# filmneg

Colour correction for film scans, built around a back-and-forth between the
computer and your eye. It runs locally on your Mac: a small Python engine plus
a browser UI.

The engine fixes what is physical (casts that change with brightness, the
scanner's per-channel clipping) with as small and smooth a change as possible.
The aesthetic decisions stay with you: gentle colour pushes straight on the
image, classic levels, and curves that show the change magnified.

## Setup

Python 3.9 or newer (the one that comes with macOS works).

```sh
git clone https://github.com/PaulPerpetual/filmneg.git
cd filmneg
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

### As a Mac app

```sh
./make-mac-app.sh            # once, in the filmneg folder after pip install -e .
```

puts **filmneg.app** on your Desktop (`./make-mac-app.sh /Applications` puts
it there instead); drag it to the Dock. Opening it asks for a folder of scans
(it remembers the last one); dropping a folder or a TIFF on its icon opens
that. The browser opens by itself. Opening it again with another folder
stops the filmneg that was running. The app uses this folder's code, so
`git pull` updates it too.

## Use

```sh
filmneg ~/Scans/roll-12            # a folder of TIFFs
filmneg ~/Scans/roll-12/frame03.tif
```

The file menu lists the scans in that folder and its subfolders (three levels
down, e.g. a folder of rolls); *Paste to roll* only touches the frames in the
same folder as the one you have open.

Your browser opens at `http://127.0.0.1:8765`. Edits are saved next to each
scan as `frame03.tif.filmneg.json` (the scan itself is never touched). Export
writes `frame03_filmneg.tif` (then `frame03_filmneg-2.tif`, `-3`, …: earlier exports are never overwritten), 16-bit, with the scan's colour profile, ready
for Pixelmator. **Export JPEG** writes `frame03_filmneg.jpg` (numbered the same
way) at full size, converted to sRGB, quality 95: for sharing, the web and
competitions.

**Reopening an export.** Every export carries the settings it was made with
(inside the file). The file menu lists exports under *Exports*; picking one
(or running `filmneg frame03_filmneg-2.tif`) opens the original scan with
exactly those settings, so you carry on editing from the full 16-bit scan, not
from the export. If you had changed the scan since, that state is kept as a
version called "Before reopening …". An export that another app saved over
(e.g. Pixelmator) has lost the settings: the scan then opens as it is.

### Photos from a camera (e.g. TIFFs from Canon DPP)

filmneg reads the colour profile embedded in any file (sRGB, Adobe RGB, Wide
Gamut RGB, ProPhoto, Display P3, …), so a picture looks as it does in
Pixelmator or Preview. A finished photo from a camera or raw converter (EXIF
exposure data, a camera maker or DPP / Lightroom / Capture One in the file)
opens exactly as it is: no film-border crop, no levels stretch, no highlight
roll-off; Reset goes back to that. Auto still works if you ask for it.

### A good order of work

1. **Auto** sets each channel's black and white point (crop is detected on first open; Reset in crop mode re-detects it)
   from the histogram. It runs by itself the first time you open a scan.
2. Set **Light** (its own panel, right above Levels): what neutral means.
   Pure grey, or keeping the light the picture was taken in (shade, daylight,
   golden hour, tungsten); **Warmth** sets anything in between, **Tint** leans
   green or magenta, **By brightness** leans highlights, midtones and shadows
   on their own. It doesn't change the picture by itself: it is what the
   points (their colour and *Correct just here*) and the grey eyedropper aim
   for.
3. The **eyedroppers in Levels** (keys K, N, W), like Photoshop's: one click
   on something that should be black (with detail, zone II), neutral grey or
   white (with texture, zone VIII, never a highlight or a lamp) sets Levels
   straight away. Black and white land neutral at 10 and 245 (not 0 and 255,
   so they keep a little density and look natural); grey brings red and blue
   to green (green keeps the brightness), or to the Light's colour. **Hold
   and drag** towards a colour (the wheel of Shift colour: up yellow, down
   blue, right magenta, left green; ⌥ finer) to leave the spot that much off
   neutral, e.g. a slightly warm black. **Black** and **White** next to the
   histogram say how dark and bright they land (0 / 255 for truly black and
   white). Each click or drag is one undo step, and the sliders stay yours to
   readjust.
4. Fine-tune black and white points in **Levels** if the scan needs it.
5. Fine-tune by hand with **Shift colour**, **Shift brightness** or the curves.

### Tools and keys

| Key | Tool |
|---|---|
| P | Measure: click a spot or drag an area to pin a point that is only read (see Points). Points update after every edit and are marked on the curves. Hover one and click it to remove it (or press Delete), drag to move it |
| C | Shift colour (the target button in Colour by tone): click a spot, drag towards a colour on the wheel. Bends warmth/tint gently at that brightness only; the further you drag, the stronger. Its bell shows in the Colour by tone panel while you drag |
| L | Shift brightness (the target button in Curves): same, but drag up to brighten or down to darken that brightness |
| [ / ] | Narrower / wider Shift colour and Shift brightness |
| pinch, ⌘+ / ⌘−, 0 | Zoom (zoomed-in detail is rendered from full resolution), fit. Two-finger scroll moves around |
| K / N / W | The black / grey / white eyedroppers of Levels: click to set Levels (neutral), hold and drag towards a colour to leave that colour; no point is left behind |
| S | Skin point: click for one point, click and drag for an area (dust specks inside are ignored). Drag a point to move it; hover it and click to remove it (or press Delete) |
| R | Crop & straighten: the sidebar shows angle, *Level by line* (draw along a horizon or wall edge), aspect ratio (6×7, 4×5, …), lens distortion and *Reset*. Drag the corners or edges to fine-tune, inside to move; a press outside the crop pulls the nearest edge there, ⇧-drag draws a new crop, dragging outside the picture rotates (⌥ finer). Leave with Done |
| ⌘[ / ⌘] | Rotate 90° left / right (also the two rotate buttons in the toolbar and in Crop). The view turns; crop, points and dust stay where they are, and the export comes out turned. Not copied by Copy settings |
| H | Selective colour: click a colour on the picture (a t-shirt), drag left/right for its saturation; ⇧ brightness, ⌘ contrast |
| B | Browse: every scan as a small picture; click one to open it (Esc closes) |
| D | Dust: find dust and hairs, review the ranked list, repair (see below) |
| right-click | Background colour around the picture (white, mid grey, dark), fit |
| \\ (hold) | Before: the scan as the scanner delivered it |
| ⌘Z / ⇧⌘Z or ⌘Y | Undo / redo (a short note on the image says what was undone) |

Hover a point (on the image or in its list) to highlight it: a small grey ×
badge appears, a click removes it (no modifier key), a drag moves it, and the
Delete key works too.

### Points

Measured points and samples are one list in the **Points** panel, numbered 1,
2, … on the image and on the curves. Click a row to see the point: change
its role (*Measure* or *Skin*)
and read what it is now (R/G/B, brightness and zone, colour in words, how it
compares with skin). Drag a point to move it; hover it and click to remove it
(or press Delete).

**Correct just here** has a slider per cast: *Blue ↔ yellow* and *Green ↔
magenta* (for a skin point, *Pink ↔ yellow* against typical skin). The middle
is neutral (in the colour of the **Light**, if one is set), and the knob sits where the point's cast is now, so drag it
toward the middle to correct, or double-click to make it neutral. It bends
the Colour by tone curves around that point's brightness only; its reach is
the **width** (the little bell slider next to Smooth / Reset, or `[` `]`).
While you hover or drag these sliders, the bell they act with shows on the
Colour by tone curve. The point's details sit at the top of the Points
panel, right under the curves.

### Shift, Tilt and Bend

Under the Colour by tone curve, **Shift** moves the whole curve up or down (an
overall cast, the same at every brightness), **Tilt** and **Bend** show the
straight and the gently bent part of the shown curve (Yellow/Blue or Magenta/Green), in 0–255
steps. Film crossover is mostly a tilt (e.g. cool shadows, warm highlights),
sometimes with one soft bend; a curve that waves up and down is usually
fitted to things that aren't grey. Moving a slider adds or takes away only
that part, so your own edits stay; double-click takes it out. They read the
curve itself, so they always match what you see.

A good order: black and white points with the Levels eyedroppers (K, W), the
grey one (N), then Shift / Tilt / Bend for what is left, R/G/B curves rarely, the
Light curve for contrast.

### Zones

Each point shows which of Ansel Adams' zones it is in now (zone n at
brightness n/10, as marked under the curves). Under **Curves**, on the
**Light** tab, **Zones** folds out a small table of what typically sits in each
zone (V grey card, grass, darker skin; VI light skin in sun; VIII textured
snow, …), with the numbers of the points in each zone now. Shaping the Light
curve to put things where they belong is up to you; nothing is fitted.

The switch in the title of Base, Levels, Curves and Colour by tone
turns that panel's adjustments off for a moment, to see what it does. It isn't saved and
doesn't touch the settings. Dust has its own *Repair here* switch.
The arrow next to it (also on Light, and on Colour wheels, where it centres
them) **reverts** that panel to its defaults. ⌘Z brings it back.

The numbers next to the Base sliders are fields: click one, then ↑/↓ steps
by 0.1 and ←/→ by 0.01 (⇧ for ten times that), or type a value and press
Enter. Double-click a slider to reset it.

**Highlights** and **Shadows** in Base set how gently the brightest parts
roll off into white and the darkest into black.

**Roll workflow.** *Copy settings* (⇧⌘C) takes this frame's adjustments,
*Paste* (⇧⌘V) puts them on another frame, *Paste to roll…* on every other
frame in the folder. Crop, rotation and each frame's automatic black/white
points are not copied. A frame that already had edits keeps them as a version
called "Before paste".

**Versions.** *Save current as version* keeps the adjustments; click a version
to switch to it (undo goes back), double-click its name to rename it.

Click a panel's title to fold it away. The eye in the Points panel hides the
points on the image. Points are
drawn quietly: a thin white ring and a small numbered pill (a coloured dot in
it shows a sample's role; the selected point's pill is blue).

### Levels

Classic levels, like Pixelmator Pro's: a histogram of the image before levels
and curves, black / grey / white input triangles under it, and output black and
white on the bar below. **RGB** moves all three channels, **R**, **G**, **B**
one each (a channel's levels apply first, then RGB). The number fields take
exact values. Clicking anywhere in the histogram moves the nearest triangle
there. To fine-tune clipping, zoom in: pinch over the histogram, use the
magnifier (click to zoom in, ⌥-click out, double-click for everything) or
pick Shadows / Highlights in the menu. Scroll sideways to move along. Hold ⌥ while dragging a triangle (black, grey, white or output) for fine
adjustment: it moves at a tenth of the speed, and you can press or let go of ⌥
mid-drag without the triangle jumping. A drag in a zoomed view
also moves the triangles in finer steps, and a click still places a triangle
that is out of view.
While you drag the black or white point, the image shows what gets clipped
(red = white, blue = black), like Lightroom's clipping warning. The panel also says how much is
clipped.

### Dust

The Flextight has no infrared dust channel, so filmneg finds dust in the
picture itself. On an inverted scan, dust and hairs are small bright specks
and thin bright lines. **Find dust** (in the Dust tool, D) looks inside the
crop and lists every candidate with how likely it is dust: specks and hairs on
smooth ground (sky, walls, skin) score high; bright details in busy texture
(catch lights, lettering, glass) score low.

- Spots from **Repair from** (60% by default) upwards are repaired until you
  decide them yourself. **Size** limits the list and the repairs to spots
  between two sizes (longest side in scan pixels, 2–150 by default; ↑/↓ in
  the fields step it).
- Reviewing: click a row, or walk the list with ↑/↓. The spot zooms to a
  comfortable size, the rest dims, corner brackets frame it and it shows
  **unrepaired**. **Return** shows the repair; **Return** again keeps it and moves
  to the next spot; **⌫** leaves it alone and moves on. Decided spots move
  down to *Kept* or *Left alone*. Esc goes back to the overview, where every
  spot has a circle (green repaired, dashed amber not); click one to switch it.
- The order of spots to review: *Least sure first* (closest to the Repair
  from line, where your eye matters most), *Most likely* or *Least likely first*.
- Every decision teaches the scores: spots that resemble what you rejected
  (contrast, size, shape, texture around them, brightness) drop, ones like
  what you kept rise. A few decisions nudge; they don't overturn the scores.
- **Clone stamp** for repairs that need a hand: ⌥-click a clean area to pick
  the source, then paint over the spot; the source follows the brush
  (aligned). `[` `]` change the brush, Esc drops the source. Each stroke is
  listed and removable (⌫) like a hand-marked spot.
- Click empty picture to mark a missed spot (drag for a bigger one).
- Hold `\` to compare with the unrepaired scan.
- A repair clones the best-matching patch nearby (compared on a ring around
  the spot, never taken from other dust) and evens out brightness and colour
  at the edge, like a healing brush, so the grain carries on. Long hairs are
  repaired piece by piece.
- **Export mask** saves `<scan>_filmneg_dust.png`, white where spots are
  marked, lined up with the exported TIFF, e.g. to use with Pixelmator Pro's
  Repair tool. Untick **Repair here** to only mark spots for the mask.
- Spots are stored in the sidecar in unrotated scan coordinates, so they stay
  put when you change the crop or angle. The exported TIFF includes the repairs.

### Colour wheels

Three **colour wheels** (Shadows, Midtones, Highlights) are a
classic colour balance: drag the dot towards a colour (⌥ finer), double-click
to centre it. They are another handle on the Colour by tone curves: the dot
shows the curves' warmth and tint at that brightness, and dragging bends the
curves there, so brightness stays where it is.

### Does shifting colour change brightness?

No, by design: Shift colour, Correct just here, Shift / Tilt / Bend and the
wheels move colour only, and the brightness (luma) of every pixel is put back
where it was. Two things can still change it: a pixel already close to white
or black can't move all its channels, so a strong shift there clips; and
Levels, the eyedroppers and the R / G / B curves work per channel, so they
change brightness and colour together. Set brightness and contrast with Base
and the Light curve, colour with the colour tools.

### Selective colour

Change one colour only, e.g. a blue t-shirt. Press the target in the
**Selective colour** panel (or H), click the colour on the picture and drag
**left/right**: one thing at a time, in small steps so it stays believable.
A plain drag changes its **saturation**, with **⇧** its **brightness**, with **⌘**
its **contrast** (light and dark within that colour spread apart or come
together around the brightness you clicked; ⌥ finer; you can switch keys
mid-drag). Hue is left out on purpose: shifting it almost always looks fake. A bar under the spot
shows where left and right lead, in that colour, and the circle at the spot
shows it before | after.
Clicking the same colour again edits it further; another colour starts a new
selection (a swatch in the panel). Per selection: **Saturation**,
**Brightness**, **Contrast**, **Range** (how wide a band of hues counts), **Softness** (how
gently it fades out, so there are no edges), **Only similar brightness** (e.g.
just the lit side of the shirt) and **Protect skin** (on by default: skin
tones are never touched unless you picked skin itself). Greys are never
affected. While you move Range, Softness or Only similar brightness, and while you hold
**Show**, the selection shows in red (the stronger the red, the more it is
affected). Saved with the edit, copied with Copy settings.

### Black & white

The **Black & white** panel turns the picture into grey like b/w film with a
colour filter on the lens: *No filter*, *Yellow* (slightly darker skies,
smooth skin), **Tri-X** (Tri-X's colour sensitivity plus a film print's tone:
a soft toe that opens the shadows a little and a gentle shoulder into the
highlights; no grain; adjusting its mix keeps the film tone), *Orange*, *Red* (dark dramatic skies, pale skin and lips),
*Green* (lighter foliage, more modelled skin) or *Blue*. The **Red / Green /
Blue** sliders set your own mix (always 100% together, so the brightness stays
about the same). It is saved with the edit, copied and pasted, works on scans
and on camera photos, and Off brings the colour back. The colour panels still
act before it: warming the skin with Colour by tone lightens it in b/w.

### Presets

Save the adjustments of a frame as a **preset** (*Save current…*) and put them
on another frame with *Apply*: the same set Copy settings takes, without
crop, rotation and the frame's own black/white points. **Average roll…** makes
one preset from every edited frame in this folder, averaging each slider and
each curve: a standard starting point for a film stock. Presets are JSON files
in *Documents/filmneg presets*, so you can back them up or share them.

### Browse

**Browse** (B) shows every scan in the folder and its subfolders as a small
picture with its edit; click one to open it. The pictures are made once, in
the background, and kept in a hidden `.filmneg-thumbs` folder, so the second
time they appear at once; working on a picture never waits for them.

### Curves and Colour by tone

- **Curves** (Light, R, G, B) shows the classic view by default: output over
  input with the diagonal, as in Photoshop or Lightroom. Pick ±5 … ±40 in the
  menu to see only the *change*, magnified, when you need to judge small moves.
- **Colour by tone** is its own panel: warmth (Yellow/Blue) and tint
  (Magenta/Green) as a function of brightness, always shown as the change.
  It changes colour only: brightness stays exactly where it was (so does
  Shift colour, which edits these curves). R/G/B curves are classic and do
  change brightness.
  This is the panel for "the shadows are too red". Shift colour on the image
  edits these curves too.
- The histogram of the current image sits behind the curves.
- **Smooth** relaxes the shown curve, like Rhino's Smooth. Click again for
  more. **Reset** or a double-click clears it.
- Dragging never places points: the change falls off smoothly around where you
  grab. Press right on the curve for a narrow change, further away from it
  for a broader one; the shaded bell, drawn along the curve, shows what will move. The background shows which
  colour each direction moves the image towards, and while you drag in the
  Colour panel a swatch shows the exact colour of the push. Curves are B-splines whose control points sit
  off the curve, like NURBS in Rhino, so they can't kink. The faint hairlines
  are a curvature comb: bumps there mean bumps in the tones.
- The x-axis is labelled in zones (I to IX).
- The **Light** curve changes brightness only: it adds the same amount to R,
  G and B, so colours keep their hue. The Light and Colour by tone curves both
  read a pixel's tone *before* the Light curve, so brightening or darkening
  something never moves it onto another part of the colour curves.

## How it works

```
scan (encoded) -> linear light
  -> [negative mode: divide by film base, invert]
  -> per-channel levels (black/white points, linear)
  -> log2 domain: per-channel slope + offset, contrast, exposure
  -> soft highlight shoulder -> encode
  -> levels: per channel, then RGB (input black/grey/white, output black/white)
  -> curves: lightness, R/G/B, warmth/tint by tone
  -> saturation (Oklab)
```

While you drag a slider, curve, levels handle or shift tool, the browser renders
the preview itself: it keeps a small 16-bit copy of the cropped input and, per
change, fetches only the per-channel stages as a 4096-entry table (`/api/lut`),
so the image follows the drag instantly. The full render replaces it when you
let go. Crop, rotation and colour noise still render on the server.

**Crossover.** The three dye layers of a colour film have slightly different
contrast, so after inversion the cast changes with brightness: neutral mids,
red shadows, cyan highlights. One white balance can't fix that. In the log
domain each channel needs only an offset and a slope. Here you fix it where
you can see it: the Levels eyedroppers and per-channel sliders for the ends
and the middle, then *Correct just here* on grey points at other
brightnesses, which bends the Colour by tone curves only around each point.

**Colour on screen.** All the maths runs in the scan's own space (Adobe RGB)
and the export keeps it. The preview is converted on the server to the
screen's space and tagged: Display P3 on wide-gamut Macs (Safari and Chrome
draw it on P3 canvases), so saturated colours look as they will in Pixelmator
instead of being clipped to sRGB; sRGB elsewhere. The status line says which
(`?display=srgb` or `?display=p3` in the address forces one). For reliable
colour, turn off True Tone, Night Shift and automatic brightness, and
calibrate the screen.

**Skin.** Skin hue is quite consistent across people; lightness and chroma
vary much more. Skin samples are therefore a hue target, not a
colour target.

**Speed.** The per-channel stages are baked into a 16-bit lookup table per
channel, so a preview renders in well under 0.1 s. Chroma noise reduction (an
edge-aware blur of the Oklab colour channels only, radius scaled to the image
size) is cached per strength.

**Scans that are already positive.** Most lab and Flextight scans come
already inverted. That works (it's the default `positive` mode), but the
scanner has already made some decisions and may have clipped channels. If you
can get un-inverted negative scans, set `"mode": "negative"` in the sidecar
(UI support to follow).

## Develop

```sh
pip install -e '.[dev]'
pytest
```

Code map: `filmneg/pipeline.py` (render), `analysis.py` (auto crop/levels,
eyedroppers, probe), `curves.py`
(B-splines), `server.py` (local HTTP API), `web/` (UI, plain JS, no build step).
