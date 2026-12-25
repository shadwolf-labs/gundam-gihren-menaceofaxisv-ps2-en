"""Title screen (file 09ea): logo(file bytes) -> bytes, the English logo of tools/logo.py; and "Translation by shadwolf-labs" drawn into the background picture, level with the copyright line. credit(file bytes) -> bytes"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import maps, pset, ui
TEXT, X, Y, SIZE = 'Translation by shadwolf-labs', 40, 427, 17
def logo(d):
    import logo as L
    m, t, px = maps.pages(d)[3]; P = [o for o, k in maps.leaves(d) if k == b'PL\0\0'][3]; pal = pset.colours(d[P:])[:, :3].astype(float); im = pal[px]; new = L.draw(im); ch = np.abs(new - im).max(2) > 3
    n = new[ch] + (np.random.default_rng(3).random((ch.sum(), 1)) - .5) * 5; out = px.copy(); out[ch] = np.concatenate([((b[:, None] - pal[None]) ** 2).sum(2).argmin(1) for b in np.array_split(n, 40)])
    r, w = maps.put(d, {m: out}); assert not w and len(r) == len(d), w; return r
def credit(d):
    m, t, px = maps.pages(d)[3]; P = [o for o, k in maps.leaves(d) if k == b'PL\0\0'][3]; pal = pset.colours(d[P:])[:, :3].astype(float); assert px.shape == (448, 640)
    M = Image.new('L', (640, 448)); ImageDraw.Draw(M).text((X, Y), TEXT, font=ui.font(SIZE), fill=255, anchor='ls'); a = np.asarray(M).astype(float)[:, :, None] / 255
    S = np.asarray(M.filter(ImageFilter.MaxFilter(3))).astype(float)[:, :, None] / 255; im = pal[px]; new = im * (1 - S) + 8 * S; new = new * (1 - a) + pal[pal.sum(1).argmax()] * a
    ch = S[:, :, 0] > 0; out = px.copy(); out[ch] = ((new[ch][:, None] - pal[None]) ** 2).sum(2).argmin(1); r, w = maps.put(d, {m: out}); assert not w and len(r) == len(d), w; return r
if __name__ == '__main__':
    import os
    R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = open(os.path.join(R, 'work', 'raw', '09ea.bin'), 'rb').read(); d = credit(logo(d)); G = maps.pages(d); print([g[2].shape for g in G]); L = [o for o, k in maps.leaves(d) if k == b'PL\0\0']
    Image.fromarray(pset.colours(d[L[3]:])[:, :3].astype(np.uint8)[G[3][2]]).save(os.path.join(R, 'work', 's', 'title_en.png'))
