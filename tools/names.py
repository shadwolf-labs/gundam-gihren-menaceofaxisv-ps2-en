"""script/names.txt -> {file: name}; names.py checks the numbering"""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load():
    out = {}; n = None; bad = []
    for l in open(os.path.join(R, 'script', 'names.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if l[:1] != '@': continue
        a, t = l[1:].split(' ', 1); a = int(a, 16)
        if n is not None and a != n: bad.append('%04x: list is at %04x' % (a, n))
        for x in t.split(';'): out[a] = x.strip(); a += 1
        n = a
    return out, bad
if __name__ == '__main__': N, b = load(); print(len(N), b)
