"""MRG bundles and dialogue strips. MRG = "MRG\\0", u32 size, u32 n, n x u32 offset; every part has its length (u32) in front of it, parts padded to 4.
Dialogue = MRG of 6: 0 id, 1 TX letter strip (22x22 cells in reading order, 15 per row), 2 palette, 3 line list {u8 lines, u8 cells per line...}, 4 lip-sync, 5 voice."""
import os, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
CELL, PER = 22, 15
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'CabinCondensed-Bold.ttf')
def parts(b, o=0):
    n = struct.unpack_from('<I', b, o + 8)[0]
    return [b[o + x:o + x + struct.unpack_from('<I', b, o + x - 4)[0]] for x in struct.unpack_from('<%dI' % n, b, o + 12)]
def join(ps):
    o, off, body = 12 + 4 * len(ps), [], b''
    for p in ps: off.append(o + 4); q = struct.pack('<I', len(p)) + p; q += bytes(-len(q) % 4); body += q; o += len(q)
    return b'MRG\0' + struct.pack('<II', o, len(ps)) + struct.pack('<%dI' % len(off), *off) + body
def isdlg(p): return p[:4] == b'MRG\0' and struct.unpack_from('<I', p, 8)[0] == 6 and parts(p)[1][:4] == b'TX\0\0'
def dialogues(b, where=()):
    """[(path of part numbers, dialogue bytes)] in the order of the pictures"""
    if b[:4] != b'MRG\0': return []
    if isdlg(b): return [(where, b)]
    return [x for i, p in enumerate(parts(b)) for x in dialogues(p, where + (i,))]
def replace(b, new):
    """new {path: dialogue bytes} -> file bytes"""
    if () in new: return new[()]
    ps = parts(b)
    for i in {w[0] for w in new}: ps[i] = replace(ps[i], {w[1:]: v for w, v in new.items() if w[0] == i})
    return join(ps)
_f = {}
def font(size=20):
    if size not in _f: _f[size] = ImageFont.truetype(FONT, size)
    return _f[size]
def wrap(text, w, f):
    out = []
    for part in text.split('|'):
        cur = ''
        for word in part.split():
            t = (cur + ' ' + word).strip()
            if cur and f.getlength(t) > w: out.append(cur); cur = word
            else: cur = t
        out.append(cur)
    return out
def draw(line, w, h, f, base):
    im = Image.new('L', (w, h)); ImageDraw.Draw(im).text((0, base), line, font=f, fill=255, anchor='ls'); return (np.asarray(im).astype(int) * 15 + 127) // 255
def pack4(px):
    h, w = px.shape; p = np.zeros((h, (w + 3) // 4 * 4), np.uint8); p[:, :w] = px; return (p[:, ::2] | p[:, 1::2] << 4).astype(np.uint8).tobytes()
def tx(px): d = pack4(px); return b'TX\0\0' + struct.pack('<IHH', 12 + len(d), px.shape[1], px.shape[0]) + d
def make(dlg, text, cells, size=20):
    """dialogue + English -> (new dialogue, number of lines)"""
    s = parts(dlg); f = font(size); ls = wrap(text, cells * CELL - 2, f); lens = []; cs = []
    for l in ls:
        assert f.getlength(l) <= cells * CELL, l
        n = max(1, min(cells, -(-int(f.getlength(l) + 1) // CELL))); px = draw(l, cells * CELL, CELL, f, 17); lens.append(n); cs += [px[:, c * CELL:c * CELL + CELL] for c in range(n)]
    rows = -(-len(cs) // PER); im = np.zeros((rows * CELL, PER * CELL), int)
    for i, c in enumerate(cs): im[i // PER * CELL:i // PER * CELL + CELL, i % PER * CELL:i % PER * CELL + CELL] = c
    t = tx(im); old = s[1]; d = struct.unpack_from('<I', old, 4)[0] - len(old); s[1] = t; s[3] = bytes([len(lens)]) + bytes(lens); return join(s), len(lens)
