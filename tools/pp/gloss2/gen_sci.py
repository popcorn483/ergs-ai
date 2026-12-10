import json, re, importlib.util, sys
sys.argv = ['x']; exec(open('/home/claude/g2/build.py').read().split('# ---------- sources')[0])
def L(s): return load(f'/home/claude/g2/defs/{s}.py').T
B, C, P = L('gcse-biology'), L('gcse-chemistry'), L('gcse-physics')
old = {}
for f in ('defs1', 'defs2', 'defs3', 'defs4'):
    m = load(f'/home/claude/{f}.py')
    for s, v in m.D.items(): old.setdefault(s, {}).update(v)
def inspec(sk, it): return bool(spec_pages(sk, it[0].split('|')))
def minedin(slug, it):
    M = MINED.get(slug, {}); names = {norm(n) for n in it[0].split('|')}
    return any(norm(e['t']) in names for e in M.values())
def oldx(slug, have):
    out = []
    for k, v in old.get(slug, {}).items():
        if v and v[0] != '=' and norm(v[0]) not in have and norm(k) not in have: out.append((v[0] + ('|' + k if k.lower() != v[0].lower() else ''), v[1]))
    return out
# Double Award: same topic names as triple
sk = SPECK['gcse-science-double-award']; DA = {}
for src in (B, C, P):
    for tp, items in src.items(): DA[tp] = [it for it in items if inspec(sk, it) or minedin('gcse-science-double-award', it)]
have = {norm(it[0].split('|')[0]) for v in DA.values() for it in v}
DA['_extra'] = oldx('gcse-science-double-award', have)
# Single Award
sk2 = SPECK['gcse-science-single-award']
MAP = {'Cells': 'Biology: cells, body systems and health', 'Nutrition and health': 'Biology: cells, body systems and health', 'Enzymes and digestion': 'Biology: cells, body systems and health', 'Breathing and respiration': 'Biology: cells, body systems and health', 'Nervous system and hormones': 'Biology: cells, body systems and health', 'Osmosis and plant transport': 'Biology: cells, body systems and health', 'Circulatory system': 'Biology: cells, body systems and health', 'Health, disease and defence': 'Biology: cells, body systems and health',
 'Photosynthesis and plants': 'Biology: genetics and ecology', 'Ecology and energy flow': 'Biology: genetics and ecology', 'DNA and genetic engineering': 'Biology: genetics and ecology', 'Cell division and genetics': 'Biology: genetics and ecology', 'Reproduction and fertility': 'Biology: genetics and ecology', 'Variation and natural selection': 'Biology: genetics and ecology',
 'Organic chemistry': 'Chemistry: earth and organic chemistry', 'Gas chemistry and the atmosphere': 'Chemistry: earth and organic chemistry',
 'Motion': 'Physics: forces, radioactivity and space', 'Forces': 'Physics: forces, radioactivity and space', 'Atomic and nuclear physics': 'Physics: forces, radioactivity and space', 'Space physics': 'Physics: forces, radioactivity and space'}
SA = {}
for src, dflt in ((B, None), (C, 'Chemistry: atoms, materials and reactions'), (P, 'Physics: energy, electricity and waves')):
    for tp, items in src.items():
        t2 = MAP.get(tp, dflt)
        SA.setdefault(t2, []).extend(it for it in items if inspec(sk2, it) or minedin('gcse-science-single-award', it))
have = {norm(it[0].split('|')[0]) for v in SA.values() for it in v}
SA['_extra'] = oldx('gcse-science-single-award', have)
# Life and Health Sciences
GB, GC, GP = L('gce-biology'), L('gce-chemistry'), L('gce-physics')
sk3 = SPECK['gce-life-and-health-sciences']; LH = {'Biology': [], 'Chemistry': [], 'Physics': [], 'Health science': []}
for src, t in ((GB, 'Biology'), (GC, 'Chemistry'), (GP, 'Physics')):
    for items in src.values(): LH[t].extend(it for it in items if inspec(sk3, it) or minedin('gce-life-and-health-sciences', it))
have = {norm(it[0].split('|')[0]) for v in LH.values() for it in v}
LH['Health science'] = oldx('gce-life-and-health-sciences', have)
for slug, T in (('gcse-science-double-award', DA), ('gcse-science-single-award', SA), ('gce-life-and-health-sciences', LH)):
    open(f'/home/claude/g2/defs/{slug}.py', 'w').write('T = ' + repr(T) + '\n')
    print(slug, {k: len(v) for k, v in T.items()})
