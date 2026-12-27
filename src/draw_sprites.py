#!/usr/bin/env python3
"""E131 series sprite generator v2 (original artwork, OpenTTD palette).
Redrawn against real photos (Boso 0-series and Tsurumi 1000-series):
 - medium-grey sustina body, individual windows (no continuous band)
 - TWO stripe bands: thin band above windows + wide band below windows,
   colour order swapped between the two bands
 - black front face with white (or livery) frame, centre gangway door,
   destination box, polka-dot grid on the lower face, black skirt
 - underframe equipment boxes, roof AC units
Layout: standard 8-view train template, row = livery, row 5 = purchase.
"""
from PIL import Image, ImageDraw
import sys
sys.path.insert(0, ".venv/lib/python3.12/site-packages")
from nml import palette as nmlpal

_raw = nmlpal.palette_data[0]
PAL = [(_raw[i * 3], _raw[i * 3 + 1], _raw[i * 3 + 2]) for i in range(256)]

def nearest(rgb):
    best, bi = 1e18, 1
    for i in range(1, 224):
        if 198 <= i <= 205:
            continue
        r, g, b = PAL[i]
        d = (r - rgb[0]) ** 2 + (g - rgb[1]) ** 2 + (b - rgb[2]) ** 2
        if d < best:
            best, bi = d, i
    return bi

C = {
    "body": nearest((148, 152, 157)),      # sustina grey
    "body_hi": nearest((178, 182, 187)),
    "body_lo": nearest((116, 120, 126)),
    "roof": nearest((205, 208, 210)),
    "ac": nearest((168, 170, 172)),
    "win": nearest((18, 26, 30)),          # dark green-black glass
    "glass": nearest((70, 100, 110)),
    "black": nearest((12, 12, 14)),
    "under": nearest((30, 30, 34)),
    "white": nearest((246, 246, 246)),
    "red": nearest((205, 32, 32)),
    "lamp": nearest((255, 244, 190)),
    "panto": nearest((52, 52, 58)),
    "dest": nearest((30, 40, 90)),
}
# c1/c2: upper band = (c1 over c2), lower wide band = (c2 over c1)
# frame: front surround colour. dots: 3 row colours (top->bottom)
LIV = []
for name, c1, c2, frame, dots in [
    ("0",    (0, 158, 219), (250, 198, 0),  (246, 246, 246), [(250, 198, 0), (0, 158, 219), (0, 158, 219)]),
    ("500",  (84, 172, 222), (0, 64, 148),  (0, 84, 166),     [(84, 172, 222), (0, 64, 148), (84, 172, 222)]),
    ("600",  (238, 176, 0), (122, 62, 32),  (246, 246, 246),  [(238, 176, 0), (122, 62, 32), (238, 176, 0)]),
    ("800",  (96, 192, 232), (0, 92, 184),  (246, 246, 246),  [(0, 92, 184), (96, 192, 232), (0, 92, 184)]),
    ("1000", (250, 198, 0), (84, 184, 228), (84, 184, 228),   [(250, 198, 0), (250, 198, 0), (150, 44, 60)]),
]:
    LIV.append(dict(name=name, c1=nearest(c1), c2=nearest(c2),
                    frame=nearest(frame), dots=[nearest(d) for d in dots]))

def new_sheet():
    img = Image.new("P", (178, 32 * 6), 0)
    img.putpalette([v for rgb in PAL for v in rgb])
    return img

DOORS = [1, 9, 17, 25]          # 4 double doors, left edges, width 3
WINS = [(5, 7), (13, 15), (21, 23)]  # wide windows between doors

def side(d, x, y, liv, cab=None, panto=False, plow=False):
    # JP+ geometry: content occupies crop rows 5..16 -> local rows 4..15
    # roof + AC (local 4..6)
    d.rectangle([x + 1, y + 5, x + 30, y + 6], fill=C["roof"])
    d.rectangle([x + 7, y + 4, x + 12, y + 5], fill=C["ac"])
    d.rectangle([x + 20, y + 4, x + 25, y + 5], fill=C["ac"])
    # body (local 6..13)
    d.rectangle([x, y + 6, x + 31, y + 12], fill=C["body"])
    d.rectangle([x, y + 6, x + 31, y + 6], fill=C["body_hi"])
    d.rectangle([x, y + 13, x + 31, y + 13], fill=C["body_lo"])
    # upper thin band (c1 over c2)
    d.rectangle([x, y + 6, x + 31, y + 6], fill=liv["c1"])
    d.rectangle([x, y + 7, x + 31, y + 7], fill=liv["c2"])
    # windows (local 8..10)
    for (a, b) in WINS:
        d.rectangle([x + a, y + 8, x + b, y + 10], fill=C["win"])
    if cab == "R":
        d.rectangle([x + 29, y + 8, x + 30, y + 10], fill=C["win"])
        d.rectangle([x + 0, y + 8, x + 0, y + 10], fill=C["win"])
    elif cab == "L":
        d.rectangle([x + 1, y + 8, x + 2, y + 10], fill=C["win"])
        d.rectangle([x + 31, y + 8, x + 31, y + 10], fill=C["win"])
    else:
        d.rectangle([x + 0, y + 8, x + 0, y + 10], fill=C["win"])
        d.rectangle([x + 31, y + 8, x + 31, y + 10], fill=C["win"])
    # lower wide band (c2 over c1), segments between doors
    segs = [(0, 0), (5, 7), (13, 15), (21, 23), (29, 31)]
    for (a, b) in segs:
        d.rectangle([x + a, y + 12, x + b, y + 12], fill=liv["c2"])
        d.rectangle([x + a, y + 13, x + b, y + 13], fill=liv["c1"])
    # doors
    for dx in DOORS:
        d.rectangle([x + dx, y + 6, x + dx + 2, y + 13], fill=C["body_hi"])
        d.rectangle([x + dx, y + 8, x + dx + 2, y + 10], fill=C["win"])
        d.line([x + dx + 1, y + 6, x + dx + 1, y + 13], fill=C["body_lo"])
        d.rectangle([x + dx, y + 6, x + dx + 2, y + 6], fill=liv["c1"])
        d.rectangle([x + dx, y + 7, x + dx + 2, y + 7], fill=liv["c2"])
    if panto:
        px = x + 19
        d.line([px - 3, y + 5, px, y + 3], fill=C["panto"])
        d.line([px, y + 3, px + 3, y + 5], fill=C["panto"])
        d.line([px - 2, y + 4, px + 2, y + 4], fill=C["panto"])
    # underframe (local 14..15)
    d.rectangle([x + 8, y + 14, x + 23, y + 15], fill=C["under"])
    d.rectangle([x + 1, y + 14, x + 6, y + 15], fill=C["black"])
    d.rectangle([x + 25, y + 14, x + 30, y + 15], fill=C["black"])
    if plow and cab == "R":
        d.polygon([(x + 29, y + 14), (x + 31, y + 14), (x + 31, y + 15)], fill=C["white"])
    if plow and cab == "L":
        d.polygon([(x + 0, y + 14), (x + 2, y + 14), (x + 0, y + 15)], fill=C["white"])

def front(d, x, y, liv, gangway=True):
    narrow = liv["name"] == "1000"
    ix = 1 if narrow else 0          # 1000: straight (narrow) body -> inset face
    # frame surround
    d.rectangle([x + ix, y + 1, x + 7 - ix, y + 20], fill=liv["frame"])
    # black face
    d.rectangle([x + 1 + ix, y + 2, x + 6 - ix, y + 19], fill=C["black"])
    # windscreens (two panes) upper half
    d.rectangle([x + 1 + ix, y + 3, x + 2, y + 9], fill=C["win"])
    d.rectangle([x + 5, y + 3, x + 6 - ix, y + 9], fill=C["win"])
    d.point([(x + 1 + ix, y + 4), (x + 6 - ix, y + 4)], fill=C["glass"])
    # destination box at top centre
    d.rectangle([x + 3, y + 2, x + 4, y + 3], fill=C["dest"])
    # headlights (top corners) + red markers
    d.point([(x + 1 + ix, y + 2), (x + 6 - ix, y + 2)], fill=C["lamp"])
    d.point([(x + 1 + ix, y + 10), (x + 6 - ix, y + 10)], fill=C["red"])
    # centre gangway door
    if gangway:
        d.rectangle([x + 3, y + 4, x + 4, y + 17], fill=C["black"])
        d.rectangle([x + 3, y + 5, x + 4, y + 8], fill=C["win"])
        d.line([x + 3, y + 4, x + 3, y + 17], fill=C["body_lo"])
        d.line([x + 4, y + 4, x + 4, y + 17], fill=C["body_lo"])
    # polka dots: 3x3 grids at lower left & right of the face
    for gx in (x + 1 + ix, x + 5):
        for r in range(3):
            for cxx in range(2):
                d.point([(gx + cxx, y + 13 + r * 2)], fill=liv["dots"][r])
                d.point([(gx + cxx, y + 14 + r * 2)], fill=liv["dots"][r])
    # black skirt + coupler
    d.rectangle([x + 2, y + 20, x + 5, y + 21], fill=C["black"])
    d.polygon([(x + 2, y + 21), (x + 5, y + 21), (x + 4, y + 23), (x + 3, y + 23)], fill=C["under"])
    d.point([(x + 3, y + 22), (x + 4, y + 22)], fill=C["body_lo"])

def diag(d, x, y, liv, cab_dir, panto=False, plow=False):
    if cab_dir == "R":
        # side surface (left part) + face (right part)
        d.polygon([(x + 1, y + 6), (x + 14, y + 3), (x + 14, y + 13), (x + 1, y + 15)], fill=C["body"])
        d.polygon([(x + 14, y + 3), (x + 20, y + 5), (x + 20, y + 14), (x + 14, y + 13)], fill=liv["frame"])
        d.polygon([(x + 15, y + 5), (x + 19, y + 6), (x + 19, y + 10), (x + 15, y + 9)], fill=C["black"])
        d.point([(x + 16, y + 6)], fill=C["glass"])
        d.point([(x + 18, y + 11)], fill=liv["dots"][0])
        d.point([(x + 16, y + 12)], fill=liv["dots"][1])
        d.point([(x + 18, y + 13)], fill=liv["dots"][2])
        d.line([x + 2, y + 6, x + 13, y + 4], fill=liv["c1"])
        d.line([x + 2, y + 7, x + 13, y + 5], fill=liv["c2"])
        for wx in (3, 8):
            d.line([x + wx, y + 7, x + wx + 2, y + 6], fill=C["win"])
            d.line([x + wx, y + 8, x + wx + 2, y + 7], fill=C["win"])
        d.line([x + 2, y + 11, x + 13, y + 10], fill=liv["c2"])
        d.line([x + 2, y + 12, x + 13, y + 11], fill=liv["c1"])
        d.rectangle([x + 5, y + 2, x + 9, y + 3], fill=C["ac"])
        if panto:
            d.line([x + 10, y + 4, x + 12, y + 1], fill=C["panto"])
        d.polygon([(x + 15, y + 14), (x + 20, y + 14), (x + 19, y + 16), (x + 16, y + 16)], fill=C["black"])
        if plow:
            d.point([(x + 19, y + 15), (x + 20, y + 16)], fill=C["white"])
    else:
        d.polygon([(x + 7, y + 3), (x + 20, y + 6), (x + 20, y + 15), (x + 7, y + 13)], fill=C["body"])
        d.polygon([(x + 1, y + 5), (x + 7, y + 3), (x + 7, y + 13), (x + 1, y + 14)], fill=liv["frame"])
        d.polygon([(x + 2, y + 6), (x + 6, y + 5), (x + 6, y + 9), (x + 2, y + 10)], fill=C["black"])
        d.point([(x + 3, y + 6)], fill=C["glass"])
        d.point([(x + 3, y + 11)], fill=liv["dots"][0])
        d.point([(x + 5, y + 12)], fill=liv["dots"][1])
        d.point([(x + 3, y + 13)], fill=liv["dots"][2])
        d.line([x + 8, y + 4, x + 19, y + 6], fill=liv["c1"])
        d.line([x + 8, y + 5, x + 19, y + 7], fill=liv["c2"])
        for wx in (10, 15):
            d.line([x + wx, y + 6, x + wx + 2, y + 7], fill=C["win"])
            d.line([x + wx, y + 7, x + wx + 2, y + 8], fill=C["win"])
        d.line([x + 8, y + 10, x + 19, y + 11], fill=liv["c2"])
        d.line([x + 8, y + 11, x + 19, y + 12], fill=liv["c1"])
        d.rectangle([x + 11, y + 2, x + 15, y + 3], fill=C["ac"])
        if panto:
            d.line([x + 9, y + 1, x + 11, y + 4], fill=C["panto"])
        d.polygon([(x + 1, y + 14), (x + 6, y + 14), (x + 5, y + 16), (x + 2, y + 16)], fill=C["black"])
        if plow:
            d.point([(x + 1, y + 15), (x + 2, y + 16)], fill=C["white"])
    d.rectangle([x + 3, y + 15, x + 6, y + 16], fill=C["black"])
    d.rectangle([x + 14, y + 15, x + 17, y + 16], fill=C["black"])

def draw_car(kind):
    img = new_sheet()
    d = ImageDraw.Draw(img)
    cab = kind in ("cabmotor", "cabtrailer")
    panto = kind in ("cabmotor", "midmotor")
    for row, liv in enumerate(LIV):
        y = 1 + 32 * row
        gang = liv["name"] != "800"
        plow = liv["name"] == "600"
        front(d, 1, y, liv, gangway=gang)
        diag(d, 10, y + 2, liv, "R", panto=panto, plow=plow)
        side(d, 33, y, liv, cab=("R" if cab else None), panto=panto, plow=plow)
        diag(d, 66, y + 2, liv, "L", panto=panto, plow=plow)
        for (sx, w, h) in [(1, 8, 24), (10, 22, 20), (33, 32, 16), (66, 22, 20)]:
            reg = img.crop((sx, y, sx + w, y + h)).transpose(Image.FLIP_LEFT_RIGHT)
            img.paste(reg, (sx + 88, y))
        d = ImageDraw.Draw(img)
    # purchase row: long side view in Boso livery, new design
    liv = LIV[0]
    y = 1 + 32 * 5
    d.rectangle([2, y + 2, 52, y + 3], fill=C["roof"])
    d.rectangle([1, y + 3, 53, y + 11], fill=C["body"])
    d.rectangle([1, y + 3, 53, y + 3], fill=liv["c1"])
    d.rectangle([1, y + 4, 53, y + 4], fill=liv["c2"])
    for dx in (4, 15, 27, 39):
        d.rectangle([dx, y + 3, dx + 4, y + 11], fill=C["body_hi"])
        d.rectangle([dx + 1, y + 4, dx + 2, y + 7], fill=C["win"])
    for (a, b) in [(10, 13), (21, 25), (33, 37), (45, 50)]:
        d.rectangle([a, y + 5, b, y + 7], fill=C["win"])
    for (a, b) in [(10, 13), (21, 25), (33, 37), (45, 50), (1, 2), (51, 53)]:
        d.rectangle([a, y + 9, b, y + 9], fill=liv["c2"])
        d.rectangle([a, y + 10, b, y + 10], fill=liv["c1"])
    if panto:
        d.line([34, y + 2, 37, y], fill=C["panto"]); d.line([37, y, 40, y + 2], fill=C["panto"])
    d.rectangle([4, y + 12, 10, y + 13], fill=C["black"])
    d.rectangle([43, y + 12, 49, y + 13], fill=C["black"])
    d.rectangle([16, y + 12, 36, y + 13], fill=C["under"])
    return img

for kind in ("cabmotor", "midmotor", "midtrailer", "cabtrailer"):
    im = draw_car(kind)
    im.save(f"gfx/{kind}.png")
    print(kind, im.size, im.mode)
