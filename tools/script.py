"""The script: script/ja.tsv (from dumptext.py) and script/en/*.tsv (key <TAB> English). key = first 10 letters of the SHA-1 of the Japanese text.
  script.py ps1    seeds script/en/ps1.tsv with the lines that are word for word the same in the PS1 game (Blood of Zeon project, read only)
  script.py stat   what is still without English"""
import glob, hashlib, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(R, 'script')
PS1 = os.path.join(R, '..', '..', 'Gundam PSX', "Mobile Suit Gundam Giren's Ambition - Blood of Zeon", 'script')
def key(ja): return hashlib.sha1(ja.encode('utf-8')).hexdigest()[:10]
def japanese():
    """[(file, offset, width, height, kind, text)]"""
    return [(int(a, 16), int(b, 16), int(c), int(d), k, t) for a, b, c, d, k, t in (l.rstrip('\n').split('\t') for l in open(os.path.join(S, 'ja.tsv'), encoding='utf-8'))]
def rows(p): return [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if '\t' in l]
def english():
    """later files win over ps1.tsv; fixes.tsv wins over everything"""
    fs = sorted(glob.glob(os.path.join(S, 'en', '*.tsv')), key=lambda p: ('ps1' not in p, 'fixes' in p, p)); return {a[0]: a[1] for p in fs for a in rows(p)}
def norm(s):
    s = re.sub(r'[\s\u3000|…]', '', unicodedata.normalize('NFKC', s)).replace('...', '')
    for a, b in ('力カ', 'ベべ', 'ー-', '−-', '口ロ'): s = s.replace(a, b)
    return s
if __name__ == '__main__':
    J = japanese(); U = {}
    for r in J: U.setdefault(r[5], r)
    if sys.argv[1] == 'ps1':
        en = {a[0]: a[1] for p in glob.glob(os.path.join(PS1, 'out', '*.tsv')) for a in rows(p)}; pair = {}
        for p in glob.glob(os.path.join(PS1, 'batches', '*.tsv')):
            for a in rows(p):
                if a[0] in en: pair.setdefault(norm(a[-1]), en[a[0]])
        o = [(key(t), pair[norm(t)], t) for t in U if norm(t) in pair]; open(os.path.join(S, 'en', 'ps1.tsv'), 'w', encoding='utf-8', newline='\n').writelines('\t'.join(x) + '\n' for x in o); print(len(o), 'texts taken over')
    E = english()
    for k in ('talk', 'text'): t = [x for x in U if U[x][4] == k]; m = [x for x in t if key(x) not in E]; print(k, len(t), 'different, without English', len(m), 'letters', sum(map(len, m)))
