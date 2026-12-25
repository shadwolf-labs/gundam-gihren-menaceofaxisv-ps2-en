"""Whole script -> script/GihrenAxis_script.xlsx (Japanese, English, where used).  Run without -I.  Not for git (game text)."""
import collections, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools'))
import script, names, props, small
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
S = lambda n: [l.rstrip('\n') for l in open(os.path.join(R, 'script', n), encoding='utf-8') if l.strip() and l[0] != '#']
W = Workbook(); W.remove(W.active); total = {}
def sheet(name, head, widths, rows):
    s = W.create_sheet(name); s.append(head); n = 0
    for r in rows: s.append([re.sub(r'[\x00-\x08\x0b-\x1f]', '', str(x)) for x in r]); n += 1
    for c in s[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='404060')
    for i, w in enumerate(widths): s.column_dimensions['ABCDEFG'[i]].width = w
    for row in s.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical='top'); c.data_type = 's'
    s.freeze_panes = 'A2'; s.auto_filter.ref = s.dimensions; total[name] = n
E = script.english(); N, _ = names.load(); J = script.japanese(); missing = []
def once(kind, where=lambda f: True):
    D = collections.OrderedDict()
    for f, o, w, h, k, t in J:
        if k == kind and where(f): D.setdefault(t, []).append(f)
    for t, fs in D.items():
        e = E.get(script.key(t), '')
        if not e: missing.append((kind, '%04x' % fs[0], t))
        u = sorted(set(fs)); yield ', '.join('%04X' % f for f in u[:12]) + (' ... (%d files)' % len(u) if len(u) > 12 else ''), t.replace('|', ''), e
sheet('Dialogue', ['File', 'Japanese', 'English'], [22, 60, 80], once('talk'))
sheet('Database articles', ['File', 'Name', 'Japanese', 'English'], [22, 30, 60, 80], ((f, N.get(int(f[:4], 16), ''), a, b) for f, a, b in once('text')))
sheet('Database names', ['File', 'English'], [10, 60], (('%04X' % f, t) for f, t in sorted(N.items())))
P = dict(l.split('|', 1) for l in S('props.txt')); T = props.titles()
sheet('Weapon proposals', ['File', 'Heading', 'Japanese', 'English'], [10, 34, 50, 80], ((n.upper(), T.get(int(n, 16), ''), t.replace('|', ''), (P.get(n + ':' + o) or P.get(props.norm(t)) or '').replace('\\n', '\n')) for n, o, h, t in (l.split('\t') for l in S('ja_prop.tsv'))))
sheet('Names', ['Group', 'Japanese', 'English'], [14, 40, 50], ((g, *x.split('=', 1)) for g, x in (lambda L: [(g, x) for g, l in L for x in l.split(';') if '=' in x])([(g, l) for g, l in (lambda o=[None]: [(o.__setitem__(0, l[1:-1]) or None, None) if re.fullmatch(r'\[[a-z ]+\]', l) else (o[0], l) for l in S('names_src.txt')])() if l])))
sheet('Small names', ['Group', 'Japanese', 'English'], [14, 40, 50], ((g, k, ' / '.join(map(str, v)) if isinstance(v, (list, tuple)) else v) for g, d in small.S.SEC.items() for k, v in d.items()))
def grouped(n):
    f = ''
    for l in S(n):
        if re.fullmatch(r'\[[0-9a-f]{4}\]', l): f = l[1:5].upper(); continue
        a, t = l.split('|', 1); yield f, a, re.sub(r'@[\d,]+:\+?', ' | ', t).strip(' |+<~').replace('/', ' / ') if '@' in t else t
sheet('Menus and labels', ['File', 'Place', 'English'], [10, 12, 80], grouped('ui.txt'))
sheet('Message boxes', ['File', 'Heading', 'English'], [10, 30, 100], ((a.upper(), b, c.replace('\\n', '\n')) for a, b, c in (l.split('|', 2) for l in S('boxes.txt'))))
def kv(n):
    for l in S(n): a, t = l.split('=', 1); yield a.upper(), t.replace('\\n', '\n').replace('|', '\n')
sheet('Help pages', ['File.page', 'English'], [12, 110], kv('help.txt'))
sheet('Endings', ['File.ending', 'English'], [12, 110], kv('endings.txt'))
sheet('Chapters and campaigns', ['File', 'English'], [12, 80], [*kv('chapters.txt'), *kv('cards.txt')])
sheet('Character plates', ['Files', 'English'], [20, 80], (l.split('|', 1) for l in S('plates.txt')))
sheet('Staff roll', ['Left', 'Right'], [50, 50], ((l.lstrip('=').split('|') + [''])[:2] for l in S('credits.txt')))
W.save(os.path.join(R, 'script', 'GihrenAxis_script.xlsx')); print(total); print('without English:', len(missing), missing[:5])
