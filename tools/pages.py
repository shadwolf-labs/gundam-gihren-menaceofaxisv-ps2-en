"""The scrolling endings (2943-294d, script/endings.txt), the staff roll (2a16-2a20, script/credits.txt) and the chapter cards (2a21-2a32, script/chapters.txt).
files(raw) -> ({number: bytes}, warnings).  NOTES.md "Tile maps"."""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import maps, ui
S = os.path.join(R, 'script'); B = 0xff000; DROP = {}
def wrap(t, f, w):
    L = ['']
    for x in t.split(' '):
        if L[-1] and f.getlength(L[-1] + ' ' + x) > w: L.append(x)
        else: L[-1] = (L[-1] + ' ' + x).strip()
    return L
def shades(d):
    """256 brightnesses -> colour number of this file's palette"""
    p = [o for o, k in maps.leaves(d) if k == b'PL\0\0'][0]; c = [sum((v >> s & 31) for s in (0, 5, 10)) / 93 for v in struct.unpack_from('<16H', d, p + 12)]; m = max(c)
    return np.array([min(range(16), key=lambda i: (abs(c[i] / m - v / 255), i)) for v in range(256)], np.uint8)
def rows(c):
    """tops of the Japanese paragraphs"""
    r = (c > 0).sum(1) > 2; o = []; y = 0; prev = None
    while y < len(r):
        if r[y]:
            e = y
            while e + 1 < len(r) and r[e + 1:e + 4].any(): e += 1
            if e - y > 4:
                if prev is None or y - prev > 34: o.append(y)
                prev = y + (26 if e - y > 29 else 0)
            y = e
        y += 1
    return o
def ending(d, k, pg, exe, i, text, warn, name):
    t = struct.unpack_from('<3H', exe, 0x27abb8 + 6 * i - B); x = struct.unpack_from('<h', exe, 0x2de5f0 + 2 * i - B)[0]; H, W = pg[0][2].shape; h2 = pg[2][2].shape[0]
    c = np.zeros((t[2] + 2 + h2, W), np.uint8)
    for a in range(3): s = c[t[a] + a:t[a] + a + pg[a][2].shape[0]]; np.maximum(s, pg[a][2], out=s)
    Y = rows(c); w = min(W, 640 - 2 * x) - 6
    if len(Y) != len(text): warn.append('%s: %d paragraphs, %d in Japanese' % (name, len(text), len(Y))); return {}
    end = t[2] + h2
    best = None
    for s in (22, 21, 20, 19):
        for cut in (0, 20, 40, 60, 80):
            for up in (0, -4, 4, -8, 8, -12, 12):
                r = lay(d, pg, t, x, W, end, h2, Y, text, s, w - cut, up)
                if r is None: continue
                out, drop, wide = r; e, bad = maps.put(d, out)
                if not bad and not wide: DROP[name] = (s, drop, cut, up); return out
                best = best or (bad, wide)
    warn.append('%s: does not fit %s' % (name, best)); return {}
def lay(d, pg, t, x, W, end, h2, Y, text, s, w, up):
    """one try: letter size s, line width w, everything `up` rows lower -> (pages, how late a paragraph is, too wide) or None"""
    f = ui.font(s); p = s + 4; P = []; y = 0; drop = 0
    for n, (q, u) in enumerate(zip(Y, text)):
        L = ['- %s -' % u] if n == 0 else wrap(u, f, w); y = max(q + up, y, 0); drop = max(drop, y - q); P.append((y, L, n == 0)); y += p * len(L) + (9 if n else 20)
    if y - 9 > end + 1 or drop > 30: return None
    im = Image.new('L', (W, end)); g = ImageDraw.Draw(im); wide = []
    for y, L, head in P:
        for n, l in enumerate(L):
            if f.getlength(l) > (W if head else w + 4): wide.append(l)
            g.text(((320 - x) if head else 2, y + s - 3 + p * n), l, font=f, fill=255, anchor='ms' if head else 'ls')
    c = shades(d)[np.array(im)]; out = {}
    for a in range(3):
        h = pg[a][2].shape[0]; q = np.zeros((h, W), np.uint8); e = t[a + 1] if a < 2 else end; q[:e - t[a]] = c[t[a]:e]; out[pg[a][0]] = q      # the rows two pages share are drawn on the lower page only
    return out, drop, wide
def endings(raw, warn):
    exe = open(os.path.join(R, 'work/disc/SLPS_259.14'), 'rb').read(); T = {}; out = {}; i = 0
    for l in open(os.path.join(S, 'endings.txt'), encoding='utf-8'):
        if l[0] != '#' and '=' in l: a, b = l.rstrip('\n').split('=', 1); T[a] = b.split('|')
    for n in range(0x2943, 0x294e):
        d = raw(n); P = maps.pages(d); new = {}
        for k in range(0, len(P), 3): new.update(ending(d, k, P[k:k + 3], exe, i, T['%04x.%d' % (n, k // 3)], warn, '%04x.%d' % (n, k // 3))); i += 1
        out[n], b = maps.put(d, new); warn += ['%04x %s' % (n, x) for x in b]
    return out
def lines(c):
    """rows of text -> [(top, height)]"""
    r = (c > 4).sum(1) > 1; L = []; y = 0
    while y < len(r):
        if r[y]:
            e = y
            while e + 1 < len(r) and r[e + 1:e + 4].any(): e += 1
            L.append((y, e - y + 1)); y = e
        y += 1
    return L
def roll(raw, warn):
    """44 pages of 384 rows, one under the other without a gap"""
    N = range(0x2a16, 0x2a21); D = {n: raw(n) for n in N}; P = [(n, *p) for n in N for p in maps.pages(D[n])]; c = np.concatenate([p[3] for p in P]); L = lines(c)
    T = [l.rstrip('\n') for l in open(os.path.join(S, 'credits.txt'), encoding='utf-8') if l[0] != '#']
    if len(T) != len(L): warn.append('staff roll: %d lines, %d in Japanese' % (len(T), len(L))); return {}
    im = Image.new('L', c.shape[::-1]); g = ImageDraw.Draw(im); f = ui.font(22)
    for (y, h), t in zip(L, T):
        b = y + 17
        if t[0:1] == '=': g.text((224, b), t[1:], font=f, fill=255, anchor='ms'); continue
        for x, w, s in zip((2, 312), (300, 198), t.split('|')):
            q = f; k = 22
            while q.getlength(s) > w and k > 17: k -= 1; q = ui.font(k)
            if q.getlength(s) > w: warn.append('staff roll: too wide: ' + s)
            g.text((x, b), s, font=q, fill=255, anchor='ls')
    a = np.array(im); y = 0; new = {n: {} for n in N}
    for n, m, x, px in P: new[n][m] = shades(D[n])[a[y:y + len(px)]]; y += len(px)
    out = {}
    for n in N:
        e = D[n]; q = new[n]
        if maps.put(e, q)[1] and len(q) == 4 and max(p.size for p in q.values()) == min(p.size for p in q.values()): e = D[N[0]]; q = dict(zip([m for m, x in maps.pairs(e)], q.values()))      # 2a1d has room for 8 tiles a page: give it the full 12 the other files have
        out[n], bad = maps.put(e, q); warn += ['%04x %s' % (n, x) for x in bad]
    return out
def chapters(raw, warn):
    out = {}; F = lambda s: ImageFont.truetype(os.path.join(R, 'tools/fonts/DejaVuSerif-Bold.ttf'), s)
    for l in open(os.path.join(S, 'chapters.txt'), encoding='utf-8'):
        if l[0] == '#': continue
        n, t = l.rstrip('\n').split('='); n = int(n, 16); d = raw(n); (m, x, px), = maps.pages(d); bg = np.bincount(px.ravel()).argmax(); H, W = px.shape; o = [i for i, r in enumerate((px != bg).any(1)) if r]; mid = (o[0] + o[-1]) // 2
        top, big, low = t.split('|'); R3 = [(top, 23, -56), (big, 46, 0), (low, 25, 53)] if top else [(big, 46, -27), (low, 25, 26)]; mask = Image.new('L', (W, H)); sh = Image.new('L', (W, H)); tone = np.zeros((H, W), np.float32)
        for s, z, dy in R3:
            f = F(z)
            while f.getlength(s) > 560: z -= 1; f = F(z)
            c = mid + dy; box = f.getbbox('AHg', anchor='ls'); by = c + round(z * .36); w = f.getlength(s)
            if z > 30: q = Image.new('L', (W, H)); ImageDraw.Draw(q).text((W // 2, by), s, font=f, fill=255, anchor='ms'); mask.paste(255, mask=q)
            else: ImageDraw.Draw(mask).text((W // 2, by), s, font=f, fill=255, anchor='ms')
            ImageDraw.Draw(sh).text((W // 2 + 3, by + 3), s, font=f, fill=255, anchor='ms')
            for y in range(max(0, c - z), min(H, c + z)): tone[y] = 255 - 95 * min(1, max(0, (y - (by - z * .73)) / (z * .73)))
        p = [q for q, k in maps.leaves(d) if k == b'PL\0\0'][0]; col = np.array([(v & 31) for v in struct.unpack_from('<16H', d, p + 12)]); col = col * 255 / col.max(); base = col[bg]
        a = np.array(mask) / 255.; s = np.array(sh) / 255.; z = base + (62 - base) * s; z = z + (tone - z) * a; z[(a == 0) & (s == 0)] = base
        near = np.array([np.argmin(np.abs(col - v)) for v in range(256)], np.uint8); near[int(base)] = bg; q = near[np.clip(z, 0, 255).astype(int)]; q[(a == 0) & (s == 0)] = bg
        out[n], bad = maps.put(d, {m: q}); warn += ['%04x %s' % (n, i) for i in bad]
    return out
def files(raw):
    warn = []; return {**endings(raw, warn), **roll(raw, warn), **chapters(raw, warn)}, warn
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); o, w = files(raw); print('\n'.join(w)); print(DROP)
    exe = open(os.path.join(R, 'work/disc/SLPS_259.14'), 'rb').read(); A = []; i = 0
    for n in range(0x2943, 0x294e):
        P = maps.pages(o[n]); p = [q for q, k in maps.leaves(o[n]) if k == b'PL\0\0'][0]; c = np.array([(v & 31) * 8 for v in struct.unpack_from('<16H', o[n], p + 12)], np.uint8)
        for k in range(0, len(P), 3):
            t = struct.unpack_from('<3H', exe, 0x27abb8 + 6 * i - B); z = np.zeros((t[2] + P[k + 2][2].shape[0], P[k][2].shape[1]), np.uint8); i += 1
            for a in range(3): s = z[t[a]:t[a] + P[k + a][2].shape[0]]; np.maximum(s, c[P[k + a][2]], out=s)
            A.append(('%04x.%d' % (n, k // 3), Image.fromarray(z)))
    for q in range(0, 43, 11):
        X = [0] * 4; O = []
        for t, m in A[q:q + 11]: j = X.index(min(X)); O.append((j * 516, X[j], t, m)); X[j] += m.height + 16
        J = Image.new('L', (2064, max(X)), 90); g = ImageDraw.Draw(J)
        for x, y, t, m in O: g.text((x, y), t, fill=255); J.paste(m, (x, y + 12))
        J.save(os.path.join(R, 'work/s/pend%d.png' % (q // 11)))
