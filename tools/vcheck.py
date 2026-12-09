"""For a patched run's VRAM dumps: list frames outside the title that display any of our tile slots."""
import os, sys
sys.path.insert(0, sys.path[0])
D = sys.argv[1]
SLOTS = [s0 + i for s0, n in [(0x1B5, 13), (0x062, 11), (0x019, 9), (0x099, 9)] for i in range(n)][:38]
ours = set()
for t in SLOTS:
    for b in range(32): ours.add((0x4000 + t * 32 + b) & 0xFFFF)
frames = sorted(f[:-5] for f in os.listdir(D) if f.endswith('.vram'))
def st(n):
    return dict(l.strip().split('=', 1) for l in open(os.path.join(D, n + '.txt')))
title_v = None; hits = []; checked = 0
for n in frames:
    v = open(os.path.join(D, n + '.vram'), 'rb').read(); s = st(n)
    if s['ppu.layers[0].doubleWidth'] == 'true' and s['ppu.layers[0].tilemapAddress'] == '4096':
        if title_v is None: title_v = v
        continue
    checked += 1
    main = int(s['ppu.mainScreenLayers']) | int(s['ppu.subScreenLayers']); mode = int(s['ppu.bgMode'])
    bpp = {0: (2, 2, 2, 2), 1: (4, 4, 2, 0)}.get(mode, (4, 4, 0, 0))
    for L in range(4):
        if not (main >> L) & 1 or not bpp[L]: continue
        chr_ = int(s['ppu.layers[%d].chrAddress' % L]) * 2; tm = int(s['ppu.layers[%d].tilemapAddress' % L]) * 2
        w = 2 if s['ppu.layers[%d].doubleWidth' % L] == 'true' else 1; h = 2 if s['ppu.layers[%d].doubleHeight' % L] == 'true' else 1
        tsz = 8 * bpp[L]
        for scr in range(w * h):
            for i in range(1024):
                o = (tm + scr * 0x800 + i * 2) & 0xFFFF
                a = (chr_ + ((v[o] | v[o + 1] << 8) & 0x3FF) * tsz) & 0xFFFF
                if any(((a + b) & 0xFFFF) in ours and v[(a + b) & 0xFFFF] == title_v[(a + b) & 0xFFFF] and v[(a+b)&0xFFFF] for b in range(tsz)):
                    hits.append((n, L)); break
print('non-title frames checked', checked, '; frames showing our title-time tile data:', sorted(set(hits))[:10], len(hits))
