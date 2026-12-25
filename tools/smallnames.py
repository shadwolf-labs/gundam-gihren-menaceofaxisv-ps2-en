"""The small-font names (half-width kana stored as text) in the program and scenario files.
find(data) -> [(offset, room incl. the closing zero, text)]; names in tables only, code that looks like text is left out."""
import re
OK = re.compile(rb'[!-;A-Z\[\]=\xa5-\xdf ]{2,31}\0+')
def good(s):
    if sum(c >= 0xa6 for c in s) < 2: return False
    for i, c in enumerate(s):
        p = s[i - 1] if i else 0
        if c == 0xde and not (0xb6 <= p <= 0xc4 or 0xca <= p <= 0xce or p == 0xb3): return False
        if c == 0xdf and not 0xca <= p <= 0xce: return False
        if 0xa6 <= c <= 0xaf and (i == 0 or p < 0xa7): return False
        if c == 0xb0 and i == 0: return False
    return True
def find(b, gap=260, least=8):
    L = []
    for m in OK.finditer(b):
        s = m[0].rstrip(b'\0'); o = m.start()
        while s and not good(s) and len(s) > 2 and s[0] < 0xa1: s = s[1:]; o += 1      # a length byte in front that looks like a letter
        if good(s): L.append((o, m.end() - o, s))
    out = []; run = []
    for x in L + [(1 << 40, 0, b'')]:
        if run and x[0] - run[-1][0] > gap:
            if len(run) >= least: out += run
            run = []
        run.append(x)
    return [(o, n, s.decode('cp932')) for o, n, s in out]


# ---------- English ----------
import collections, os, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {1: [1] + list(range(4, 12)) + list(range(22, 28)), 2: [1] + list(range(131, 139)) + list(range(149, 155)), 3: [8]}
OVERLAY = 0x8006ac00                                                  # where the program files are loaded (files 1 and 11: 80062000)
SEC = collections.defaultdict(dict); _s = None
for _l in open(os.path.join(ROOT, 'script', 'small.txt'), encoding='utf-8'):
    _l = _l.rstrip('\n')
    if _l.startswith('# ') or not _l: continue
    if re.fullmatch(r'\[[a-z ]+\]', _l): _s = _l[1:-1]; continue
    for _p in _l.split(';'):
        if _p: _k, _v = _p.split('=', 1); SEC[_s][_k] = _v.split('/') if _s in ('people', 'misc') and not _k.startswith('[') and '/' in _v else [_v]
WHOLE = {}
for _s in ('areas', 'machines', 'weapons', 'people', 'short', 'misc'): WHOLE.update({k: WHOLE.get(k, []) + v for k, v in SEC[_s].items()})


def english(s, long=False):
    """-> list of English forms, best first ([] = not known)"""
    if s in SEC['misc']: return SEC['misc'][s]
    if long and s in SEC['long']: return SEC['long'][s] + SEC['machines'].get(s, [])
    if s in WHOLE: return WHOLE[s]
    if s in SEC['long']: return SEC['long'][s]
    m = re.fullmatch(r'(.+?)( VS | \+ )(.+)', s)
    if m:
        a, b = english(m[1]), english(m[3]); j = m[2].replace('VS', 'vs')
        return [x + jj + y for jj in (j, j.strip().join(' .') if 0 else j) for x in a for y in b] if a and b else []
    m = re.fullmatch(r'P-(.+)', s)
    if m and m[1] in WHOLE: return ['P-' + x for x in WHOLE[m[1]]]
    if '/' in s and '[' not in s.split('/')[0].replace('[G]', ''):
        a, b = s.split('/', 1); t = ''
        q = re.fullmatch(r'(Pｶｽﾀﾑ)(\[..\])', b)
        if q: b, t = q[1], q[2]
        if b in SEC['plan kinds']:
            e = a if not any(c > '\x7f' for c in a) else SEC['plan names'].get(a, [''])[0]
            return ['%s/%s%s' % (e, SEC['plan kinds'][b][0], t)] if e else []
    m = re.fullmatch(r'(VS )?(.*?)\[([^\]]+)\]', s)
    if m:
        b = english(m[2], long) if m[2] else ['']; t = SEC['tags'].get(m[3]) or ([m[3]] if not any(c > '\x7f' for c in m[3]) else None)
        return [x + sp + '[' + y + ']' for sp in (' ', '') for x in b for y in t] if b and t else []
    m = re.fullmatch(r'(.+?)(-?)(\d+)', s)
    if m and m[1] in WHOLE: return [x + sp + m[3] for sp in ((' ', '') if m[2] or m[1] == 'ｻｲﾄﾞ' else ('',)) for x in WHOLE[m[1]]]
    return []


def code(t): return t.replace(' ', '`').encode('ascii')               # ` = narrow blank (the real space keeps its 8 pixels, numbers need it)


def lookup(raw, long=False):
    """-> (letters to skip in front, forms)"""
    for k in (0, 1):
        e = english(raw[k:], long)
        if e: return k, e
    return 0, []


def names(b, base, remarks):
    """put the English in; b: bytearray"""
    L = find(b); start = next((i for i in range(len(L) - 8) if all(len(x[2]) >= 3 and lookup(x[2])[1] for x in L[i:i + 5])), None)
    if start is None: return 0
    words = struct.unpack_from('<%dI' % (len(b) // 4), b); at = collections.defaultdict(list); n = 0
    for i, w in enumerate(words):
        if base <= w < base + len(b): at[w - base].append(i * 4)
    todo = []
    for o, room, s in L[start:]:
        k, forms = lookup(s, base == 0x80062000 and o in at)
        if not forms:
            if not re.search('^[!-?]*[ｦ-ｿ]ｯ|^.{1,3}$|ﾖW|ｬA', s): remarks.append(('unknown', s))
            continue
        o += k; room -= k
        tight = [forms[-1].replace(' + ', '+').replace(' vs ', ' v ')]
        if tight[0] != forms[-1]: forms = list(forms) + tight
        if o in at: todo.append([o, room, s, forms]); continue
        t = next((f for f in forms if len(f) < room and (len(f) <= 12 or room > 14)), None)
        if t is None: t = forms[-1][:min(room - 1, 12 if room <= 14 else 99)]; remarks.append(('cut', s, forms[-1], t))
        b[o:o + room - 0] = code(t).ljust(room, b'\0'); n += 1
    # names reached through pointers: neighbours share their room
    groups = []
    for x in todo:
        if groups and groups[-1][-1][0] + groups[-1][-1][1] == x[0]: groups[-1].append(x)
        else: groups.append([x])
    for g in groups:
        a, z = g[0][0], g[-1][0] + g[-1][1]; pick = [0] * len(g)
        for al in (4, 1):
            size = lambda: sum((len(x[3][p]) + al) // al * al for x, p in zip(g, pick))
            pick = [0] * len(g)
            while size() > z - a:
                c = [(len(x[3][p]) - len(x[3][p + 1]), -i) for i, (x, p) in enumerate(zip(g, pick)) if p + 1 < len(x[3])]
                if not c: break
                pick[-max(c)[1]] += 1
            if size() <= z - a: break
        else: remarks.append(('no room', [x[2] for x in g][:3], len(g), size() - (z - a)))
        pos = a; new = bytearray(z - a); short = size() - (z - a)
        for x, p in zip(g, pick):
            t = x[3][p]
            if short > 0 and len(t) + 1 > x[1]: short -= len(t) + 1 - x[1]; t = t[:x[1] - 1]; remarks.append(('cut', x[2], x[3][p], t))
            c = code(t) + b'\0'; c = c.ljust((len(c) + al - 1) // al * al, b'\0'); new[pos - a:pos - a + len(c)] = c
            for w in at[x[0]]: struct.pack_into('<I', b, w, base + pos)
            pos += len(c); n += 1
        b[a:z] = new[:z - a]
        if len(new) > z - a: raise SystemExit('names: overflow')
    return n


# ---------- small font (disc 1 file 598, 256x40, cells 8x8) and the letter widths ----------
GLYPH = {'a': '.##.|...#|.###|#..#|.###', 'b': '#...|#...|###.|#..#|#..#|#..#|###.', 'c': '.##|#..|#..|#..|.##', 'd': '...#|...#|.###|#..#|#..#|#..#|.###',
 'e': '.##.|#..#|####|#...|.###', 'f': '.##|#..|###|#..|#..|#..|#..', 'g': '.###|#..#|.###|...#|###.', 'h': '#...|#...|###.|#..#|#..#|#..#|#..#',
 'i': '#|.|#|#|#|#|#', 'j': '.#|..|.#|.#|.#|.#|#.', 'k': '#...|#...|#..#|#.#.|##..|#.#.|#..#', 'l': '#|#|#|#|#|#|#', 'm': '####.|#.#.#|#.#.#|#.#.#|#.#.#',
 'n': '###.|#..#|#..#|#..#|#..#', 'o': '.##.|#..#|#..#|#..#|.##.', 'p': '###.|#..#|#..#|###.|#...', 'T': '#####|..#..|..#..|..#..|..#..|..#..|..#..', 'q': '.###|#..#|#..#|.###|...#', 'r': '#.#|##.|#..|#..|#..',
 's': '.###|#...|.##.|...#|###.', 't': '.#.|.#.|###|.#.|.#.|.#.|.##', 'u': '#..#|#..#|#..#|#..#|.###', 'v': '#...#|#...#|.#.#.|.#.#.|..#..', 'w': '#.#.#|#.#.#|#.#.#|#.#.#|.#.#.',
 'x': '#..#|#..#|.##.|#..#|#..#', 'y': '#..#|#..#|.###|...#|###.', 'z': '####|...#|.##.|#...|####', "'": '#|#|.|.|.|.|.', '.': '##|##', 'I': '#|#|#|#|#|#|#'}
APOS = 0x3e                                                                     # cell of an old katakana, now the apostrophe
TABLE = bytes.fromhex('2e2f303100ffffffffff01020304050607 08090a0b0c0d0e0fffffffffffffff'.replace(' ', ''))


def cell(c, T): return APOS if c == "'" else T[ord(c) - 0x21]


def shape(px, w, T):
    """draw the new letters into the font picture; -> (pixels, {letter: width})"""
    px = bytearray(px); W = {}
    for n in range(0x21, 0x7b):
        c = chr(n); W[c] = 8; k = cell(c, T)
        if k == 255: continue
        ox, oy = k % 32 * 8, k // 32 * 8; get = lambda: [[px[(oy + y) * w + ox + x] for x in range(8)] for y in range(8)]
        if c in GLYPH:
            R = GLYPH[c].split('|'); g = [[0] * 8 for _ in range(8 - len(R))] + [[1 if ch == '#' else 0 for ch in r.ljust(8, '.')] for r in R]
        elif c.isupper():
            g = get(); l = min(x for r in g[1:] for x in range(8) if r[x]); g = [r[l:] + [0] * l for r in g]
        else: continue
        for y in range(1 if c.isupper() and c not in GLYPH else 0, 8): px[(oy + y) * w + ox:(oy + y) * w + ox + 8] = bytes(g[y])
        W[c] = max(x for r in g for x in range(8) if r[x]) + 2
    W['`'] = 4
    return bytes(px), W


def widths(b, W):
    """patch the four text routines and the letter table of a program file; -> number of routines changed"""
    i = b.find(TABLE)
    if i < 0: return 0
    old = bytes(b[i:i + 0x95]); T = bytearray(old[:0x5a]); T[0x27 - 0x21] = APOS; T[0x60 - 0x21] = 255
    w = [min(15, W[chr(n)]) for n in range(0x21, 0x7b)]
    b[i:i + 0x95] = (bytes(T) + bytes(w[k] | w[k + 1] << 4 for k in range(0, 90, 2))).ljust(0x95, b'\0'); n = 0
    top = struct.pack('<4I', 0x24620022, 0x304200ff, 0x2c420002, 0x10400002); p = b.find(top)
    while p >= 0:
        I = list(struct.unpack_from('<25I', b, p)); t = I[13] >> 16 & 31 if False else (I[12] >> 16 & 31)
        # I[12] = addu v0,v0,T
        assert p % 4 == 0 and I[12] >> 26 == 0 and I[12] & 0x7ff == 0x21 and I[23] >> 26 == 4 and I[23] >> 21 & 31 == 17 and I[5] == 0x2673fff8, hex(p)
        skip = 23 + 1 + (I[23] & 0xffff)                                         # index of the common end of the loop
        E = list(struct.unpack_from('<5I', b, p + skip * 4)); assert E[0] == 0x26520001 and E[1] == 0x92430000 and E[2] == 0 and E[4] == 0x26730008, hex(p)
        br = lambda at: skip - at - 1
        new = [0x2464ffdf, 0x2c82005a, 0x10400000 | br(2), 0x3c110001,           # number of the letter; none: 8 pixels further, draw nothing
               0x00802821 | t << 16, 0x90b10000, 0x00042842, 0x00a02821 | t << 16, 0x90a5005a, 0x30840001, 0x00042080, 0x00852806,
               0x30a5000f, 0x00052b40, 0x240200ff, 0x12220000 | br(15), 0x02258825] + [0] * 8    # cell in the low byte of s1, width above
        struct.pack_into('<25I', b, p, *new)
        E[2] = 0x00111342; E[4] = 0x02629821                                     # srl v0,s1,13 / addu s3,s3,v0
        struct.pack_into('<5I', b, p + skip * 4, *E); n += 1; p = b.find(top, p + 4)
    return n


def make(k, get):
    """-> ({file: new bytes}, remarks) for disc k; get(f) = the file as it is now"""
    import container, ranks
    out = {}; R = []; ff = {1: 598, 2: 725, 3: 1749}[k]
    F = container.File(bytes(get(ff))); it = F.items[0]; w, h, px = it.pix(); W = None
    for f in FILES.get(k, []):
        b = bytearray(get(f)); i = b.find(TABLE)
        if i >= 0 and W is None: px, W = shape(px, w, bytes(b[i:i + 0x95]))
        r = []; n = names(b, 0x80062000 if f in (1, 11, 138) or k == 3 else OVERLAY, r); m = widths(b, W); R += [('%d:%d' % (k, f), x) for x in r]
        t = ranks.table(b) if k < 3 else 0
        if n or m or t: out[f] = bytes(b)
        assert len(b) == len(get(f)) and m in (0, 4), f
    it.set(w, h, px); out[ff] = F.root.pack()
    return out, R
