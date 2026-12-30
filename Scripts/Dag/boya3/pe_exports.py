import struct, sys, re
def exports(path):
    d = open(path, 'rb').read()
    pe = struct.unpack_from('<I', d, 0x3c)[0]
    nsec = struct.unpack_from('<H', d, pe + 6)[0]; optsz = struct.unpack_from('<H', d, pe + 20)[0]
    opt = pe + 24; exp_rva = struct.unpack_from('<I', d, opt + 112)[0]
    secs = []
    for i in range(nsec):
        o = opt + optsz + 40 * i
        va, vs, raw = struct.unpack_from('<I', d, o + 12)[0], struct.unpack_from('<I', d, o + 8)[0], struct.unpack_from('<I', d, o + 20)[0]
        secs.append((va, vs, raw))
    def off(rva):
        for va, vs, raw in secs:
            if va <= rva < va + max(vs, 1): return rva - va + raw
    e = off(exp_rva)
    n = struct.unpack_from('<I', d, e + 24)[0]; names = off(struct.unpack_from('<I', d, e + 32)[0])
    out = []
    for i in range(n):
        r = struct.unpack_from('<I', d, names + 4 * i)[0]; o = off(r)
        out.append(d[o:d.index(b'\0', o)].decode())
    return out
if __name__ == '__main__':
    pat = re.compile(sys.argv[2])
    for s in exports(sys.argv[1]):
        if pat.search(s): print(s)
