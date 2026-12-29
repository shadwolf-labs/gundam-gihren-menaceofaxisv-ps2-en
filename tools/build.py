"""Puts all English into test_j.iso.   build.py [mark]   mark: dialogue without English shows its file number (test aid)"""
import collections, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools'))
from multiprocessing import Pool
import dialog, disc, drawn, help, pages, plates, psetw, script, small, boxes, props, texts, ui
CELLS = 20          # longest line: 440 pixels (the original goes up to 26 cells, mostly 20)
def talk(a):
    n, tx = a; b = open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read(); new = {}; warn = []
    for (w, d), en in zip(dialog.dialogues(b), tx):
        if en is None: continue
        new[w], k = dialog.make(d, en, CELLS); old = dialog.parts(d)[3][0]
        if k > max(old, 3): warn.append((n, k, old))
    return n, dialog.replace(b, new) if new else None, warn
def raw(n): return open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read()
def names_(f):
    """one file of drawn names and database texts"""
    a, w = drawn.files(raw, f); b, v = texts.files(set(f)); out = {}
    for n in f:
        new = {**a.get(n, {}), **b.get(n, {})}
        if not new: continue
        d = raw(n)
        if 0x9f4 <= n < 0xd4b:
            for o, (bits, p) in ui.pics(d).items():
                if p.shape == (24, 173): new[o] = ui.label(p, '@38,0,135,24:Show/Hide')[0]
        out[n] = psetw.replace_pics(d, new)
    return out, w + v
def raw_elf(): return open(os.path.join(R, 'work', 'disc', 'SLPS_259.14'), 'rb').read()
def part(m): return {'props': props, 'boxes': boxes, 'help': help, 'pages': pages, 'plates': plates}[m].files(raw)
def stamp(*mods):
    """hash of these tools, of all our tools they import, and of every text file they name"""
    import hashlib, re
    todo = list(mods); seen = set(); h = hashlib.sha1()
    while todo:
        m = todo.pop(); f = os.path.join(R, 'tools', m + '.py')
        if m in seen or not os.path.exists(f): continue
        seen.add(m); s = open(f, encoding='utf-8').read(); todo += [x.split()[0] for l in re.findall(r'(?:^|;|:)\s*(?:import|from) +([^;\n]+)', s, re.M) for x in re.split(r'[,]| import ', l) if x.split()]
    files = set()
    for m in sorted(seen):
        s = open(os.path.join(R, 'tools', m + '.py'), 'rb').read(); h.update(s)
        files |= {x.decode() for x in re.findall(rb'[A-Za-z0-9_]+\.(?:txt|tsv|pkl)', s)}
        if m == 'script': files |= {'en/' + x for x in os.listdir(os.path.join(R, 'script', 'en'))}
    for x in sorted(files):
        f = os.path.join(R, 'script', x)
        if os.path.isfile(f): h.update(x.encode() + open(f, 'rb').read())
    return h.hexdigest()
def kept(name, key):
    """finished drawings of an earlier build, if nothing they depend on has changed"""
    import pickle
    f = os.path.join(R, 'work', 'kept_%s.pkl' % name)
    if os.path.exists(f):
        k, v = pickle.load(open(f, 'rb'))
        if k == key: return v
def keep(name, key, v):
    import pickle; f = os.path.join(R, 'work', 'kept_%s.pkl' % name); pickle.dump((key, v), open(f + '.t', 'wb')); os.replace(f + '.t', f); return v
def elf():
    P = []; N = 82; PVT, NONE, CPL, M, SGT, TWO, ONE, LT, CPT, MAJ, COL, GEN = range(N, N + 12)      # ranks: pairs of pieces, as in the PS1 project
    P.append((0x2C89F8, b''.join(x.to_bytes(4, 'little') for p in [(PVT, NONE), (CPL, NONE), (SGT, NONE), (SGT, M), (TWO, LT), (ONE, LT), (CPT, NONE), (MAJ, NONE), (LT, COL), (COL, NONE), (M, GEN), (LT, GEN), (GEN, NONE)] for x in p)))
    d = raw_elf()
    for i in (0, 4, 7, 65): a = 0x25AAD0 + 12 * i; x = d[a - 0xFF000:a - 0xFF000 + 12]; assert x[7] == 34; P += [(a + 4, x[7:8]), (a + 7, x[4:5])]      # plan names in two words: Operation + V / Odessa / Star One / Stardust
    import banner, phase, saves, wipe; return P + banner.elf(raw) + saves.elf(d) + phase.patch(d) + wipe.patch(d)
def blocks(a, b, gap=64):
    """changed stretches [(file offset, bytes)]"""
    x = [i for i in range(0, len(a), 64) if a[i:i + 64] != b[i:i + 64]]; out = []
    for i in x:
        if out and out[-1][1] == i: out[-1][1] = i + 64
        else: out.append([i, i + 64])
    return [(p - 0x1000 + 0x100000, b[p:q]) for p, q in out]
def main():
    E = script.english(); T = collections.defaultdict(list); mark = 'mark' in sys.argv
    for r in script.japanese():
        if r[4] == 'talk': T[r[0]].append(E.get(script.key(r[5]), '#%04x' % r[0] if mark else None))
    ns = list(range(0x693, 0xd9a)); ch = [ns[i::24] for i in range(24)]
    M = ('help', 'boxes', 'pages', 'props', 'plates'); K = {m: stamp(m) for m in M}; K['names'] = stamp('build', 'drawn', 'texts', 'ui', 'psetw'); Q = {m: kept(m, K[m]) for m in M}; nm = kept('names', K['names'])
    with Pool(6) as q:
        j = None if nm else q.map_async(names_, ch); J = {m: q.apply_async(part, (m,)) for m in M if not Q[m]}; res = q.map(talk, sorted(T.items()), 32)
        if j: nm = keep('names', K['names'], j.get())
        for m, x in J.items(): Q[m] = keep(m, K[m], x.get())
    files = {n: b for n, b, w in res if b}; W = [x for r in res for x in r[2]]; print(len(files), 'dialogue files,', len(W), 'longer than the original', W[:12]); 
    n_ = {k: v for a, _ in nm for k, v in a.items()}; files.update(n_); print(len(n_), 'name files', sorted({x for _, w in nm for x in w})); Z, zw = Q['props']; U, w = ui.files(lambda n: Z[n] if n == 0x692 else raw(n)); import title, banner; U[0x9ea] = title.credit(title.logo(U[0x9ea])); banner.apply(raw, U); files.update(U); print(len(U), 'interface files', w); 
    d = open(os.path.join(R, 'work', 'disc', 'SLPS_259.14'), 'rb').read(); e = small.elf(d); files[0x44d] = small.font(raw(0x44d))
    for n in range(0x84, 0xbc): files[n] = small.scenario(raw(n), n)
    files.update({**Z, **{n: U[n] for n in U if n in Z}}); print(len(Z), 'proposals', zw)
    z, w = Q['boxes']; files.update(z); print(len(z), 'boxes', w)
    z, w = Q['help']; files.update(z); print(len(z), 'help pages and campaign cards', w)
    z, w = Q['plates']; files.update(z); print(len(z), 'character plates', w)
    z, w = Q['pages']; files.update(z); print(len(z), 'endings, staff roll and chapter titles', w)
    print('small names', small.PROBLEMS); disc.write(files, blocks(d, e) + elf())
if __name__ == '__main__': main()
