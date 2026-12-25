"""Drawn names: database headings (right, white with shadow), yellow labels, area names, plan titles.
files(raw, only=None) -> {file: {offset: picture}};  run alone = preview sheets work/s/drawn_N.png"""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools')]
import names, ui
SS = 4
def line(text, size, room, least=.72):
    """text -> (mask 0..1 as a float array, one row = one pixel, baseline row, squeeze).  "Name [note]": note smaller"""
    m = re.fullmatch(r'(.*?) (\[.*\])', text); parts = [(m[1] + ' ', size), (m[2], round(size * .66))] if m else [(text, size)]
    while True:
        F = [(t, ui.font(s * SS)) for t, s in parts]; L = sum(f.getlength(t) for t, f in F) / SS
        if L <= room or parts[0][1] <= size * .8: break
        parts = [(t, s - 1) for t, s in parts]
    asc = size + 4; I = Image.new('L', (int(L * SS) + 2 * SS, (asc + size // 2) * SS)); D = ImageDraw.Draw(I); x = 0
    for t, f in F: D.text((x, asc * SS), t, font=f, fill=255, anchor='ls'); x += f.getlength(t)
    w = min(room, int(L) + 1); q = min(1, room / L); return np.asarray(I.resize((w, I.height // SS), Image.LANCZOS)).astype(float) / 255, asc, q
def place(shape, a, asc, x, base):
    """mask onto an empty picture"""
    H, W = shape; o = np.zeros((H + 200, W + 200)); y = 100 + base - asc; o[y:y + a.shape[0], 100 + x:100 + x + a.shape[1]] = a; return o[100:100 + H, 100:100 + W]
def shaded(m, ink, shadow, d=(3, 3)):
    """ink with a dark shadow down right"""
    s = np.zeros_like(m)
    for k in range(1, d[0] + 1): j = k * d[1] // d[0]; s[j:, k:] = np.maximum(s[j:, k:], m[:m.shape[0] - j, :m.shape[1] - k])
    out = np.where(s > .5, shadow, 0).astype(float); out = np.where(m > .12, np.maximum(np.round(shadow + (ink - shadow) * np.minimum(1, m * 1.1)), shadow), out); return out.astype(np.uint8)
def plain(m, ink):
    v = np.round(ink * np.minimum(1, m * 1.1)); v[m < .1] = 0; return v.astype(np.uint8)
def heading(shape, t): a, s, q = line(t, 36, 470); return shaded(place(shape, a, s, 492 - a.shape[1], 34), 13, 1), q
def person(shape, t, ink): a, s, q = line(t, 26, shape[1] - 12); return plain(place(shape, a, s, 7, 25), ink), q
def area(shape, t): a, s, q = line(t, 34, shape[1] - 26); return shaded(place(shape, a, s, 20, 33), 15, 1), q
def title(shape, t): a, s, q = line(t, 34, shape[1] - 20); return shaded(place(shape, a, s, 12, 34), 14, 1), q
def files(raw, only=None):
    N, bad = names.load(); out = {}; warn = list(bad)
    for f, t in N.items():
        if not t: continue
        for n, kind in ((f, 'area' if f >= 0xd4c else 'heading'),) + (((f - 0x361, 'label'),) if f < 0xd4b else ()):
            if only and n not in only: continue
            P = ui.pics(raw(n))
            c = [(o, p) for o, (b, p) in P.items() if b == 4 and (p.shape == (44, 511) if kind == 'heading' else p.shape == (44, 380) if kind == 'area' else p.shape in ((32, 224), (35, 214)))]
            if len(c) != 1: warn.append('%04x: %d %s pictures' % (n, len(c), kind)); continue
            o, p = c[0]; v, q = heading(p.shape, t) if kind == 'heading' else area(p.shape, t) if kind == 'area' else person(p.shape, t, int(p.max()))
            if q < .72: warn.append('%04x %s squeezed to %d%%: %s' % (n, kind, q * 100, t))
            out[n] = {o: v}
    return out, warn
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); F, W = files(raw); print(len(F), 'files'); [print(x) for x in W]
    for k, (a, b, cw, ch, cols) in enumerate(((0x9f4, 0xd4b, 512, 45, 3), (0x693, 0x9ea, 226, 36, 6), (0xd4c, 0xd9a, 382, 45, 4))):
        L = [next(iter(F[n].values())) for n in sorted(F) if a <= n < b]; 
        for s in range(0, len(L), 200):
            S = L[s:s + 200]; I = Image.new('L', (cw * cols, ch * -(-len(S) // cols)), 40)
            for i, p in enumerate(S): I.paste(Image.fromarray((p * 17).astype(np.uint8)), (i % cols * cw, i // cols * ch))
            I.save(os.path.join(R, 'work', 's', 'drawn_%d_%d.png' % (k, s // 200)))
