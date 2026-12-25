"""Cut script/jp/*.tsv into translation batches (each different text once): script/batches/NAME.tsv = id, max letters, info, Japanese."""
import os, re, struct
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda k: [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'script', 'jp', k + '.tsv'), encoding='utf-8')]
d = open(os.path.join(R, 'work', 'mkd', '0001.bin'), 'rb').read(); names = dict(l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'script', 'names.tsv'), encoding='utf-8'))
o = d.index('レビル\0'.encode('cp932') + bytes(20)); who = [d[o + 64 * i:o + 64 * i + 40].split(b'\0')[0].decode('cp932', 'replace') for i in range(0x96)]
def person(v): return '-' if v == 0xffff else names.get(who[v & 0xff], who[v & 0xff]) if v & 0xff < 0x96 else 'staff%x' % (v & 0xff)
def cut(k, rows, n):
    seen = set(); rows = [r for r in rows if not (r[3] in seen or seen.add(r[3]))]; tot = sum(len(r[3]) for r in rows); part = 0; acc = 0; F = {}
    for r in rows: F.setdefault(min(n - 1, acc * n // tot), []).append(r); acc += len(r[3])
    for i, v in F.items():
        open(os.path.join(R, 'script', 'batches', '%s%d.tsv' % (k, i + 1)), 'w', encoding='utf-8', newline='\n').write(''.join('\t'.join(map(str, r)) + '\n' for r in v)); print('%s%d' % (k, i + 1), len(v), 'texts', sum(len(r[3]) for r in v), 'chars')
ev = []
for i, info, t in J('ev'):
    l, r, _ = [int(q[1:], 16) for q in info.split()]; a, b = (l, r) if not l & 0x8000 else (r, l); n = t.count('\\n') + 1
    ev.append((i, 210 if n <= 4 else min(440, 52 * n), person(a) + ' > ' + person(b), t.replace('\\n', '')))
cut('ev', ev, 5)
cut('dev', [(i, 290, '', t) for i, _, t in J('dev')], 2)
cut('help', [(i, 26 if '\\n' not in t and len(t) < 14 else 620, '', t) for i, _, t in J('help') if not re.match('文字列|改ページ', t)], 1)
cut('cmd', [(i, 620, '', t) for i, _, t in J('cmd')], 2)
enc = []
for i, _, t in J('enc'):
    f = re.findall(r'"([^"]*)"|([^,"]+)', t); f = [a or b for a, b in f]; enc.append((i, 25 * max(6, min(11, len(f[-1]) // 12 + 1)), ' | '.join(f[:-1]), f[-1].replace('\\\\n', '')))
cut('enc', enc, 3)
cut('end', [(i, 2000, '', t.replace('\\r', '')) for i, _, t in J('end') if not i.startswith('13a5')], 2)
ov = []
for a, room, ref, t in J('ovl'):
    if t in names or not re.search('[ぁ-んァ-ヶ一-龠Ａ-Ｚ]', t) or (len(t) < 4 and not re.search('[ぁ-んァ-ヶ一-龠]{2}|^[一-龠]$', t)): continue
    w = max(len(re.sub(r'[ -~ｦ-ﾟ]', '', x)) * 2 + len(re.findall(r'[ -~ｦ-ﾟ]', x)) for x in t.split('\\n')); ov.append((a, min(54, w + 1) if w > 8 else w + 1, 'room %s' % room if ref == '0' else '', t))
cut('ovl', ov, 3)
