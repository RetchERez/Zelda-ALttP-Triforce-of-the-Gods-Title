"""Build the 'Triforce of the Gods' title subtitle onto a LoROM ALttP image.

python tools/build.py IN.sfc OUT.sfc [--text "..."]
Works on the US 1.0 ROM and on Native Fixes v1.1; the patch bytes are identical for both.
"""
import sys, argparse, zlib
sys.path.insert(0, sys.path[0])
from compose import load_font, compose, colorize, to_image
from snesgfx import cg

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--text', default='TRIFORCE OF THE GODS')
ap.add_argument('--font', default='work/font.json')
ap.add_argument('--preview', default=None)
ap.add_argument('--x', type=int, default=84, help='screen x of the strip left edge')
ap.add_argument('--y', type=int, default=144, help='screen y of the strip top')
ap.add_argument('--condensed', action='store_true', help='old draft: narrow O C D E G by one column (use --x 96 --y 136)')
ap.add_argument('--vram', default='work/vram.bin', help='title VRAM dump (for the existing BG1 map)')
a = ap.parse_args()

rom = bytearray(open(a.inp, 'rb').read())
assert len(rom) == 0x100000, 'expects an unheadered 1 MB ROM'

# ---- art ------------------------------------------------------------------
COND = {} if not a.condensed else {'O': [3], 'C': [3], 'D': [3], 'E': [3], 'G': [3]}
g = load_font(a.font)
fill, W = compose(a.text, g, kern={'TO': 1, 'PA': 1}, cond=COND)
idx = colorize(fill)

# ---- tiles + map --------------------------------------------------------------
vram = open(a.vram, 'rb').read()
def cur(r, c):
    o = 0x2000 + (r * 32 + c) * 2
    return vram[o] | vram[o + 1] << 8
BLANK, ATTR = 0x1EC, 0x1C00                 # blank tile; palette 7, priority 0
OLD = range(0x160, 0x180)                   # old subtitle tiles
c0, c1 = min(a.x // 8, 12), max((a.x + W - 1) // 8, 27)
r0, r1 = min(a.y // 8, 17), max((a.y + 15) // 8, 18)
# Tile slots that neither the title nor the intro story that follows it (which keeps the
# title's VRAM) ever shows: from tools/vsafe.py over dumps of frames 760-9600 (work/vmap).
RUNS = [(0x1B5, 13), (0x062, 11), (0x019, 9), (0x099, 9)]
SLOTS = [s0 + i for s0, n in RUNS for i in range(n)]
tiles, rows = [], []
for r in range(r0, r1 + 1):
    ents = []
    for c in range(c0, c1 + 1):
        px = [[0] * 8 for _ in range(8)]
        for y in range(8):
            for x in range(8):
                sy, sx = r * 8 + y - a.y, c * 8 + x - a.x
                if 0 <= sy < 16 and 0 <= sx < W: px[y][x] = idx[sy][sx]
        e = cur(r, c)
        mine = (e & 0x3FF) == BLANK or (e & 0x3FF) in OLD
        if not any(any(q) for q in px):
            ents.append(ATTR | BLANK if mine else e); continue
        assert mine, 'text overlaps other logo art at row %d col %d' % (r, c)
        b = bytearray(32)
        for y in range(8):
            for x in range(8):
                v = px[y][x]
                for pl in range(4):
                    if v >> pl & 1: b[(pl >> 1) * 16 + y*2 + (pl & 1)] |= 0x80 >> x
        b = bytes(b)
        if b not in tiles: tiles.append(b)
        assert len(tiles) <= len(SLOTS), 'too many tiles'
        ents.append(ATTR | SLOTS[tiles.index(b)])
    rows.append((0x1000 + r * 32 + c0, b''.join(e.to_bytes(2, 'little') for e in ents)))
tiledata = b''.join(tiles)
# upload list: (VRAM word address, bytes) for each run of consecutive slots used, then the map rows
uploads = []
k = 0
for s0, n in RUNS:
    m = min(n, len(tiles) - k)
    if m <= 0: break
    uploads.append((0x2000 + s0 * 16, tiledata[k * 32:(k + m) * 32])); k += m
assert k == len(tiles)
uploads += rows

# ---- free space: $1B:B1F0-$1B:B7FF (0xFF padding in US 1.0 and Native Fixes) --
BANK, BASE = 0x1B, 0xB1F0
def pc(addr): return BANK * 0x8000 + (addr & 0x7FFF)
assert all(x == 0xFF for x in rom[pc(BASE):pc(0xB800)]), 'free space not empty'

# The title stripe list is at $0C:DD6D in the US 1.0 ROM and $0C:E179 in Native Fixes v1.1
# (same bytes, moved). The hook accepts a bank $0C list only if its row-17 header
# (12 26 00 2B at +$154) matches, which only the title list has.
code = bytearray()
def emit(*bs): code.extend(bs)
emit(0x30, 0x04)                         # BMI end
emit(0x5C, 0xB2, 0x92, 0x00)             # JML $0092B2  (next stripe)
# end:
emit(0x08)                               # PHP
emit(0xC2, 0x10)                         # REP #$10
emit(0xE2, 0x20)                         # SEP #$20
emit(0xA5, 0x02)                         # LDA $02
emit(0xC9, 0x0C)                         # CMP #$0C
bne2 = len(code); emit(0xD0, 0x00)       # BNE done
emit(0xC2, 0x20)                         # REP #$20
emit(0x5A)                               # PHY
emit(0xA0, 0x54, 0x01)                   # LDY #$0154
emit(0xB7, 0x00)                         # LDA [$00],Y
emit(0xC9, 0x12, 0x26)                   # CMP #$2612
bne3 = len(code); emit(0xD0, 0x00)       # BNE fail
emit(0xC8, 0xC8)                         # INY : INY
emit(0xB7, 0x00)                         # LDA [$00],Y
emit(0xC9, 0x00, 0x2B)                   # CMP #$2B00
bne4 = len(code); emit(0xD0, 0x00)       # BNE fail
emit(0x7A)                               # PLY
emit(0xE2, 0x20)                         # SEP #$20
bra = len(code); emit(0x80, 0x00)        # BRA body
fail = len(code)
emit(0x7A)                               # PLY
done = len(code)
emit(0x28)                               # PLP
emit(0xE2, 0x30)                         # SEP #$30
emit(0x5C, 0x46, 0x93, 0x00)             # JML $009346 (RTS)
body = len(code)
emit(0xA9, 0x80, 0x8D, 0x15, 0x21)       # LDA #$80 : STA $2115
emit(0xC2, 0x20)                         # REP #$20
emit(0xA2, 0x00, 0x00)                   # LDX #$0000
loop = len(code)
tbl_refs = []
def ldal(field):                         # LDA table+field,X (long)
    tbl_refs.append((len(code) + 1, field)); emit(0xBF, 0, 0, BANK)
ldal(0)
emit(0xC9, 0xFF, 0xFF)                   # CMP #$FFFF
beq_end = len(code); emit(0xF0, 0x00)    # BEQ out
emit(0x8D, 0x16, 0x21)                   # STA $2116
ldal(2); emit(0x8D, 0x12, 0x43)          # source address
ldal(4); emit(0x8D, 0x15, 0x43)          # length
emit(0xA9, 0x01, 0x18, 0x8D, 0x10, 0x43) # $4310=$01 $4311=$18
emit(0xE2, 0x20)                         # SEP #$20
emit(0xA9, BANK, 0x8D, 0x14, 0x43)       # source bank
emit(0xA9, 0x02, 0x8D, 0x0B, 0x42)       # start channel 1
emit(0xC2, 0x20)                         # REP #$20
emit(0x8A, 0x18, 0x69, 0x06, 0x00, 0xAA) # TXA : CLC : ADC #6 : TAX
bra_loop = len(code); emit(0x80, 0x00)   # BRA loop
out_ = len(code)
emit(0x4C, (BASE + done) & 0xFF, (BASE + done) >> 8)     # JMP done (PLP restores widths)
def branch(at, target):
    d = target - (at + 2)
    assert -128 <= d <= 127, 'branch out of range'
    code[at + 1] = d & 0xFF
branch(bne2, done)
branch(bne3, fail)
branch(bne4, fail)
branch(bra, body)
branch(beq_end, out_)
branch(bra_loop, loop)
tbl_at = BASE + len(code)
data_at = tbl_at + 6 * len(uploads) + 2
table = bytearray(); data = bytearray()
for vaddr, blob in uploads:
    table += vaddr.to_bytes(2, 'little') + (data_at + len(data)).to_bytes(2, 'little') + len(blob).to_bytes(2, 'little')
    data += blob
table += bytes([0xFF, 0xFF])
for pos, field in tbl_refs:
    t = tbl_at + field; code[pos] = t & 0xFF; code[pos + 1] = t >> 8
out = bytes(code) + bytes(table) + bytes(data)
off = BASE + len(out)
assert off <= 0xB800, 'out of free space by %d bytes' % (off - 0xB800)
rom[pc(BASE):pc(BASE) + len(out)] = out

# hook: $00:933F  BMI $9344 / JMP $92B2  ->  JML $1B:B1F0
assert rom[0x133D:0x1347] == bytes.fromhex('b700300 34cb292e23060'.replace(' ', '')), 'unexpected code at $00:933D'
rom[0x133F:0x1343] = bytes([0x5C, BASE & 0xFF, BASE >> 8, BANK])

# The header checksum is left alone: one IPS must fit both base ROMs.
open(a.out, 'wb').write(rom)
print('text %d px at x=%d..%d y=%d, %d tiles, %d bytes at $%02X:%04X-%04X' % (W, a.x, a.x + W - 1, a.y, len(tiles), len(out), BANK, BASE, off - 1))
print('CRC32 %08X' % zlib.crc32(rom))
if a.preview:
    v = open('work/cgram.bin', 'rb').read(); pal = cg(v)  # noqa
    to_image(idx, {k: pal[112 + k] for k in range(16)}, 4).save(a.preview)
