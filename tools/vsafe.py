"""Find VRAM 4bpp tile slots (BG chr base $4000) safe to overwrite at the title (frame ~754).
Unsafe if any later dumped frame references the bytes while they still hold the title-time data."""
import os, re, sys
D = sys.argv[1]
frames = sorted(f[:-5] for f in os.listdir(D) if f.endswith('.vram'))
def st(n):
    d = {}
    for line in open(os.path.join(D, n + '.txt')):
        k, v = line.strip().split('=', 1); d[k] = v
    return d
base_v = open(os.path.join(D, frames[0] + '.vram'), 'rb').read()   # title-time VRAM (f760)
title_ref = set(); later_bad = set(); seen_title_end = False; title_frames = []
for n in frames:
    v = open(os.path.join(D, n + '.vram'), 'rb').read(); s = st(n)
    mode = int(s['ppu.bgMode']); main = int(s['ppu.mainScreenLayers']) | int(s['ppu.subScreenLayers'])
    refs = set()   # VRAM byte addresses referenced
    bpp = {0: (2, 2, 2, 2), 1: (4, 4, 2, 0)}.get(mode, (4, 4, 0, 0))
    for L in range(4):
        if not (main >> L) & 1 or bpp[L] == 0: continue
        chr_ = int(s['ppu.layers[%d].chrAddress' % L]) * 2; tm = int(s['ppu.layers[%d].tilemapAddress' % L]) * 2
        w = 2 if s['ppu.layers[%d].doubleWidth' % L] == 'true' else 1
        h = 2 if s['ppu.layers[%d].doubleHeight' % L] == 'true' else 1
        tsz = 8 * bpp[L]
        for scr in range(w * h):
            for i in range(1024):
                o = (tm + scr * 0x800 + i * 2) & 0xFFFF
                t = (v[o] | v[o + 1] << 8) & 0x3FF
                a = chr_ + t * tsz
                for b in range(tsz): refs.add((a + b) & 0xFFFF)
    if (main >> 4) & 1:
        oam = open(os.path.join(D, n + '.oam'), 'rb').read()
        ob = int(s['ppu.oamBaseAddress']) * 2; off = int(s['ppu.oamAddressOffset']) * 2
        for i in range(128):
            t = oam[i*4+2] | (oam[i*4+3] & 1) << 8; big = (oam[512 + i//4] >> ((i % 4)*2 + 1)) & 1
            if oam[i*4+1] >= 224 and oam[i*4+1] < 240: continue
            for dy in range(2 if big else 1):
                for dx in range(2 if big else 1):
                    tt = ((t & 0x100) | ((t + dx) & 0x0F | (t & 0xF0)) + dy * 16) & 0x1FF
                    a = ob + (tt & 0xFF) * 32 + ((off) if tt & 0x100 else 0)
                    for b in range(32): refs.add((a + b) & 0xFFFF)
    is_title = s['ppu.layers[0].doubleWidth'] == 'true' and int(s['ppu.layers[0].tilemapAddress']) == 4096 and seen_title_end is False
    if not is_title and n != frames[0]: seen_title_end = True
    if n == frames[0] or is_title:
        title_ref |= refs; title_frames.append(n)
    else:
        for a in refs:
            if v[a] == base_v[a]: later_bad.add(a)
bad = title_ref | later_bad
safe = [t for t in range(0x200) if not any(((0x4000 + t*32 + b) & 0xFFFF) in bad for b in range(32))]
runs = []
for t in safe:
    if runs and t == runs[-1][1] + 1: runs[-1][1] = t
    else: runs.append([t, t])
print('frames', len(frames), frames[0], frames[-1], 'title frames', title_frames[0], '-', title_frames[-1])
print('safe 4bpp slots (BG chr $4000):', ', '.join('%03X-%03X(%d)' % (a, b, b - a + 1) for a, b in runs))
print('old slots 180-1A5 bad:', sorted({t for t in range(0x180, 0x1A6) if any(((0x4000 + t*32 + b) & 0xFFFF) in bad for b in range(32))})[:10], '...')
# slots that only the title references (e.g. the old subtitle) and nothing later relies on
later_only = [t for t in range(0x200) if not any(((0x4000 + t*32 + b) & 0xFFFF) in later_bad for b in range(32))]
print('old subtitle slots safe after the title:', [('%03X' % t) for t in range(0x160, 0x180) if t in later_only])
print('not safe:', [('%03X' % t) for t in range(0x160, 0x180) if t not in later_only])
