"""Animation frames for Cori (option A) and the three Coralyn forms, built from the
shapes in draw_sprites.py. Writes frames.png (contact sheet) and preview.gif."""
import os, struct, sys, zlib
from art import *

W, H, TOP = 56, 64, 8  # room above for hops
REST = dict(dx=0, dy=0, head=0, face=0, arm=0, leg=0, sq=0, eyes=None, mouth=None, z=0, food=0, fx=0)

def P(**k): return {**REST, **k}

# name -> (milliseconds per frame, poses), in the game's action order
ACTS = [
 ('IDLE',   280, [P(), P(head=1, arm=0), P(head=1, arm=1), P(arm=1)]),
 ('WALKL',  160, [P(face=-2, leg=1, arm=1), P(face=-2, dy=-1), P(face=-2, leg=-1, arm=-1), P(face=-2, dy=-1)]),
 ('WALKR',  160, [P(face=2, leg=1, arm=1), P(face=2, dy=-1), P(face=2, leg=-1, arm=-1), P(face=2, dy=-1)]),
 ('SLEEP',  700, [P(head=3, arm=-3, eyes='closed', z=1), P(head=4, arm=-3, eyes='closed', z=2)]),
 ('EAT',    220, [P(food=1, mouth='open'), P(head=2, food=1, mouth='open'), P(head=2, food=2, eyes='happy'), P(head=1, eyes='happy')]),
 ('HURT',   200, [P(dx=-1, arm=4, eyes='hurt', mouth='open'), P(dx=1, arm=3, eyes='hurt', mouth='open')]),
 ('ATTACK', 130, [P(dy=1, head=1, arm=-2, eyes='open'), P(dy=-3, arm=6, eyes='open', mouth='open'), P(dy=-2, arm=8, eyes='open', mouth='open', fx=1), P(arm=2, eyes='open')]),
 ('POSE',   450, [P(arm=7, eyes='happy', fx=2), P(arm=8, head=-1, eyes='happy', fx=3)]),
 ('HOP',    140, [P(head=2, arm=-2), P(dy=-4, arm=4, eyes='happy'), P(dy=-8, arm=6, eyes='happy'), P(dy=-3, arm=2)]),
 ('NOD',    220, [P(), P(head=3, eyes='happy'), P(head=1)]),
 ('BREATH', 300, [P(), P(head=-1, arm=1), P(head=-2, arm=2, eyes='closed'), P(head=-1, arm=1)]),
 ('SIT',    600, [P(head=2, arm=-2), P(head=3, arm=-2, eyes='closed')]),
]

INK = '2e1c28'

def face(s, cx, y, pose, kind_default, gap, blush):
    cx += pose['face']
    eyes = pose['eyes'] or kind_default
    for side in (-1, 1):
        x = cx + side*gap - (1 if side < 0 else 0)
        if eyes == 'open':
            s.dots([(x+i, y+j) for i in (0, 1) for j in (-1, 0, 1)], INK); s.dots([(x, y-1)], 'ffffff')
        elif eyes == 'closed':
            s.dots([(x-2, y), (x-1, y+1), (x, y+1), (x+1, y+1), (x+2, y)], INK)
        elif eyes == 'happy':
            s.dots([(x-2, y+1), (x-1, y), (x, y-1), (x+1, y), (x+2, y+1)], INK)
        else:  # hurt: > <
            s.dots([(x-side*1, y), (x, y-1), (x+side*1, y-2), (x, y+1), (x+side*1, y+2)], INK)
    my = y + 3
    if pose['mouth'] == 'open':
        s.dots([(cx-1, my), (cx, my), (cx-1, my+1), (cx, my+1), (cx-1, my+2), (cx, my+2)], '6b1838')
    else:
        s.dots([(cx-2, my), (cx-1, my+1), (cx, my+1), (cx+1, my)], INK)
    s.dots([(cx-gap-2, my), (cx-gap-1, my), (cx+gap, my), (cx+gap+1, my)], blush)

def extras(s, pose, mouth_y):
    if pose['z']:
        for n in range(pose['z']):
            x, y = 44 + n*4, TOP + 8 - n*5
            s.dots([(x, y), (x+1, y), (x+2, y), (x+1, y+1), (x, y+2), (x+1, y+2), (x+2, y+2)], 'cfe3ff')
    if pose['food']:
        r = 3 if pose['food'] == 1 else 2
        s.ell(28 + pose['face'], mouth_y + 7, r, r, pal('5c0d10', 'a81f1c', 'e0402a', 'ff8a4a'))
    if pose['fx'] == 1:
        for x, y in ((3, 16), (52, 18), (8, 9), (47, 8)): s.dots([(x, y), (x-1, y), (x+1, y), (x, y-1), (x, y+1)], 'fff09a')
    elif pose['fx']:
        for x, y in ((6, 14), (49, 11), (10, 4)) if pose['fx'] == 2 else ((7, 7), (50, 18), (46, 4)):
            s.dots([(x, y), (x-1, y), (x+1, y), (x, y-1), (x, y+1)], 'ffffff')

def coralyn_frame(v, pose):
    s = Sprite(W, H)
    B, A, A2, Hh = v['body'], v['accent'], v['accent_back'], v['heart']
    kind, dx, dy, hd, arm, leg = v['kind'], pose['dx'], pose['dy'], pose['head'], pose['arm'], pose['leg']
    def T(x, y): return (x + dx, y + TOP + dy)
    def both_(pts): return [[T(*p) for p in pts], [T(56 - x, y) for x, y in pts]]
    cape = [(20,22,7,14), (36,22,49,14), (20,27,6,23), (36,27,50,23), (20,33,9,33), (36,33,47,33), (21,40,13,47), (35,40,43,47)]
    if kind == 'fire':
        cape = [(20,23,8,8), (36,23,48,8), (20,28,5,18), (36,28,51,18), (20,34,8,29), (36,34,48,29), (21,40,13,45), (35,40,43,45)]
    for i, (x0, y0, x1, y1) in enumerate(cape):
        flick = (arm % 2) if kind == 'fire' else 0
        a, b = T(x0, y0 + hd//2), T(x1, y1 + hd//2 - flick)
        s.leaf(*a, *b, 4.2, A2)
        if kind == 'fire': s.leaf(*a, a[0]+(b[0]-a[0])*.68, a[1]+(b[1]-a[1])*.68, 1.7, Hh)
    for a in both_([(22,30), (12,27-arm//2), (8,36-arm), (4,39-arm)]): s.stroke(a, 2.1, 1.7, B)
    s.ell(*T(28, 40), 10, 11, B)
    for cx, cy, r in ((23,33,3.6),(33,33,3.6),(28,32,3.4),(20.5,40,3.6),(35.5,40,3.6),(21.5,46,4),(34.5,46,4),(28,48,4.5)):
        s.ell(*T(cx, cy), r, r, B)
    s.poly([T(*p) for p in [(28,39),(30,36.5),(33,36.5),(34.5,39),(33.5,42),(28,48.5),(22.5,42.5),(21.5,39),(23,36.5),(26,36.5)]], Hh)
    for a in both_([(22,31), (13,33-arm//2), (14,49-arm), (7,50-arm)]): s.stroke(a, 2.3, 1.9, B)
    for x, y in ((4,39), (7,50)):
        for px in (x, 56-x):
            s.ell(*T(px, y - arm + .3), 3.6, 2.7, A)
            for k in (-2, 0, 2): s.ell(*T(px+k, y - arm - 1.7), 1.3, 1.3, A, outline=False)
    lift = (max(leg, 0)*2, max(-leg, 0)*2)
    for i, a in enumerate(both_([(23,46), (19,47), (22,52)])):
        a[-1] = (a[-1][0], a[-1][1] - lift[i]); s.stroke(a, 2.3, 2.0, B)
    for i, x in enumerate((21.5, 34.5)): s.ell(*T(x, 52.6 - lift[i]), 3.3, 2.4, A)
    hx, hy = 28 + pose['face']//2, 23 + hd
    s.ell(*T(hx, hy), 10.2, 8.6, B)
    for e in both_([(21,18+hd), (16,17+hd), (16,23+hd)]): s.stroke(e, 2.8, 2.5, B)
    face(s, 28 + dx, 24 + hd + TOP + dy, pose, 'closed', 5, v['blush'])
    c = Sprite(56, 56); crown(c, kind, A, Hh, v.get('core'))  # the crown rides on the head
    for y in range(56):
        for x in range(56):
            X, Y = x + dx + pose['face']//2, y + TOP + dy + hd
            if c.px[y][x] and 0 <= X < W and 0 <= Y < H: s.px[Y][X] = c.px[y][x]
    extras(s, pose, 27 + hd + TOP + dy)
    return s

def cori_frame(pose, body=ROSE, accent=SAGE, blush='c4697c'):
    s = Sprite(W, H)
    dx, dy, hd, arm, leg = pose['dx'], pose['dy'], pose['head']//2, pose['arm']//2, pose['leg']
    ox, oy = 8 + dx, H - 40 + dy
    def T(x, y): return (x + ox, y + oy)
    def m(pts): return [[T(*p) for p in pts], [T(40-x, y) for x, y in pts]]
    for x, y, ex, ey in ((13,28,4,27), (27,28,36,27)): s.leaf(*T(x, y), *T(ex, ey), 3.4, accent)
    for a in m([(12,27), (4,24-arm), (6,35-arm), (3,35-arm)]): s.stroke(a, 2.0, 1.7, body)
    for x in (3.5, 36.5): s.ell(*T(x, 34.8 - arm), 2.8, 2.3, accent)
    s.ell(*T(20, 25 + hd/2), 10.5, 10.5 - hd/2, body)
    for i, x in enumerate((14.5, 25.5)): s.ell(*T(x, 35.3 - 2*max(leg if i == 0 else -leg, 0)), 3.2, 2.4, accent)
    for e in m([(12,18+hd), (8,18+hd), (8,24+hd)]): s.stroke(e, 2.6, 2.0, body)
    for pts in ([(17,15),(13,10)], [(23,15),(27,10)], [(20,15),(20,7)]):
        s.stroke([T(x + pose['face']//2, y + hd) for x, y in pts], 2.2, 2.1, accent)
    s.ell(*T(20 + pose['face']//2, 14.5 + hd), 5, 2.6, accent)
    face(s, 20 + ox, 23 + hd + oy, pose, 'open', 5, blush)
    s.poly([T(*p) for p in [(20,31),(22,29),(24,31),(20,35),(16,31),(18,29)]], accent)
    extras(s, {**pose, 'z': pose['z']}, 26 + hd + oy)
    return s

FORMS = [('CORI', cori_frame), ('WATER', lambda p: coralyn_frame(WATER, p)),
         ('FIRE', lambda p: coralyn_frame(FIRE, p)), ('GRASS', lambda p: coralyn_frame(GRASS, p))]
SHINY_FORMS = [('CORI', lambda p: cori_frame(p, *SHINY_CORI)), ('WATER', lambda p: coralyn_frame(SHINY_WATER, p)),
         ('FIRE', lambda p: coralyn_frame(SHINY_FIRE, p)), ('GRASS', lambda p: coralyn_frame(SHINY_GRASS, p))]

def text(img, x, y, label):
    for n, c in enumerate(label):
        for b, bit in enumerate(FONT.get(c, FONT[' '])):
            if bit == '1': img[y + b//3][x + n*4 + b%3] = (232, 232, 240)

def paste(img, sp, ox, oy):
    for y in range(sp.h):
        for x in range(sp.w):
            if sp.px[y][x]: img[oy+y][ox+x] = sp.px[y][x]

def png(path, img, scale):
    raw = b''.join((b'\x00' + b''.join(bytes(c)*scale for c in row))*scale for row in img)
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', len(img[0])*scale, len(img)*scale, 8, 2, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

def gif(path, frames, delay_ms, scale):
    colours = sorted({c for f in frames for row in f for c in row})
    assert len(colours) <= 256
    index = {c: i for i, c in enumerate(colours)}
    w, h = len(frames[0][0])*scale, len(frames[0])*scale
    out = bytearray(b'GIF89a' + struct.pack('<HHBBB', w, h, 0xF7, 0, 0))
    out += b''.join(bytes(c) for c in colours) + bytes(3*(256-len(colours)))
    out += b'\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00'
    for f in frames:
        pixels = [p for row in f for p in [index[c] for c in row for _ in range(scale)]*scale]
        # LZW
        data = bytearray(); bits = n = 0
        def emit(code, size):
            nonlocal bits, n
            bits |= code << n; n += size
            while n >= 8: data.append(bits & 255); bits >>= 8; n -= 8
        table, next_code, size, prefix = {}, 258, 9, pixels[0]
        emit(256, size)
        for p in pixels[1:]:
            key = (prefix, p)
            if key in table: prefix = table[key]; continue
            emit(prefix, size)
            if next_code < 4096:
                table[key] = next_code
                if next_code >= (1 << size): size += 1
                next_code += 1
            else:
                emit(256, size); table, next_code, size = {}, 258, 9
            prefix = p
        emit(prefix, size); emit(257, size)
        if n: data.append(bits & 255)
        out += b'\x21\xf9\x04\x04' + struct.pack('<H', delay_ms//10) + b'\x00\x00'
        out += b'\x2c' + struct.pack('<HHHHB', 0, 0, w, h, 0) + b'\x08'
        for i in range(0, len(data), 255): out += bytes([len(data[i:i+255])]) + data[i:i+255]
        out += b'\x00'
    open(path, 'wb').write(out + b'\x3b')

def render(forms, here, suffix):
    sets = {name: [[fn(p) for p in poses] for _, _, poses in ACTS] for name, fn in forms}
    # contact sheet: one block per form, one row per action
    cols = 4; bw = 30 + cols*W
    sheet_img = [[BG]*(bw*4) for _ in range(len(ACTS)*H + 8)]
    for k, (name, _) in enumerate(forms):
        text(sheet_img, k*bw + 30, 2, name)
        for a, (act, _, _) in enumerate(ACTS):
            text(sheet_img, k*bw + 2, 8 + a*H + H//2, act)
            for i, sp in enumerate(sets[name][a]): paste(sheet_img, sp, k*bw + 30 + i*W, 8 + a*H)
    png(os.path.join(here, f'frames{suffix}.png'), sheet_img, 2)
    # preview: the four forms side by side, playing each action in turn (~2 s each)
    STEP = 200; frames = []
    for a, (act, ms, poses) in enumerate(ACTS):
        for t in range(0, max(2000, ms*len(poses)), STEP):
            img = [[BG]*(W*4) for _ in range(H + 16)]
            text(img, W*2 - len(act)*2, 2, act)
            for k, (name, _) in enumerate(forms):
                paste(img, sets[name][a][(t//ms) % len(poses)], k*W, 8)
                text(img, k*W + W//2 - len(name)*2, H + 10, name)
            frames.append(img)
    gif(os.path.join(here, f'preview{suffix}.gif'), frames, STEP, 3)
    print(len(frames), 'preview frames;', sum(len(p) for _, _, p in ACTS), 'poses per form')

if __name__ == '__main__':
    # previews go to the folder named on the command line, else next to this file
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    render(FORMS, out, '')
    render(SHINY_FORMS, out, '-shiny')
