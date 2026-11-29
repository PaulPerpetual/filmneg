"""Selective colour: change hue, saturation and brightness of one colour only
(e.g. a blue t-shirt), in Oklab, with a soft falloff so there are no edges.

An adjustment is a dict:
  hue      picked hue (radians, Oklab a/b plane)
  L        picked lightness (Oklab L, 0..1)
  range    full hue width that is fully affected (radians)
  soft     extra width over which it fades out (radians)
  lum      0 = any brightness; else only lightness within ±lum of L (fading over 0.08)
  skin     protect skin tones (unless the picked colour is itself skin)
  dh       hue shift (radians)
  ds       saturation change (-1 .. +1: chroma x (1 + ds))
  dl       brightness change (Oklab L, about -0.2 .. +0.2)
  dc       contrast within this colour, around the picked lightness L (-0.8 .. +1)
The browser's live preview mirrors weight() and apply() line for line.
"""
import numpy as np

from .color import SKIN_HUE

DEFAULT = {"hue": 0.0, "L": 0.5, "range": 0.5, "soft": 0.35, "lum": 0.0, "skin": True,
           "dh": 0.0, "ds": 0.0, "dl": 0.0, "dc": 0.0}
CHROMA = (0.012, 0.045)   # greys don't belong to any colour: fade in over this chroma
SKIN = (0.22, 0.45)       # protection: full within 0.22 rad (~13°) of skin hue, none beyond 0.45


def _smooth(e0, e1, x):
    t = np.clip((x - e0) / max(e1 - e0, 1e-6), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _hue_dist(h, h0):
    return np.abs(np.angle(np.exp(1j * (h - h0))))


def weight(L, C, h, adj):
    a = {**DEFAULT, **adj}
    w = 1 - _smooth(a["range"] / 2, a["range"] / 2 + a["soft"], _hue_dist(h, a["hue"]))
    w = w * _smooth(CHROMA[0], CHROMA[1], C)
    if a["lum"] > 0:
        w = w * (1 - _smooth(a["lum"], a["lum"] + 0.08, np.abs(L - a["L"])))
    if a["skin"] and _hue_dist(a["hue"], SKIN_HUE) > SKIN[1]:
        w = w * _smooth(SKIN[0], SKIN[1], _hue_dist(h, SKIN_HUE))
    return w


def mask(lab, adjustments):
    """How much each pixel belongs to the selections (0..1), before any change."""
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    C, h = np.hypot(A, B), np.arctan2(B, A)
    total = np.zeros_like(L)
    for adj in adjustments:
        total = np.maximum(total, weight(L, C, h, adj))
    return total


def apply(lab, adjustments):
    """lab: Oklab (..., 3). Returns the changed lab."""
    if not adjustments:
        return lab
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    for adj in adjustments:
        a = {**DEFAULT, **adj}
        C, h = np.hypot(A, B), np.arctan2(B, A)
        w = weight(L, C, h, a)
        h = h + w * a["dh"]
        C = C * np.maximum(1 + w * a["ds"], 0)
        L = L + w * (a["dl"] + a["dc"] * (L - a["L"]))
        A, B = C * np.cos(h), C * np.sin(h)
    return np.stack([L, A, B], axis=-1)
