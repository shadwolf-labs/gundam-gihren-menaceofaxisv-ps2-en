"""The English faction banners in the game's own art that did not match our names (user, 2026-12-25): LEGITIMACY ZEON -> LEGITIMATE ZEON, NEW ZEON -> ZEON REBORN,
put together from the art's own letters.  apply(raw, U) changes 044c (map screen) and 26f6 (enemy turn) in U; elf() = their new x positions; run alone = preview work/s/banner.png"""
import os, struct, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import ui, pset, psetw
EARTH, PRINC, LEGIT, NEW = 0x6bf0, 0x73e8, 0x8340, 0x888c       # pictures in 044c the letters come from
def words(raw):
    P = ui.pics(raw(0x44c)); g = lambda o, a, b: P[o][1][-13:, a:b]
    p = g(PRINC, 0, 17).copy(); B = p[[0, 1, 2, 3, 4, 6, 7, 6, 3, 4, 5, 2, 1]]                      # B = the bowl of P twice
    B[7:12, 11:17] = np.maximum(B[7:12, 11:17], 0)
    O, N, E, L = g(NEW, 95, 111), g(NEW, 112, 129), g(LEGIT, 14, 27), g(PRINC, 17, 34); T = g(LEGIT, 53, 68)
    def line(xs):
        w = max(x + a.shape[1] for x, a in xs); o = np.zeros((15, w), np.uint8)
        for x, a in xs: o[2:15, x:x + a.shape[1]] = np.maximum(o[2:15, x:x + a.shape[1]], a)
        return o
    def row(ls, x=0): 
        out = []
        for a in ls: out.append((x, a)); x += a.shape[1] + 1
        return out
    a = g(LEGIT, 0, 117); legit = line([(0, a), *row([T, E], 116), *((x + 154, k) for x, k in [(0, g(LEGIT, 158, 223))])])
    return legit, line([(0, g(NEW, 64, 129)), *row([L, E, B, O, L, N], 73)])
def shades(q, like): A, C = sorted(set(q.ravel().tolist())), sorted(set(like.ravel().tolist())); return np.array([C[A.index(v)] if v in A else 0 for v in range(256)], np.uint8)[q]
def frame(d, o, w=None, uv=None):
    s = pset.Set(d, 0)
    for i, t in enumerate(s.tables()):
        if o in t:
            p = s.frames[i][0][0]
            if w: struct.pack_into('<H', d, p, w)
            if uv: struct.pack_into('<2H', d, p + 4, *uv)
            return
    raise KeyError(hex(o))
def apply(raw, U):
    L, Z = words(raw)
    for f, l, n, uv in ((0x44c, LEGIT, NEW, (320, 430)), (0x26f6, 0x66f8, 0x6c44, None)):      # 044c: no room beside the old picture, moved to a free part of the sheet
        d = bytearray(U.get(f) or raw(f)); o0 = ui.pics(raw(f)); k0 = list(o0); P = ui.pics(d); k = list(P); l1, n1 = k[k0.index(l)], k[k0.index(n)]
        w0 = P[l1][1].shape[1]; q = np.zeros((15, w0), np.uint8); q[:, :L.shape[1]] = L; assert L.shape[1] <= w0
        new = {l1: shades(q, P[l1][1]), n1: shades(Z, P[n1][1])}; frame(d, n1, Z.shape[1], uv); U[f] = psetw.replace_pics(bytes(d), new)
def elf(raw):
    w = words(raw)[1].shape[1]; return [(0x25A07E, struct.pack('<h', 580 - w)), (0x2D8190, struct.pack('<i', 320 - w // 2))]
if __name__ == '__main__':
    from PIL import Image
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); L, Z = words(raw); print(L.shape, Z.shape, elf(raw)); U = {}; apply(raw, U)
    J = Image.new('L', (720, 100)); J.paste(Image.fromarray(L * 24).resize((L.shape[1] * 3, 45), 0), (0, 0)); J.paste(Image.fromarray(Z * 24).resize((Z.shape[1] * 3, 45), 0), (0, 50)); J.save(os.path.join(R, 'work', 's', 'banner.png'))
