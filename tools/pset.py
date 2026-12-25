"""Picture sets. PSET = "PSET", u16 32, u16 32, u32 size, then at +12 (= the base of all offsets): u8 a (frames), u8 b, b x u8 palette numbers, pad 4; u32 palette part,
u32 picture part, a x u16 frame offsets (from here), frames {u16 n, n x (u16 w, h, u, v, s16 x, y)}. "PTN\\0SET\\0" = the same with bytes for w, h, u, v (PS1).
Picture part: u32 offsets to sub-tables, each u32 offsets (from the sub-table) to TX or CMP0-packed TX."""
import struct
import numpy as np
def dec0(d, p=0):
    n = struct.unpack_from('<I', d, p + 8)[0]; q = p + 12; o = bytearray()
    while len(o) < n:
        o += bytes(d[q]); q += 1
        if len(o) >= n: break
        c = d[q]; q += 1; o += d[q:q + c]; q += c
    return bytes(o)
def pixels(t):
    """TX -> array; bits from the size"""
    s, w, h = struct.unpack_from('<IHH', t, 4); n = min(s, len(t)) - 12
    for bits, p in ((4, (w + 3) // 4 * 4), (8, (w + 1) // 2 * 2), (16, w)):
        if 0 <= n - p * h * bits // 8 < 16:
            b = np.frombuffer(t, np.uint8, p * h * bits // 8, 12)
            if bits == 4: return 4, np.stack([b & 15, b >> 4], 1).reshape(h, p)[:, :w]
            return (8, b.reshape(h, p)[:, :w]) if bits == 8 else (16, b.view('<u2').reshape(h, p))
    raise ValueError('size %d %dx%d' % (s, w, h))
def colours(t):
    n = (struct.unpack_from('<I', t, 4)[0] - 12) // 2; v = np.frombuffer(t, '<u2', n, 12).astype(int); return np.stack([(v & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v >> 10 & 31) * 255 // 31, (v != 0) * 255], 1).astype(np.uint8)
class Set:
    def __init__(s, d, o=0):
        s.wide = d[o:o + 4] == b'PSET'; s.size = struct.unpack_from('<I', d, o + 8)[0]; s.b = B = o + 12; s.d = d; a, b = d[B], d[B + 1]; s.pal = list(d[B + 2:B + 2 + b]); q = B + (2 + b + 3) // 4 * 4
        s.po, s.to = struct.unpack_from('<II', d, q); F = B; s.frames = []; s.q = q
        fo = struct.unpack_from('<%dH' % a, d, q + 8); 
        for f in fo:
            p = q + 8 + f; n = struct.unpack_from('<H', d, p)[0]; z = 12 if s.wide else 8
            s.frames.append([(p + 2 + z * i,) + struct.unpack_from('<4H2h' if s.wide else '<4B2h', d, p + 2 + z * i) for i in range(n)])
        T = s.T = None
    def tables(s):
        """[[offset of every picture]]"""
        d = s.d; best = None
        for base in (s.q, s.b, s.q + 8, s.b - 12):
            T = base + s.to
            if T + 4 > len(d): continue
            n = struct.unpack_from('<I', d, T)[0]
            if not 0 < n <= 4096 or n % 4: continue
            try:
                r = []
                for o in struct.unpack_from('<%dI' % (n // 4), d, T):
                    U = T + o; m = struct.unpack_from('<I', d, U)[0]
                    if not 0 < m <= 4096 or m % 4: raise ValueError
                    v = [U + x for x in struct.unpack_from('<%dI' % (m // 4), d, U)]
                    if any(d[x:x + 4] not in (b'TX\0\0', b'CMP0') for x in v): raise ValueError
                    r.append(v)
                s.base = base; return r
            except (ValueError, struct.error): continue
        raise ValueError('no picture table')
