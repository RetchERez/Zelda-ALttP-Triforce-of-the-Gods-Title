import sys; sys.path.insert(0, sys.path[0])
from lz2 import decompress
rom = open(sys.argv[1], 'rb').read(); vram = open(sys.argv[2], 'rb').read()
def snes2pc(b, a): return ((b & 0x7F) << 15) | (a & 0x7FFF)
for little in (True, False):
    hits = 0
    for s in range(223):
        bank, hi, lo = rom[0x4F80 + s], rom[0x505F + s], rom[0x513E + s]
        pc = snes2pc(bank, hi << 8 | lo)
        try:
            d, clen = decompress(rom, pc, little)
        except Exception as e:
            continue
        for t in range(0x100, 0x180):
            pat = vram[0x4000 + t*32: 0x4000 + t*32 + 16]
            if pat == bytes(16): continue
            k = d.find(pat)
            if k >= 0 and k % 24 == 0:
                print('little' if little else 'big', 'sheet', s, 'pc %06X' % pc, 'clen', clen, 'tile %03X' % t, 'at sheet tile', k // 24)
                hits += 1
                break
    print('hits', hits)
