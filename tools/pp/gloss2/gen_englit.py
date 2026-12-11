import json, re, sys
sys.argv = ['x']; exec(open('/home/claude/g2/build.py').read())
X = {}; exec(open('/home/claude/g2/englit_terms.py').read(), X); GR = {}; exec(open('/home/claude/g2/englit_groups.py').read(), GR); GR = GR['G']
slug = 'gce-english-literature'; sk = 'gce-english-literature-2016'
REPO = '/home/claude/ergs-ai-repo'
J = json.load(open(f'{REPO}/papers/{slug}.json'))
TQ = json.load(open('/home/claude/qtm2/gce-english-literature.json'))
# 1. topics = ERGS set texts; reassign questions
names = [t[0] for t in X['TOPICS']] + ['Other set texts (not studied at ERGS)']
OTHER = len(names) - 1
RX = [(0, 'AS1', r'Frost|Heaney'), (1, 'AS1', r'Streetcar|Williams'), (2, 'AS2', r'Frankenstein|Shelley'), (3, 'A21', r'Othello'), (4, 'A22', r'Donne'), (5, 'A22', r'[Uu]nseen')]
J['topics'] = [['*', n] for n in names]
c = [0] * len(names)
for i, q in enumerate(J['qs']):
    u = J['papers'][q[0]]['u']; t = TQ.get(str(i), [''])[0]
    tp = next((k for k, uu, r in RX if uu == u and re.search(r, t)), OTHER)
    q[5] = tp; q[6] = -1; c[tp] += 1
print(dict(zip(names, c)))
json.dump(J, open(f'{REPO}/papers/{slug}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
# 2. glossary from the matching CCEA eGuides / fact files
F = FF[sk]
GPAGES = {}
def gpages(di):
    if di not in GPAGES:
        P = F[di]['pages']; st = next((i for i, (h, L) in enumerate(P) if any(re.match(r"(?i)^\s*(general )?glossary", l[3]) for l in L)), None)
        GPAGES[di] = set(range(st, len(P))) if st is not None else set()
    return GPAGES[di]
def doc_find(docs, n):
    nn = re.sub(r"\(.*?\)", "", n).strip()
    if len(nn) < 3: return None
    rx_c = re.compile(r"^\s*(?:[•\-–]\s*)?" + re.escape(nn) + r"(?:\s*\([^)]*\))?\s*(?::|–|—|\s-\s)\s*\S", re.I)
    rx_g = re.compile(r"^\s*(?:[•\-–]\s*)?" + re.escape(nn) + r"(?:\s*\([^)]*\))?\s+\S", re.I)
    for di in docs:
        P = F[di]['pages']; gp = gpages(di)
        for pn, (h, L) in enumerate(P, 1):
            for i, (t, b, x, txt) in enumerate(L):
                ok = rx_c.match(txt) or ((pn - 1) in gp and rx_g.match(txt)) or (re.match(r"^\s*[•]", txt) and rx_g.match(txt) and re.search(r"(?i)\b(a|an|the)\b", txt[len(nn) + 3:len(nn) + 12]))
                if not ok: continue
                j = i
                while j + 1 < len(L) and j < i + 6 and L[j + 1][0] - L[j][1] < (b - t) * 1.4 and L[j + 1][2] > x + 3: j += 1
                return di, F[di]['t'], [[pn, round(max(0, t / h - .006), 4), round(min(1, L[j][1] / h + .007), 4)]]
    return None
def doc_ctx(docs, n):
    docs = [d for d in docs if d.startswith('10') or d == '5'][:1] or docs[:1]
    nn = re.sub(r"\(.*?\)", "", n).split(':')[0].strip()
    if len(nn) < 4: return None
    head = re.compile(r"^\s*" + re.escape(nn) + r"s?\b.{0,25}$", re.I)
    word = re.compile(r"\b" + re.escape(nn) + r"(?:s|es|ism)?\b", re.I)
    for mode in ('head', 'word'):
        for di in docs:
            P = F[di]['pages']
            for pn, (h, L) in enumerate(P, 1):
                for i, (t, b, x, txt) in enumerate(L):
                    if re.search(r"(?i)key terms|glossary|pg \d|answer booklet", txt): continue
                    if mode == 'head' and head.match(txt) and i + 1 < len(L):
                        j = i + 1
                        while j + 1 < len(L) and j < i + 7 and L[j + 1][0] - L[j][1] < (b - t) * 1.5: j += 1
                        return di, F[di]['t'], [[pn, round(max(0, t / h - .006), 4), round(min(1, L[j][1] / h + .007), 4)]]
                    if mode == 'word' and word.search(txt) and len(txt) > 30:
                        i0 = i
                        while i0 > 0 and i0 > i - 2 and not re.search(r"[.!?]\s*$", L[i0 - 1][3]) and t - L[i0 - 1][1] < (b - t) * 1.5: i0 -= 1
                        j = i
                        while j + 1 < len(L) and j < i + 3 and not re.search(r"[.!?]\s*$", L[j][3]) and L[j + 1][0] - L[j][1] < (b - t) * 1.5: j += 1
                        return di, F[di]['t'], [[pn, round(max(0, L[i0][0] / h - .006), 4), round(min(1, L[j][1] / h + .007), 4)]]
    return None
out = []
for tp, (topic, docs, items) in enumerate(X['TOPICS']):
    for term, d in items:
        ns = term.split('|'); e = {'t': ns[0], 'd': d, 'tp': tp, 'r': []}
        sub = [k for k, v in GR.get(topic, {}).items() if ns[0] in v]
        e['g'] = sub[0] if sub else 'General terminology'
        e['st'] = 'AS' if topic.startswith('AS') else 'A2'
        e['go'] = list(GR.get(topic, {})).index(sub[0]) if sub else 99
        sp = spec_pages(sk, ns)
        if sp: e['sp'] = sp
        f = None
        for n in ns:
            f = doc_find(docs, n)
            if f: break
        ctx = False
        if not f:
            for n in ns:
                f = doc_ctx(docs, n)
                if f: ctx = True; break
        if f:
            e['c'] = {'s': 'ff', 'fk': sk, 'fi': int(f[0]), 'ft': f[1], 'fu': F[f[0]]['h'], 'b': f[2]}
            if ctx: e['c']['x'] = 1
        out.append(e)
json.dump({'out': out, 'miss': [], 'other': None}, open(f'/home/claude/g2/out/{slug}.json', 'w'), ensure_ascii=False)
import collections
print(len(out), collections.Counter((o['tp'], 'c' in o) for o in out))
print('own:', [o['t'] for o in out if 'c' not in o]); print('ctx:', [o['t'] for o in out if o.get('c',{}).get('x')])
