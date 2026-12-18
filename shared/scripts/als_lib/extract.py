"""Turn lecture PDFs into page-numbered text (and page images) so lessons can cite exact pages.

Uses whatever is installed: `pdftotext`/`pdftoppm` (Poppler, also shipped with Git for Windows,
TeX Live and MiKTeX), else the optional Python packages `pypdf` or `pymupdf`. A Jupyter notebook
(.ipynb) is read with the standard library: one page per cell, cited as p.N = cell N.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

THIN_CHARS = 40  # fewer visible characters than this: the page is probably a figure
# Page images: the long side in pixels unless --dpi is given. Small slide pages (a 5 in wide 4:3 deck) came out
# at about 400 px at a fixed 80 dpi, too small to read a figure.
LONG_SIDE_PX = 1600
NOTEBOOK_OUTPUT_CHARS = 4000  # saved output kept per cell; longer output is cut with a note

_EXTRA_DIRS = [
    r"C:\Program Files\Git\mingw64\bin", r"C:\Program Files\Git\usr\bin", r"C:\msys64\ucrt64\bin", r"C:\msys64\mingw64\bin",
    "/opt/homebrew/bin", "/usr/local/bin",
]


def find_tool(name: str) -> str | None:
    hit = shutil.which(name)
    if hit:
        return hit
    for d in _EXTRA_DIRS:
        for cand in (Path(d) / name, Path(d) / (name + ".exe")):
            if cand.is_file():
                return str(cand)
    return None


def parse_pages(spec: str | None, total: int) -> list[int]:
    """'1-5,8,12-' -> page numbers (1-based), clipped to the document."""
    if not spec:
        return list(range(1, total + 1))
    out: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"^(\d*)\s*-\s*(\d*)$", part)
        if m:
            a = int(m.group(1) or 1)
            b = int(m.group(2) or total)
        elif part.isdigit():
            a = b = int(part)
        else:
            raise ValueError(f"cannot read page range {part!r}; use e.g. 1-10,14")
        out.extend(range(max(1, a), min(total, b) + 1))
    return sorted(set(out))


def page_texts(pdf: Path, layout: bool = False) -> tuple[list[str], str]:
    """Text of every page, plus the name of the engine that produced it."""
    tool = find_tool("pdftotext")
    if tool:
        cmd = [tool, "-enc", "UTF-8"] + (["-layout"] if layout else []) + [str(pdf), "-"]
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode == 0:
            pages = res.stdout.decode("utf-8", "replace").split("\f")
            if pages and not pages[-1].strip():
                pages.pop()
            return pages, "pdftotext"
    try:
        import pypdf  # type: ignore
        reader = pypdf.PdfReader(str(pdf))
        return [(p.extract_text() or "") for p in reader.pages], "pypdf"
    except ImportError:
        pass
    try:
        import fitz  # type: ignore
        with fitz.open(str(pdf)) as doc:
            return [page.get_text() for page in doc], "pymupdf"
    except ImportError:
        pass
    raise RuntimeError("no PDF text extractor found: install Poppler (pdftotext) or run `pip install pypdf`")


def clean(text: str) -> str:
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.replace("\r", "").split("\n")]
    out: list[str] = []
    for ln in lines:
        if ln or (out and out[-1]):
            out.append(ln)
    return "\n".join(out).strip()


_FOOTER = re.compile(r"^\s*(\d+\s*(/|of|von)\s*\d+|\d+)\s*$", re.I)


def _lines(text: str) -> list[str]:
    return [ln.strip() for ln in text.split("\n") if ln.strip()]


def _cores(a: str, b: str) -> tuple[str, str]:
    """Two neighbouring pages' text with their page numbers removed, whitespace collapsed: a first or last line that
    is a page number on both pages and differs between them ('5' / '6', '4 of 7' / '5 of 7'). Every other line,
    numbers included (a matrix entry), is content."""
    la, lb = _lines(a), _lines(b)
    for k in (0, -1):
        if la and lb and _FOOTER.match(la[k]) and _FOOTER.match(lb[k]) and la[k] != lb[k]:
            del la[k]
            del lb[k]
    return " ".join(la), " ".join(lb)


def build_ups(pages: list[str]) -> dict[int, int]:
    """Map page -> the later page that contains it, for slides that only add text to the previous one: the page's
    whole text, numbers included, starts the next page's longer text. Two pages with the same text are both kept:
    what differs is in their images (a figure built up step by step), which the text cannot show."""
    out: dict[int, int] = {}
    for i in range(len(pages) - 2, -1, -1):
        a, b = _cores(pages[i], pages[i + 1])
        if a and len(b) > len(a) and b.startswith(a):
            out[i + 1] = out.get(i + 2, i + 2)
    return out


def render_pages(pdf: Path, pages: list[int], out_dir: Path, dpi: int | None = None) -> dict[int, Path]:
    """PNG per page: LONG_SIDE_PX on the long side, or `dpi` when given."""
    out: dict[int, Path] = {}
    if not pages:
        return out
    out_dir.mkdir(parents=True, exist_ok=True)
    tool = find_tool("pdftoppm")
    if tool:
        for n in pages:
            base = out_dir / f"{pdf.stem}-p{n:03d}"
            size = ["-r", str(dpi)] if dpi else ["-scale-to", str(LONG_SIDE_PX)]
            res = subprocess.run([tool, "-png", *size, "-f", str(n), "-l", str(n), "-singlefile", str(pdf), str(base)], capture_output=True)
            if res.returncode == 0 and base.with_suffix(".png").exists():
                out[n] = base.with_suffix(".png")
        if out:
            return out
    try:
        import fitz  # type: ignore
    except ImportError:
        raise RuntimeError("no PDF renderer found: install Poppler (pdftoppm) or run `pip install pymupdf`") from None
    with fitz.open(str(pdf)) as doc:
        for n in pages:
            target = out_dir / f"{pdf.stem}-p{n:03d}.png"
            page = doc[n - 1]
            res_dpi = dpi or max(1, round(LONG_SIDE_PX * 72 / max(page.rect.width, page.rect.height, 1)))
            page.get_pixmap(dpi=res_dpi).save(str(target))
            out[n] = target
    return out


_BLOCK = re.compile(r"^=== .+? p\.(\d+)(?: \(.*\))? ===[ \t]*$", re.M)


def read_blocks(path: Path) -> dict[int, str]:
    """Existing extracted text as {page: block including its header line}."""
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8")
    heads = list(_BLOCK.finditer(text))
    out: dict[int, str] = {}
    for k, m in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else len(text)
        out[int(m.group(1))] = text[m.start():end].rstrip("\n") + "\n"
    return out


def _cell_text(cell: dict) -> str:
    src = cell.get("source") or ""
    body = "".join(src) if isinstance(src, list) else str(src)
    kind = cell.get("cell_type") or "cell"
    parts = [body.rstrip()] if kind == "markdown" else [f"[{kind}]", body.rstrip()]
    out: list[str] = []
    for o in cell.get("outputs") or []:
        if not isinstance(o, dict):
            continue
        if o.get("output_type") == "stream":
            txt = o.get("text") or ""
        elif o.get("output_type") == "error":
            txt = f"{o.get('ename', 'Error')}: {o.get('evalue', '')}"
        else:
            data = o.get("data") or {}
            txt = data.get("text/plain") or ""
            if not txt and any(k.startswith("image/") for k in data):
                txt = "[image output, not extracted]"
        out.append("".join(txt) if isinstance(txt, list) else str(txt))
    shown = "\n".join(x.rstrip() for x in out if x.strip())
    if shown:
        if len(shown) > NOTEBOOK_OUTPUT_CHARS:
            shown = shown[:NOTEBOOK_OUTPUT_CHARS].rstrip() + "\n[output cut]"
        parts += ["[output]", shown]
    lines = [ln.rstrip() for ln in "\n".join(parts).replace("\r", "").split("\n")]
    return "\n".join(lines).strip()


def notebook_texts(path: Path) -> tuple[list[str], str]:
    """One text per notebook cell (markdown, code and saved outputs), in order."""
    try:
        nb = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read the notebook: {exc}") from None
    cells = nb.get("cells") if isinstance(nb, dict) else None
    if not isinstance(cells, list):  # nbformat 3 kept cells in worksheets
        cells = [c for w in (nb.get("worksheets") or []) if isinstance(w, dict) for c in w.get("cells") or []]
    return [_cell_text(c) for c in cells if isinstance(c, dict)], "notebook"


def is_notebook(path: Path) -> bool:
    return Path(path).suffix.lower() == ".ipynb"


def extract(pdf: Path, out_dir: Path, pages: str | None = None, images: str = "none", dpi: int | None = None,
            keep_builds: bool = False, layout: bool = False, text: bool = True, images_dir: Path | None = None) -> dict:
    """Write <out_dir>/<stem>.txt with `=== <stem> p.N ===` headers and return a report.

    With `pages` and an existing text file, only those pages are replaced; the other pages are kept, so
    re-running for a few pages (e.g. to render their images) never shrinks the text. `text=False` only
    renders images, into `images_dir` when given (else beside the text). Build-up pages get no image: their
    content is on the page that replaces them.
    """
    pdf = Path(pdf)
    if not pdf.is_file():
        raise FileNotFoundError(pdf)
    notebook = is_notebook(pdf)
    if notebook:  # cells keep their indentation; a cell is never a build-up of the previous one
        texts, engine = notebook_texts(pdf)
    else:
        raw, engine = page_texts(pdf, layout)
        texts = [clean(t) for t in raw]
    wanted = parse_pages(pages, len(texts))
    merged = {} if keep_builds or notebook else build_ups(texts)
    thin = [] if notebook else [n for n in wanted if len(re.sub(r"\s", "", texts[n - 1])) < THIN_CHARS]
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{pdf.stem}.txt"
    blocks: dict[int, str] = {}
    toc: list[tuple[int, str, int]] = []
    dropped: list[int] = []
    for n in wanted:
        if n in merged and merged[n] in wanted:
            dropped.append(n)
            continue
        body = texts[n - 1]
        head = [ln for ln in body.split("\n") if ln.strip()][:2]
        toc.append((n, " · ".join(head)[:90], len(body)))
        note = " (no text: figure or image, look at the page image)" if n in thin else ""
        blocks[n] = f"=== {pdf.stem} p.{n}{note} ===\n{body}\n"
    kept = 0
    if text:
        if pages:  # a page subset updates the file instead of replacing it
            old = read_blocks(target)
            for n in dropped:
                old.pop(n, None)
            kept = len([n for n in old if n not in blocks])
            old.update(blocks)
            blocks = old
        target.write_text("\n".join(blocks[n] for n in sorted(blocks)), encoding="utf-8")
    shots: dict[int, Path] = {}
    if images != "none" and not notebook:
        pick = [n for n in (wanted if images == "all" else thin) if n not in dropped]
        shots = render_pages(pdf, pick, Path(images_dir) if images_dir else out_dir, dpi)
    return {
        "pdf": str(pdf), "text": target if text or target.exists() else None, "text_written": text, "kept": kept,
        "engine": engine, "pages": len(texts), "written": len(toc) if text else 0,
        "chars": sum(c for _, _, c in toc), "thin": thin, "merged": {k: v for k, v in merged.items() if k in wanted},
        "images": shots, "toc": toc, "notebook": notebook,
    }


def ranges(nums: list[int]) -> str:
    """[1,2,3,7] -> '1-3, 7'"""
    out: list[str] = []
    start = prev = None
    for n in sorted(nums):
        if prev is not None and n == prev + 1:
            prev = n
            continue
        if start is not None:
            out.append(str(start) if start == prev else f"{start}-{prev}")
        start = prev = n
    if start is not None:
        out.append(str(start) if start == prev else f"{start}-{prev}")
    return ", ".join(out)
