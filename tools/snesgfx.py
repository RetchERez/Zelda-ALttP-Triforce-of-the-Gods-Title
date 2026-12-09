"""Helpers: decode SNES VRAM tiles / tilemaps / CGRAM into images."""
from PIL import Image

def cg(cgram):
    out = []
    for i in range(256):
        v = cgram[i*2] | cgram[i*2+1] << 8
        out.append(((v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3))
    return out

def tile4(data, off):
    px = [[0]*8 for _ in range(8)]
    for y in range(8):
        b0, b1 = data[off+y*2], data[off+y*2+1]
        b2, b3 = data[off+16+y*2], data[off+16+y*2+1]
        for x in range(8):
            s = 7-x
            px[y][x] = ((b0>>s)&1) | ((b1>>s)&1)<<1 | ((b2>>s)&1)<<2 | ((b3>>s)&1)<<3
    return px

def tile2(data, off):
    px = [[0]*8 for _ in range(8)]
    for y in range(8):
        b0, b1 = data[off+y*2], data[off+y*2+1]
        for x in range(8):
            s = 7-x
            px[y][x] = ((b0>>s)&1) | ((b1>>s)&1)<<1
    return px

def render_map(vram, cgram, mapbyte, chrbyte, bpp=4, w=32, h=32, transparent=(255,0,255)):
    pal = cg(cgram)
    img = Image.new('RGB', (w*8, h*8), transparent)
    p = img.load()
    for ty in range(h):
        for tx in range(w):
            # 64x64 map is 4 32x32 screens
            scr = (tx//32) + (ty//32)*2
            e_off = mapbyte + scr*0x800 + ((ty%32)*32 + (tx%32))*2
            e = vram[e_off] | vram[e_off+1] << 8
            t, pl, hf, vf = e & 0x3FF, (e >> 10) & 7, e >> 14 & 1, e >> 15 & 1
            tb = chrbyte + t*(32 if bpp == 4 else 16)
            px = tile4(vram, tb & 0xFFFF) if bpp == 4 else tile2(vram, tb & 0xFFFF)
            for y in range(8):
                for x in range(8):
                    c = px[7-y if vf else y][7-x if hf else x]
                    if c:
                        p[tx*8+x, ty*8+y] = pal[pl*(16 if bpp == 4 else 4) + c]
    return img
