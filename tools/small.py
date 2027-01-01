"""The small-font names. The game writes them as text (half-width kana) with a 16x16 font (file 044d), one letter every 16 pixels.
We add narrow English letters in the unused lower part of the font picture, give them their own unused codes and patch the two
routines (drawing, counting) to use each letter's width; every original letter keeps its code, look and 16 pixels.
elf(d) -> patched program bytes;  font(b) -> new file 044d;  scenario(b, n) -> new scenario file;  small.py = check + previews"""
import os, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools')]
import names, smallnames as S
B = 0x100000 - 0x1000
# ---------- letters ----------
PUNCT = ' !"&\'()+-./0123456789:,%'                     # codes 01..
CODE = {c: i + 1 for i, c in enumerate(PUNCT) if i + 1 != 0x25}
CODE.update({chr(65 + i): 0x80 + i for i in range(26)}); CODE.update({chr(97 + i): 0xE0 + i for i in range(26)}); CODE['['] = 0x1B; CODE[']'] = 0x1C
LL, LA, QU = '\u01c1\u01c2\u01c3'; JOIN = {LL: 'll', LA: 'La', QU: 'qu'}; CODE.update({LL: 0x9A, LA: 0x9B, QU: 0x9C})   # two letters as one: makes a name one byte shorter (see KEPT)
FIRST = 160                                             # first new cell (row 5); the drawing routine treats cells from here on as narrow
CELL = {c: FIRST + i for i, c in enumerate(sorted(CODE)) if c != ' '}
assert max(CELL.values()) < 0xFE and len(set(CODE.values())) == len(CODE)
FONT = os.path.join(R, 'tools', 'fonts', 'CabinCondensed-Bold.ttf'); SIZE = 17; BASE = 13
_f = ImageFont.truetype(FONT, SIZE)
WIDTH = {c: max(3, int(_f.getlength(c) + .75)) for c in CODE if c not in JOIN}; WIDTH[' '] = 4; WIDTH.update({c: sum(WIDTH[x] for x in t) for c, t in JOIN.items()})
def enc(t): return bytes(CODE[c] for c in t)
def width(t): return sum(WIDTH[c] for c in t)
def font(b):
    o = b.index(b'TX\0\0'); n, w, h = struct.unpack_from('<IHH', b, o + 4); assert (w, h) == (512, 80)
    a = np.frombuffer(b, np.uint8, 512 * 40, o + 12); px = np.zeros((128, 512), np.uint8); px[:80] = np.stack([a & 15, a >> 4], 1).reshape(80, 512)
    for c, k in CELL.items():
        I = Image.new('L', (16, 16)); D = ImageDraw.Draw(I); assert (WIDTH[c] if c in JOIN else _f.getbbox(c, anchor='ls')[2]) <= 16, c
        for i, x in enumerate(JOIN.get(c, c)): D.text((i * WIDTH[JOIN.get(c, c)[0]], BASE), x, font=_f, fill=255, anchor='ls')
        px[k // 32 * 16:k // 32 * 16 + 16, k % 32 * 16:k % 32 * 16 + 16] = np.minimum(15, (np.asarray(I).astype(int) * 16 + 100) // 255)
    t = b'TX\0\0' + struct.pack('<IHH', 12 + 512 * 64, 512, 128) + (px[:, ::2] | px[:, 1::2] << 4).tobytes()
    # MRG of 2: the picture, its colours
    p = struct.unpack_from('<2I', b, 12); assert b[:4] == b'MRG\0' and struct.unpack_from('<I', b, 8)[0] == 2 and p[0] == o
    l2 = struct.unpack_from('<I', b, p[1] - 4)[0]; pal = b[p[1]:p[1] + l2]; q = o + len(t) + 4
    r = bytearray(b[:o - 4]) + struct.pack('<I', len(t)) + t + struct.pack('<I', l2) + pal; struct.pack_into('<I', r, 16, q); struct.pack_into('<I', r, 4, len(r)); return bytes(r)
# ---------- the two routines ----------
FREE = 0x11B018                                         # 384 bytes: a routine the game never calls (checked: no call, jump or pointer to it)
HELP = 0x114288                                         # 88 bytes, never called
STUB = 0x11B4E8                                         # 104 bytes, also never called
STRCPY = 0x230A5C                                       # the game's own library routine
REF = 0x1D                                              # a name that starts with this code: the next two bytes say where in the big name pool it stands
NAMES = (0x1DAF00, 0x1DDE68)                            # (file offsets) all names of people and machines, in alphabetical order
def ref(i): return bytes([REF, 0x80 | i >> 7, 0x80 | i & 127])
REG = {n: i for i, n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def asm(at, src):
    """very small assembler: one instruction or 'label:' per item"""
    lab = {}; L = []
    for x in src.split('\n'):
        x = x.strip()
        if not x: continue
        if x.endswith(':'): lab[x[:-1]] = at + 4 * len(L)
        else: L.append(x)
    out = b''
    for i, x in enumerate(L):
        n, _, a = x.partition(' '); a = [y.strip() for y in a.split(',')] if a else []; pc = at + 4 * i; r = lambda k: REG[a[k]]; v = lambda s: int(s, 0) & 0xFFFF
        if n == 'nop': w = 0
        elif n == 'raw': w = int(a[0], 16)
        elif n == 'jr': w = r(0) << 21 | 8
        elif n in ('addu', 'daddu', 'or'): w = r(1) << 21 | r(2) << 16 | r(0) << 11 | {'addu': 33, 'daddu': 45, 'or': 37}[n]
        elif n in ('srl', 'sll'): w = r(1) << 16 | r(0) << 11 | int(a[2]) << 6 | {'srl': 2, 'sll': 0}[n]
        elif n in ('addiu', 'sltiu', 'andi'): w = {'addiu': 9, 'sltiu': 11, 'andi': 12}[n] << 26 | r(1) << 21 | r(0) << 16 | v(a[2])
        elif n == 'lui': w = 15 << 26 | r(0) << 16 | v(a[1])
        elif n in ('beq', 'bne', 'beql'): w = {'beq': 4, 'bne': 5, 'beql': 20}[n] << 26 | r(0) << 21 | r(1) << 16 | ((lab[a[2]] - pc - 4) >> 2 & 0xFFFF)
        elif n in ('lbu', 'lb', 'lw', 'sw'): o, q = a[1].rstrip(')').split('('); w = {'lbu': 36, 'lb': 32, 'lw': 35, 'sw': 43}[n] << 26 | REG[q] << 21 | r(0) << 16 | v(o)
        else: raise ValueError(x)
        out += struct.pack('<I', w)
    return out
def table(d):
    """256 cell numbers by code (0xff = nothing), then 96 widths for the cells from 160 on (the last = nothing: a full cell)"""
    t = bytearray(b'\xff' * 256); 
    for c in range(0x21, 0x5E): t[c] = d[0x24C5C7 + c - B]
    for c in range(0xA1, 0xE0): t[c] = d[0x24C59D + c - B]
    for c in range(0x5E, 0x7F): t[c] = d[0x24C5C7 + c - B]
    w = bytearray([16] * 96)
    for c, k in CODE.items():
        if c != ' ': t[k] = CELL[c]; w[CELL[c] - FIRST] = WIDTH[c]
    t[CODE[' ']] = 0xFE; w[0xFE - FIRST] = WIDTH[' ']                                          # an empty cell
    return bytes(t + w)
def code(d):
    """[(address, bytes)]"""
    P = [(FREE, table(d))]; hi, lo = (FREE + 0x8000) >> 16, FREE - ((FREE + 0x8000) >> 16 << 16)
    base = NAMES[0] + B - (0x80 << 7) - 0x80; h2, l2 = (base + 0x8000) >> 16, base - ((base + 0x8000) >> 16 << 16); assert d[0x11B1DC - B:0x11B1E8 - B] == bytes.fromhex('000044922f0080102df0c000')
    P.append((0x11B1DC, asm(0x11B1DC, 'raw %08x\nraw 00c0f02d\nnop' % (2 << 26 | STUB >> 2)))); src = ['lbu a0,0(s2)', 'addiu v0,zero,%d' % REF, 'bne a0,v0,done', 'lbu v1,1(s2)', 'lbu v0,2(s2)', 'sll v1,v1,7', 'addu v0,v0,v1', 'lui s2,%d' % h2, 'addu s2,s2,v0', 'addiu s2,s2,%d' % l2, 'lbu a0,0(s2)', 'done:']
    k = STUB + 4 * 11; src += ['raw %08x' % (4 << 26 | REG['a0'] << 21 | ((0x11B2A0 - k - 4) >> 2 & 0xFFFF)), 'nop', 'raw %08x' % (2 << 26 | 0x11B1E8 >> 2), 'nop']; n = asm(STUB, '\n'.join(src)); assert len(n) <= 104; P.append((STUB, n))
    # the one sentence that gets a name through %s: hand over the name itself instead of the reference
    n = asm(HELP, '\n'.join(['sll v1,a0,6', 'lui v0,0x13f', 'addiu v0,v0,0x39de', 'addu v0,v0,v1', 'lbu a0,2(v0)', 'addiu v1,zero,%d' % REF, 'bne a0,v1,end', 'lbu v1,3(v0)', 'lbu a0,4(v0)', 'sll v1,v1,7', 'addu a0,a0,v1', 'lui v0,%d' % h2, 'addu v0,v0,a0', 'addiu v0,v0,%d' % (l2 - 2), 'end:', 'jr ra', 'nop']))
    assert len(n) <= 88; P.append((HELP, n)); assert d[0x160014 - B:0x160018 - B] == bytes.fromhex('2c6e040c'); P.append((0x160014, struct.pack('<I', 3 << 26 | HELP >> 2)))
    # the promotions list puts a mark in front of the name (strcpy + strcat): hand over the name itself there too
    o = lambda x: struct.unpack_from('<I', d, x - B)[0]; assert o(0x16B240) == 3 << 26 | 0x11B8B0 >> 2; P.append((0x16B240, struct.pack('<I', 3 << 26 | HELP >> 2)))
    # lists that write a machine's name into a buffer (32 bytes) and add the marks +F, -F, + behind it: copy the name, not the reference, or the marks are lost
    COPY = STUB + len(asm(STUB, '\n'.join(src))); END = FREE + 352; assert not any(o(q) == 3 << 26 | x >> 2 for q in range(0x100000, 0x245C00, 4) if not FREE <= q < FREE + 384 for x in (0x11B018, 0x11B148, 0x11B4E8, HELP)); P.append((END, asm(END, 'raw %08x\nnop' % (2 << 26 | STRCPY >> 2))))
    n = asm(COPY, '\n'.join(['lbu v0,0(a1)', 'addiu v1,zero,%d' % REF, 'raw %08x' % (5 << 26 | REG['v0'] << 21 | REG['v1'] << 16 | ((END - COPY - 12) >> 2 & 0xFFFF)), 'lbu v0,1(a1)', 'lbu v1,2(a1)', 'sll v0,v0,7', 'addu v0,v0,v1', 'lui a1,%d' % h2, 'addu a1,a1,v0', 'raw %08x' % (2 << 26 | STRCPY >> 2), 'addiu a1,a1,%d' % l2]))
    assert COPY + len(n) <= STUB + 104, len(n); P.append((COPY, n)); assert max(len(enc(machine(k))) for k in range(579)) + 3 <= 32
    for q in (0x145B9C, 0x15982C, 0x159A58, 0x166330, 0x1666AC, 0x166CB8): assert o(q) == 3 << 26 | STRCPY >> 2; P.append((q, struct.pack('<I', 3 << 26 | COPY >> 2)))
    assert o(0x15C454) == 3 << 26 | 0x2319C8 >> 2 and o(0x15C458) == 0x24460034; P.append((0x15C454, struct.pack('<2I', 3 << 26 | COPY >> 2, 0x24450034)))      # sprintf("%s", name)
    a = 0x11B1E8 - B; assert d[a:a + 8] == bytes.fromhex('2500023ce8c55324'); P.append((0x11B1E8, asm(0x11B1E8, 'lui v0,%d\naddiu s3,v0,%d' % (hi, lo))))
    a = 0x11B208 - B; o = lambda x: '%08x' % struct.unpack_from('<I', d, x - B)[0]; keep = [o(x) for x in range(0x11B23C, 0x11B248, 4)]; body = [o(x) for x in range(0x11B24C, 0x11B290, 4)]
    T = '\n'.join(['addu v0,a0,s3', 'lbu s0,0(v0)', 'addiu v1,zero,16', 'addu a1,s0,s3', 'sltiu v0,s0,160', 'beql v0,zero,narrow', 'lbu v1,96(a1)', 'narrow:', 'sw v1,8(sp)', 'addiu a1,zero,255', 'beq s0,a1,next', 'nop']
        + ['raw ' + x for x in keep] + ['beq a2,zero,next'] + ['raw ' + x for x in body] + ['next:', 'addiu s2,s2,1', 'lbu a0,0(s2)', 'lw v0,8(sp)', 'LOOP', 'addu s1,s1,v0'])
    k = [x for x in T.split('\n') if not x.endswith(':')].index('LOOP'); at = 0x11B208 + 4 * k; w = 5 << 26 | REG['a0'] << 21 | ((0x11B1F0 - at - 4) >> 2 & 0xFFFF)
    n = asm(0x11B208, T.replace('LOOP', 'raw %08x' % w)); assert len(n) <= 0x11B2A0 - 0x11B208, len(n); n += bytes(0x11B2A0 - 0x11B208 - len(n)); P.append((0x11B208, n))
    # the counting routine: number of 16-pixel cells -> rounded from the real width
    n = asm(0x15F278, '\n'.join(['lui a3,%d' % hi, 'addiu v0,zero,8', 'loop:', 'lbu v1,0(a0)', 'beq v1,zero,end', 'addiu a0,a0,1', 'addu v1,v1,a3', 'lbu v1,%d(v1)' % lo, 'addiu a2,zero,16', 'addu a1,v1,a3', 'sltiu v1,v1,160', 'beql v1,zero,add', 'lbu a2,%d(a1)' % (lo + 96), 'add:', 'beq zero,zero,loop', 'addu v0,v0,a2', 'end:', 'jr ra', 'srl v0,v0,4']))
    assert len(n) <= 0x15F2B8 - 0x15F278, len(n); P.append((0x15F278, n)); return P
# ---------- the names ----------
def load(name='small2.txt'):
    """[section] kana=English; both word lists; keys may contain '=' (:= is the game's sign for "development")"""
    sec = None
    for l in open(os.path.join(R, 'script', name), encoding='utf-8'):
        l = l.rstrip('\n')
        if l[:2] == '# ' or not l: continue
        if re.fullmatch(r'\[[a-z ]+\]', l): sec = l[1:-1]; continue
        for x in l.split(';'):
            if x: k, v = re.fullmatch(r'(:=|.*?:=|[^=]+)=(.*)', x).groups(); S.SEC[sec][k] = [v]
load(); WORDS = {}
for _s in ('areas', 'weapons', 'people', 'short', 'person', 'misc'): WORDS.update({k: v for k, v in S.SEC[_s].items()})
KANA = re.compile('[\uff66-\uff9f]'); N, _ = names.load(); PROBLEMS = []
SHORT = [('Machine Gun', 'MG'), ('Hyper Bazooka', 'HB'), ('Nuclear Bazooka', 'Nuke'), ('Bazooka', 'BZ'), ('Beam Rifle', 'BR'), ('Missile Launcher', 'ML'), ('Rocket Launcher', 'RL'), ('Long Rifle', 'LR'), ('Spray Missiles', 'SM'), ('Missiles', 'Msl'),
    ('/Glemy Forces', ''), ('Glemy Forces', ''), ('/Base Jabber', ''), ('Base Jabber', ''), ('/Dodai Kai', ''), ('Dodai Kai', ''), ('/Dodai', ''), ('Mega Rider', 'MR'), ('Fin Funnels', 'FF'), ('Waverider', 'WR'), ('Blue Team', 'BT'), ('Commander Type', 'Cmdr'), ('Commander', 'Cmdr'),
    ('Ground Type', 'Ground'), ('Mass Prod.', 'MP'), ('Early Type', 'Early'), ('Late Type', 'Late'), ('High Mobility', 'HM'), ('Prototype', 'Proto'), ('Full Armor', 'FA'), ('/Federation', ''), ('Federation', ''), ('Augusta Institute', 'Aug'), ('A.E.U.G./', ''), ('/A.E.U.G.', ''), ('Fed./', ''), ('Titans/', ''), ('Titans', 'T'), ('Type', '')]
def fit(t, w, over=None):
    """the name if it is at most w pixels wide, else shorter forms"""
    if width(t) <= w: return t
    if over: return over
    for a, b in SHORT:
        t = re.sub(' +', ' ', t.replace(a, b)).replace(' ]', ']').replace('[]', '').strip()
        if width(t) <= w: return t
    t = t.replace('"', '')
    return t if width(t) <= w else t.replace('Gundam', 'G.')
def machine(k): return fit(re.sub(r'(?<=\[)(Base Jabber|Dodai Kai|Dodai)(?=\])|/(Base Jabber|Dodai Kai|Dodai)(?=\])', '', N.get(0xb08 + k, '')).replace(' []', ''), WM, (S.SEC['machine'].get(str(k)) or [None])[0])
WM, WP = 172, 140                                       # room in the lists: machines, people
def full(k):
    t = re.sub(r' \((Zero Murasame|Cyber NT-001)\)', '', N.get(0x9f4 + k, '')); w = t.split()
    return t if width(t) <= WP else fit(w[0][0] + '. ' + ' '.join(w[1:]), WP)
def person(k, kana):
    """the one-word name"""
    if not KANA.search(kana): return None
    return (WORDS.get(kana) or [full(k)])[0]
def put_ref(b, o, room, t, what):
    e = b.index(b'\0', o)
    if any(b[e:o + room]): PROBLEMS.append('%s: other data after "%s"' % (what, text(b, o)))
    b[o:o + room] = ref(PLACE[enc(t)]).ljust(room, b'\0')
PLACE = {}; EXTRA = ['Can Withdraw', 'Confined']               # words too long for their own place
# saves hold places in this pool, so a name changed after v1.0 stays where the old one stood: new name -> (old name, letters to store)
KEPT = {'Akahana': ('Red Nose', 'Akahana'), 'Mulligan': ('Marigan', 'Mu' + LL + 'igan'), 'La Coque': ('Racock', LA + ' Co' + QU + 'e'), 'Antonio Karas': ('Antonio Karras', 'Antonio Karas'),
    'Gene Coliny': ('Jean Colliny', 'Gene Coliny'), 'Dreyse': ('Dreize', 'Dreyse'), 'Detrow Kossel': ('Detrof Cossel', 'Detrow Kossel')}
def pool():
    """fills PLACE; -> bytes"""
    K = {enc(n): (enc(a), enc(b)) for n, (a, b) in KEPT.items()}
    L = sorted({enc(full(k)) for k in range(276) if N.get(0x9f4 + k)} | {enc(machine(k)) for k in range(579)} | {enc(x) for x in EXTRA}, key=lambda x: K.get(x, (x,))[0]); o = bytearray(); assert set(K) <= set(L)
    for x in L:
        a, b = K.get(x, (x, x)); assert len(b) <= len(a), x; PLACE[x] = len(o); o += b.ljust(len(a), b'\0') + b'\0'
    assert len(o) <= NAMES[1] - NAMES[0], len(o); return bytes(o)
def other(t):
    """everything else: weapons, plans, areas, words; None = nothing to do"""
    if '/' in t and t.split('/', 1)[1].split('[')[0] in S.SEC['plan kinds'] or '/' in t and re.match(r'[A-Z0-9>-]+[^/]*/', t) and t.split('/', 1)[1] in S.SEC['plan kinds']:
        a, b = t.split('/', 1); q = re.fullmatch(r'(.*?)(\[..\])', b); tail = ''
        if q and q[1] in S.SEC['plan kinds']: b, tail = q[1], q[2]
        e = a.replace('\uff65', '-').replace('$', 'III').replace('!', 'II').replace('>', 'Mk-').replace('@', 't') if not KANA.search(a) else S.SEC['plan names'].get(a, S.SEC['weapons'].get(a, [None]))[0]
        k = S.SEC['plan kinds'].get(b)
        return e + '/' + k[0] + tail if e and k else False
    if not KANA.search(t): return None
    if t in WORDS: return next((x for x in WORDS[t]), None)
    m = re.fullmatch(r'(P-)?(.+?)(-?)(\d+)', t)
    if m and m[2] in WORDS: return (m[1] or '') + WORDS[m[2]][0] + ' ' + m[4]
    if t[:2] == 'P-' and t[2:] in WORDS: return 'P-' + WORDS[t[2:]][0]
    m = re.fullmatch(r'\d', t[:1])
    if m and t[1:] in WORDS: return t[0] + ' ' + WORDS[t[1:]][0]
    return False
def put(b, o, room, t, what):
    """fixed slot: room = letters + closing zero"""
    e = b.index(b'\0', o)
    if any(b[e:o + room]): PROBLEMS.append('%s: other data after "%s"' % (what, text(b, o))); room = e - o + 1
    if len(t) >= room and t in EXTRA: b[o:o + room] = ref(PLACE[enc(t)]).ljust(room, b'\0'); return
    if len(t) >= room: PROBLEMS.append('%s: %s is %d letters, room %d' % (what, t, len(t), room - 1)); t = t[:room - 1]
    b[o:o + room] = enc(t).ljust(room, b'\0')
def text(b, o): return bytes(b[o:b.index(b'\0', o)]).decode('cp932', 'replace')
def scenario(b, n=0):
    """start files 0084-00bb: 276 people (64 bytes each), 78 areas (114 bytes each)"""
    o = b.index('ﾚﾋﾞﾙ'.encode('cp932') + b'\0'); r = bytearray(b)
    for k in range(276):
        q = o + 64 * k; t = text(b, q)
        if KANA.search(t): put_ref(r, q, 13, full(k), '%04x person %d' % (n, k))
    a = b.index('ｸﾞﾘｰﾝﾗﾝﾄﾞ'.encode('cp932') + b'\0')
    for k in range(80):
        q = a + 114 * k
        if q + 12 > len(b): break
        t = text(b, q); e = other(t) if len(t) < 12 else None
        if e is None and not KANA.search(t): continue
        if not e: PROBLEMS.append('%04x area %d %s' % (n, k, t)); continue
        if len(e) > 11: e = AREA.get(e, e)
        put(r, q, 12, e, '%04x area %d' % (n, k))
    return bytes(r)
AREA = {'S. America 1': 'S.America 1', 'S. America 2': 'S.America 2'}
POOLS = [(0x1B5A00, 0x1B5A80), (0x1B5CF0, 0x1B6458), (0x1D41B8, 0x1D4318)]
DASH = []; WORDS_LEFT = []
def elf(d):
    """program bytes -> list of (file offset, bytes)"""
    b = bytearray(d)
    for a, x in code(d): b[a - B:a - B + len(x)] = x
    names_ = pool()
    for k in range(579): put_ref(b, 0x14DFA4 + 80 * k, 14, machine(k), 'machine %d' % k)
    o = 0x1B8569
    while o < 0x1C0231:
        t = text(d, o); e = other(t)
        if e: put(b, o, 15, e, 'weapon')
        elif e is False: PROBLEMS.append('weapon %s' % t)
        o += 24
    for o in range(0x1C03E0, 0x1C5000, 52):
        t = text(d, o)
        if not re.fullmatch(r'[!-\x7f\uff61-\uff9f]{5,22}', t): break
        e = other(t if '/' in t else t.replace('\uff65:=', '/:=')) or t
        if KANA.search(e) or not set(e) <= set(CODE): PROBLEMS.append('plan %s' % t); continue
        put(b, o, 23, e, 'plan')
    # names reached through pointer tables: all their strings are laid out anew in the three pools
    T = [(0x14DAB8, 263, person)]; b[NAMES[0]:NAMES[1]] = names_.ljust(NAMES[1] - NAMES[0], b'\0')
    for k in range(855):
        t = (full(k) if N.get(0x9f4 + k) else None) if k < 276 else machine(k - 276)
        if t: struct.pack_into('<I', b, 0x1796F8 + 4 * k, NAMES[0] + B + PLACE[enc(t)])
        else: DASH.append(0x1796F8 + 4 * k)
    new = {}; used = set(); W = struct.unpack_from('<%dI' % ((0x1E3000 - 0x146C80) // 4), d, 0x146C80); inside = lambda w: any(p + B <= w < q + B for p, q in POOLS); special = {}
    for at, n, f in T:
        for k in range(n):
            q = at + 4 * k; w = struct.unpack_from('<I', d, q)[0]; assert inside(w), hex(q); e = f(k, text(d, w - B)); special[q] = e
    jobs = []
    for q in DASH: jobs.append((q, b'----', '----'))
    for i, w in enumerate(W):
        q = 0x146C80 + 4 * i
        if inside(w) and (w - B == 0 or d[w - B - 1] == 0):
            t = text(d, w - B); e = special.get(q) if q in special else other(t)
            if e is False: PROBLEMS.append('pool %x %s' % (q, t)); e = None
            jobs.append((q, enc(e) if e else t.encode('cp932'), t))
    hit = {w - B for w in W}
    for p, q in POOLS:
        for m in re.finditer(rb'[^\0]+', d[p:q]):
            if p + m.start() not in hit: PROBLEMS.append('pool string without pointer: %x %r' % (p + m.start(), m.group()))
    left = [[p, q] for p, q in POOLS]; place = {}
    for x in sorted({j[1] for j in jobs}, key=lambda x: (-len(x), x)):
        for l in left:
            if l[1] - l[0] >= len(x) + 1: place[x] = l[0]; new[l[0]] = x + b'\0'; l[0] += len(x) + 1; break
        else: PROBLEMS.append('no room for %r' % x)
    for p, q in POOLS: b[p:q] = bytes(q - p)
    for o, x in new.items(): b[o:o + len(x)] = x
    for q, x, t in jobs:
        if x in place: struct.pack_into('<I', b, q, place[x] + B)
    elf.left = sum(q - p for p, q in left)
    # the rest: words with their own place, in groups found by hand
    P = 0
    for m in re.finditer(rb'(?<=\0)[\x20-\x7e\xa1-\xdf]{3,40}\0+', d[0x146C80:0x1E3000]):
        q = 0x146C80 + m.start(); t = m.group().rstrip(b'\0').decode('cp932')
        if inside(q + B) or NAMES[0] <= q < NAMES[1] or 0x14DF00 <= q < 0x159000 or 0x1B8560 <= q < 0x1C5000 or not KANA.search(t): continue
        e = other(t)
        if e: put(b, q, len(m.group()), e, 'word %x' % q); P += 1
        elif e is False: WORDS_LEFT.append((q + B, t))
    o = 0x2C5BA8 - B; assert text(d, o) == '\uff90\uff8a\uff72\uff7f\uff9e\uff78'; put(b, o, 8, 'Reserve', 'reserve')      # its place in the people list
    elf.words = P
    return bytes(b)
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); d = open(os.path.join(R, 'work', 'disc', 'SLPS_259.14'), 'rb').read()
    e = elf(d); assert len(e) == len(d); print('program ok, pool bytes left', elf.left, 'single words', elf.words); [scenario(raw(n), n) for n in range(0x84, 0xbc)]; print(len(PROBLEMS)); print('\n'.join(sorted({re.sub('^00..', '', p) for p in PROBLEMS})))
    f = font(raw(0x44d)); o = f.index(b'TX\0\0'); a = np.frombuffer(f, np.uint8, 512 * 64, o + 12); Image.fromarray((np.stack([a & 15, a >> 4], 1).reshape(128, 512) * 17).astype(np.uint8)).resize((1024, 256)).save(os.path.join(R, 'work', 's', 'small.png'))
    print('names', sum(len(x) + 1 for x in PLACE), 'of', NAMES[1] - NAMES[0]); print('; '.join('%s%s' % (k if width(machine(k)) > WM else '', machine(k)) for k in range(579))); print('; '.join(full(k) for k in range(276)))
