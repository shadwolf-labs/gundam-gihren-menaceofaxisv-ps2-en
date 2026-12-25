"""The title logo in English (user, 2026-12-25): the Japanese is painted out of the title picture and MOBILE SUIT GUNDAM / GIHREN'S AMBITION / THE MENACE OF AXIS V
drawn in its places, in the same gold metal, brown and grey.  draw(rgb picture 640x448) -> rgb picture; tools/title.py puts it into file 09ea.  Needs Windows' Palatino Linotype Bold (palab.ttf)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
S = 4; W, H = 640, 448; F = 'C:/Windows/Fonts/palab.ttf'
def spread(m, r): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 127
def close(m, r): return np.asarray(Image.fromarray((spread(m, r) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(2 * r + 1))) > 127
def old(a):
    """where the Japanese letters are"""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.zeros((H, W), bool); y, x = np.mgrid[:H, :W]
    big = (y > 26) & (y < 202) & (x > 16) & (x < 625); gold = (r - g > 22) & (r - b > 45) & big; gold = close(gold, 2); dark = (a.sum(2) < 175) & big & spread(gold, 6)
    m |= spread(gold, 3) | spread(dark, 1); z = Image.new('L', (W, H)); q = ImageDraw.Draw(z)      # above the robots only the two strokes that reach down to them
    q.polygon([(504, 176), (606, 166), (621, 188), (620, 199), (515, 199), (509, 189)], fill=255); q.polygon([(440, 166), (481, 166), (479, 190), (473, 199), (458, 199), (440, 172)], fill=255); zaku = (y > 172) & (x > 405); m = np.where(zaku, np.asarray(z) > 0, m)
    sub = (y > 197) & (y < 228) & (x > 34) & (x < 374); m |= spread((r - g > 14) & sub & (a.sum(2) < 420), 2) & sub
    top = (y > 7) & (y < 31) & (x > 190) & (x < 448); m |= top; return m
def fill(a, m):
    """smooth filling from the edges, coarse to fine, plus a little of the picture's own grain"""
    def solve(a, m, n):
        if min(m.shape) > 24:
            h, w = m.shape; k = (~m).astype(float); p = lambda z: z[:h // 2 * 2, :w // 2 * 2].reshape(h // 2, 2, w // 2, 2, -1).sum((1, 3)); c = p(k[..., None]); q = p(a * k[..., None]) / np.maximum(c, 1); s = solve(q, c[..., 0] == 0, n)
            u = np.repeat(np.repeat(s, 2, 0), 2, 1); u = np.pad(u, ((0, h - u.shape[0]), (0, w - u.shape[1]), (0, 0)), 'edge'); a = np.where(m[..., None], u, a)
        else: a = np.where(m[..., None], a[~m].mean(0), a)
        for _ in range(n):
            p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); a = np.where(m[..., None], (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4, a)
        return a
    o = solve(a.astype(float), m, 60); g = a - np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float); grain = np.resize(g[232:264, 60:300].clip(-10, 10), (32, 240, 3)); grain = np.tile(grain, (14, 3, 1))[:H, :W]
    return np.where(m[..., None], o + grain, a)
def line(d, text, x0, x1, base, cap, gap=0):
    """capital letters from x0 to x1, capitals cap high; first letter of a word may be larger: ("G", 1.18)"""
    parts = [(c, 1.0) if isinstance(c, str) else c for c in text]; f = lambda k: ImageFont.truetype(F, round(cap * k * S / .69)); L = [f(k).getlength(c) for c, k in parts]; tot = sum(L) + gap * S * (len(L) - 1); im = Image.new('L', (int(tot) + 80, 200 * S)); q = ImageDraw.Draw(im); x = 40
    for (c, k), l in zip(parts, L): q.text((x, 150 * S), c, font=f(k), fill=255, anchor='ls'); x += l + gap * S
    im = im.crop((40, 0, 40 + int(tot), 200 * S)).resize(((x1 - x0) * S, 200 * S), Image.LANCZOS); d.paste(255, (x0 * S, (base - 150) * S), im)
def down(m): return np.asarray((m if isinstance(m, Image.Image) else Image.fromarray(m.astype(np.uint8))).resize((W, H), Image.BOX)).astype(float)[..., None] / 255
def draw(a):
    a = np.asarray(a).astype(float)[..., :3]; o = fill(a, old(a)); new = lambda: Image.new('L', (W * S, H * S)); y = np.mgrid[:H * S, :W * S][0] / S
    big = new(); line(big, [('G', 1.2), *'IHREN\u2019S'], 26, 420, 106, 58, 1); line(big, [('A', 1.2), *'MBITION'], 158, 616, 186, 58, 1)
    M = np.asarray(big).astype(float) / 255
    sh = Image.fromarray(np.roll(np.asarray(big.filter(ImageFilter.MaxFilter(13))), (3 * S, 3 * S), (0, 1))).filter(ImageFilter.GaussianBlur(5)); o = o * (1 - .8 * down(sh)) + np.array([14, 10, 6]) * .8 * down(sh)
    ed = down(big.filter(ImageFilter.MaxFilter(11))); o = o * (1 - ed) + np.array([26, 16, 8]) * ed
    t = np.where(y < 112, (y - 38) / 70, (y - 118) / 70).clip(0, 1); C = np.array([[222, 160, 44], [186, 108, 24], [124, 66, 20], [196, 120, 30]], float); X = [0, .42, .66, 1]; col = np.stack([np.interp(t, X, C[:, i]) for i in range(3)], -1)
    rng = np.random.default_rng(5); col *= (1 + .16 * np.repeat(rng.uniform(-1, 1, H), S)[:, None, None])                                                                    # brushed metal
    soft = np.asarray(big.filter(ImageFilter.GaussianBlur(7))).astype(float) / 255; gy, gx = np.gradient(soft); lit = (-(gx + gy) * -1 * 9); col = col + (np.array([255, 226, 96]) - col) * lit.clip(0, 1)[..., None] * .95; col = col * (1 - .6 * (-lit).clip(0, 1)[..., None])
    c = np.stack([np.asarray(Image.fromarray((col[..., i].clip(0, 255) * 1).astype(np.uint8)).resize((W, H), Image.BOX)).astype(float) for i in range(3)], -1); k = down(big); o = o * (1 - k) + c * k
    s = new(); line(s, [('T', 1.2), 'H', 'E', ' ', ('M', 1.2), *'ENACE', ' ', 'O', 'F', ' ', ('A', 1.2), *'XIS', ' ', ('V', 1.2)], 40, 368, 222, 14, 2); g = down(s.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(4))); o = o * (1 - .45 * g) + np.array([214, 190, 120]) * .45 * g; k = down(s); o = o * (1 - k) + np.array([92, 40, 26]) * k
    s = new(); line(s, [('M', 1.2), *'OBILE', ' ', ('S', 1.2), *'UIT', ' ', ('G', 1.2), *'UNDAM'], 190, 450, 25, 11, 4); g = down(s.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))); o = o * (1 - .8 * g) + np.array([52, 46, 40]) * .8 * g; k = down(s); o = o * (1 - k) + np.array([214, 210, 200]) * k
    return o.clip(0, 255)
if __name__ == '__main__':
    import os
    R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = np.asarray(Image.open(os.path.join(R, 'work', 's', 'title3.png')).convert('RGB')).astype(float); m = old(a); J = Image.new('RGB', (W * 2, H * 2)); J.paste(Image.fromarray(a.astype(np.uint8)), (0, 0)); J.paste(Image.fromarray((np.where(m[..., None], [255, 0, 255], a)).astype(np.uint8)), (W, 0)); J.paste(Image.fromarray(fill(a, m).clip(0, 255).astype(np.uint8)), (0, H)); J.paste(Image.fromarray(draw(a).astype(np.uint8)), (W, H)); J.save(os.path.join(R, 'work', 's', 'logo.png'))
