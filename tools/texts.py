"""Loose text pictures (database pages: voice actor, series, article, model number; 22-pixel rows) -> English in pictures of the same size.
files(raw) -> ({file: {offset: picture}}, remarks)"""
import collections, os, sys
import numpy as np
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools')]
import dialog, script
SIZES = ((20, 22), (19, 21), (18, 20), (17, 19), (16, 18))
def row(t, w, h, ink=15):
    for s in (20, 19, 18, 17, 16):
        f = dialog.font(s); L = f.getlength(t)
        if L <= w: break
    I = Image.new('L', (max(w, int(L) + 2), h)); ImageDraw.Draw(I).text((0, 17), t, font=f, fill=255, anchor='ls'); q = min(1, w / L) if L else 1
    if q < 1: I = I.crop((0, 0, int(L) + 1, h)).resize((w, h), Image.LANCZOS)
    return ((np.asarray(I)[:, :w].astype(int) * ink + 127) // 255).astype(np.uint8), q
def block(t, w, h):
    for s, st in SIZES:
        f = dialog.font(s); ls = dialog.wrap(t, w - 1, f)
        if len(ls) * st <= h + st - 17: break
    I = Image.new('L', (w, h)); D = ImageDraw.Draw(I)
    for i, l in enumerate(ls): D.text((0, 17 + i * st), l, font=f, fill=255, anchor='ls')
    return ((np.asarray(I).astype(int) * 15 + 127) // 255).astype(np.uint8), len(ls) * st - (st - 17) <= h, s
def files(only=None):
    E = script.english(); out = collections.defaultdict(dict); warn = []
    for f, o, w, h, k, ja in script.japanese():
        if k != 'text' or only and f not in only: continue
        t = E.get(script.key(ja))
        if t is None: warn.append('%04x:%x no English' % (f, o)); continue
        if h == 22:
            out[f][o], q = row(t, w, h)
            if q < .75: warn.append('%04x:%x %d%% %s' % (f, o, q * 100, t))
        else:
            out[f][o], ok, s = block(t, w, h)
            if not ok or s < 18: warn.append('%04x:%x size %d %s' % (f, o, s, 'ok' if ok else 'TOO LONG'))
    return out, warn
if __name__ == '__main__': F, W = files(); print(len(F), len(W)); [print(x) for x in W]
