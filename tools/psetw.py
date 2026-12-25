"""Writes pictures back into a file. replace_pics(file bytes, {offset of a picture (as pset/col list them): array of the same size}) -> file bytes.
Pictures keep their size and packing kind; sets, bundles and their tables are laid out again exactly as the game's own.   psetw.py = round trip over all files"""
import glob, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pset
def enc0(b):
    """CMP0: runs of zeros (count byte) and copied bytes (count byte) in turn"""
    o = bytearray(b'CMP0' + bytes(4) + struct.pack('<I', len(b))); p = 0; n = len(b)
    while p < n:
        q = p
        while q < n and q - p < 255 and b[q] == 0: q += 1
        o.append(q - p); p = q
        if p >= n: break
        q = p
        while q < n and q - p < 255 and not (b[q] == 0 and (q + 1 >= n or b[q + 1] == 0)): q += 1
        o.append(q - p); o += b[p:q]; p = q
    struct.pack_into('<I', o, 4, len(o)); return bytes(o)
def body(px, bits):
    h, w = px.shape
    if bits == 4: p = np.zeros((h, (w + 3) // 4 * 4), np.uint8); p[:, :w] = px; return (p[:, ::2] | p[:, 1::2] << 4).astype(np.uint8).tobytes()
    if bits == 8: p = np.zeros((h, (w + 1) // 2 * 2), np.uint8); p[:, :w] = px; return p.tobytes()
    return px.astype('<u2').tobytes()
def newtx(old, px):
    """old = plain TX bytes"""
    bits, o = pset.pixels(old); b = body(px, bits)
    if o.shape[1] != px.shape[1]: assert bits == 4 and o.shape[0] == px.shape[0]; b += bytes(-len(b) % 4); return old[:4] + struct.pack('<IHH', 12 + len(b), px.shape[1], px.shape[0]) + b       # a picture of another width (its frame must say so too)
    assert o.shape == px.shape, (o.shape, px.shape); return old[:12] + b + old[12 + len(b):]
def pad4(b): return b + bytes(-len(b) % 4)
def _set(d, o, e, new):
    s = pset.Set(d, o); s.tables(); t0 = s.base + s.to; n = struct.unpack_from('<I', d, t0)[0] // 4; sub = [t0 + y for y in struct.unpack_from('<%dI' % n, d, t0)]
    pics = {U: [U + x for x in struct.unpack_from('<%dI' % (struct.unpack_from('<I', d, U)[0] // 4), d, U)] for U in sub}; P = {x for v in pics.values() for x in v}
    pl = s.b + s.po; cut = sorted(P | set(sub) | ({pl} if pl > min(P | set(sub)) else set())); out = bytearray(d[o:cut[0]]); at = {}
    for i, x in enumerate(cut):
        b = d[x:cut[i + 1] if i + 1 < len(cut) else e]
        if x in new and x in P:
            if b[:4] == b'CMP0': b = pad4(enc0(newtx(pset.dec0(b), new[x])))
            else: k = struct.unpack_from('<I', b, 4)[0]; b = newtx(b[:k], new[x]) + b[k:]
        at[x] = len(out); out += b
    if pl in at: struct.pack_into('<I', out, s.q - o, at[pl] + o - s.b)
    for i, U in enumerate(sub):
        struct.pack_into('<I', out, t0 - o + 4 * i, at[U] - (t0 - o))
        for j, x in enumerate(pics[U]): struct.pack_into('<I', out, at[U] + 4 * j, at[x] - at[U])
    if struct.unpack_from('<I', d, o + 8)[0] == e - o: struct.pack_into('<I', out, 8, len(out))
    return bytes(out)
def replace_pics(d, new, o=0, e=None):
    e = len(d) if e is None else e; m = d[o:o + 4]; hit = any(o <= x < e for x in new)
    if m == b'MRG\0' and (hit or new.get('all')):
        n = struct.unpack_from('<I', d, o + 8)[0]; of = struct.unpack_from('<%dI' % n, d, o + 12) if n else (); out = bytearray(d[o:o + (of[0] - 4 if n else e)]); 
        for i, x in enumerate(of):
            l = struct.unpack_from('<I', d, o + x - 4)[0]; b = replace_pics(d, new, o + x, o + x + l); stop = o + of[i + 1] - 4 if i + 1 < n else e; gap = d[o + x + l:stop]
            if len(b) != l: gap = bytes(-len(b) % 4)
            struct.pack_into('<I', out, 12 + 4 * i, len(out) + 4); out += struct.pack('<I', len(b)) + b + gap
        if struct.unpack_from('<I', d, o + 4)[0] == e - o: struct.pack_into('<I', out, 4, len(out))
        return bytes(out)
    if m in (b'PSET', b'PTN\0') and (hit or new.get('all')): return _set(d, o, e, new)
    if m == b'TX\0\0' and o in new: return newtx(d[o:e], new[o])
    return d[o:e]
class All(dict):
    def get(s, k, v=None): return True if k == 'all' else v
def _one(p):
    d = open(p, 'rb').read(); r = []
    try:
        if replace_pics(d, All()) != d: r.append('layout')
        sys.path.insert(0, 'work'); import col
        P = {q: px for q, b, px, _ in col.pics(d) if b in (4, 8)}
        n = replace_pics(d, P); r += ['repack bigger %d>%d' % (len(n), len(d))] if len(n) > len(d) + 64 else []
        A = [c for *_, c in col.pics(d)]; g = replace_pics(d, {q: (px * 0 + np.random.randint(0, 15, px.shape)).astype(px.dtype) for q, px in P.items()}); C = [c for *_, c in col.pics(g)]
        if len(A) != len(C) or any((a is None) != (c is None) or a is not None and a.tobytes() != c.tobytes() for a, c in zip(A, C)): r.append('colours')
        Q = [px for q, b, px, _ in col.pics(n) if b in (4, 8)]
        if len(Q) != len(P) or any((a != b).any() for a, b in zip(P.values(), Q)): r.append('pixels')
    except Exception as x: r.append(repr(x))
    return os.path.basename(p), r, len(P) if 'P' in dir() else 0
if __name__ == '__main__':
    from multiprocessing import Pool
    F = [p for p in sorted(glob.glob('work/raw/*.bin')) if open(p, 'rb').read(4) in (b'MRG\0', b'PSET') and not 0xdac <= int(os.path.basename(p)[:4], 16) <= 0x2357]
    with Pool(6) as q: R = q.map(_one, F, 8)
    bad = [x for x in R if x[1]]; print(len(F), 'files', sum(x[2] for x in R), 'pictures', len(bad), 'with a remark'); [print(x) for x in bad[:25]]
