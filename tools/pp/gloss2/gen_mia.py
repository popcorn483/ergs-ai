import json, re, sys, collections
sys.argv = ['x']; exec(open('/home/claude/g2/build.py').read())
X = {}; exec(open('/home/claude/g2/mia_terms.py').read(), X)
def rxdef(nn):
    return re.compile(r"^\s*(?:[•\-–▪●]\s*)?(?:(?:the|an?)\s+)?" + re.escape(nn) + r"(?:s|es)?\s*(?:\([^)]{1,30}\)\s*)?(?:(?:is|are)\s+(?:defined as|the|a|an|when|where|how|any)\b|means\b|refers to\b|describes\b|[:–—]\s*(?=[A-Za-z(])|-\s+(?=[A-Za-z(]))", re.I)
MSL = {}
def ms_find(slug, J, ns):
    for pi, p in sorted(enumerate(J['papers']), key=lambda x: -x[1]['y']):
        key = (slug, pi)
        if key not in MSL: MSL[key] = crop.lines(ffile(slug, J, pi, 'm')) or []
        P = MSL[key]
        for n in ns:
            nn = re.sub(r"\(.*?\)", "", n).strip()
            if len(nn) < 3: continue
            rx = rxdef(nn)
            for pn, (h, L) in enumerate(P, 1):
                if pn < 4: continue
                for i, (t, b, x, txt) in enumerate(L):
                    m = rx.search(txt)
                    if not m or m.start() > 4 or re.search(r"minutes\)|used (throughout|to|in|for)|\bis used\b", txt) or len(txt) - m.end() < 20: continue
                    j = i
                    while j + 1 < len(L) and j < i + 6 and L[j + 1][0] - L[j][1] < (b - t) * 1.4 and L[j + 1][2] > x + 3 and not re.match(r"^\s*[•]", L[j + 1][3]): j += 1
                    rr = next((ri for ri, q in enumerate(J['qs']) if q[0] == pi and any(bb[0] == pn for bb in (q[9] or []))), None)
                    if rr is None: continue
                    return {'s': 'ms', 'p': pi, 'b': [[pn, round(max(0, t / h - .006), 4), round(min(1, L[j][1] / h + .007), 4)]], 'r': rr}
    return None
def okdef(sk, f):
    doc = FF[sk][str(f[0])]; pn, t, b = f[3][0]; h, L = doc['pages'][pn - 1]
    txt = ' '.join(l[3] for l in L if l[0] >= t * h - 1 and l[1] <= b * h + 1)
    rest = re.split(r"[:–—-]\s|\bis\b|\bare\b|\bmeans\b", txt, maxsplit=1)[-1].strip()
    if re.search(r"http|www\.|INTRODUCTION", txt) or len(rest) < 25 or re.match(r"^[A-Z][a-z]+ [A-Z][a-z]+\s*(/|$)", rest) or sum(c.isupper() for c in rest[:30]) > 15: return False
    return True
def ctx_find(sk, ns):
    docs = FF.get(sk) or {}
    for n in ns:
        nn = re.sub(r"\(.*?\)", "", n).strip()
        if len(nn) < 4: continue
        head = re.compile(r"^\s*(?:[•\-–]\s*)?" + re.escape(nn) + r"(?:s|es)?(?:\s+shots?)?\s*:?\s*$", re.I)
        sent = re.compile(r"^\s*(?:[•\-–]\s*)?(?:(?:the|an?)\s+)?" + re.escape(nn) + r"(?:s|es)?(?:\s+shots?)?\s+(?:is|are|was|were|can|creates?|gives?|shows?|keeps?|helps?|uses?|involves?|refers?|occurs?|happens?)\b", re.I)
        for mode in ('head', 'sent'):
            for di, doc in docs.items():
                for pn, (h, L) in enumerate(doc['pages'], 1):
                    for i, (t, b, x, txt) in enumerate(L):
                        if re.search(r"(?i)contents|glossary|http|www\.|pg \d", txt): continue
                        if mode == 'head' and head.match(txt) and i + 1 < len(L) and len(L[i + 1][3]) > 40:
                            j = i + 1
                            while j + 1 < len(L) and j < i + 4 and not re.search(r"[.!?]\s*$", L[j][3]) and L[j + 1][0] - L[j][1] < (b - t) * 1.5: j += 1
                            return int(di), doc['t'], doc['h'], [[pn, round(max(0, t / h - .006), 4), round(min(1, L[j][1] / h + .007), 4)]]
                        if mode == 'sent' and sent.match(txt):
                            j = i
                            while j + 1 < len(L) and j < i + 3 and not re.search(r"[.!?]\s*$", L[j][3]) and L[j + 1][0] - L[j][1] < (b - t) * 1.5: j += 1
                            return int(di), doc['t'], doc['h'], [[pn, round(max(0, t / h - .006), 4), round(min(1, L[j][1] / h + .007), 4)]]
    return None
for lvl, slug, sk in (('gcse', 'gcse-moving-image-arts', 'gcse-moving-image-arts-2017'), ('gce', 'gce-moving-image-arts', 'gce-moving-image-arts-2016')):
    J = json.load(open(f'{REPO}/papers/{slug}.json')); tix = {t[1]: i for i, t in enumerate(J['topics'])}
    mn = collections.defaultdict(list)
    for k, e in MINED.get(slug, {}).items(): mn[norm(re.sub(r'^(what is meant by|what) (the )?', '', e['t'], flags=re.I))].append(e)
    out = []; seen = set()
    for topic, groups in X['LEVELS'][lvl]:
        tp = tix.get(topic, -1)
        if lvl == 'gce' and topic == 'AS: Analysing suspense sequences': topic_name = 'Film language (all sequence-analysis questions)'
        for go, (sub, items) in enumerate(groups.items()):
            for term, d in items:
                ns = term.split('|')
                if norm(ns[0]) in seen: continue
                seen.add(norm(ns[0]))
                hits = []
                for n in ns:
                    for e in mn.get(norm(n), []): hits += [h for h in e.get('hits', []) if h not in hits]
                rows = sorted({h[0] for h in hits}, key=lambda r: -J['papers'][J['qs'][r][0]]['y'])
                e = {'t': ns[0], 'd': d, 'tp': tp if not (lvl == 'gce' and topic == 'AS: Analysing suspense sequences') else -1, 'r': rows, 'g': sub, 'go': go}
                if lvl == 'gce': e['st'] = 'A2' if topic.startswith('A2') else ('AS' if topic.startswith('AS:') and tp >= 0 else '')
                if not e.get('st') or e['tp'] < 0: e.pop('st', None)
                sp = spec_pages(sk, ns)
                if sp: e['sp'] = sp
                src = None
                for r, path, kind in sorted(hits, key=lambda h: -J['papers'][J['qs'][h[0]][0]]['y']):
                    q = J['qs'][r]; pi = q[0]
                    if kind != 'rev' and q[9]:
                        b = crop.find(ffile(slug, J, pi, 'm'), q[9], path)
                        if b: src = {'s': 'ms', 'p': pi, 'b': b, 'r': r}; break
                if not src:
                    f = ff2_find(sk, ns)
                    if f and okdef(sk, f): src = {'s': 'ff', 'fk': sk, 'fi': f[0], 'ft': f[1], 'fu': f[2], 'b': f[3]}
                if not src: src = ms_find(slug, J, ns)
                if not src:
                    f = ctx_find(sk, ns)
                    if f: src = {'s': 'ff', 'fk': sk, 'fi': f[0], 'ft': f[1], 'fu': f[2], 'b': f[3], 'x': 1}
                if src and not (src['s'] == 'ff' and ns[0] in ('Production', 'Realism', 'Screenplay', 'Costume', 'Director', 'Ellipsis', 'Voice-over', 'Deep focus')): e['c'] = src
                out.append(e)
    json.dump({'out': out, 'miss': [], 'other': 'Film language (all sequence-analysis questions)' if lvl == 'gce' else None}, open(f'/home/claude/g2/out/{slug}.json', 'w'), ensure_ascii=False)
    print(slug, len(out), collections.Counter(o.get('c', {}).get('s', 'own') for o in out))
