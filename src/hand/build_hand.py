import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/workspace/e131-newgrf/.venv/lib/python3.12/site-packages"))
from PIL import Image, ImageDraw
from maps import PAL, SIDE_CAB, FRONT_CAB, DIAG_CAB, FACE_DIAG, FACE_DIAG_MID

OUT = os.path.expanduser("~/workspace/e131-newgrf/gfx")
BLUE = (0, 0, 255)
# liveries: (c1, c2, frame) matching draw_sprites.py LIV order
LIVS = [
    ((0, 158, 219), (250, 198, 0), (246, 246, 246)),
    ((84, 172, 222), (0, 64, 148), (0, 84, 166)),
    ((238, 176, 0), (122, 62, 32), (246, 246, 246)),
    ((96, 192, 232), (0, 92, 184), (246, 246, 246)),
    ((250, 198, 0), (84, 184, 228), (84, 184, 228)),
]
END_FRONT = [
"........",
".ssssss.",
".sSSSSs.",
".sSBBBs.",
".sSBBBs.",
".sSSSSs.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".ssKKss.",
".shhhhs.",
".sGGGGs.",
"..GGGG..",
"..GGGG..",
"...GG...",
"........",
"........",
]

def pal_for(liv):
    p = dict(PAL)
    p['1'], p['2'] = liv[0], liv[1]
    return p

def draw_map(img, m, ox, oy, pal, frame=None):
    px = img.load()
    for yy, row in enumerate(m):
        for xx, ch in enumerate(row):
            if ch == '.': continue
            col = pal[ch]
            if ch == 'W' and frame is not None: col = frame
            px[ox + xx, oy + yy] = col + (255,)

def mid_side():
    rows = list(SIDE_CAB)
    rows[9] = rows[9][:31] + 'S'
    rows[10] = rows[10][:31] + 'S'
    rows[11] = rows[11][:31] + 'S'
    rows[5] = rows[5][:31] + 'r'
    rows[6] = rows[6][:31] + 's'
    rows[7] = rows[7][:31] + '1'
    rows[8] = rows[8][:31] + '2'
    return rows

def mid_diag():
    rows = [list(r) for r in DIAG_CAB]
    # flatten face (cols 17-21) into a plain end wall
    fill = {3: 'rrrr', 4: 'ssss', 5: '1111', 6: '2222', 7: 'sBBs', 8: 'sBBs',
            9: 'ssss', 10: '2222', 11: '1111', 12: 'hhhh', 13: '....', 14: '....'}
    for r, s in fill.items():
        rows[r][17:21] = list(s)
    return [''.join(r) for r in rows]

def add_panto(img, ox, oy):
    px = img.load()
    G = PAL['G'] + (255,)
    for dx in (20, 21, 22, 23): px[ox + dx, oy + 3] = G
    for dx, dy in ((19, 4), (24, 4), (20, 4), (23, 4)): px[ox + dx, oy + dy] = G

def build(kind):
    img = Image.new("RGBA", (176, 192), BLUE + (255,))
    cab = kind in ("cabmotor", "cabtrailer")
    panto = kind in ("cabmotor", "midmotor")
    side = SIDE_CAB if cab else mid_side()
    front = FRONT_CAB if cab else END_FRONT
    diag = DIAG_CAB if cab else mid_diag()
    for row, liv in enumerate(LIVS):
        y = 1 + 32 * row
        pal = pal_for(liv)
        draw_map(img, front, 1, y, pal, frame=liv[2])
        # diag: shear the side view into a true 3/4 view (JP+ grammar)
        def render_map(m):
            im = Image.new("RGBA", (len(m[0]), len(m)), (0, 0, 0, 0))
            px = im.load()
            for yy, row in enumerate(m):
                for xx, ch in enumerate(row):
                    if ch == '.': continue
                    col = pal[ch]
                    if ch == 'W': col = liv[2]
                    px[xx, yy] = col + (255,)
            return im
        side_img = render_map(side)
        content = side_img.crop((0, 5, 32, 17)).resize((17, 12), Image.NEAREST)
        diag_img = Image.new("RGBA", (22, 20), (0, 0, 0, 0))
        for cx in range(17):
            shift = round((16 - cx) * 0.38)
            colimg = content.crop((cx, 0, cx + 1, 12))
            diag_img.paste(colimg, (cx, 3 + shift), colimg)
        face_img = render_map(FACE_DIAG if cab else FACE_DIAG_MID)
        diag_img.paste(face_img, (17, 3), face_img)
        img.paste(diag_img, (10, y), diag_img)
        img.paste(diag_img.transpose(Image.FLIP_LEFT_RIGHT), (66, y), diag_img.transpose(Image.FLIP_LEFT_RIGHT))
        draw_map(img, side, 33, y - 1, pal)
        if panto: add_panto(img, 33, y - 1)
        for (sx, sy, w, h) in [(1, y, 8, 24), (10, y, 22, 20), (33, y - 1, 32, 17), (66, y, 22, 20)]:
            reg = img.crop((sx, sy, sx + w, sy + h)).transpose(Image.FLIP_LEFT_RIGHT)
            img.paste(reg, (sx + 88, sy))
    if kind == "cabmotor":
        # purchase row (reuse simple long-side icon, Boso)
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
    # convert to 8bpp TTD palette (index 0 = blue/transparent)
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

for k in ("cabmotor", "midmotor", "midtrailer", "cabtrailer"):
    build(k)
