"""ZZZPS20-215.MKD: one index for all containers, in ZZZPS2.MIF.   usage: mkd.py list | extract
Index: records (u16 first, u16 last, u32 start, u32 offset of the table), ended by first = 0xFFFF. 'start' counts sectors with every container
rounded up to 16: it is NOT the place on the disc (the game must look the .MKD files up by name). Table entry = u16 sector, u16 bytes used in
the last sector; each table closes with (total sectors, 0)."""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISC = os.path.join(ROOT, 'work', 'disc')
def index(head):
    """[(file number, container, sector, size)]"""
    out = []; p = 0; box = 0
    while True:
        a, b, lba, off = struct.unpack_from('<HHII', head, p)
        if a == 0xFFFF: break
        t = [struct.unpack_from('<HH', head, off + 4 * i) for i in range(b - a + 2)]
        for i in range(b - a + 1):
            s, r = t[i]; n = t[i + 1][0]
            out.append((a + i, box, s, max(0, (n - s - (1 if r else 0)) * 2048 + r)))
        p += 12; box += 1
    return out
if __name__ == '__main__':
    ix = index(open(os.path.join(DISC, 'ZZZPS2.MIF'), 'rb').read()); boxes = max(x[1] for x in ix) + 1
    fs = [open(os.path.join(DISC, 'ZZZPS2%d.MKD' % i), 'rb') for i in range(boxes)]
    d = os.path.join(ROOT, 'work', 'mkd'); os.makedirs(d, exist_ok=True); heads = {}
    for n, b, s, z in ix:
        fs[b].seek(s * 2048)
        if sys.argv[1] == 'extract':
            x = fs[b].read(z); assert len(x) == z; heads[x[:4]] = heads.get(x[:4], 0) + 1; open(os.path.join(d, '%04x.bin' % n), 'wb').write(x)
        else: print('%04x' % n, b, s, z, fs[b].read(min(z, 24)).hex(' '))
    if heads: print(len(ix), 'files', sorted(heads.items(), key=lambda x: -x[1])[:10])
