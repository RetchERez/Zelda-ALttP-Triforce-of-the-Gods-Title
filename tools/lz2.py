"""ALttP (Nintendo LZ2-style) graphics decompress/compress."""

def decompress(rom, pos, little=True):
    out = bytearray(); start = pos
    while True:
        h = rom[pos]; pos += 1
        if h == 0xFF:
            return bytes(out), pos - start
        if (h & 0xE0) == 0xE0:
            cmd = (h >> 2) & 7; ln = ((h & 3) << 8 | rom[pos]) + 1; pos += 1
        else:
            cmd = h >> 5; ln = (h & 0x1F) + 1
        if cmd == 0:
            out += rom[pos:pos+ln]; pos += ln
        elif cmd == 1:
            out += bytes([rom[pos]]) * ln; pos += 1
        elif cmd == 2:
            a, b = rom[pos], rom[pos+1]; pos += 2
            for i in range(ln): out.append(a if i % 2 == 0 else b)
        elif cmd == 3:
            a = rom[pos]; pos += 1
            for i in range(ln): out.append((a + i) & 0xFF)
        elif cmd == 4:
            off = rom[pos] | rom[pos+1] << 8 if little else rom[pos] << 8 | rom[pos+1]; pos += 2
            for i in range(ln): out.append(out[off + i])
        else:
            raise ValueError('bad cmd %d at %X' % (cmd, pos))

def compress(data):
    """Greedy compressor using direct, byte fill, word fill, increasing, and LZ copy."""
    out = bytearray(); i = 0; n = len(data); lit = bytearray()
    def emit(cmd, ln, payload):
        if ln <= 32:
            out.append(cmd << 5 | (ln - 1))
        else:
            out.append(0xE0 | cmd << 2 | ((ln - 1) >> 8)); out.append((ln - 1) & 0xFF)
        out.extend(payload)
    def flush():
        nonlocal lit
        while lit:
            ch = lit[:1024]; lit = lit[1024:]
            emit(0, len(ch), ch)
    while i < n:
        best = (0, None, None)
        # byte fill
        j = i
        while j < n and j - i < 1024 and data[j] == data[i]: j += 1
        if j - i > best[0]: best = (j - i, 1, bytes([data[i]]))
        # word fill
        if i + 1 < n:
            j = i
            while j < n and j - i < 1024 and data[j] == data[i + ((j - i) & 1)]: j += 1
            if j - i > best[0]: best = (j - i, 2, bytes([data[i], data[i+1]]))
        # increasing
        j = i
        while j < n and j - i < 1024 and data[j] == (data[i] + j - i) & 0xFF: j += 1
        if j - i > best[0]: best = (j - i, 3, bytes([data[i]]))
        # copy
        for s in range(0, i):
            k = 0
            while i + k < n and k < 1024 and data[s + k] == data[i + k]: k += 1
            if k > best[0]: best = (k, 4, bytes([s & 0xFF, s >> 8]))
        ln, cmd, pl = best
        cost = {1: 2, 2: 3, 3: 2, 4: 3}.get(cmd, 99) + (1 if ln > 32 else 0)
        if cmd is None or ln < cost + 1:
            lit.append(data[i]); i += 1
            continue
        flush(); emit(cmd, ln, pl); i += ln
    flush(); out.append(0xFF)
    return bytes(out)
