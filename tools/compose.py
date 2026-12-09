"""Compose the subtitle from game letter fills and render it in the logo style."""
import sys, json
from PIL import Image
sys.path.insert(0, sys.path[0])

R = """
................
................
######..
.##..##.
.##...##
.##...##
.##..##.
.#####..
.##.##..
.##..##.
.##..##.
.##...##
.##...##
####..##
................
................"""
C = """
................
......#.
..#####.
.##..##.
.#....#.
##......
##......
##......
##......
##......
.#....#.
.##..##.
..####..
................
................
................"""

def parse(s, w=8):
    rows = [r[:w].ljust(w, '.') for r in s.strip('\n').split('\n')]
    rows = (rows + ['.' * w] * 16)[:16]
    return rows

def load_font(path):
    d = json.load(open(path))
    g = {}
    pick = {'T': ('sub', 'T', 1), 'I': ('sub', 'I', 0), 'F': ('top', 'F', 0), 'O': ('sub', 'O', 0),
            'E': ('sub', 'E', 0), 'H': ('sub', 'H', 0), 'G': ('top', 'G', 0), 'D': ('top', 'D', 0),
            'S': ('sub', 'S', 0), 'A': ('sub', 'A', 0), 'L': ('sub', 'L', 0), 'N': ('sub', 'N', 0),
            'K': ('sub', 'K', 0), 'P': ('sub', 'P', 0)}
    for ch, (src, n, i) in pick.items():
        g[ch] = d[src][n][i]['rows']
    # R: the game's P (rows 0-9, bowl included) plus a leg in the bowl's 2px stroke
    P = g['P']
    g['R'] = P[:10] + ['.##..##.', '.##..##.', '.##...##', '####..##'] + P[14:]
    # C: the game's G down to its terminal (rows 0-6), straight side, then the O's own bottom curve
    G, O = g['G'], g['O']
    g['C'] = G[:7] + ['##......'] * 4 + O[11:]
    for ch in 'RC': assert len(g[ch]) == 16 and all(len(r) == 8 for r in g[ch])
    return g

def condense(rows, col):
    return [r[:col] + r[col+1:] for r in rows]

ROWCOL = {2: 9, 3: 9, 4: 9, 5: 9, 6: 9, 7: 14, 8: 15, 9: 10, 10: 15, 11: 14, 12: 9, 13: 9, 1: 9, 14: 9}

def compose(text, g, letter_gap=2, word_gap=4, kern=None, cond=None):
    kern = kern or {}; cond = cond or {}
    placed = []; x = 1; prev = None
    for ch in text:
        if ch == ' ':
            prev = ' '; continue
        rows = g[ch]
        if ch in cond:
            for c in sorted(cond[ch], reverse=True): rows = condense(rows, c)
        if placed:
            gap = word_gap if prev == ' ' else letter_gap
            gap -= kern.get(placed[-1][0] + ch, 0) if prev != ' ' else 0
            x = placed[-1][1] + len(placed[-1][2][0]) - 1 + gap
        placed.append((ch, x, rows)); prev = ch
    W = placed[-1][1] + len(placed[-1][2][0]) + 1
    fill = [[0] * W for _ in range(16)]
    for ch, x0, rows in placed:
        for y, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == '#': fill[y][x0 + i] = 1
    return fill, W

def colorize(fill):
    H, W = len(fill), len(fill[0])
    out = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if fill[y][x]:
                out[y][x] = ROWCOL[y]
            elif any(0 <= y+dy < H and 0 <= x+dx < W and fill[y+dy][x+dx] for dy, dx in ((1,0),(-1,0),(0,1),(0,-1))):
                out[y][x] = 13
    return out

def to_image(idx, pal, scale=1, bg=(255, 0, 255)):
    H, W = len(idx), len(idx[0])
    im = Image.new('RGB', (W, H), bg); p = im.load()
    for y in range(H):
        for x in range(W):
            if idx[y][x]: p[x, y] = pal[idx[y][x]]
    return im.resize((W*scale, H*scale), Image.NEAREST)
