import json, collections, importlib.util, os
REPO = '/home/claude/ergs-ai-repo'
D = {}
for f in ('defs1', 'defs2', 'defs3'):
    sp = importlib.util.spec_from_file_location(f, f'/home/claude/{f}.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for s, v in m.D.items(): D.setdefault(s, {}).update(v)
EXTRA = {  # second term in a "define X and Y" question
 ('gce-biology', 'radial symmetry and bilateral symmetry'): ['bilateral symmetry'],
 ('gce-digital-technology', 'data and information'): ['information'],
 ('gce-physics', 'activity and the decay constant'): ['decay constant'],
 ('gcse-religious-studies', 'natural and moral evil'): ['moral evil'],
 ('gcse-technology-and-design', 'market pull and technology push'): ['technology push'],
 ('gce-life-and-health-sciences', 'empirical formula and molecular formula'): ['molecular formula'],
 ('gce-technology-and-design', 'mechanical properties of elasticity and plasticity'): ['plasticity'],
}
D['gce-life-and-health-sciences']['molecular formula'] = ('Molecular formula', 'The actual number of atoms of each element in one molecule of a compound.')
D['gce-technology-and-design']['plasticity'] = ('Plasticity', 'The ability of a material to be permanently deformed without breaking.')
T = json.load(open('/home/claude/terms_clean.json'))
idx = json.load(open(f'{REPO}/papers/index.json'))
missing = []
for s, terms in T.items():
    defs = D.get(s, {}); J = json.load(open(f'{REPO}/papers/{s}.json'))
    ent = collections.OrderedDict()
    def canon(k):
        seen = set()
        while k in defs and defs[k] and defs[k][0] == '=' and k not in seen: seen.add(k); k = defs[k][1]
        return k
    def add(k, rows):
        k = canon(k)
        if k not in defs: missing.append((s, k)); return
        if defs[k] is None: return
        e = ent.setdefault(k, {'t': defs[k][0], 'd': defs[k][1], 'r': []})
        for r in rows:
            if r not in e['r']: e['r'].append(r)
    for k, rows in terms.items():
        add(k, rows)
        for x in EXTRA.get((s, k), []): add(x, rows)
    out = []
    for k, e in ent.items():
        tps = collections.Counter(J['qs'][r][5] for r in e['r'] if J['qs'][r][5] >= 0)
        e['r'].sort(key=lambda r: -J['papers'][J['qs'][r][0]]['y'])
        out.append({'t': e['t'], 'd': e['d'], 'tp': tps.most_common(1)[0][0] if tps else -1, 'r': e['r']})
    out.sort(key=lambda e: e['t'].lower())
    os.makedirs(f'{REPO}/papers/gloss', exist_ok=True)
    json.dump({'s': J['s'], 'l': J['l'], 'terms': out}, open(f'{REPO}/papers/gloss/{s}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    J['gloss'] = 1; json.dump(J, open(f'{REPO}/papers/{s}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    print(s, len(out))
print('MISSING', missing)
