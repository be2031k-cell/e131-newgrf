"""E131 as a GPL v2 derivative of JP+ (OpenTTD-JPplus) E235 sprites.
Base artwork: JPplusMU yamanote.png (GPL v2). Recoloured/reworked for E131.

JP+ E235 side layout (32x17, content rows 5-16), measured from the source:
  rows 5-8  roof (AC box at cols 11-19), row 9 pale glass band,
  row 10 body + door tops, rows 11-12 windows (dark) with body pillars,
  rows 13-14 body + door lowers, row 15 skirt, row 16 black base.
E131 stripes therefore go on rows 8-9 (just below the roof edge, above the
windows/doors) and rows 13-14 (just below the windows, across the doors).
Front (8x24): row 1 top frame, rows 2-10 black mask + centre gangway door,
rows 11-16 black dot field beside the door, rows 17-23 skirt + plows.
"""
from PIL import Image

BODY = (156, 160, 172)
DARKGLASS = (52, 60, 72)
FRAMEGREY = (132, 140, 152)
MASK = (48, 48, 48)
BLACK = (16, 16, 16)
DOORDARK = (24, 26, 30)

def is_green(c):
    r, g, b = c
    return g > r + 8 and g > b + 8

def extract(sheet, band, boxes):
    out = {}
    for name, (x, y, w, h) in boxes.items():
        out[name] = sheet.crop((x, band + y, x + w, band + y + h)).convert("RGBA")
    return out

BOXES = {"front": (0, 0, 8, 24), "diag1": (9, 0, 22, 20),
         "side": (32, 0, 32, 17), "diag2": (65, 0, 22, 20)}

def mod_side(im, c1, c2, cab=False):
    px = im.load()
    for yy in range(im.height):
        for xx in range(im.width):
            r, g, b, a = px[xx, yy]
            if not a or (r, g, b) == (0, 0, 255): continue
            col = (r, g, b)
            if yy == 8: col = c1            # upper stripe, top line
            elif yy == 9: col = c2          # upper stripe, bottom line
            elif yy == 13: col = c2         # lower stripe, top line
            elif yy == 14: col = c1         # lower stripe, bottom line
            elif is_green(col):
                if cab and yy in (11, 12) and xx >= 28: col = DARKGLASS
                elif yy == 15: col = FRAMEGREY
                elif yy in (5, 6): col = (36, 40, 44)   # cab front edge
                else: col = BODY
            px[xx, yy] = col + (a,)
    # EMU door/window pattern (rows 10-15): without this the side reads as a
    # plain coach - doors invisible, windows a uniform row of small holes.
    SEAM = (100, 104, 112)
    def put(x, y, col):
        r, g, b, a = px[x, y]
        if a and (r, g, b) != (0, 0, 255): px[x, y] = col + (a,)
    for yy in (11, 12):                       # reset window row to body
        for xx in range(32): put(xx, yy, BODY)
    for (a0, b0) in ((6, 10), (14, 18), (22, 26)):   # between-door windows:
        for xx in range(a0, b0 + 1):                 # two panes + centre pillar
            if xx != (a0 + b0) // 2:
                for yy in (11, 12): put(xx, yy, DARKGLASS)
    for xx in (0, 1, 30, 31):                 # end windows
        for yy in (11, 12): put(xx, yy, DARKGLASS)
    if cab:                                   # driver's side window, taller
        for xx in (30, 31):
            for yy in (10, 11, 12): put(xx, yy, DARKGLASS)
    for dc in (4, 12, 20, 28):                # doors (3px wide, centre dc)
        for yy in (11, 12): put(dc, yy, DARKGLASS)          # door window
        for yy in (10, 15):
            put(dc - 1, yy, SEAM); put(dc + 1, yy, SEAM)    # door frame
            put(dc, yy, SEAM)                               # centre split
        for yy in (11, 12):
            put(dc - 1, yy, SEAM); put(dc + 1, yy, SEAM)
    return im

def mod_front(im, c1, c2, frame, dots):
    px = im.load()
    for yy in range(im.height):
        for xx in range(im.width):
            r, g, b, a = px[xx, yy]
            if not a or (r, g, b) == (0, 0, 255): continue
            col = (r, g, b)
            if yy == 1:
                col = frame                                # top frame
            elif 2 <= yy <= 10:                            # black mask zone
                if xx in (0, 7): col = frame
                elif xx in (3, 4) and yy >= 3: col = DOORDARK
                else: col = MASK
            elif 11 <= yy <= 16:                           # dot field zone
                if xx in (0, 7): col = frame if yy <= 12 else (108, 116, 124)
                elif xx in (3, 4): col = DOORDARK
                else: col = (20, 20, 22)
            px[xx, yy] = col + (a,)
    for xx in (3, 4):
        px[xx, 2] = (0, 92, 184, 255)                      # destination display
    for yy in (4, 5, 6):
        for xx in (3, 4):
            px[xx, yy] = DARKGLASS + (255,)                # door window
    pat = [(dots[0], dots[1]), (dots[1], dots[0]),
           (dots[1], dots[1]), (dots[0], dots[1])]
    for i, yy in enumerate((13, 14, 15, 16)):
        lft, rgt = pat[i]
        px[1, yy] = lft + (255,); px[2, yy] = rgt + (255,)
        px[5, yy] = rgt + (255,); px[6, yy] = lft + (255,)
    for yy in (19, 20):
        for xx in (0, 1, 6, 7):
            px[xx, yy] = BLACK + (255,)                    # snow plows
    return im

def mod_diag(im, c1, c2, frame=(246, 246, 246), mirrored=False):
    """Diagonal view, following JP+'s own construction (checked against the
    Yokosuka E235, a stripe livery): JP+ draws each side stripe in diag as
    a 1px diagonal line that follows the window band's slope, stepped like
    the band itself. So: find the glass band per column, and draw the two
    colour lines parallel to it - upper stripe 2-3px above the band top
    (c1 over c2), lower stripe 1-2px below the band bottom (c2 over c1).
    Greens (E235 door frames) become body colour; the front face keeps its
    frame colour."""
    px = im.load()
    W, H = im.width, im.height
    def get(x, y):
        r, g, b, a = px[x, y]
        return (r, g, b), a
    def is_glass(c):
        r, g, b = c
        return b > r + 18 and r > 80 and not is_green(c)
    for yy in range(H):
        for xx in range(W):
            col, a = get(xx, yy)
            if not a or col == (0, 0, 255): continue
            if is_green(col):
                on_face = (xx <= 5 and yy >= 4) if mirrored else (xx >= 15)
                px[xx, yy] = (frame if on_face else BODY) + (a,)
    xmax = 16 if mirrored else 14
    def paint(x, y, cc):
        if 0 <= x < W and 0 <= y < H:
            col, a = get(x, y)
            if a and col != (0, 0, 255):
                px[x, y] = cc + (a,)
    for xx in range(0, xmax + 1):
        band = [yy for yy in range(H) if get(xx, yy)[1] and is_glass(get(xx, yy)[0])]
        if not band: continue
        paint(xx, min(band) - 3, c1); paint(xx, min(band) - 2, c2)
        paint(xx, max(band) + 1, c2); paint(xx, max(band) + 2, c1)
    return im

def add_panto_side(im):
    px = im.load()
    G = (48, 48, 48)
    for (x, y) in [(19, 3), (20, 3), (21, 3), (22, 3), (18, 4), (23, 4), (20, 4), (21, 4)]:
        px[x, y] = G + (255,)
    return im

# --- Yokosuka-based variants (v19): the Yokosuka E235 is a stripe livery
# with the same layout grammar as the E131, so its side/diag need only
# recolouring, not restructuring. Stripe blues: (0,52,160) / (0,72,184).
# Cream band colour: (236,188,148). ---
YOKO_BLUES = {(0, 52, 160), (0, 72, 184), (0, 36, 132), (56, 144, 232), (0, 24, 108), (0, 96, 212), (20, 52, 124)}
YOKO_CREAM = (236, 188, 148)

def mod_side_yoko(im, c1, c2, cab=False):
    px = im.load()
    for yy in range(im.height):
        for xx in range(im.width):
            r, g, b, a = px[xx, yy]
            if not a or (r, g, b) == (0, 0, 255): continue
            col = (r, g, b)
            if yy == 9: col = c1                       # upper stripe, top
            elif yy == 10: col = c2                    # upper stripe, bottom
            elif yy == 13: col = c2                    # lower stripe, top (continuous:
            elif yy == 14: col = c1                    #   crosses the doors, as on the real car)
            elif col in YOKO_BLUES:                    # cab-end edge etc.
                col = (36, 40, 44) if xx >= 29 else BODY
            elif col == YOKO_CREAM: col = BODY
            px[xx, yy] = col + (a,)
    # same EMU door/window pattern as the approved v16 side
    SEAM = (100, 104, 112)
    def put(x, y, col):
        r, g, b, a = px[x, y]
        if a and (r, g, b) != (0, 0, 255): px[x, y] = col + (a,)
    for yy in (11, 12):
        for xx in range(32): put(xx, yy, BODY)
    for (a0, b0) in ((6, 10), (14, 18), (22, 26)):
        for xx in range(a0, b0 + 1):
            if xx != (a0 + b0) // 2:
                for yy in (11, 12): put(xx, yy, DARKGLASS)
    for xx in (0, 1, 30, 31):
        for yy in (11, 12): put(xx, yy, DARKGLASS)
    if cab:
        for xx in (30, 31):
            for yy in (10, 11, 12): put(xx, yy, DARKGLASS)
    for dc in (4, 12, 20, 28):
        for yy in (11, 12): put(dc, yy, DARKGLASS)
        for yy in (15,):
            put(dc - 1, yy, SEAM); put(dc + 1, yy, SEAM); put(dc, yy, SEAM)
        for yy in (11, 12):
            put(dc - 1, yy, SEAM); put(dc + 1, yy, SEAM)
    return im

def mod_diag_yoko(im, c1, c2, frame=(246, 246, 246), mirrored=False):
    px = im.load()
    W, H = im.width, im.height
    def get(x, y):
        r, g, b, a = px[x, y]
        return (r, g, b), a
    def is_glass(c):
        r, g, b = c
        return b > r + 18 and r > 80 and c not in YOKO_BLUES
    def on_face(x, y):
        if mirrored: return x <= 5 and y >= 4
        return x >= 15 or (x == 14 and y >= 11)   # front corner pillar = face frame
    band = {}
    for xx in range(W):
        rows = [yy for yy in range(H) if get(xx, yy)[1] and is_glass(get(xx, yy)[0])]
        if rows: band[xx] = (min(rows), max(rows))
    ref = band.get(16) or band.get(14) or (8, 12)
    blues = []
    for yy in range(H):
        for xx in range(W):
            col, a = get(xx, yy)
            if not a or col == (0, 0, 255): continue
            if col in YOKO_BLUES:
                if on_face(xx, yy): px[xx, yy] = frame + (a,)
                else: blues.append((xx, yy))
            elif col == YOKO_CREAM or (col[0] > 150 and col[0] > col[2] + 60 and col[1] > col[2] + 30):
                px[xx, yy] = ((20, 20, 22) if on_face(xx, yy) else BODY) + (a,)
    for (xx, yy) in blues:
        top, bot = band.get(xx, ref)
        endzone = xx >= 17 if mirrored else xx >= 14
        if endzone or top <= yy <= bot:    # end wrap: single tone, no stacking
            px[xx, yy] = (c1 if yy <= (top + bot) // 2 else c2) + (255,)
        elif yy < top:                     # upper stripe line
            px[xx, yy] = c1 + (255,)
            col2, a2 = get(xx, yy + 1) if yy + 1 < H else (None, 0)
            if a2 and col2 != (0, 0, 255): px[xx, yy + 1] = c2 + (a2,)
        else:                              # lower stripe line
            px[xx, yy] = c2 + (255,)
            col2, a2 = get(xx, yy + 1) if yy + 1 < H else (None, 0)
            if a2 and col2 != (0, 0, 255): px[xx, yy + 1] = c1 + (a2,)
    return im
