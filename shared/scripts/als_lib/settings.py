"""Lesson settings collapsed into three coherent presets: mode, strict_only, lang.

Stored as `lesson_*` keys in the front matter of profile.md (all modules) or modules/<id>/module.md
(one module). Resolution: module.md, then profile.md, then the default. Legacy keys (`lesson_depth`,
`lesson_grounding`, `lesson_audience`, `lesson_explain`, `lesson_view`, `lesson_language`) are still
read and accepted as aliases so existing workspaces keep working without destructive flag collisions.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import workspace
from .paths import module_dir

# Primary settings: key -> (allowed values or None for free text, default, what it does)
LESSON: dict[str, tuple[list[str] | None, str, str]] = {
    "lesson_mode": (
        ["learn", "revise", "present"],
        "learn",
        "learn = standalone teaching (lead, full explain, point details, checks every 4-5 slides); "
        "revise = compact exam review (shorter prose, frequent checks); "
        "present = live-talk deck (compact slides, opens in Present view)",
    ),
    "lesson_strict_only": (
        ["off", "on"],
        "off",
        "off = source-grounded with badged gap-fills (bridge/intuition) for undefined handout terms; "
        "on = strict-only (no bridge or grounded:false; omit undefined terms and flag in handover)",
    ),
    "lesson_lang": (
        None,
        "source",
        "source = same language as the material; or a language code/name, e.g. en, de, ar",
    ),
}

# Coherent envelope fields expanded from each mode preset (no contradictory combos)
PRESETS: dict[str, dict[str, str]] = {
    "learn": {"mode": "learn", "depth": "medium", "explain": "full", "view": "study"},
    "revise": {"mode": "revise", "depth": "brief", "explain": "short", "view": "study"},
    "present": {"mode": "present", "depth": "brief", "explain": "off", "view": "present"},
}

ALIASES: dict[str, dict[str, str]] = {
    "lesson_mode": {
        "study": "learn",
        "full": "learn",
        "first-time": "learn",
        "medium": "learn",
        "standard": "learn",
        "normal": "learn",
        "deep": "learn",
        "detailed": "learn",
        "revision": "revise",
        "review": "revise",
        "brief": "revise",
        "short": "revise",
        "slides": "present",
        "talk": "present",
        "off": "present",
    },
    "lesson_strict_only": {
        "true": "on",
        "yes": "on",
        "1": "on",
        "strict": "on",
        "false": "off",
        "no": "off",
        "0": "off",
        "bridged": "off",
        "extended": "off",
    },
}

# Legacy short/full key names mapped to the three primary settings
_LEGACY_KEY: dict[str, str] = {
    "lesson_language": "lesson_lang",
    "lesson_strict": "lesson_strict_only",
    "lesson_grounding": "lesson_strict_only",
    "lesson_depth": "lesson_mode",
    "lesson_audience": "lesson_mode",
    "lesson_explain": "lesson_mode",
    "lesson_view": "lesson_mode",
}


def preset_defaults(mode: str, strict_only: str = "off") -> dict[str, str]:
    """Expand a (mode, strict_only) pair into coherent lesson JSON envelope fields."""
    m = normalise("lesson_mode", mode)
    if m not in PRESETS:
        raise ValueError(f"unknown lesson_mode {mode!r}; choose from {', '.join(PRESETS)}")
    s = normalise("lesson_strict_only", strict_only)
    if s not in ("off", "on"):
        raise ValueError(f"lesson_strict_only must be off or on; got {strict_only!r}")
    out = dict(PRESETS[m])
    out["grounding"] = "strict" if s == "on" else "bridged"
    return out


def normalise(key: str, value: str | None) -> str:
    value = str(value or "").strip()
    return ALIASES.get(key, {}).get(value.lower(), value)


def _extract_from_source(source: dict[str, str], key: str) -> str:
    """Read primary key first, then fall back to legacy keys inside the same front-matter dict."""
    v = normalise(key, source.get(key))
    if v:
        return v
    if key == "lesson_lang":
        return normalise(key, source.get("lesson_language"))
    if key == "lesson_strict_only":
        for lk in ("lesson_strict", "lesson_grounding"):
            v = normalise(key, source.get(lk))
            if v:
                return v
    if key == "lesson_mode":
        # Check explicit mode-implying legacy flags in priority order (view=present, explain=off, audience=revision, depth=brief, else learn)
        for lk in ("lesson_view", "lesson_explain", "lesson_audience", "lesson_depth"):
            raw = str(source.get(lk) or "").strip().lower()
            if not raw:
                continue
            if lk == "lesson_view" and raw == "present":
                return "present"
            if lk == "lesson_explain" and raw == "off":
                return "present"
            if lk == "lesson_explain" and raw == "short":
                return "revise"
            if lk == "lesson_audience" and raw == "revision":
                return "revise"
            if lk == "lesson_depth" and raw in ("brief", "short"):
                return "revise"
            v = normalise(key, raw)
            if v in PRESETS:
                return v
    return ""


def resolve(ws: Path | None, module: str | None = None) -> dict[str, dict[str, str]]:
    """Return {key: {value, from, help}} for the three lesson settings."""
    prof = workspace.profile(ws) if ws and (ws / "profile.md").exists() else {}
    mod = workspace.module_info(ws, module) if ws and module else {}
    out: dict[str, dict[str, str]] = {}
    for key, (allowed, default, text) in LESSON.items():
        value, origin = default, "default"
        for source, label in ((prof, "profile.md"), (mod, f"modules/{module}/module.md")):
            v = _extract_from_source(source, key)
            if v and (allowed is None or v in allowed):
                value, origin = v, label
        out[key] = {"value": value, "from": origin, "help": text}
    return out


def check(key: str, value: str) -> tuple[str, str]:
    """Return the canonical key and normalised value, or raise ValueError."""
    raw_key = key.strip().lower()
    if not raw_key.startswith("lesson_"):
        raw_key = "lesson_" + raw_key
    canon = _LEGACY_KEY.get(raw_key, raw_key)
    if canon not in LESSON:
        raise ValueError(f"unknown setting {raw_key!r}; choose from {', '.join(LESSON)} (or short names: mode, strict_only, lang)")
    allowed = LESSON[canon][0]
    norm = normalise(canon, value)
    if allowed is not None and norm not in allowed:
        raise ValueError(f"{canon} must be one of {', '.join(allowed)}; got {value!r}")
    if not norm or "\n" in norm:
        raise ValueError(f"{canon} needs a one-line value")
    return canon, norm


def set_frontmatter(path: Path, values: dict[str, str]) -> None:
    """Set `key: value` lines in a file's front matter, keeping every other line as it is."""
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    m = re.match(r"^(﻿?---\s*\n)(.*?)(\n---\s*(?:\n|$))", text, re.S)
    if m:
        head, body, tail, rest = m.group(1), m.group(2), m.group(3), text[m.end():]
    else:
        head, body, tail, rest = "---\n", "", "\n---\n\n", text
    lines = body.splitlines()
    for key, value in values.items():
        new = f"{key}: {value}"
        for i, line in enumerate(lines):
            if re.match(rf"^{re.escape(key)}\s*:", line):
                lines[i] = new
                break
        else:
            lines.append(new)
    path.write_text(head + "\n".join(lines) + tail + rest, encoding="utf-8")


def save(ws: Path, pairs: dict[str, str], module: str | None = None) -> Path:
    values = dict(check(k, v) for k, v in pairs.items())
    if module:
        target = module_dir(ws, module) / "module.md"
        if not target.exists():
            raise FileNotFoundError(f"no module {module!r} in {ws} (create it with: als.py module new {module} --title ...)")
    else:
        target = ws / "profile.md"
        if not target.exists():
            workspace.init(ws)
    set_frontmatter(target, values)
    return target
