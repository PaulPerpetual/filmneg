"""Saved adjustments (presets), e.g. a standard starting point for a film stock.

A preset is the adjustments of a frame without what belongs to that frame
alone (crop, rotation, automatic black/white points): the same set Copy
settings takes. Presets are plain JSON files in ~/Documents/filmneg presets
(FILMNEG_PRESETS overrides it), so they can be backed up, shared or edited.
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

FRAME_ONLY = ("crop", "angle", "quarter", "black", "white", "base", "mode")


def folder() -> Path:
    return Path(os.environ.get("FILMNEG_PRESETS") or Path.home() / "Documents" / "filmneg presets")


def settings_of(params):
    return {k: v for k, v in params.items() if k not in FRAME_ONLY}


def _file(name):
    safe = re.sub(r'[/\\:*?"<>|]+', "-", name).strip(" .") or "preset"
    return folder() / (safe + ".json")


def names():
    d = folder()
    return sorted((p.stem for p in d.glob("*.json")), key=str.lower) if d.is_dir() else []


def load(name):
    return json.loads(_file(name).read_text())["settings"]


def save(name, settings, frames=None):
    path = _file(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = {"name": name, "settings": settings_of(settings)}
    if frames:
        doc["averaged_from"] = frames
    path.write_text(json.dumps(doc, indent=1))
    return path


def average(items):
    """The average of several frames' settings: numbers and lists of numbers
    are averaged (curves point by point), anything else takes the most common
    value."""
    items = [x for x in items if x is not None]
    if not items:
        return None
    first = items[0]
    if all(isinstance(x, bool) for x in items):
        return Counter(items).most_common(1)[0][0]
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in items):
        return sum(items) / len(items)
    if all(isinstance(x, dict) for x in items):
        keys = list(dict.fromkeys(k for x in items for k in x))
        return {k: average([x.get(k) for x in items]) for k in keys}
    if all(isinstance(x, list) and len(x) == len(first) for x in items):
        return [average([x[i] for x in items]) for i in range(len(first))]
    common = Counter(json.dumps(x, sort_keys=True) for x in items).most_common(1)[0][0]
    return json.loads(common)
