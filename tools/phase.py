"""The four phase titles, pictures inside the program (SD0 block at file offset 0x146F90): large English instead of the Japanese, the small English under it taken away (same words).
patch(program) -> [(address, bytes)]; phase.py = preview work/s/phase.png"""
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import psetw, sd0, ui
AT, BIG, SMALL = 0x146F90, {0xf4: 'Strategy Phase', 0xcc4: 'Setup Phase', 0x1db8: 'Attack Phase', 0x2e3c: 'Enemy Phase'}, (0x3ca0, 0x41ec, 0x4600, 0x4a68)
def draw(p, t, size):
    h, w = p.shape; f = ImageFont.truetype('tools/fonts/DejaVuSerif-Bold.ttf', size); m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((w - 2, 33), t, font=f, fill=255, anchor='rs'); a = np.asarray(m).astype(float) / 255
    shade = np.interp(np.arange(h), [0, 10, 16, 34, h], [15, 15, 14, 9, 7])[:, None]; v = np.round(a * shade); assert f.getlength(t) <= w - 3, t; return v.astype(p.dtype)
def pictures(d):
    u = sd0.unpack(d[AT:AT + struct.unpack_from('<I', d, AT + 4)[0]]); P = ui.pics(u); new = {o: draw(P[o][1], t, 27) for o, t in BIG.items()}; new.update({o: np.zeros_like(P[o][1]) for o in SMALL}); return u, psetw.replace_pics(u, new)
def patch(d):
    room = struct.unpack_from('<I', d, AT + 4)[0]; u, v = pictures(d); assert len(v) <= len(u); b = sd0.pack(v); assert sd0.unpack(b) == v and len(b) <= room, (len(b), room); return [(AT + 0xFF000, b)]
if __name__ == '__main__':
    d = open('work/disc/SLPS_259.14', 'rb').read(); u, v = pictures(d); J = Image.new('L', (640, 260)); y = 0
    for (_, a), (_, b) in list(zip(ui.pics(u).values(), ui.pics(v).values()))[:8]:
        J.paste(Image.fromarray((a * 17).astype(np.uint8)), (0, y)); J.paste(Image.fromarray((b * 17).astype(np.uint8)), (320, y)); y += a.shape[0] + 3
    J.save('work/s/phase.png'); print(len(u), len(v)); print(len(patch(d)[0][1]), 'of', struct.unpack_from('<I', d, AT + 4)[0])
