"""MESSAGE boxes (26f7-27ff): script/boxes.txt (file | heading | text) drawn into the original frames.  Alone: check + previews work/s/boxes_N.png"""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import ui, psetw
def wrap(t, f, w):
    out = []
    for p in t.split('\n'):
        ind = '- ' if p[:2] == '- ' else ''; l = ''
        for x in p.split(' '):
            q = l + ' ' + x if l else x
            if l and f.getlength(q) > w: out.append(l); l = ('\u2002' if ind else '') + x
            else: l = q
        out.append(l)
    return out
def draw(px, y0, y1, x0, x1, items, bg):
    """items [(x, baseline, text, font)] in white (15) over the plain colour bg (number or one per row)"""
    h, w = px.shape; m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)
    for x, y, t, f in items: d.text((x, y), t, font=f, fill=255, anchor='ls')
    a = np.minimum(1, np.asarray(m).astype(float) / 255 * 1.1); b = np.zeros((h, 1)) + 1; b[:] = np.asarray(bg, float).reshape(-1, 1); v = np.round(b + (15 - b) * a); px[y0:y1, x0:x1] = v[y0:y1, x0:x1]
def box(px, head, text, warn):
    px = px.copy(); H, W = px.shape; mid = 14; col = px[:, W - 20]; r = [y for y in range(38, H) if (px[y, 22:26] == 1).all()]; y0, y1 = r[0], r[-1] + 1; big = W == 469
    x0 = next(x for x in range(W) if px[y0 + 4, x] == 1); x1 = next(x for x in range(W - 1, 0, -1) if px[y0 + 4, x] == 1) + 1
    if head:
        f = ui.font(23); s = 23
        while f.getlength(head) > W - 60: s -= 1; f = ui.font(s)
        draw(px, 8, 37, 30, W - 30, [((W - f.getlength(head)) / 2, 31, head, f)], px[:, 28])
    if text == '@':                                             # Sell Resources: the game writes the amount after "(+"
        t = 'Sell surplus resources. The price depends on the current rate, which changes as resources are sold, turns go by and weapons are built.'; f = ui.font(19); L = wrap(t, f, W - 60); z = px.copy(); draw(px, y0, y1, x0, x1, [(30, 68 + 23 * i, l, f) for i, l in enumerate(L)] + [(30, 219, '- Funds up', f), (30, 244, '- Res. down', f), (30, 194, '<Effects>', f)], 1)
        px[201:226, 146:320] = z[201:226, 146:320]; px[228:250, 146:320] = z[228:250, 146:320]; return px
    ink = np.argwhere(px[y0:y1, x0:x1] > 8); left = x0 + ink[:, 1].min(); left = x0 + 20 if big else min(left, 24); top = y0 + 8 if big else y0 + ink[:, 0].min(); room = y1 - top - 6; s = 20 if big else 21; w = x1 - left - (18 if big else 6)
    while True:
        f = ui.font(s); L = wrap(text, f, w); st = [s * 1.22 if l else s * .62 for l in L]
        if sum(st) <= room + 4 and max(f.getlength(l) for l in L) <= w and (big or len(L) == text.count('\n') + 1): break
        s -= 1
        if s < 13: warn.append('too long: ' + text[:40]); break
    if s < 17: warn.append('size %d: %s' % (s, text[:50]))
    it = []; y = top + s * .84 + (0 if big else max(0, (room - sum(st)) / 2 * .6))
    for l, q in zip(L, st):
        if l: it.append((left, round(y), l, f))
        y += q
    draw(px, y0, y1, x0, x1, it, 1); return px
def files(raw):
    out = {}; warn = []
    for l in open(os.path.join(R, 'script', 'boxes.txt'), encoding='utf-8'):
        if l[0] == '#' or '|' not in l: continue
        n, h, t = l.rstrip('\n').split('|', 2); n = int(n, 16); d = raw(n); P = ui.pics(d); o = next(iter(P)); w = []; out[n] = psetw.replace_pics(d, {o: box(P[o][1], h, t.replace('\\n', '\n'), w)}); warn += ['%04x %s' % (n, x) for x in w]
    return out, warn
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); F, W = files(raw); print(len(F), 'boxes'); print('\n'.join(W))
    I = []
    for n, d in F.items():
        px = next(iter(ui.pics(d).values()))[1]; i = Image.fromarray((px * 17).astype(np.uint8)); I.append((n, i))
    for k in range(0, len(I), 40):
        c = [0] * 4; J = Image.new('L', (4 * 475, 3400))
        for n, i in I[k:k + 40]: q = c.index(min(c)); J.paste(i, (q * 475, c[q])); ImageDraw.Draw(J).text((q * 475 + 2, c[q]), '%04x' % n, fill=255, font_size=14); c[q] += i.height + 3
        J.crop((0, 0, 1900, max(c))).save(os.path.join(R, 'work', 's', 'boxes_%d.png' % (k // 40)))
