"""Writes changed MKD files and program patches into test_j.iso, in place (made from the original if missing).
Unchanged files keep their packed bytes; every container keeps its place and size. A file that outgrows its sectors pushes the files after it on until
there is room again; if the end of the container is reached, the files before it move forward instead."""
import hashlib, os, pickle, shutil, struct, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'ps2')]
import sd0, ps2disc
from game import ORIGINAL, TEST, BOOT, ROOT
SEC = 2048
def _pack(x): return sd0.keep(*x)
def packall(files):
    """The original packed bytes stay wherever a file's content did not change (sd0.keep): the release patch must not carry the game's own data.
    Results are kept in work/packed.pkl, so a rebuild packs only what changed."""
    p = os.path.join(ROOT, 'work', 'packed.pkl'); old = pickle.load(open(p, 'rb')) if os.path.exists(p) else {}; src = originals(files)
    key = {n: hashlib.sha1(b'keep256' + src[n] + d).digest() for n, d in files.items()}; todo = {key[n]: (src[n], files[n]) for n in files if key[n] not in old}
    if len(todo) > 8:
        with Pool(6) as q: old.update(zip(todo, q.map(_pack, todo.values(), 8)))
    else: old.update({k: _pack(x) for k, x in todo.items()})
    if todo: pickle.dump({k: old[k] for k in list(old)[-20000:]}, open(p + '.t', 'wb')); os.replace(p + '.t', p)
    return {n: old[key[n]] for n in files}
def originals(ns):
    """{number: packed bytes on the original disc}"""
    P = places(ORIGINAL); out = {}
    with open(ORIGINAL, 'rb') as f:
        ml, mz = P['ZZZPS2.MIF']; f.seek(ml * SEC); h = f.read(mz)
        for k, (a, b, off) in enumerate(boxes(h)):
            for n in range(a, b + 1):
                if n not in ns: continue
                q = (P['ZZZPS2%d.MKD' % k][0] + struct.unpack_from('<H', h, off + 4 * (n - a))[0]) * SEC; f.seek(q); x = f.read(12); assert x[:4] == b'SD0\0'; f.seek(q); out[n] = f.read(struct.unpack_from('<I', x, 4)[0])
    return out
def boxes(head):
    out = []; p = 0
    while True:
        a, b, _, off = struct.unpack_from('<HHII', head, p)
        if a == 0xFFFF: return out
        out.append((a, b, off)); p += 12
def places(path):
    with ps2disc.DiscImage(path) as d: return {e.path.strip('/').upper(): (e.lba, e.size) for e in d.walk() if not e.is_dir}
def write(files, elf=()):
    """files {number: unpacked bytes}, elf [(address, bytes)]"""
    if not os.path.exists(TEST) or os.path.getsize(TEST) != os.path.getsize(ORIGINAL): shutil.copyfile(ORIGINAL, TEST); os.chmod(TEST, 0o644)
    P = places(ORIGINAL); packed = packall(files); moved = wrote = 0
    with open(ORIGINAL, 'rb') as src, open(TEST, 'r+b') as dst:
        def rd(f, s, n): f.seek(s * SEC); return f.read(n)
        ml, mz = P['ZZZPS2.MIF']; head = bytearray(rd(src, ml, mz))
        for k, (a, b, off) in enumerate(boxes(bytes(head))):
            lba, size = P['ZZZPS2%d.MKD' % k]; end = size // SEC; t = [struct.unpack_from('<HH', head, off + 4 * i) for i in range(b - a + 2)]; n = b - a + 1
            ln = [(len(packed[a + i]) + SEC - 1) // SEC if a + i in packed else t[i + 1][0] - t[i][0] for i in range(n)]
            if sum(ln) > end: raise SystemExit('container %d: %d sectors too many' % (k, sum(ln) - end))
            s = []; pos = 0
            for i in range(n): s.append(max(pos, t[i][0])); pos = s[-1] + ln[i]
            lim = end
            for i in range(n - 1, -1, -1): s[i] = min(s[i], lim - ln[i]); lim = s[i]
            old = rd(src, lba, size); new = bytearray(size)
            for i in range(n):
                d = packed.get(a + i) or old[t[i][0] * SEC:(t[i][0] + ln[i]) * SEC]; new[s[i] * SEC:s[i] * SEC + len(d)] = d; moved += s[i] != t[i][0]
                room = (s[i + 1] if i + 1 < n else t[n][0] if s[i] + ln[i] <= t[n][0] else end) - s[i]
                rem = t[i][1] if a + i not in packed else len(d) - (ln[i] - 1) * SEC
                struct.pack_into('<HH', head, off + 4 * i, s[i], rem if room == ln[i] else SEC)
            struct.pack_into('<H', head, off + 4 * n, max(t[n][0], s[-1] + ln[-1]))
            for q in range(0, size, 1 << 20):              # only what differs from the disc as it is
                dst.seek(lba * SEC + q); c = bytes(new[q:q + (1 << 20)])
                if dst.read(len(c)) != c: dst.seek(lba * SEC + q); dst.write(c); wrote += 1
        dst.seek(ml * SEC); dst.write(head)
        el, ez = P[BOOT]; e = bytearray(rd(src, el, ez))
        for ad, by in elf: o = ad - 0x100000 + 0x1000; assert 0x1000 <= o and o + len(by) <= 0x1E323B, hex(ad); e[o:o + len(by)] = by
        dst.seek(el * SEC); dst.write(e)
    print('written: %d files, %d moved, %d MB touched, %d program patches' % (len(packed), moved, wrote, len(elf)))
