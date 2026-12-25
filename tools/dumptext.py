"""All text pictures made of 22x22 letters -> script/ja.tsv: file, offset of the TX, width, height, kind (talk = dialogue strip in reading order, text = rows), Japanese ('|' = row)"""
import glob, os, struct, sys
import numpy as np
from multiprocessing import Pool
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import glyphtable
T = None
def txs(d):
    """every 4-bit loose picture: (offset, width, height, pixels one byte each)"""
    i = d.find(b'TX\0\0'); r = []
    while i >= 0:
        s, w, h = struct.unpack_from('<IHH', d, i + 4); p = (w + 3) // 4 * 4
        if 0 < w <= 1024 and 0 < h <= 1024 and 0 <= s - 12 - p * h // 2 < 16 and len(d) >= i + 12 + p * h // 2:
            b = np.frombuffer(d, np.uint8, p * h // 2, i + 12); r.append((i, w, h, np.stack([b & 15, b >> 4], 1).reshape(h, p)[:, :w])); i += s - 12
        i = d.find(b'TX\0\0', i + 1)
    return r
def one(p):
    global T
    T = T or glyphtable.table(); d = open(p, 'rb').read(); n = os.path.basename(p)[:4]; out = []
    for i, w, h, px in txs(d):
        if w % 22 or h % 22: continue
        c = [[T.get(px[y:y + 22, x:x + 22].tobytes()) for x in range(0, w, 22)] for y in range(0, h, 22)]
        if sum(x is None for r in c for x in r) > 2: continue
        talk = w == 330 and int(n, 16) >= 0xDAC
        rows = [''.join(x or '□' for x in r) for r in c]; t = ''
        if talk: t = ''.join(rows).rstrip('\u3000')
        else: t = '|'.join(r.rstrip('\u3000') for r in rows)
        out.append((n, '%x' % i, w, h, 'talk' if talk else 'text', t))
    return out
if __name__ == '__main__':
    fs = [p for p in sorted(glob.glob(os.path.join(R, 'work', 'raw', '*.bin'))) if int(os.path.basename(p)[:4], 16) >= 0x24a]
    with Pool(6) as q: o = [x for r in q.imap(one, fs, 32) for x in r]
    open(os.path.join(R, 'script', 'ja.tsv'), 'w', encoding='utf-8', newline='\n').writelines('\t'.join(map(str, x)) + '\n' for x in o)
    for k in ('talk', 'text'):
        t = [x for x in o if x[4] == k]; u = {x[5] for x in t}; print(k, len(t), 'pictures', len(u), 'different', sum(len(x.replace('\u3000', '').replace('|', '')) for x in u), 'characters; unread', sum('□' in x for x in u), 'files', t[0][0], t[-1][0])
