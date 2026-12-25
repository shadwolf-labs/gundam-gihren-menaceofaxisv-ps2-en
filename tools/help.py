"""Help pages 26e6-26f5 (script/help.txt) and the campaign cards 0d9b-0da9 (script/cards.txt): 256-colour pictures, each with its own palette, which stays as it is.
files(raw) -> ({number: bytes}, warnings)"""
import os, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import maps, pset, ui
SERIF = lambda s: ImageFont.truetype(os.path.join(R, 'tools/fonts/DejaVuSerif-Bold.ttf'), s)
def page(d, k):
    """-> (offset of the picture, picture, palette RGB)"""
    L = list(maps.leaves(d)); T = [o for o, t in L if t == b'TX\0\0']; P = [o for o, t in L if t == b'PL\0\0']; s = struct.unpack_from('<I', d, T[k] + 4)[0]
    return T[k], pset.pixels(d[T[k]:T[k] + s])[1].copy(), pset.colours(d[P[k]:])[:, :3].astype(float)
def put(d, o, px):
    w = px.shape[1]; q = np.zeros((px.shape[0], (w + 1) // 2 * 2), np.uint8); q[:, :w] = px; b = q.tobytes(); d[o + 12:o + 12 + len(b)] = b
def shift(p, ref):
    """how far this plan list lies from the one of 26ea.1 (dx, dy): its lines are compared"""
    e = lambda q, x, y: np.stack([np.abs(np.diff(q.sum(2), axis=0))[y + 180:y + 325, x + 240:x + 325]]).ravel(); a = e(ref, 0, 0); r = lambda q: np.corrcoef(a, q)[0, 1]
    return max(((r(e(p.old, dx, dy)), dx, dy) for dx in range(-9, 10) for dy in range(-9, 10)))
class Page:
    def __init__(s, px, pal): s.dx = s.dy = 0; s.px = px; s.pal = pal; s.im = pal[px]; s.old = s.im.copy()
    def mix(s, mask, col):
        """colour over the picture where mask (0-255) is"""
        a = np.asarray(mask, float)[:, :, None] / 255; s.im = s.im * (1 - a) + np.asarray(col, float) * a
    def text(s, x, y, t, f, col, anchor='ls', squeeze=None):
        m = Image.new('L', s.px.shape[::-1]); g = ImageDraw.Draw(m)
        if squeeze and f.getlength(t) > squeeze:
            w = int(f.getlength(t)) + 2; z = Image.new('L', (w, 60)); ImageDraw.Draw(z).text((0, 40), t, font=f, fill=255, anchor='ls'); z = z.resize((int(squeeze), 60), Image.LANCZOS); x -= {'l': 0, 'm': squeeze / 2, 'r': squeeze}[anchor[0]]; m.paste(z, (int(x), int(y) - 40))
        else: g.text((x, y), t, font=f, fill=255, anchor=anchor)
        s.mix(m, col)
    def wipe(s, x0, y0, x1, y1):
        """a box filled from its left and right edge, row by row"""
        for y in range(y0, y1): a, b = s.im[y, x0 - 1].copy(), s.im[y, x1].copy(); t = np.linspace(0, 1, x1 - x0)[:, None]; s.im[y, x0:x1] = a * (1 - t) + b * t
    def label(s, x0, y0, x1, y1, t, size, col=None, anchor='l', room=None):
        x0 += s.dx; x1 += s.dx; y0 += s.dy; y1 += s.dy; c = s.old[y0:y1, x0:x1].reshape(-1, 3); c = c[np.argsort(c.sum(1))[-max(4, len(c) // 40):]].mean(0) if col is None else col; s.wipe(x0, y0, x1, y1); f = ui.font(size); b = (y0 + y1) / 2 + size * .33
        s.text(x0 if anchor == 'l' else x1 if anchor == 'r' else (x0 + x1) / 2, b, t, f, c, anchor + 's', room or x1 - x0)
    def done(s):
        ch = np.abs(s.im - s.old).max(2) > .5; out = s.px.copy(); v = s.im[ch]
        u, i = np.unique(np.round(v).astype(int), axis=0, return_inverse=True); n = np.empty(len(u), np.uint8)
        for k in range(0, len(u), 512): n[k:k + 512] = ((u[k:k + 512, None] - s.pal[None]) ** 2 * [.9, 1.4, .7]).sum(2).argmin(1)
        out[ch] = n[i.ravel()]; return out
TABS = ['Info', 'Military', 'Develop', 'Special', 'System', 'End']
def shot(p, kind, own):
    """the small game screens"""
    head = lambda t: p.label(38, 142, 275, 157, t, 13)
    if kind in ('main', 'modify'): head('Select a command [START: HELP]'); p.label(88, 331, 111, 344, 'Funds', 11, room=25); p.label(207, 331, 230, 344, 'Res.', 11)
    if kind == 'main':
        for i, t in enumerate(TABS): p.label(25, 163 + round(16.1 * i), 67 if i else 72, 176 + round(16.1 * i), t, 12, anchor='r')
    if kind == 'modify':
        for i, t in enumerate(['Units', 'Move', 'Launch', 'Descend', 'Build', 'Modify', 'Refill', 'Scrap']): p.label(25, 164 + round(16.05 * i), 72 if i == 5 else 67, 177 + round(16.05 * i), t, 12, anchor='r')
        p.label(106, 172, 170, 184, 'P-America', 11); p.label(88, 188, 130, 200, 'Income', 11); p.label(88, 202, 130, 214, 'Output', 11); p.label(88, 217, 121, 229, 'Units', 11)
    if kind in ('plan', 'plan2'):
        head2 = p.label(32, 139, 178, 151, 'Select a special plan', 12); p.label(83, 334, 105, 347, 'Funds', 11, room=25); p.label(207, 334, 230, 347, 'Res.', 11); p.label(90, 167, 153, 180, 'Special Plans', 12)
        for i, t in enumerate(TABS):
            a = i == 3; y = 166 + 16.7 * i; p.label(26 if a else 23, round(y - 6), 63 if a else 54, round(y + 6), t, 11, anchor='r')
        a, b = own; rows = [a, 'Speech', 'Extra Funds Collection', 'Extra Resources Collection', 'Sell Resources']
        if kind == 'plan2': rows = [a, b] + rows[1:]
        for i, t in enumerate(rows): y = 191.7 + 13.9 * i; p.label(85, round(y - 5), 250, round(y + 6), t, 11)
    if kind == 'xplan':        # 26e8.1: this one picture was made smaller than the others
        p.label(40, 142, 182, 157, 'Select a special plan', 13); p.label(89, 331, 111, 344, 'Funds', 11, room=25); p.label(208, 331, 230, 344, 'Res.', 11); p.label(95, 171, 158, 185, 'Special Plans', 12)
        for i, t in enumerate(TABS): y = 169 + 16.1 * i; p.label(26, round(y - 6), 70 if i == 3 else 66, round(y + 7), t, 12, anchor='r')
        for i, t in enumerate([own[0], 'Speech', 'Extra Funds Collection', 'Extra Resources Collection', 'Sell Resources']): y = 194.4 + 13.1 * i; p.label(90, round(y - 5), 250, round(y + 6), t, 11)
    if kind == 'devel':
        for i, t in enumerate(TABS): a = i == 2; y = 147 + 20.5 * i; p.label(26 if a else 23, round(y - 8), 71 if a else 61, round(y + 8), t, 14, anchor='r')
        for y, t in zip((158, 178, 199, 220), ('Fund Basic Research', 'Fund MS Research', 'Fund MA Research', 'New Weapons')): p.label(97, y - 8, 217, y + 8, t, 14, anchor='m')
        p.label(101, 248, 182, 265, 'R&D Ability', 14)
        for y, t in zip((278, 295, 313, 331), ('Basic', 'MS', 'MA', 'Enemy')): p.label(96, y - 7, 166, y + 7, t + ' Tech LV', 13)
    if kind == 'align':
        p.label(50, 157, 180, 174, 'Principality of Zeon', 14); p.label(225, 161, 286, 173, 'Side 3', 12, anchor='m')
        for x, w, y, t in [(33, 45, 188, 'Income'), (33, 45, 209, 'Output'), (33, 70, 231, 'Basic Tech LV'), (33, 70, 249, 'MS Tech LV'), (33, 70, 267, 'MA Tech LV'), (33, 70, 285, 'Enemy Tech LV'), (177, 84, 188, 'Special Areas'), (177, 84, 207, 'Held Areas'), (177, 60, 228, 'Units'),
                           (177, 40, 267, 'Vehicle'), (253, 40, 267, 'Air'), (177, 34, 285, 'Space'), (253, 34, 285, 'Ships')]: p.label(x, y - 7, x + w, y + 7, t, 12)
    if kind == 'force': p.label(146, 140, 208, 154, 'Gihren Zabi', 12, anchor='m'); p.label(238, 137, 330, 152, 'Select your army', 12, anchor='m'); p.wipe(104, 296, 246, 310)
    if kind == 'map': p.label(238, 307, 275, 318, own[0], 10)
def runs(t, f, w):
    """paragraph -> [(indent, line)]"""
    o = []
    for l in t.split('\\n'):
        ind = 0; head = ''
        if l[:2] == '- ' or l[1:3] == '. ': n = 2 if l[0] == '-' else 3; head = l[:n]; l = l[n:]; ind = 20
        q = ['']
        for x in l.split(' '):
            if q[-1] and f.getlength(q[-1] + ' ' + x) > w - ind: q.append(x)
            else: q[-1] = (q[-1] + ' ' + x).strip()
        for i, x in enumerate(q): o.append((head if i == 0 else '', ind, x))
    return o
def helps(raw, warn):
    T = {}; out = {}
    for l in open(os.path.join(R, 'script/help.txt'), encoding='utf-8'):
        if l[0] != '#': a, b = l.rstrip('\n').split('=', 1); T[a] = re.sub(r'(Side|Sides|Gryps|Tech|turn|New|Extra) (\d|Gundam|LV)', '\\1\u00a0\\2', b).split('|')
    for a, t in T.items():
        n, k = int(a[:4], 16), int(a[5]); d = out.setdefault(n, bytearray(raw(n))); o, px, pal = page(d, k); p = Page(px, pal); kind, *own = t[0].split(';'); text = t[2:] if t[2][0] != '=' else T[t[2][1:]][2:]
        bg = np.bincount(px[106:388, 342:638].ravel()).argmax(); c = pal[px[106:388, 342:630]].reshape(-1, 3); col = c[np.argsort(c.sum(1))[-600:]].mean(0); tt = pal[px[28:104, 18:420]]; m = np.abs(tt - pal[bg]).max(2); top = tt[m > m.max() * .75].mean(0)
        if kind[:4] == 'plan':
            _, q, c2 = page(raw(0x26ea), 1); r, p.dx, p.dy = shift(p, c2[q])
        shot(p, kind, own); p.im[104:389, 341:639] = pal[bg]; tb = pal[np.bincount(px[26:30, 16:420].ravel()).argmax()]; p.im[24:104, 16:424] = tb
        for x in range(424, 442): p.im[max(24, 24 + x - 425):104, x] = tb
        for s in range(54, 20, -1):
            if SERIF(s).getlength(t[1]) <= 392: break
        p.text(24, 82, t[1], SERIF(s), top)
        for s in (19, 18, 17, 16, 15):
            f = ui.font(s); L = [runs(x, f, 284) for x in text]; h = sum(map(len, L)) * (s + 3); gap = (276 - h) / max(1, len(L) - 1)
            if gap >= s * .55: break
        else: warn.append('%s: help text too long' % a)
        gap = min(gap, s); y = 108
        for q in L:
            for head, i, x in q:
                y += s + 3
                if head: p.text(346, y - 4, head, f, col)
                p.text(346 + i, y - 4, x, f, col)
            y += gap
        put(d, o, p.done())
    return {n: bytes(d) for n, d in out.items()}
def fill(im, hole):
    """holes filled from their surroundings"""
    im = im.copy(); h = hole.copy(); known = ~h; w = known.astype(float); v = im * w[:, :, None]
    def box(a, r):
        for ax in (0, 1):
            n = a.shape[ax]; c = np.cumsum(np.concatenate([np.zeros_like(a.take([0], ax)), a], ax), ax); i = np.arange(n); a = c.take(np.minimum(i + r + 1, n), ax) - c.take(np.maximum(i - r, 0), ax)
        return a
    for r in (2, 4, 8, 16, 32, 64):      # mean of the known points, wider where nothing is near
        W = box(w, r); q = h & (W > (.1 * (2 * r + 1) ** 2 if r < 64 else 0))
        if q.any(): im[q] = np.stack([box(v[:, :, k], r) for k in range(3)], 2)[q] / W[q][:, None]; h &= ~q
    assert not h.any()
    rng = np.random.default_rng(1); im[hole] += rng.normal(0, 3, (hole.sum(), 1)); return im
def cards(raw, warn):
    D = {}; T = {}; out = {}
    for l in open(os.path.join(R, 'script/cards.txt'), encoding='utf-8'):
        if l[0] != '#': a, b = l.rstrip('\n').split('=', 1); T[int(a, 16)] = b
    for n in T:
        o, px, pal = page(raw(n), 0); im = pal[px]; H, W = px.shape; e = (im.min(2) > im.max() * .45) & (im.max(2) - im.min(2) < 25); e[:66] = e[138:] = False
        m = Image.fromarray((e * 255).astype(np.uint8)); from PIL import ImageFilter; g = np.array(m.filter(ImageFilter.MaxFilter(9))) > 0; s = np.zeros_like(g); s[3:, 3:] = g[:-3, :-3]; D[n] = (o, px, pal, im, g | s, im[e].mean(0) if e.any() else [255] * 3)
    for n, (o, px, pal, im, hole, col) in D.items():
        base = im.copy(); left = hole.copy()
        for m, (_, _, _, im2, h2, _) in D.items():      # another card with the same picture shows what is behind the letters
            free = ~hole & ~h2; z = free[60:145]
            if m != n and np.abs(im[60:145][z] - im2[60:145][z]).mean() < 3: q = left & ~h2; base[q] = im2[q]; left &= ~q
        base = fill(base, left) if left.any() else base; p = Page(px, pal); p.im = base; t = T[n]
        for s in range(50, 20, -1):
            if SERIF(s).getlength(t) <= 520: break
        p.text(323, 121, t, SERIF(s), [0, 0, 0], 'ms'); p.text(321, 119, t, SERIF(s), [0, 0, 0], 'ms'); p.text(320, 118, t, SERIF(s), pal[px[66:138][im[66:138].min(2) > im.max() * .52]].max(0) if hole.any() else [230] * 3, 'ms')
        d = bytearray(raw(n)); put(d, o, p.done()); out[n] = bytes(d)
    return out
def files(raw):
    warn = []; return {**helps(raw, warn), **cards(raw, warn)}, warn
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); F, w = files(raw); print(w, len(F)); I = []
    for n, d in F.items():
        for k in range(sum(t == b'TX\0\0' for _, t in maps.leaves(d))): _, px, pal = page(d, k); I.append(('%04x.%d' % (n, k), Image.fromarray(np.clip(pal[px] * 1.8, 0, 255).astype(np.uint8))))
    def sheet(L, c, nm):
        W, H = L[0][1].size; J = Image.new('RGB', (c * (W + 4), -(-len(L) // c) * (H + 4)), (90, 0, 90)); g = ImageDraw.Draw(J)
        for i, (t, m) in enumerate(L): J.paste(m, (i % c * (W + 4), i // c * (H + 4))); g.text((i % c * (W + 4) + 2, i // c * (H + 4)), t, fill=(255, 255, 0))
        J.save(os.path.join(R, 'work/s', nm + '.png'))
    h = [x for x in I if x[0] >= '26']; c = [x for x in I if x[0] < '26']; sheet(c, 3, 'cardE'); sheet(h[:9], 3, 'helpE0'); sheet(h[9:18], 3, 'helpE1'); sheet(h[18:27], 3, 'helpE2'); sheet(h[27:], 3, 'helpE3')
