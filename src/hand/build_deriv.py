import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/workspace/e131-newgrf/.venv/lib/python3.12/site-packages"))
from PIL import Image, ImageDraw
from deriv import extract, mod_side_yoko, mod_front, mod_diag_yoko, add_panto_side, BOXES

SRC = "/tmp/jpref/yoko.png"
OUT = os.path.expanduser("~/workspace/e131-newgrf/gfx")
BLUE = (0, 0, 255)
LIVS = [  # (c1, c2, frame, dots) same order as e131.nml refits
    ((0, 158, 219), (250, 198, 0), (246, 246, 246), [(250, 198, 0), (0, 158, 219), (0, 158, 219)]),
    ((84, 172, 222), (0, 64, 148), (0, 84, 166), [(84, 172, 222), (0, 64, 148), (84, 172, 222)]),
    ((238, 176, 0), (122, 62, 32), (246, 246, 246), [(238, 176, 0), (122, 62, 32), (238, 176, 0)]),
    ((96, 192, 232), (0, 92, 184), (246, 246, 246), [(0, 92, 184), (96, 192, 232), (0, 92, 184)]),
    ((250, 198, 0), (84, 184, 228), (84, 184, 228), [(250, 198, 0), (250, 198, 0), (150, 44, 60)]),
]
BANDS = {"cabmotor": 0, "cabtrailer": 0, "midmotor": 75, "midtrailer": 50}

def build(kind, sheet):
    img = Image.new("RGBA", (176, 192), BLUE + (255,))
    band = BANDS[kind]
    for row, (c1, c2, frame, dots) in enumerate(LIVS):
        y = 1 + 32 * row
        spr = extract(sheet, band, BOXES)
        front = mod_front(spr['front'], c1, c2, frame, dots)
        side = mod_side_yoko(spr['side'], c1, c2, cab=(band == 0))
        if kind == "cabmotor":
            # Pantograph: real KuMoHa E131 carries it at the REAR of the roof
            # (away from the cab) -> transplant JP+'s, mirrored to cols 3-6.
            # The 600 series (livery row 2) has a second, de-icing pantograph
            # near the cab -> also keep the original position for that row.
            pspr = extract(sheet, 75, BOXES)['side']
            ppx, spx = pspr.load(), side.load()
            for pyy in range(0, 6):
                for pxx in range(20, 32):
                    r, g, bb, a = ppx[pxx, pyy]
                    if not a or (r, g, bb) == (0, 0, 255): continue
                    if pyy == 5 and (r, g, bb) == (80, 80, 80): continue
                    spx[31 - pxx, pyy] = (r, g, bb, a)
                    if row == 2: spx[pxx, pyy] = (r, g, bb, a)
        diag1 = mod_diag_yoko(spr['diag1'], c1, c2, frame, mirrored=True)
        diag2 = mod_diag_yoko(spr['diag2'], c1, c2, frame, mirrored=False)
        img.paste(front, (1, y), front)
        img.paste(diag1, (10, y), diag1)
        img.paste(side, (33, y - 1), side)
        img.paste(diag2, (66, y), diag2)
        for (sx, sy, w, h) in [(1, y, 8, 24), (10, y, 22, 20), (33, y - 1, 32, 17), (66, y, 22, 20)]:
            reg = img.crop((sx, sy, sx + w, sy + h)).transpose(Image.FLIP_LEFT_RIGHT)
            img.paste(reg, (sx + 88, sy))
    if kind == "cabmotor":
        d = ImageDraw.Draw(img)
        y = 1 + 32 * 5
        liv = LIVS[0]
        d.rectangle([2, y + 2, 52, y + 3], fill=(198, 201, 205, 255))
        d.rectangle([1, y + 3, 53, y + 11], fill=(208, 212, 216, 255))
        d.rectangle([1, y + 3, 53, y + 3], fill=liv[0] + (255,))
        d.rectangle([1, y + 4, 53, y + 4], fill=liv[1] + (255,))
        for dx in (4, 15, 27, 39):
            d.rectangle([dx, y + 3, dx + 4, y + 11], fill=(188, 192, 198, 255))
            d.rectangle([dx + 1, y + 4, dx + 2, y + 7], fill=(52, 60, 72, 255))
        for (a, b) in [(10, 13), (21, 25), (33, 37), (45, 50)]:
            d.rectangle([a, y + 5, b, y + 7], fill=(52, 60, 72, 255))
        d.rectangle([1, y + 9, 53, y + 9], fill=liv[1] + (255,))
        d.rectangle([1, y + 10, 53, y + 10], fill=liv[0] + (255,))
        d.rectangle([3, y + 12, 8, y + 13], fill=(16, 16, 16, 255))
        d.rectangle([46, y + 12, 51, y + 13], fill=(16, 16, 16, 255))
    # to 8bpp TTD palette
    from nml import palette as nmlpal
    _raw = nmlpal.palette_data[0]
    PALN = [tuple(_raw[i * 3:(i + 1) * 3]) for i in range(256)]
    def nearest(rgb):
        best, bi = 1e18, 1
        for i in range(1, 224):
            if 198 <= i <= 205: continue
            r, g, b = PALN[i]
            dd = (r - rgb[0]) ** 2 + (g - rgb[1]) ** 2 + (b - rgb[2]) ** 2
            if dd < best: best, bi = dd, i
        return bi
    out = Image.new("P", img.size, 0)
    out.putpalette([v for rgb in PALN for v in rgb])
    px, opx = img.load(), out.load()
    cache = {}
    for yy in range(img.height):
        for xx in range(img.width):
            r, g, b, a = px[xx, yy]
            if (r, g, b) == BLUE: continue
            if (r, g, b) not in cache: cache[(r, g, b)] = nearest((r, g, b))
            opx[xx, yy] = cache[(r, g, b)]
    out.save(os.path.join(OUT, kind + ".png"))
    print("built", kind)

sheet = Image.open(SRC)
for k in ("cabmotor", "midmotor", "midtrailer", "cabtrailer"):
    build(k, sheet)
