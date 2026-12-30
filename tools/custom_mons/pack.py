#!/usr/bin/env python3
"""Builds the sprite files for this fork's own creatures (dex #387-390) from the
drawings in art.py and animate.py, and appends their gallery thumbnails.

  python tools/custom_mons/pack.py
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animate import ACTS, FORMS, W

FIRST_DEX = 387
MONS = os.path.join(HERE, '..', 'sdcard', 'mons')
# The firmware picks the zoom from the idle frame's height (170 // h), so this
# keeps all four forms at 3x.
IDLE_MIN_H = 52

def rgb565(c): return (c[0] >> 3) << 11 | (c[1] >> 2) << 5 | (c[2] >> 3)

def bounds(sprites):
    cells = [(x, y) for s in sprites for y in range(s.h) for x in range(s.w) if s.px[y][x]]
    return min(x for x, _ in cells), min(y for _, y in cells), max(x for x, _ in cells), max(y for _, y in cells)

def pack(draw):
    pal, out = [], []
    def index(c):
        if c is None: return 0xFF
        v = rgb565(c)
        if v not in pal: pal.append(v)
        return pal.index(v)
    for act_id, (name, ms, poses) in enumerate(ACTS):
        sprites = [draw(p) for p in poses]
        x0, y0, x1, y1 = bounds(sprites)
        half = max(W // 2 - x0, x1 + 1 - W // 2)   # stay centred on the body
        left, width = W // 2 - half, half * 2
        bottom = sprites[0].h
        height = bottom - y0
        if act_id == 0: height = max(height, IDLE_MIN_H)
        data = bytearray()
        for s in sprites:
            for y in range(bottom - height, bottom):
                for x in range(left, left + width):
                    data.append(index(s.px[y][x] if 0 <= x < s.w and 0 <= y < s.h else None))
        out.append(struct.pack('<4B', act_id, width, height, len(sprites))
                   + struct.pack(f'<{len(sprites)}H', *[ms] * len(sprites)) + bytes(data))
    assert len(pal) <= 255
    return (b'TPK2' + struct.pack('<BH', len(out), len(pal)) + struct.pack(f'<{len(pal)}H', *pal)
            + b''.join(out))

def thumb(sprite, cell=40):
    x0, y0, x1, y1 = bounds([sprite])
    w, h = x1 - x0 + 1, y1 - y0 + 1
    scale = min(cell / w, cell / h, 1.0)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    pal, data = [], bytearray()
    for y in range(nh):
        for x in range(nw):
            c = sprite.px[y0 + min(h - 1, int(y / scale))][x0 + min(w - 1, int(x / scale))]
            if c is None: data.append(0xFF); continue
            v = rgb565(c)
            if v not in pal: pal.append(v)
            data.append(pal.index(v))
    return struct.pack('<3B', nw, nh, len(pal)) + struct.pack(f'<{len(pal)}H', *pal) + bytes(data)

def main():
    for n, (_, draw) in enumerate(FORMS):
        blob = pack(draw)
        for prefix in ('p', 'ps'):   # no separate shiny colours yet
            with open(os.path.join(MONS, f'{prefix}{FIRST_DEX + n}.bin'), 'wb') as f:
                f.write(blob)
    path = os.path.join(MONS, 'thumbs.bin')
    old = open(path, 'rb').read()
    count = struct.unpack_from('<H', old, 4)[0]
    offsets = list(struct.unpack_from(f'<{count}I', old, 6))
    ends = offsets[1:] + [len(old)]
    blobs = [old[a:b] for a, b in zip(offsets, ends)][:FIRST_DEX - 1]
    assert len(blobs) == FIRST_DEX - 1, 'thumbs.bin must already cover #1-386'
    blobs += [thumb(draw(ACTS[0][2][0])) for _, draw in FORMS]
    pos, offsets = 6 + 4 * len(blobs), []
    for b in blobs:
        offsets.append(pos); pos += len(b)
    with open(path, 'wb') as f:
        f.write(b'TPTH' + struct.pack('<H', len(blobs)) + struct.pack(f'<{len(blobs)}I', *offsets) + b''.join(blobs))
    print(f'sprites #{FIRST_DEX}-{FIRST_DEX + len(FORMS) - 1} written, {len(blobs)} thumbnails')

if __name__ == '__main__':
    main()
