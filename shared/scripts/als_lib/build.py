"""Assemble a self-contained HTML page from a template, the design system and a JSON data file."""
from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path

from . import progress
from .paths import DESIGN, TEMPLATE_FOR_KIND, TEMPLATES, module_of, read_json, version
from .findings import Finding
from .lessoncheck import default_depth_name
from .validate import Ctx, check_data

EARLY = (
    "(function(){try{var m=localStorage.getItem('als:mode')||'auto';"
    "var d=m==='dark'||(m==='auto'&&window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches);"
    "document.documentElement.setAttribute('data-als-mode',d?'dark':'light');}catch(e){}})();"
)


class BuildError(Exception):
    def __init__(self, msg: str, errors: list | None = None, warnings: list | None = None):
        super().__init__(msg)
        self.errors = errors or []
        self.warnings = warnings or []


def _safe_json(data) -> str:
    """JSON that cannot close the surrounding <script> element."""
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return s.replace("</", "<\\/").replace("<!--", "<\\u0021--").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def css_bundle() -> str:
    """base.css (the component contract) followed by theme.css (the tokens)."""
    return "\n".join((DESIGN / f).read_text(encoding="utf-8") for f in ("base.css", "theme.css"))


RTL_LANGS = {"ar", "he", "fa", "ur", "ps", "sd", "ckb", "yi", "dv", "ug"}


def is_rtl(data: dict) -> bool:
    """Right-to-left page? `dir` in the data file wins; otherwise the language decides."""
    if data.get("dir") in ("rtl", "ltr"):
        return data["dir"] == "rtl"
    return str(data.get("lang") or "en").split("-")[0].lower() in RTL_LANGS


def render(data: dict) -> str:
    kind = data.get("kind")
    if kind == "lesson" and not data.get("depth"):
        data = dict(data, depth=default_depth_name(data))  # the mode sets the default depth the page opens at
    tpl_name = TEMPLATE_FOR_KIND.get(kind)
    if not tpl_name:
        raise BuildError(f"no template for kind {kind!r}")
    tpl = (TEMPLATES / tpl_name).read_text(encoding="utf-8")
    core = (TEMPLATES / "i18n.js").read_text(encoding="utf-8") + "\n" + (TEMPLATES / "core.js").read_text(encoding="utf-8")
    out = (
        tpl.replace("{{lang}}", html.escape(data.get("lang") or "en", quote=True))
        .replace("{{dir}}", "rtl" if is_rtl(data) else "ltr")
        .replace("{{title}}", html.escape(data.get("title", "Study"), quote=False))
        .replace("{{version}}", version())
    )
    for marker, value in (
        ("/*ALS:EARLY*/", EARLY),
        ("/*ALS:CSS*/", css_bundle()),
        ("/*ALS:CORE*/", core),
    ):
        if marker not in out:
            raise BuildError(f"template {tpl_name} is missing marker {marker}")
        out = out.replace(marker, value, 1)
    if "/*ALS:VIZ*/" in out:
        out = out.replace("/*ALS:VIZ*/", (TEMPLATES / "viz.js").read_text(encoding="utf-8"), 1)
    if "<!--ALS:DATA-->" not in out:
        raise BuildError(f"template {tpl_name} is missing the data marker")
    out = out.replace("<!--ALS:DATA-->", '<script type="application/json" id="als-data">' + _safe_json(data) + "</script>", 1)
    return out


IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml"}
IMAGE_WARN_BYTES = 1_500_000


def embed_images(data: dict, base: Path) -> list[str]:
    """Inline `figure` slide images as data URIs so the page stays self-contained. Returns warnings."""
    warns: list[str] = []
    if data.get("kind") != "lesson":
        return warns
    for i, s in enumerate(data.get("slides", [])):
        img = s.get("image") if s.get("layout") == "figure" else None
        if not img or re.match(r"^(data:|https?://)", img):
            continue
        path = (base / img).resolve()
        mime = IMAGE_TYPES.get(path.suffix.lower())
        if not mime:
            raise BuildError(f"$.slides[{i}].image: unsupported image type {path.suffix!r}; use png, jpg, gif, webp or svg")
        if not path.is_file():
            raise BuildError(f"$.slides[{i}].image: file not found: {path}")
        raw = path.read_bytes()
        if len(raw) > IMAGE_WARN_BYTES:
            warns.append(f"$.slides[{i}].image: {len(raw) // 1024} KB; render the page at a lower dpi to keep the lesson small")
        s["image"] = f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")
    return warns


def default_output(src: Path) -> Path:
    src = src.resolve()
    if src.parent.name == "data" and module_of(src):
        return src.parent.parent / "out" / (src.stem + ".html")
    return src.with_suffix(".html")


def module_title(src: Path, module_id: str, ws: Path | None = None) -> str:
    """The module's readable title for page headers: module.md's title when the module exists (next to the data
    file, or in the workspace), else one read from the id ('linear-algebra' -> 'Linear algebra')."""
    from .workspace import frontmatter, readable_title
    cands = []
    parts = src.resolve().parts
    if "modules" in parts:
        k = len(parts) - 1 - parts[::-1].index("modules")
        if k + 1 < len(parts) and parts[k + 1] == module_id:
            cands.append(Path(*parts[:k + 2]) / "module.md")
    if ws is not None:
        cands.append(Path(ws) / "modules" / module_id / "module.md")
    for mf in cands:
        if mf.is_file():
            title = str(frontmatter(mf.read_text(encoding="utf-8")).get("title") or "").strip()
            if title and title != module_id:
                return title
    return readable_title(module_id)


def build_file(src: Path, out: Path | None = None, ws: Path | None = None, embed_due: bool = True,
               partial: bool = False, text_dirs=()) -> tuple[Path, list]:
    """Validate and build one data file. Returns (output path, warnings as Finding objects).

    Raises BuildError carrying `.errors` and `.warnings` (Finding lists) when the data is invalid.
    """
    try:
        data = read_json(src)
    except ValueError as exc:
        err = Finding("JSON", f"invalid JSON: {exc}")
        raise BuildError(str(err), [err], []) from exc
    errs, warns = check_data(data, Ctx(Path(src).resolve().parent, text_dirs, partial))
    if errs:
        raise BuildError("data file is invalid:\n  " + "\n  ".join(str(e) for e in errs), errs, warns)
    if ws is not None and not ws.exists():
        ws = None
    if embed_due and ws and data.get("kind") == "deck" and data.get("module"):
        ids = progress.due(ws, data["module"]).get(data["module"], [])
        known = {c["id"] for c in data["cards"]}
        data["_due"] = [i for i in ids if i in known]
    if data.get("kind") == "lesson" and data.get("module"):
        data["_moduleTitle"] = module_title(Path(src), str(data["module"]), ws)
    try:
        warns = warns + [Finding("L-IMG-2", w) for w in embed_images(data, Path(src).resolve().parent)]
    except BuildError as exc:
        err = Finding("L-IMG-1", str(exc))
        raise BuildError(str(exc), [err], warns) from exc
    page = render(data)
    out = (out or default_output(src)).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return out, warns


def build_data(data: dict, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(data), encoding="utf-8")
    return out
