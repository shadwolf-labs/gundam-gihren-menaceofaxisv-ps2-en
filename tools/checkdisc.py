"""Reads test_j.iso back through its own index: every file must unpack; files the build did not change must be byte-identical to the original; nothing may overlap."""
import os, struct, sys
R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R, os.path.join(R, 'ps2')]
import disc, sd0
from multiprocessing import Pool
from game import ORIGINAL, TEST
def table(path):
    P = disc.places(ORIGINAL); out = []
    with open(path, 'rb') as f:
        ml, mz = P['ZZZPS2.MIF']; f.seek(ml * 2048); h = f.read(mz)
        for k, (a, b, off) in enumerate(disc.boxes(h)):
            l, s = P['ZZZPS2%d.MKD' % k]
            for i in range(b - a + 1): q, m = struct.unpack_from('<HH', h, off + 4 * i); out.append((a + i, l + q, m, l + s // 2048, l + struct.unpack_from('<H', h, off + 4 * i + 4)[0]))
    return out
def one(x):
    (n, q, m, end, nxt), (_, q0, *_) = x
    with open(TEST, 'rb') as f, open(ORIGINAL, 'rb') as g:
        g.seek(q0 * 2048); a = g.read(12); f.seek(q * 2048); b = f.read(12)
        if a[:4] != b'SD0\0': return n, 'other', None
        if b[:4] != b'SD0\0': return n, 'BAD HEAD', None
        s = struct.unpack_from('<I', b, 4)[0]; f.seek(q * 2048); b = f.read(s); g.seek(q0 * 2048); a = g.read(struct.unpack_from('<I', a, 4)[0])
    if q + (s + 2047) // 2048 > nxt: return n, 'OVERLAP', None
    if a == b: return n, 'same', None
    try: u = sd0.unpack(b)
    except Exception as e: return n, 'BAD ' + repr(e), None
    return n, 'changed', len(u)
if __name__ == '__main__':
    import collections
    with Pool(6) as p: r = p.map(one, list(zip(table(TEST), table(ORIGINAL))), 64)
    print(collections.Counter(x[1] for x in r)); print([x for x in r if x[1] not in ('same', 'changed', 'other')][:10])
