import json, re, os, sys, glob, importlib.util, collections
REPO = '/home/claude/ergs-ai-repo'
S = json.load(open('/home/claude/spec/specs.json'))
SPECK = {}  # slug -> spec key
for k in S:
    base = re.sub(r'-20\d\d$', '', k)
    SPECK[base] = k
SPECK.update({'gcse-construction-and-the-built-environment': 'gcse-construction-and-built-environment-2017', 'gcse-learning-for-life-and-work': 'gcse-learning-life-and-work-2017', 'gce-sports-science-and-the-active-leisure-industry': 'gce-sports-science-and-active-leisure-industry-2016'})
MINED = json.load(open('/home/claude/g2/mined2.json'))
def load(path):
    sp = importlib.util.spec_from_file_location('m', path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def norm(t):
    t = t.lower().replace('’', "'")
    t = re.sub(r"\(.*?\)", "", t)
    t = re.sub(r"^(the|an?)\s+", "", t.strip())
    t = re.sub(r"[^a-z0-9' ]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(?<=[a-z]{3})ies$", "y", t)
    return re.sub(r"(?<=[a-z]{3})s$", "", t)
FLAT = {}
def spec_pages(sk, names):
    if not sk: return []
    if sk not in FLAT: FLAT[sk] = [re.sub(r"[^a-z0-9]", "", ' '.join(l).lower()) for l in S[sk]['pages']]
    pages = []
    for n in names:
        n2 = re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*?\)", "", n.lower()))
        if len(n2) < 3: continue
        for i, t in enumerate(FLAT[sk]):
            if i >= 4 and n2 in t: pages.append(i + 1)
        if pages: break
    return sorted(set(pages))[:3]
def build(slug, verbose=True):
    m = load(f'/home/claude/g2/defs/{slug}.py')
    J = json.load(open(f'{REPO}/papers/{slug}.json'))
    tix = {t[1]: i for i, t in enumerate(J['topics'])}
    sk = SPECK.get(slug) or getattr(m, 'SPEC', None)
    mined = MINED.get(slug, {})
    mn = collections.defaultdict(list)
    for k, e in mined.items(): mn[norm(e['t'])].append(e)
    used = set(); out = []
    for topic, items in m.T.items():
        tp = tix.get(topic, -1)
        if tp < 0 and verbose: print('  ! unknown topic', topic)
        for it in items:
            names = it[0].split('|'); d = it[1]
            rows = []
            for n in names:
                nn = norm(n)
                keys = [k2 for k2 in mn if k2 == nn or (len(k2) >= 6 and (nn.startswith(k2 + ' ') or k2.startswith(nn + ' ')))]
                for k2 in keys:
                  for e in mn[k2]:
                    used.add(k2)
                    for r in e['rows']:
                        if r not in rows: rows.append(r)
            rows.sort(key=lambda r: -J['papers'][J['qs'][r][0]]['y'])
            out.append({'t': names[0], 'd': d, 'tp': tp, 'r': rows, 'sp': spec_pages(sk, [n for n in names if len(n) > 2])})
    miss = [mined_e['t'] for k2, es in mn.items() if k2 not in used for mined_e in es]
    return J, out, miss, sk
def _main():
    for slug in sys.argv[1:]:
        J, out, miss, sk = build(slug)
        print(slug, 'terms', len(out), 'examined', sum(1 for o in out if o['r']), 'in spec', sum(1 for o in out if o['sp']), 'spec', sk)
        print('  not in spec:', '; '.join(o['t'] for o in out if not o['sp']))
        print('  mined but not covered:', '; '.join(miss))

# ---------- sources: mark scheme > CCEA exam wording > CCEA fact file/glossary > own ----------
sys.path.insert(0, '/home/claude/g2')
import crop
HOSTDIR = {'https://popcorn483.github.io/ergs-papers-3/': '/home/claude/ergs-papers-3', 'https://popcorn483.github.io/ergs-papers-4/': '/home/claude/ergs-papers-4', 'https://popcorn483.github.io/ergs-papers-5/': '/home/claude/ergs-papers-5'}
def ffile(slug, J, pi, kind):
    return f'/home/claude/comb/{slug}/{pi}-{kind}.bin'
GLOSSTXT = {}
def gloss_docs(slug):
    if slug in GLOSSTXT: return GLOSSTXT[slug]
    out = []
    d = f'/home/claude/ergs-papers-3/papers/gloss/{slug}'
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            P = crop.lines(f'{d}/{f}')
            if P: out.append((int(f[1:-4]), P))
    GLOSSTXT[slug] = out; return out
def ff_find(slug, names):
    """find a term defined in CCEA's glossary docs -> (doc index, bands)"""
    for gi, P in gloss_docs(slug):
        for n in names:
            nn = re.sub(r"[^a-z0-9 ]", "", re.sub(r"\(.*?\)", "", n.lower())).strip()
            if len(nn) < 3: continue
            rx = re.compile(r"^(?:[•\-–]\s*)?(?:(?:the|an?)\s+)?" + re.escape(nn) + r"(?:s|es)?(?:\s*\([^)]*\))?\s*(?:is|are|means|refers to|describes|[:–\-=])(?:\s|$)|^(?:[•\-–]\s*)?" + re.escape(nn) + r"(?:s|es)?\s*$")
            for pn, (h, L) in enumerate(P, 1):
                for i, (y0, y1, x, txt) in enumerate(L):
                    tt = re.sub(r"[^a-z0-9 •:=\-–()]", "", txt.lower()).strip()
                    if rx.match(tt):
                        j = i + 1
                        while j < len(L) and j < i + 10 and L[j][2] > x + 3 and L[j][0] - L[j - 1][1] < (y1 - y0) * 1.2: j += 1
                        if j == i + 1 and not re.search(r"(is|are|means|:|–|-)\s", tt):  # heading-style: take following block
                            while j < len(L) and j < i + 10 and not rx.match(L[j][3].lower()) and (j == i + 1 or L[j][2] > x + 3 or len(L[j][3]) > 40): j += 1
                        return gi, [[pn, round(max(0, y0 / h - .006), 4), round(min(1, L[j - 1][1] / h + .006), 4)]]
    return None
def sources(slug, J, rows_hits):
    best = None
    for r, path, kind in sorted(rows_hits, key=lambda h: (h[2] == 'rev', -J['papers'][J['qs'][h[0]][0]]['y'])):
        q = J['qs'][r]; pi = q[0]; P = J['papers'][pi]
        if kind != 'rev' and P.get('ms') and q[9]:
            b = crop.find(ffile(slug, J, pi, 'm'), q[9], path)
            if b: return {'s': 'ms', 'p': pi, 'b': b, 'r': r}
        if kind == 'rev' and q[7] and not best:
            b = crop.find(ffile(slug, J, pi, 'q'), q[7], path)
            if b: best = {'s': 'q', 'p': pi, 'b': b, 'r': r}
    return best
def build_full(slug):
    m = load(f'/home/claude/g2/defs/{slug}.py')
    J = json.load(open(f'{REPO}/papers/{slug}.json'))
    tix = {t[1]: i for i, t in enumerate(J['topics'])}
    sk = SPECK.get(slug) or getattr(m, 'SPEC', None)
    mined = MINED.get(slug, {})
    mn = collections.defaultdict(list)
    for k, e in mined.items(): mn[norm(e['t'])].append(e)
    out = []; seen = set()
    for topic, items in m.T.items():
        tp = tix.get(topic, -1)
        for it in items:
            names = it[0].split('|')
            if norm(names[0]) in seen: continue
            seen.add(norm(names[0]))
            hits = []
            for n in names:
                nn = norm(n)
                for k2 in [k2 for k2 in mn if k2 == nn or (len(k2) >= 6 and (nn.startswith(k2 + ' ') or k2.startswith(nn + ' ')))]:
                    for e in mn[k2]:
                        for h in e.get('hits', []):
                            if h not in hits: hits.append(h)
            rows = sorted({h[0] for h in hits}, key=lambda r: -J['papers'][J['qs'][r][0]]['y'])
            e = {'t': names[0], 'd': it[1], 'tp': tp, 'r': rows, 'sp': spec_pages(sk, names)}
            src = sources(slug, J, hits)
            if not src or src['s'] != 'ms':
                f = ff_find(slug, names)
                if f: src = {'s': 'ff', 'g': f[0], 'b': f[1]}
            if src: e['c'] = src
            out.append(e)
    return J, out, sk

FF = json.load(open('/home/claude/spec/ff.json'))
def ff2_find(sk, names):
    """definition sentence for a term inside CCEA fact files -> (doc index, title, url, bands)"""
    docs = FF.get(sk) or {}
    best = None
    for n in names:
        nn = re.sub(r"\(.*?\)", "", n).strip()
        if len(nn) < 3: continue
        rx = re.compile(r"^\s*(?:[•\-–▪●o]\s*)?(?:\d+[.)]\s*)?(?:(?:the|an?)\s+)?" + re.escape(nn) + r"(?:s|es)?\s*(?:\([^)]{1,30}\)\s*)?(?:(?:is|are)\s+(?:defined as|the|a|an|when|where|how|any)\b|means\b|refers to\b|describes\b|can be defined as\b|[:–—]\s*(?=[A-Za-z(])|-\s+(?=[A-Za-z(]))", re.I)
        for di, doc in docs.items():
            for pn, (h, L) in enumerate(doc['pages'], 1):
                for i, (t, b, x, txt) in enumerate(L):
                    m = rx.search(txt)
                    if not m or len(txt) - m.end() < 8 and i + 1 >= len(L): continue
                    after = txt[m.end():].strip().lower()
                    if re.search(r"[→=]", txt) or re.match(r"(huge|big|great|good|very|major|important|key|common|popular|useful|serious|growing|real|problem|remember|for regular|take|check|see|note)\b", after) or re.match(r"^\d", after): continue
                    j = i; rest = txt[m.end():]
                    while '.' not in rest and j + 1 < len(L) and j < i + 3 and L[j + 1][0] - L[j][1] < (b - t) * 1.3 and L[j + 1][2] >= x - 2 and not re.match(r"^\s*(?:[•\-–▪●]\s*|\d+[.)]\s*)?[A-Z][\w ()'/-]{1,40}\s*(?:[:–—]|\s-\s)", L[j + 1][3]):
                        j += 1; rest = L[j][3]
                    if len(' '.join(l[3] for l in L[i:j + 1])) - m.end() < 12: continue
                    cand = (int(di), doc['t'], doc['h'], [[pn, round(max(0, t / h - .006), 4), round(min(1, L[j][1] / h + .008), 4)]], j - i)
                    if best is None or cand[4] < best[4]: best = cand
                    break
        if best: return best
    return best

OLD = {}
for _f in ('defs1', 'defs2', 'defs3', 'defs4'):
    _m = load(f'/home/claude/{_f}.py')
    for _s, _v in _m.D.items(): OLD.setdefault(_s, {}).update(_v)
def build_all(slug):
    m = load(f'/home/claude/g2/defs/{slug}.py')
    T = {k: list(v) for k, v in m.T.items()}
    have = {norm(n) for v in T.values() for it in v for n in it[0].split('|')}
    ex = [(v[0] + '|' + k, v[1]) for k, v in OLD.get(slug, {}).items() if v and v[0] != '=' and norm(v[0]) not in have and norm(k) not in have]
    _X = {}; exec(open('/home/claude/g2/defs/_extras.py').read(), _X)
    ex += [it for it in _X['E'].get(slug, []) if norm(it[0].split('|')[0]) not in have]
    if ex: T.setdefault('_extra', []).extend(ex)
    J = json.load(open(f'{REPO}/papers/{slug}.json'))
    tix = {t[1]: i for i, t in enumerate(J['topics'])}
    sk = SPECK.get(slug)
    mn = collections.defaultdict(list)
    for k, e in MINED.get(slug, {}).items(): mn[norm(e['t'])].append(e)
    out = []; seen = set(); used = set()
    for topic, items in T.items():
        tp = tix.get(topic, -1)
        for it in items:
            names = [n for n in it[0].split('|') if n]
            if norm(names[0]) in seen: continue
            seen.add(norm(names[0]))
            hits = []
            for n in names:
                nn = norm(n)
                for k2 in [k2 for k2 in mn if k2 == nn or (len(k2) >= 6 and (nn.startswith(k2 + ' ') or k2.startswith(nn + ' ')))]:
                    used.add(k2)
                    for e in mn[k2]:
                        for h in e.get('hits', []):
                            if h not in hits: hits.append(h)
            rows = sorted({h[0] for h in hits}, key=lambda r: -J['papers'][J['qs'][r][0]]['y'])
            e = {'t': names[0], 'd': it[1], 'tp': tp, 'r': rows}
            sp = spec_pages(sk, names)
            if sp: e['sp'] = sp
            src = None
            for r, path, kind in sorted(hits, key=lambda h: -J['papers'][J['qs'][h[0]][0]]['y']):
                q = J['qs'][r]; pi = q[0]; P = J['papers'][pi]
                if kind != 'rev' and P.get('ms') and q[9]:
                    b = crop.find(ffile(slug, J, pi, 'm'), q[9], path)
                    if b: src = {'s': 'ms', 'p': pi, 'b': b, 'r': r}; break
            if not src:
                f = ff_find(slug, names)
                if f: src = {'s': 'gl', 'g': f[0], 'b': f[1]}
            if not src and sk:
                f = ff2_find(sk, names)
                if f: src = {'s': 'ff', 'fk': sk, 'fi': f[0], 'ft': f[1], 'fu': f[2], 'b': f[3]}
            if not src:
                for r, path, kind in sorted(hits, key=lambda h: -J['papers'][J['qs'][h[0]][0]]['y']):
                    q = J['qs'][r]; pi = q[0]
                    if kind == 'rev' and q[7]:
                        b = crop.find(ffile(slug, J, pi, 'q'), q[7], path)
                        if b: src = {'s': 'q', 'p': pi, 'b': b, 'r': r}; break
            if src: e['c'] = src
            out.append(e)
    miss = sorted({e['t'] for k2, es in mn.items() if k2 not in used for e in es})
    return J, out, miss, getattr(m, 'OTHER', None)
