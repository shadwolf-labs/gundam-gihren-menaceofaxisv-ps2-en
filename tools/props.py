"""Weapon proposals 044f-0692: texts (script/props.txt) and drawn headings (script/titles.txt).  files(raw, only) -> ({file: new bytes}, remarks); run alone = check"""
import os, re, sys, unicodedata
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import ui, psetw, texts, drawn, dialog
def norm(t): return re.sub(r'[\s|\u3000]', '', unicodedata.normalize('NFKC', t))
def titles():
    T = {n: 'Flight Unit' for n in range(0x5ee, 0x692)}
    for l in open(os.path.join(R, 'script', 'titles.txt'), encoding='utf-8'):
        if l[0] == '#': continue
        for x in l.strip().split(';'):
            a, t = x.split('=', 1); a = [int(y, 16) for y in a.split('-')]
            for n in range(a[0], a[-1] + 1): T[n] = t
    return T
def files(raw, only=None):
    E = dict(l.rstrip('\n').split('|', 1) for l in open(os.path.join(R, 'script', 'props.txt'), encoding='utf-8') if l[0] != '#'); T = titles(); new = {}; warn = []
    for l in open(os.path.join(R, 'script', 'ja_prop.tsv'), encoding='utf-8'):
        n, o, h, t = l.rstrip('\n').split('\t'); f = int(n, 16)
        if only and f not in only: continue
        e = E.get(n + ':' + o) or E.get(norm(t))
        if not e: warn.append('%s:%s no English' % (n, o)); continue
        v, ok, s = texts.block(e.replace('\\n', '\n'), 176, int(h)); new.setdefault(f, {})[int(o, 16)] = v
        if not ok or s < 17: warn.append('%s:%s h%s size %d %s %s' % (n, o, h, s, '' if ok else 'TOO LONG', e))
    out = {}
    for f in range(0x44f, 0x693):
        if only and f not in only: continue
        d = raw(f); P = ui.pics(d)
        for o, (b, p) in P.items():
            if p.shape == (43, 426):
                v, q = drawn.title(p.shape, T[f]); new.setdefault(f, {})[o] = v
                if q < .75: warn.append('%04x heading squeezed %d%%: %s' % (f, q * 100, T[f]))
        out[f] = psetw.replace_pics(d, new[f])
    return out, warn
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); F, W = files(raw); print(len(F), len(W)); print('\n'.join(sorted(set(W)))[:9000])
