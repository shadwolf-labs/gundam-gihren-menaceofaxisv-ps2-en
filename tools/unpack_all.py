"""Unpacks every SD0 file of work/mkd into work/raw (6 processes, sd0.c) and lists the kinds in work/kinds.tsv."""
import collections, ctypes, glob, os, struct, sys
from multiprocessing import Pool
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def one(p):
    L = ctypes.CDLL(os.path.join(R, 'tools', 'sd0c.dll')); d = open(p, 'rb').read(); n = os.path.basename(p)[:4]
    if d[:4] != b'SD0\0': return n, 'plain', len(d), d[:16].hex(' ')
    a, u = struct.unpack_from('<II', d, 4); o = ctypes.create_string_buffer(u)
    r = L.sd0_unpack(d[12:], len(d) - 12, o, u)
    if r < 0: return n, 'FAIL %d' % r, u, ''
    open(os.path.join(R, 'work', 'raw', n + '.bin'), 'wb').write(o.raw[:u])
    return n, 'ok' if a == len(d) and 0 <= len(d) - 12 - r < 4 else 'ok? %d %d %d' % (a, len(d), r + 12), u, o.raw[:16].hex(' ')
if __name__ == '__main__':
    os.makedirs(os.path.join(R, 'work', 'raw'), exist_ok=True)
    with Pool(6) as q: r = q.map(one, sorted(glob.glob(os.path.join(R, 'work', 'mkd', '*.bin'))), 32)
    open(os.path.join(R, 'work', 'kinds.tsv'), 'w').writelines('\t'.join(map(str, x)) + '\n' for x in r)
    print(len(r), 'files', collections.Counter(x[1].split()[0] for x in r), sum(x[2] for x in r), 'bytes')
    print(collections.Counter(bytes.fromhex(x[3].replace(' ', ''))[:4] for x in r).most_common(20)); print([x for x in r if x[1] not in ('ok', 'plain')][:8])
