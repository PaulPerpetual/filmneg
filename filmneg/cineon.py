"""Cineon log from a raw (uninverted, linear) negative scan, for grading the way
cinema does: in DaVinci Resolve with a print-film LUT such as Kodak 2383.

Cineon stores film density, not light: code value = 95 + 500 x (density above
the film base), on a 0-1023 scale (0.002 density per step, 2.046 density in
all). The film base (the clear orange edge between frames) lands on 95, the
"black" of the negative; a normally exposed grey card sits around 445-470.

A scanner is not a printing densitometer: its RGB filters see the dyes a bit
differently from the print film's (Status M / printing density), so this is
close to a lab's Cineon scan but not identical. Expect small colour
differences that a grade evens out, not a different picture.
"""
import numpy as np

STEP = 0.002      # density per code value
BLACK = 95        # code value of the film base (D-min)
MAX = 1023


def estimate_base(lin, clear=0.98, pct=99.5):
    """The film base (D-min) per channel, in linear transmittance: the clearest
    film there is, i.e. the brightest pixels, leaving out fully clear areas
    (sprocket holes, light leaking past the holder) that read near 1.0."""
    flat = lin.reshape(-1, 3)
    ok = np.all(flat < clear, axis=1) & np.all(flat > 1e-4, axis=1)
    pick = flat[ok] if ok.sum() > 100 else flat
    return [float(np.percentile(pick[:, c], pct)) for c in range(3)]


def to_cineon(lin, base):
    """Linear transmittance (0..1) -> Cineon code values / 1023 (0..1)."""
    t = np.maximum(lin.astype(np.float32), 1e-6)
    density = np.log10(np.asarray(base, np.float32)) - np.log10(t)   # density above the base
    code = BLACK + density / STEP
    return np.clip(code, 0, MAX) / MAX
