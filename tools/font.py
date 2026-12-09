"""Extract the title-logo letter fills from the VRAM dump."""
import sys, json; sys.path.insert(0, sys.path[0])
from grid import strip

def fillmask(g):
    return [[1 if c not in (0, 13) else 0 for c in row] for row in g]

def components(m):
    H, W = len(m), len(m[0]); seen = set(); comps = []
    for y in range(H):
        for x in range(W):
            if m[y][x] and (y, x) not in seen:
                st = [(y, x)]; seen.add((y, x)); pts = []
                while st:
                    a, b = st.pop(); pts.append((a, b))
                    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        p = (a+dy, b+dx)
                        if 0 <= p[0] < H and 0 <= p[1] < W and m[p[0]][p[1]] and p not in seen:
                            seen.add(p); st.append(p)
                comps.append(pts)
    return comps

def letters(m, names):
    comps = components(m)
    groups = []
    for pts in sorted(comps, key=lambda p: min(q[1] for q in p)):
        x0 = min(q[1] for q in pts); x1 = max(q[1] for q in pts)
        if groups and x0 <= groups[-1][1]:
            groups[-1][1] = max(groups[-1][1], x1); groups[-1][2].extend(pts)
        else:
            groups.append([x0, x1, list(pts)])
    print([(g[0], g[1]) for g in groups])
    merged = []
    for g, n in zip(groups, names):
        if n == '+':
            merged[-1][1] = max(merged[-1][1], g[1]); merged[-1][2].extend(g[2])
        else:
            merged.append(g)
    names = [n for n in names if n != '+']
    assert len(groups) == len(merged) + (len(groups) - len(merged)) and len(merged) == len(names), (len(groups), names)
    groups = merged
    out = {}
    for (x0, x1, pts), n in zip(groups, names):
        w = x1 - x0 + 1
        rows = [['.'] * w for _ in range(16)]
        for y, x in pts: rows[y][x - x0] = '#'
        out.setdefault(n, []).append(dict(x0=x0, rows=[''.join(r) for r in rows]))
    return out

if __name__ == '__main__':
    v = open(sys.argv[1], 'rb').read()
    top = letters(fillmask(strip(v, 0x2000, 8, 11, 13)), list('THELEGEN+DOF'))
    sub = letters(fillmask(strip(v, 0x2000, 17, 12, 16)), list('ALINKTOTHEPAST'))
    json.dump(dict(top=top, sub=sub), open(sys.argv[2], 'w'), indent=1)
    for src, d in (('top', top), ('sub', sub)):
        for n, lst in d.items():
            for i, L in enumerate(lst):
                print(src, n, i, 'x0', L['x0'], 'w', len(L['rows'][0]))
                print('\n'.join(L['rows'][1:15]))
