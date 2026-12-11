import json, glob, os, re
REPO = '/home/claude/ergs-ai-repo'; H5 = 'https://popcorn483.github.io/ergs-papers-5/'
exec(open('/home/claude/g2/build.py').read().split('MINED =')[0].split('S = json.load')[0])
S = json.load(open('/home/claude/spec/specs.json'))
SPECK = {re.sub(r'-20\d\d$', '', k): k for k in S}
SPECK.update({'gcse-construction-and-the-built-environment': 'gcse-construction-and-built-environment-2017', 'gcse-learning-for-life-and-work': 'gcse-learning-life-and-work-2017', 'gce-sports-science-and-the-active-leisure-industry': 'gce-sports-science-and-active-leisure-industry-2016'})
tot = 0
PM = json.load(open('/home/claude/g2/ffpages.json'))
for f in sorted(glob.glob('/home/claude/g2/out/*.json')):
    slug = os.path.basename(f)[:-5]; O = json.load(open(f))
    J = json.load(open(f'{REPO}/papers/{slug}.json'))
    cd = {int(c['u'].rsplit('/g', 1)[1][:-4]): c['u'] for c in J.get('cdocs', [])}
    terms = []
    for o in O['out']:
        e = {'t': o['t'], 'd': o['d'], 'tp': o['tp'], 'r': o['r']}
        if o.get('sp'): e['sp'] = o['sp']
        if o.get('g'): e['g'] = o['g']; e['go'] = o.get('go', 0)
        if o.get('st'): e['st'] = o['st']
        c = o.get('c')
        if c:
            if c['s'] in ('ms', 'q'): e['c'] = {'s': c['s'], 'p': c['p'], 'b': c['b'], 'r': c['r']}
            elif c['s'] == 'gl' and c['g'] in cd: e['c'] = {'s': 'gl', 'u': cd[c['g']], 'b': c['b']}
            elif c['s'] == 'ff':
                pl = PM[f"{c['fk']}|{c['fi']}"]
                e['c'] = {'s': 'ff', 'u': f"{H5}papers/ff/{c['fk']}/{c['fi']}.bin", 'ft': c['ft'], 'b': [[pl.index(b[0]) + 1, round(max(0, b[1] - .006), 4), round(min(1, b[2] + .007), 4)] for b in c['b']]}
                if c.get('x'): e['c']['x'] = 1
        terms.append(e)
    sk = SPECK.get(slug)
    G = {'s': J['s'], 'l': J['l'], 'terms': terms}
    if O.get('other'): G['other'] = O['other']
    if sk: G['spec'] = f'{H5}papers/spec/{sk}.bin'
    json.dump(G, open(f'{REPO}/papers/gloss/{slug}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    J['gloss'] = 1; json.dump(J, open(f'{REPO}/papers/{slug}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    tot += len(terms)
print('terms', tot, 'files', len(glob.glob(REPO + '/papers/gloss/g*.json')))
