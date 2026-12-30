"""Draws the Cori options and Coralyn variants as pixel art. Plain Python, no libraries beyond zlib/struct.
Run: python draw_sprites.py   (writes the PNGs next to this file)"""
import math, os, struct, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
BG = (22, 24, 34)

def rgb(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def pal(out, dark, mid, light): return tuple(map(rgb, (out, dark, mid, light)))

class Sprite:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.px = [[None]*w for _ in range(h)]

    def mask(s, fn):
        return {(x, y) for y in range(s.h) for x in range(s.w) if fn(x+.5, y+.5)}

    def part(s, m, p, shade=True, outline=True):
        """Paint a shape: outline just outside it, highlight top-left, shadow bottom-right."""
        out, dark, mid, light = p
        if outline:
            for x, y in m:
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    q = (x+dx, y+dy)
                    if q not in m and 0 <= q[0] < s.w and 0 <= q[1] < s.h:
                        s.px[q[1]][q[0]] = out
        for x, y in m:
            c = mid
            if shade:
                if (x+1, y+1) not in m or (x, y+2) not in m: c = dark
                if (x-1, y-1) not in m and (x, y+1) in m and (x+1, y) in m: c = light
            s.px[y][x] = c

    def ell(s, cx, cy, rx, ry, p, **k):
        s.part(s.mask(lambda x, y: ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1), p, **k)

    def stroke(s, pts, r0, r1, p, **k):
        """Tapered tube along a quadratic/cubic Bezier."""
        def bez(t, q):
            while len(q) > 1:
                q = [((1-t)*a[0]+t*b[0], (1-t)*a[1]+t*b[1]) for a, b in zip(q, q[1:])]
            return q[0]
        dots = [(bez(i/60, pts), r0+(r1-r0)*i/60) for i in range(61)]
        s.part(s.mask(lambda x, y: any((x-c[0])**2 + (y-c[1])**2 <= r*r for c, r in dots)), p, **k)

    def poly(s, pts, p, **k):
        def inside(x, y):
            c = False
            for (ax, ay), (bx, by) in zip(pts, pts[1:]+pts[:1]):
                if (ay > y) != (by > y) and x < ax + (y-ay)*(bx-ax)/(by-ay): c = not c
            return c
        s.part(s.mask(inside), p, **k)

    def leaf(s, x0, y0, x1, y1, w, p):
        dx, dy = x1-x0, y1-y0
        n = math.hypot(dx, dy); ux, uy = -dy/n*w, dx/n*w
        mx, my = x0+dx*.42, y0+dy*.42
        s.poly([(x0, y0), (mx+ux, my+uy), (x1, y1), (mx-ux, my-uy)], p)

    def dots(s, cells, colour):
        c = rgb(colour) if isinstance(colour, str) else colour
        for x, y in cells: s.px[y][x] = c

    def mirror_x(s, cells): return [(s.w-1-x, y) for x, y in cells]

# ---------------------------------------------------------------- Coralyn (56x56, centre x=28)
def both(pts): return [pts, [(56-x, y) for x, y in pts]]

def coralyn(v):
    s = Sprite(56, 56)
    B, A, A2, H = v['body'], v['accent'], v['accent_back'], v['heart']
    kind = v['kind']
    # back cape: fan of leaves (flames for fire)
    cape = [(20,22, 7,14), (36,22, 49,14), (20,27, 6,23), (36,27, 50,23), (20,33, 9,33), (36,33, 47,33),
            (21,40, 13,47), (35,40, 43,47)]
    if kind == 'fire':
        cape = [(20,23, 8,8), (36,23, 48,8), (20,28, 5,18), (36,28, 51,18), (20,34, 8,29), (36,34, 48,29),
                (21,40, 13,45), (35,40, 43,45)]
    for i, l in enumerate(cape):
        s.leaf(*l, 4.2, A2)
        if kind == 'fire':
            x0, y0, x1, y1 = l
            s.leaf(x0, y0, x0+(x1-x0)*.68, y0+(y1-y0)*.68, 1.7, H)
    # far (upper) pair of arms
    for a in both([(22,30), (12,27), (8,36), (4,39)]): s.stroke(a, 2.1, 1.7, B)
    # body: bumpy coral texture
    s.ell(28, 40, 10, 11, B)
    for cx, cy, r in ((23,33,3.6),(33,33,3.6),(28,32,3.4),(20.5,40,3.6),(35.5,40,3.6),(21.5,46,4),(34.5,46,4),(28,48,4.5)):
        s.ell(cx, cy, r, r, B)
    for cx, cy in ((23,36),(33,36),(22,43),(34,43),(26,47),(31,47),(28,35)):
        s.dots([(cx, cy), (cx+1, cy)], B[1])
        s.dots([(cx, cy-1)], B[3])
    # heart plate
    hx = [(28,39),(30,36.5),(33,36.5),(34.5,39),(33.5,42),(28,48.5),(22.5,42.5),(21.5,39),(23,36.5),(26,36.5)]
    s.poly(hx, H)
    s.dots([(24,38),(25,38),(24,39)], H[3])
    # near (lower) pair of arms
    near = [(22,31), (13,33), (14,49), (7,50)]
    for a in both(near): s.stroke(a, 2.3, 1.9, B)
    # pads
    for x, y in ((4,39), (7,50)):
        for px in (x, 56-x):
            s.ell(px, y+.3, 3.6, 2.7, A)
            for k in (-2, 0, 2): s.ell(px+k, y-1.7, 1.3, 1.3, A, outline=False)
    # legs and feet
    for a in both([(23,46), (19,47), (22,52)]): s.stroke(a, 2.3, 2.0, B)
    for x in (21.5, 34.5):
        s.ell(x, 52.6, 3.3, 2.4, A)
        s.dots([(int(x)-1, 51), (int(x)+1, 51)], A[3])
    # head
    s.ell(28, 23, 10.2, 8.6, B)
    # droopy ear flaps
    for e in both([(21,18), (16,17), (16,23)]): s.stroke(e, 2.8, 2.5, B)
    ink = '4a1f35'
    lid = [(21,24),(22,25),(23,25),(24,25),(25,24)]
    s.dots(lid + s.mirror_x(lid), ink)
    s.dots([(26,27),(27,28),(28,28),(29,27)], ink)
    s.dots([(20,27),(21,27),(34,27),(35,27)], v['blush'])
    crown(s, kind, A, H)
    return s

def crown(s, kind, A, H, core=None):
    if kind == 'water':
        for x, y in ((19,14),(37,14),(23,15.5),(33,15.5),(28,15.5)): s.leaf(28, 16, x+(x-28)*.45, y+2, 3, A)
        for pts in ([(24,14),(19,8)], [(32,14),(37,8)], [(26,13),(23,4)], [(30,13),(33,4)], [(28,14),(28,3)]):
            s.stroke(pts, 2.1, 1.9, A)
            x, y = pts[1]; s.dots([(int(x)-1, int(y)), (int(x)-1, int(y)-1)], A[3])
        for x, y in ((23.5,12),(32.5,12),(28,9.5)): s.ell(x, y, 2.3, 2.3, A)
    elif kind == 'fire':
        def flame(pts, p): s.poly(pts, p)
        flame([(20,17),(15,9),(19,10),(20,3),(25,8),(28,0),(31,8),(36,3),(37,10),(41,9),(36,17),(28,19)], A)
        flame([(23,16),(21,9),(25,12),(28,5),(31,12),(35,9),(33,16),(28,18)], H)
        flame([(26,16),(26,13),(28,10),(30,13),(30,16),(28,17)],
              core or pal('f4901f','ffd23c','fff09a','ffffe0'))
    else:  # grass: leaf collar and a layered rose bud
        for x, y in ((14,13),(42,13),(18,6),(38,6),(17,18),(39,18)): s.leaf(28, 15, x, y, 3.6, A)
        R = H  # the rose matches the heart
        s.ell(28, 9.5, 7.6, 6.8, R)
        s.stroke([(21,9),(23,17),(31,13)], 2.2, 1.4, R)
        s.stroke([(35,9),(35,17),(27,15)], 2.2, 1.4, R)
        s.stroke([(23,6),(28,1),(33,6)], 1.8, 1.8, R)
        s.ell(28, 9, 3.6, 3.2, R)
        s.dots([(27,8),(28,8),(29,9),(28,10),(27,10)], R[0])

TEAL  = pal('073f43','0e7f78','1fa69a','6fe0cd')
TEALB = pal('052f36','0a5f62','127d78','2ec4b6')
PINK  = pal('7a1f48','d94f7f','ff7fa5','ffb3c7')

WATER = dict(kind='water', body=PINK, accent=TEAL, accent_back=TEALB, heart=TEAL, blush='ff5f8f')
FIRE  = dict(kind='fire', body=pal('6e2410','d9702f','f79a4a','ffd08a'),
             accent=pal('5c0d10','a81f1c','e0402a','ff8a4a'), accent_back=pal('4a0a12','8c1a1c','c02e22','ee6030'),
             heart=pal('8a2c08','f08a14','ffbf2e','fff08a'), blush='f0603a')
GRASS = dict(kind='grass', body=pal('2e4a1c','74a345','a3cd62','d8ee9c'),
             accent=pal('0d3318','1f6b32','34924a','7ccc6a'), accent_back=pal('082813','154c26','206a35','47a052'),
             heart=pal('6b1838','b02a5a','e34f7e','ff94b0'), blush='f08aa0')

# ---------------------------------------------------------------- shiny colours
SHINY_WATER = dict(kind='water', body=pal('33215c','7457c4','9d80e8','cdbcff'),
             accent=pal('6b4a05','c9930f','f2bd24','ffe68a'), accent_back=pal('523804','9c7009','c2900f','e8b93a'),
             heart=pal('6b4a05','c9930f','f2bd24','ffe68a'), blush='c85ad0')
SHINY_FIRE = dict(kind='fire', body=pal('4a4652','bdb6c4','e8e3ec','ffffff'),
             accent=pal('0b1f66','1c46c0','2f6ff0','7fb4ff'), accent_back=pal('08164a','132f8a','1e48b8','4a7ee0'),
             heart=pal('06506b','1399c4','35cdea','b5f6ff'), blush='8fa8f0',
             core=pal('1399c4','7fe6fa','d8fbff','ffffff'))
SHINY_GRASS = dict(kind='grass', body=pal('6b4410','c99a35','ecc65a','fbe79a'),
             accent=pal('4a1408','9c3318','cc5224','f28a4a'), accent_back=pal('36100a','74240f','9a3416','c2562c'),
             heart=pal('0f2a5c','2257a8','3a82d8','8cc4ff'), blush='e88a50')
# Cori: (body, accents, cheeks)
SHINY_CORI = (pal('27365c','6b80b8','93a8da','c6d4f5'), pal('5c4208','b58a1c','dcb338','f6dc85'), '6f7fd0')

# ---------------------------------------------------------------- Cori (40x40, centre x=20)
# muted normal-type colours: oatmeal / dusty rose body, greyed sage-teal accents
OAT   = pal('5a423c','b8968a','d9bcae','f2e0d4')
ROSE  = pal('573640','a87580','c99aa2','e6c2c5')
CREAM = pal('5c4a38','bba888','dccbaa','f4ead2')
SAGE  = pal('283c39','567a72','759d92','a9c9bd')
MOSS  = pal('303828','66745a','87977a','b6c3a6')

def m40(pts): return [pts, [(40-x, y) for x, y in pts]]

def eyes(s, y, gap=4, closed=False):
    l, ink = 20-gap-1, '2e1c28'
    if closed:
        cells = [(l-1,y),(l,y+1),(l+1,y+1),(l+2,y)]
        s.dots(cells + s.mirror_x(cells), ink)
    else:
        cells = [(l,y),(l+1,y),(l,y+1),(l+1,y+1),(l,y+2),(l+1,y+2)]
        s.dots(cells + s.mirror_x(cells), ink)
        s.dots([(l,y), (s.w-l-2,y)], 'ffffff')

def smile(s, y): s.dots([(18,y),(19,y+1),(20,y+1),(21,y)], '4a2430')

def cori_a():
    """A 'Nubbin': one round coral bud, three crown nubs, short stubby tendrils."""
    s = Sprite(40, 40)
    for x, y, ex, ey in ((13,28,4,27), (27,28,36,27)): s.leaf(x, y, ex, ey, 3.4, SAGE)
    for a in m40([(12,27), (4,24), (6,35), (3,35)]): s.stroke(a, 2.0, 1.7, ROSE)
    for x in (3.5, 36.5): s.ell(x, 34.8, 2.8, 2.3, SAGE)
    s.ell(20, 25, 10.5, 10.5, ROSE)
    for x in (14.5, 25.5): s.ell(x, 35.3, 3.2, 2.4, SAGE)
    for e in m40([(12,18), (8,18), (8,24)]): s.stroke(e, 2.6, 2.0, ROSE)
    for pts in ([(17,15),(13,10)], [(23,15),(27,10)], [(20,15),(20,7)]):
        s.stroke(pts, 2.2, 2.1, SAGE)
    s.ell(20, 14.5, 5, 2.6, SAGE)
    eyes(s, 22); smile(s, 27)
    s.dots([(11,26),(12,26),(27,26),(28,26)], 'c4697c')
    s.poly([(20,31),(22,29),(24,31),(20,35),(16,31),(18,29)], SAGE)
    return s

def cori_b():
    """B 'Polyp': dome sitting in a frill of seaweed, long floppy ear-arms, dozing."""
    s = Sprite(40, 40)
    for x, y in ((3,27),(37,27),(5,35),(35,35),(11,39),(29,39)):
        s.leaf(20, 29, x, y, 3.8, MOSS)
    s.ell(20, 27, 11, 10.5, OAT)
    for x, y, r in ((13,33,3.6),(27,33,3.6),(20,34.5,4)): s.ell(x, y, r, r, OAT)
    for x, y in ((14,32),(26,32),(17,35),(23,35)): s.dots([(x,y),(x+1,y)], OAT[1])
    for e in m40([(14,18), (3,15), (7,27), (5,32)]): s.stroke(e, 3.0, 2.0, OAT)
    for x in (5, 35): s.ell(x, 32.5, 2.9, 2.5, MOSS)
    for pts in ([(20,18),(20,8)], [(19,13),(15,9)], [(21,14),(25,11)]):
        s.stroke(pts, 2.0, 1.8, MOSS)
    s.ell(20, 17.5, 5.5, 2.4, MOSS)
    eyes(s, 24, closed=True); smile(s, 28)
    s.dots([(12,27),(13,27),(26,27),(27,27)], 'd08a88')
    return s

def cori_c():
    """C 'Toddler': a tiny Coralyn - big head, bumpy body, two arms, tuft crown, leaf tail."""
    s = Sprite(40, 40)
    for x, y in ((8,26),(32,26),(9,33),(31,33)): s.leaf(20, 28, x, y, 3.2, SAGE)
    s.ell(20, 30, 6.5, 6, CREAM)
    for x, y, r in ((15.5,31,2.8),(24.5,31,2.8),(20,27,3)): s.ell(x, y, r, r, CREAM)
    for a in m40([(15,27), (9,27), (11,36), (5,36)]): s.stroke(a, 2.0, 1.7, CREAM)
    for x in (4.5, 35.5): s.ell(x, 35.8, 2.7, 2.2, SAGE)
    for x in (16, 24):
        s.ell(x, 36, 2.8, 2.3, SAGE)
    s.poly([(20,29),(22,27.5),(23.5,29.5),(20,34),(16.5,29.5),(18,27.5)], SAGE)
    s.ell(20, 18, 10.5, 9, CREAM)
    for e in m40([(13,13), (8,13), (8,21)]): s.stroke(e, 2.9, 2.2, CREAM)
    for x, y in ((15.5,9),(24.5,9),(20,6.5)):
        s.ell(x, y, 2.6, 3, SAGE)
    s.ell(20, 10.5, 4, 2.5, SAGE)
    eyes(s, 18); smile(s, 23)
    s.dots([(12,22),(13,22),(26,22),(27,22)], 'd4948c')
    return s

# ---------------------------------------------------------------- sheet layout and PNG
FONT = {
 'A':'010101111101101','B':'110101110101110','C':'011100100100011','E':'111100110100111','F':'111100110100100',
 'G':'011100101101011','I':'111010010010111','L':'100100100100111','M':'101111111101101','N':'110101101101101',
 'O':'010101101101010','P':'110101110100100','R':'110101110101101','S':'011100010001110','T':'111010010010010',
 'U':'101101101101111','W':'101101111111101','Y':'101101010010010','D':'110101101101110','H':'101101111101101',
 'K':'101101110101101',':':'000010000010000',' ':'000000000000000','-':'000000111000000'}

def sheet(path, items, cell, scale=8, gap=3):
    cw, ch = cell
    W, H = gap + len(items)*(cw+gap), ch + 9
    img = [[BG]*W for _ in range(H)]
    for i, (label, sp) in enumerate(items):
        ox = gap + i*(cw+gap); oy = ch - sp.h; sx = ox + (cw-sp.w)//2
        for y in range(sp.h):
            for x in range(sp.w):
                if sp.px[y][x]: img[oy+y][sx+x] = sp.px[y][x]
        tx = ox + (cw - (len(label)*4-1))//2
        for n, c in enumerate(label):
            for b, bit in enumerate(FONT[c]):
                if bit == '1': img[ch+2+b//3][tx+n*4+b%3] = (232, 232, 240)
    raw = b''
    for row in img:
        line = b''.join(bytes(c)*scale for c in row)
        raw += (b'\x00' + line)*scale
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W*scale, H*scale, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

if __name__ == '__main__':
    water = coralyn(WATER)
    sheet(os.path.join(HERE, 'cori-options.png'),
          [('A', cori_a()), ('B', cori_b()), ('C', cori_c()), ('CORALYN', water)], (56, 56))
    sheet(os.path.join(HERE, 'coralyn-variants.png'),
          [('FIRE', coralyn(FIRE)), ('GRASS', coralyn(GRASS)), ('ORIGINAL', water)], (56, 56))
