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

# Built-in black & white starting points. Each sets only the b/w mix and the
# Light curve (deltas at the curve's 13 control points, tone 0..1:
# 0, .03, .1, .2 ... .9, .97, 1); everything else on the frame stays, and
# the Light curve can be reshaped afterwards. No grain. A saved preset of the
# same name takes their place.
BUILTIN = {
    # plain panchromatic grey, no curve: the honest base to work from
    "B&W · Neutral": {"bw": {"filter": "neutral", "mix": [0.25, 0.65, 0.10]},
                      "curves": {"lightness": [0.0] * 13}},
    # Tri-X mix with its soft toe and shoulder
    "B&W · Tri-X": {"bw": {"filter": "trix", "mix": [0.30, 0.55, 0.15], "film": True},
                    "curves": {"lightness": [0.0] * 13}},
    # deep blacks and presence, skin light and open (yellow-orange mix), not smoothed
    "B&W · Lindbergh portrait": {
        "bw": {"filter": "custom", "mix": [0.42, 0.50, 0.08], "film": False},
        "curves": {"lightness": [0.0, -0.025, -0.06, -0.075, -0.06, -0.03, 0.0,
                                 0.03, 0.05, 0.05, 0.03, 0.01, 0.0]}},
    # long dark greys, lowered middle, no pure white (tops out near 90%), low contrast
    "B&W · van der Molen landscape": {
        "bw": {"filter": "custom", "mix": [0.25, 0.65, 0.10], "film": False},
        "curves": {"lightness": [0.0, 0.01, 0.012, -0.015, -0.05, -0.075, -0.09,
                                 -0.095, -0.1, -0.1, -0.1, -0.1, -0.1]}},
    # full scale, glowing highlights, open shadows; a little green for modelled skin and leaves
    "B&W · Weston": {
        "bw": {"filter": "custom", "mix": [0.20, 0.70, 0.10], "film": True},
        "curves": {"lightness": [0.0, -0.01, -0.025, -0.035, -0.025, -0.008, 0.01,
                                 0.025, 0.035, 0.03, 0.015, 0.005, 0.0]}},
    # pale and open, light greys, no deep black, hazy skies (a bit more blue), gentle
    "B&W · Robert Adams": {
        "bw": {"filter": "custom", "mix": [0.25, 0.55, 0.20], "film": True},
        "curves": {"lightness": [0.04, 0.045, 0.055, 0.065, 0.07, 0.07, 0.065,
                                 0.055, 0.04, 0.025, 0.012, 0.004, 0.0]}},
}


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


def builtin_names():
    """The built-in presets not replaced by a saved one of the same name."""
    mine = set(names())
    return [n for n in BUILTIN if n not in mine]


def load(name):
    path = _file(name)
    if not path.exists() and name in BUILTIN:
        return json.loads(json.dumps(BUILTIN[name]))
    return json.loads(path.read_text())["settings"]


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
