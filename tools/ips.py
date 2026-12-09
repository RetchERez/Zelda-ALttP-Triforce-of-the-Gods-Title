"""Make / apply IPS patches. python ips.py make ORIG NEW OUT.ips | apply ORIG PATCH OUT"""
import sys
def make(a, b):
    assert len(a) == len(b)
    out = bytearray(b'PATCH'); i = 0
    while i < len(b):
        if a[i] == b[i]: i += 1; continue
        j = i
        while j < len(b) and j - i < 0xFFFF and (a[j] != b[j] or (j + 1 < len(b) and a[j+1] != b[j+1] and j + 2 < len(b))):
            j += 1
        assert i != 0x454F46
        out += i.to_bytes(3, 'big') + (j - i).to_bytes(2, 'big') + b[i:j]; i = j
    return bytes(out + b'EOF')
def apply(a, p):
    a = bytearray(a); assert p[:5] == b'PATCH'; k = 5
    while p[k:k+3] != b'EOF':
        off = int.from_bytes(p[k:k+3], 'big'); n = int.from_bytes(p[k+3:k+5], 'big'); k += 5
        if n: a[off:off+n] = p[k:k+n]; k += n
        else:
            rn = int.from_bytes(p[k:k+2], 'big'); a[off:off+rn] = p[k+2:k+3] * rn; k += 3
    return bytes(a)
if __name__ == '__main__':
    r = lambda f: open(f, 'rb').read()
    if sys.argv[1] == 'make': open(sys.argv[4], 'wb').write(make(r(sys.argv[2]), r(sys.argv[3])))
    else: open(sys.argv[4], 'wb').write(apply(r(sys.argv[2]), r(sys.argv[3])))
