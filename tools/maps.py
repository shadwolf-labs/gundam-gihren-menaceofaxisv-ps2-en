"""Pictures made of tiles.  MPnn: size, u16 w, h (tiles); MP20 then u16 sheet w, h (tiles), tile w, h (px); u16 map.  MP16: 16x16 tiles, sheet 512 wide.
A bundle holds (map, TX) pairs + one palette, in any order; pages(d) -> [(offset of map, offset of TX, picture)]; put(d, {offset of map: picture}) -> new bytes (same sizes everywhere)"""
import os, struct, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import pset
def leaves(d, o=0, e=None):
    if d[o:o + 4] == b'MRG\0':
        n = struct.unpack_from('<I', d, o + 8)[0]
        for x in struct.unpack_from('<%dI' % n, d, o + 12): yield from leaves(d, o + x)
    else: yield o, d[o:o + 4]
def head(d, m):
    w, h = struct.unpack_from('<2H', d, m + 8)
    if d[m:m + 4] == b'MP20': tw, th = struct.unpack_from('<2H', d, m + 16); q = m + 20
    else: tw = th = 16; q = m + 12
    return w, h, tw, th, q
def pairs(d):
    M = []; T = []
    for o, k in leaves(d):
        if k in (b'MP20', b'MP16'): M.append(o)
        elif k == b'TX\0\0': T.append(o)
    return list(zip(M, T)) if len(M) == len(T) else []
def pages(d):
    out = []
    for m, t in pairs(d):
        w, h, tw, th, q = head(d, m); s = struct.unpack_from('<I', d, t + 4)[0]; px = pset.pixels(d[t:t + s])[1]; c = px.shape[1] // tw; a = np.frombuffer(d, '<u2', w * h, q); im = np.zeros((h * th, w * tw), np.uint8)
        for i, k in enumerate(a.tolist()): b = px[k // c * th:k // c * th + th, k % c * tw:k % c * tw + tw]; im[i // w * th:i // w * th + b.shape[0], i % w * tw:i % w * tw + tw] = b
        out.append((m, t, im))
    return out
def put(d, new):
    """-> (bytes, remarks)"""
    d = bytearray(d); bad = []
    for m, t in pairs(d):
        if m not in new: continue
        im = new[m]; w, h, tw, th, q = head(d, m); s, W, H = struct.unpack_from('<I2H', d, t + 4); c = W // tw; room = c * (H // th); sheet = np.zeros((H, W), np.uint8); T = {}; a = []
        for i in range(w * h):
            b = im[i // w * th:i // w * th + th, i % w * tw:i % w * tw + tw]; k = T.setdefault(b.tobytes(), len(T)); a.append(k)
            if k < room: sheet[k // c * th:k // c * th + th, k % c * tw:k % c * tw + tw] = b
        if len(T) > room: bad.append('%x: %d tiles, room for %d' % (m, len(T), room)); continue
        struct.pack_into('<%dH' % len(a), d, q, *a); x = sheet.tobytes() if s - 12 >= W * H else (sheet[:, ::2] | sheet[:, 1::2] << 4).astype(np.uint8).tobytes(); d[t + 12:t + 12 + len(x)] = x
    return bytes(d), bad
if __name__ == '__main__':
    for n in [0x9ea, *range(0x2943, 0x294e), *range(0x2a16, 0x2a33)]:
        d = open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); P = pages(d); e, b = put(d, {m: i for m, t, i in P}); ok = all((x[2] == y[2]).all() for x, y in zip(P, pages(e))); print('%04x' % n, len(P), P[0][2].shape, 'same' if ok and len(e) == len(d) and not b else ('BAD', b), end='; ')
