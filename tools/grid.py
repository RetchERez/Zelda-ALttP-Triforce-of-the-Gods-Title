import sys; sys.path.insert(0, sys.path[0])
from snesgfx import tile4
def strip(v, mapbyte, row, col0, ncols):
    g = [[0]*(ncols*8) for _ in range(16)]
    for r in range(2):
        for c in range(ncols):
            o = mapbyte + ((row + r)*32 + col0 + c)*2
            e = v[o] | v[o+1] << 8
            t = e & 0x3FF; hf = e >> 14 & 1; vf = e >> 15 & 1
            px = tile4(v, 0x4000 + t*32)
            for y in range(8):
                for x in range(8):
                    g[r*8+y][c*8+x] = px[7-y if vf else y][7-x if hf else x]
    return g
def show(g):
    return '\n'.join(''.join('.' if c == 0 else '%X' % c for c in row) for row in g)
