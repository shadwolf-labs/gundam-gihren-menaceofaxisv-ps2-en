"""Interface pictures from script/ui.txt.  files(raw) -> {file: new bytes};  ui.py = previews (Japanese next to English) in work/s/ui_*.png
Colour numbers in these pictures rise with brightness, 0 is see-through; some labels have a dark outline of one colour."""
import collections, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools')]
import pset, psetw, struct
FONT = os.path.join(R, 'tools', 'fonts', 'CabinCondensed-Bold.ttf'); _f = {}
def font(s):
    if s not in _f: _f[s] = ImageFont.truetype(FONT, s)
    return _f[s]
def pics(d, o=0, e=None, out=None):
    """{offset: (bits, pixels)}"""
    out = {} if out is None else out; e = len(d) if e is None else e; m = d[o:o + 4]
    if m == b'MRG\0':
        for x in struct.unpack_from('<%dI' % struct.unpack_from('<I', d, o + 8)[0], d, o + 12): pics(d, o + x, o + x + struct.unpack_from('<I', d, o + x - 4)[0], out)
    elif m in (b'PSET', b'PTN\0'):
        for t in pset.Set(d, o).tables():
            for x in t: out[x] = pset.pixels(pset.dec0(d, x) if d[x:x + 4] == b'CMP0' else d[x:])
    elif m == b'TX\0\0':
        try: out[o] = pset.pixels(d[o:e])
        except ValueError: pass
    return out
def shrink(d, o, w):
    p = d.find(b'PSET')
    while p >= 0:
        s = pset.Set(d, p)
        for i, t in enumerate(s.tables()):
            if o in t: struct.pack_into('<H', d, s.frames[i][0][0], w)
        p = d.find(b'PSET', p + 4)
def script(name='ui.txt'):
    out = collections.OrderedDict(); f = None
    for l in open(os.path.join(R, 'script', name), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l[0] == '#': continue
        if l[0] == '[': f = int(l[1:5], 16); continue
        a, t = l.split('|', 1); out.setdefault(f, []).append((int(a, 16), t))
    return out
def look(px):
    """(ink colour, outline colour or 0)"""
    n = px[px > 0]; c = collections.Counter(n.tolist()); p = np.pad(px, 1); near = (p[:-2, 1:-1] == 0) | (p[2:, 1:-1] == 0) | (p[1:-1, :-2] == 0) | (p[1:-1, 2:] == 0)
    e = collections.Counter(px[(px > 0) & near].tolist()); k, v = e.most_common(1)[0]; tot = sum(e.values()); hi = max(i for i in c if c[i] >= max(2, len(n) // 100)); top = [i for i in c if i > hi * .7]
    return hi, (k if v > .55 * tot and k < hi * .5 else 0)
def mask(lines, W, H, size, step, x0, x1, left, top=None):
    """white letters on black, lines of one size; too wide lines are squeezed to 78 % at most"""
    f = font(size); m = Image.new('L', (W, H)); bad = []; w = x1 - x0; asc = -f.getbbox('H', anchor='ls')[1]; hh = sum(step if l else step * .5 for l in lines) - step + asc; y = (H - hh) / 2 + asc if top is None else top + asc
    for l in lines:
        if not l: y += step * .5; continue
        L = f.getlength(l); i = Image.new('L', (int(L) + 3, H + 40)); ImageDraw.Draw(i).text((1, H), l, font=f, fill=255, anchor='ls')
        if L > w: bad.append(L / w); i = i.resize((max(1, w), i.height), Image.LANCZOS)
        m.paste(255, (x0 if left else x0 + max(0, (w - i.width) // 2), round(y) - H), i); y += step
    return m, bad
def label(px, text, size=None):
    """px = the Japanese picture (4 bit) -> the English one, list of problems.  "@x,y,w,h:text@..." = only these boxes are cleared and written (+ before the text = centred)"""
    c = collections.Counter(px.ravel().tolist()); bg = c.most_common(1)[0][0]
    if text[:1] == '@':
        o = px.copy(); bad = []; ink = look(px)
        for part in text[1:].split('@'):
            a, t = part.split(':', 1); x, y, w, h = map(int, a.split(',')); w = min(w, px.shape[1] - x); h = min(h, px.shape[0] - y); r = px[y:y + h, x:x + w]; b = 0 if (r == 0).mean() > .1 else collections.Counter(r.ravel().tolist()).most_common(1)[0][0]; o[y:y + h, x:x + w] = b
            if t: v, z = _label(r if b == 0 else r, t if t[0] == '+' else '<' + t, size, ink, True); o[y:y + h, x:x + w] = np.where(v > 0, np.maximum(v, b) if b else v, b); bad += z
        return o, bad
    if bg and c[bg] > px.size * .4 and c[0] < px.size * .1: v, z = _label(np.where(px == bg, 0, px), text, size); return np.where(v <= bg, bg, v).astype(px.dtype), z
    return _label(px, text, size)
def _label(px, text, size=None, ink_=None, box=False):
    H, W = px.shape; ink, edge = ink_ or look(px); left = text[:1] == '<'; text = text.lstrip('<+'); lines = text.split('/') if H > 45 else [text]; g = 1 if edge else 0
    xs = np.nonzero(px)[1]; l, r = (0, W) if box else (xs.min(), xs.max() + 1); out = []
    x0, x1 = (l, W - 1) if left else (1 + g, W - 1 - g)
    if not left and abs((l + r) - W) > 8:                       # not centred in its picture: keep its middle if it fits
        c = (l + r) / 2; h = min(c - g, W - c - g); x0, x1 = int(c - h), int(c + h)
        if font(12).getlength(text) > x1 - x0: x0, x1 = 1 + g, W - 1 - g
    n = sum(1 if t else .5 for t in lines); top = size or (18 if H > 45 else min(21, int(H * .84)))
    for s in range(top, 10, -1):
        step = min((H - 2 * g - 2) / n, s * 1.35)
        if max(font(s).getlength(t) for t in lines) <= (x1 - x0) * (1.12 if s <= 14 else 1.0) and step >= s * .98: break
    m, bad = mask(lines, W, H, s, step, x0, x1, left); out += ['squeezed to %.0f%%: %s' % (100 / b, text) for b in bad if b > 1.2]
    a = np.asarray(m).astype(float) / 255; a = np.minimum(1, a * 1.15); lo = edge
    v = np.round(lo + (ink - lo) * a); v[a < (.04 if edge else .14)] = 0
    if edge:
        d = np.asarray(m.filter(ImageFilter.MaxFilter(3 if H < 40 else 5))).astype(int); v = np.where((v == 0) & (d > 70), edge, v)
    else: v = np.where((a >= .14) & (v < 1), 1, v)
    return v.astype(px.dtype), out
def card(px, words):
    """a save card: three headings over an emblem; the Japanese is replaced by the nearest emblem colour. words = difficulty / turn / play time"""
    o = px.copy(); H, W = px.shape; two = [k for k, _ in collections.Counter(px[px <= 5].ravel().tolist()).most_common(2)]
    for x0, y0, x1, y1 in ((8, 12, 58, 35), (8, 60, 74, 81), (54, 80, 106, 100), (8, 109, 90, 131)):
        r = o[y0:y1, x0:x1]; b = np.zeros(r.shape, bool); bad = np.argwhere(r > 5)
        for y, x in bad: b[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = True
        b |= ~np.isin(r, two)
        while b.any():
            n = b.copy()
            for y, x in zip(*np.nonzero(b)):
                c = [o[y0 + y + j, x0 + x + i] for j in (-1, 0, 1) for i in (-1, 0, 1) if (i or j) and (not (0 <= y + j < b.shape[0] and 0 <= x + i < b.shape[1]) or not b[y + j, x + i])]
                if len(c) > 2: r[y, x] = collections.Counter([int(k) for k in c if k in two] or two[:1]).most_common(1)[0][0]; n[y, x] = False
            if (n == b).all(): break
            b = n
    I = Image.new('L', (W, H)); g = ImageDraw.Draw(I)
    for y, s in zip((29, 77, 126), words.split('/')): g.text((11, y), s, font=font(17), fill=255, anchor='ls')
    a = np.asarray(I).astype(float) / 255; return np.round(o * (1 - a) + 15 * a).astype(px.dtype)
def files(raw, name='ui.txt'):
    out = {}; warn = []
    for f, jobs in script(name).items():
        d = bytearray(raw(f)); P = pics(d); new = {}
        for o, t in jobs:
            if o not in P: warn.append('%04x:%x not a picture' % (f, o)); continue
            if t[0] == '=':                                    # =file:offset = the same words as in that picture, in this picture's shades
                n, k = t[1:].split(':'); q = pics(raw(int(n, 16)))[int(k, 16)][1]; A, B = sorted(set(q.ravel().tolist())), sorted(set(P[o][1].ravel().tolist())); assert q.shape == P[o][1].shape and len(A) == len(B)
                new[o] = np.array([B[A.index(v)] if v in A else 0 for v in range(256)], np.uint8)[q].astype(P[o][1].dtype); continue
            if t[0] == '%': new[o] = card(P[o][1], t[1:]); continue
            if t[0] == '~':                                    # word of a joined name: written at the left, its frame shrunk to the word
                h = P[o][1].shape[0]; W = min(250, int(font(19).getlength(t[1:])) + 7); q = np.zeros((h, W), P[o][1].dtype); k = min(h, P[o][1].shape[0]); w0 = P[o][1].shape[1]; q[:, :min(W, w0)] = P[o][1][:, :min(W, w0)]
                new[o], w = _label(q, '<' + t[1:], 19, look(P[o][1]), True); shrink(d, o, W); w = w + (['wider than 250'] if W == 250 else [])
            else: new[o], w = label(P[o][1], t); warn += ['%04x:%x %s' % (f, o, x) for x in w]
        out[f] = psetw.replace_pics(bytes(d), new)
    return out, warn
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); F, W = files(raw, *sys.argv[1:2]); print(len(F), 'files'); [print(x) for x in W]
    for f, d in F.items():
        A, B = pics(raw(f)), pics(d); x = y = rh = 0; put = []
        for (o, a), (q, b) in zip(A.items(), B.items()):
            if a[1].shape != b[1].shape or (a[1] != b[1]).any():
                h, w = a[1].shape; tall = h > 45
                if x + w * 2 + 8 > 1400: x = 0; y += rh + 4; rh = 0
                put.append((x, y, a[1])); put.append((x + w + 3, y, b[1])); x += w * 2 + 14; rh = max(rh, h)
        im = Image.new('RGB', (1400, y + rh + 2), (60, 0, 60))
        for x, y, p in put: im.paste(Image.fromarray((p * 17).astype(np.uint8)).convert('RGB'), (x, y))
        im.save(os.path.join(R, 'work', 's', 'ui_%04x.png' % f)); print('%04x' % f, len(put) // 2, im.size)
