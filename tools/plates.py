"""Character plates (files 265c-26e4): the names painted under the portraits, from script/plates.txt.  files(raw) -> ({file: bytes}, problems); plates.py = sheets work/s/plates0/1.png"""
import numpy as np
from PIL import Image, ImageDraw
import pset, psetw, ui
BOX = {1: (156,), 2: (63, 241), 3: (10, 156, 301)}                 # left edge of the white frames, 137 wide, rows 203-233
def script():
    r = {}
    for l in open('script/plates.txt', encoding='utf-8'):
        if l.strip() and l[0] != '#':
            a, *t = l.rstrip('\n').split('|')
            for n in a.split(): assert int(n, 16) not in r, n; r[int(n, 16)] = t
    return r
def draw(px, pal, text):
    im = pal[px].astype(float); out = px.copy(); bad = []; near = lambda c: ((c[..., None, :] - pal[None, None].astype(float)) ** 2).sum(-1).argmin(-1)
    for x0, t in zip(BOX[len(text)], text):
        a, z = x0 + 3, x0 + 134; R = im[207:230, a:z]; bg = np.median(im[207:230, a:a + 2].reshape(-1, 3), 0); d = np.abs(R - bg).sum(2); ink = np.median(R[d > d.max() * .8], 0); W, H = z - a, 23
        for s in range(18, 12, -1):
            f = ui.font(s)
            if f.getlength(t) <= W - 4: break
        L = f.getlength(t); m = Image.new('L', (int(L) + 2, 60)); ImageDraw.Draw(m).text((1, 40), t, font=f, fill=255, anchor='ls')
        if L > W - 2: bad.append('%s %.0f%%' % (t, 100 * (W - 2) / L)); m = m.resize((W - 2, 60), Image.LANCZOS)
        M = Image.new('L', (W, H)); cap = -f.getbbox('H', anchor='ls')[1]; M.paste(m, ((W - m.width) // 2, (H + cap) // 2 - 40)); k = np.asarray(M).astype(float)[:, :, None] / 255
        for y in (*range(205, 207), *range(230, 232)): v = np.bincount(px[y, a - 1:z + 1]).argmax(); out[y, a - 1:z + 1] = v
        out[206:231, [a - 1, z]] = np.bincount(px[207:230, a]).argmax(); out[207:230, a:z] = near(bg * (1 - k) + ink * k)
    return out, bad
def files(raw):
    o, bad = {}, []
    for n, t in script().items():
        d = raw(n); s = pset.Set(d); p = s.tables()[0][0]; b, px = pset.pixels(d[p:]); q = d.find(b'PL\0\0', p + 12 + px.size); assert b == 8 and px.shape == (249, 450) and q > 0, n
        v, e = draw(px, pset.colours(d[q:])[:, :3], t); bad += ['plate %x: %s' % (n, x) for x in e]; o[n] = psetw.replace_pics(d, {p: v}); assert len(o[n]) == len(d), n
    return o, bad
if __name__ == '__main__':
    raw = lambda n: open('work/raw/%04x.bin' % n, 'rb').read(); F, bad = files(raw); print(len(F), bad); K = sorted(F)
    assert K == list(range(0x265c, 0x26e5)), set(range(0x265c, 0x26e5)) - set(K)
    for i in range(2):
        J = Image.new('RGB', (1820, 1890), (90, 0, 90)); g = ImageDraw.Draw(J)
        for k, n in enumerate(K[i::2]):
            x, y = k % 4 * 455, k // 4 * 105
            for h, d in enumerate((raw(n), F[n])): p = pset.Set(d).tables()[0][0]; px = pset.pixels(d[p:])[1]; q = d.find(b'PL\0\0', p + 12 + px.size); J.paste(Image.fromarray(pset.colours(d[q:])[:, :3][px[192:240]]), (x, y + 8 + h * 48))
            g.text((x, y - 2), '%x' % n, fill=(255, 255, 0), font_size=10)
        J.save('work/s/plates%d.png' % i)
