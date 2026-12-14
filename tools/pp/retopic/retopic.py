"""Re-split each subject into teacher-style specification topics.
Topic lists live in g3/specs/*.py as S['<slug>'] = dict(un=..., T=[(unit, name, regex), ...], um=..., old=...).
um: paper-unit -> list of topic units allowed (default: all). old: old topic name -> new topic name (fallback).
Run after the glossary build: python3 -I g3/retopic.py [slug ...]"""
import json, os, re, sys, glob, collections
def alts(rx):
    out, d, cur, esc = [], 0, '', False
    for ch in rx:
        if esc: cur += ch; esc = False; continue
        if ch == '\\': cur += ch; esc = True; continue
        if ch == '(': d += 1
        elif ch == ')': d -= 1
        if ch == '|' and d == 0: out.append(cur); cur = ''; continue
        cur += ch
    out.append(cur)
    res = []
    for a in out:
        if not a.strip(): continue
        if re.fullmatch(r'[A-Za-z0-9]{1,3}', a): a = r'\b' + a + r'\b'
        core = re.sub(r'\\[bdswBDSW]|[\\()?:*+.\[\]{}^$|]|\{\d+,?\d*\}', '', a)
        w = 4 if len(core) >= 9 else 2 if len(core) >= 5 else 1
        res.append((re.compile(a, re.I), w))
    return res
R = '/home/claude/ergs-ai-repo/papers'; G = '/home/claude/g3'
S = {}
for f in sorted(glob.glob(G + '/specs/*.py')): exec(open(f).read(), {'S': S})
os.makedirs(G + '/orig', exist_ok=True)
only = sys.argv[1:]
report = []
for slug, spec in S.items():
    if only and slug not in only: continue
    jp = f'{R}/{slug}.json'; D = json.load(open(jp))
    op = f'{G}/orig/{slug}.json'
    if spec.get('keepq') and os.path.exists(op) and len(json.load(open(op))['q']) != len(D['qs']): os.remove(op)
    if not os.path.exists(op):
        gl = f'{R}/gloss/{slug}.json'; GL = json.load(open(gl)) if os.path.exists(gl) else None
        json.dump({'topics': D['topics'], 'unitNames': D.get('unitNames'), 'q': [[q[5], q[6]] for q in D['qs']],
                   'gtp': [t['tp'] for t in GL['terms']] if GL else None}, open(op, 'w'))
    O = json.load(open(op))
    T = spec['T']; names = [t[1] for t in T]
    assert len(set((t[0], t[1]) for t in T)) == len(T), slug
    RX = [alts(t[2]) for t in T]
    old = spec.get('old', {}); um = spec.get('um', {})
    oldmap = {}
    for i, t in enumerate(O['topics']):
        n = old.get(t[1])
        if n is not None: oldmap[i] = names.index(n)
    txt = json.load(open(f'/home/claude/qtm2/{slug}.json'))
    def allowed(pu):
        a = um.get(pu)
        if a is None: a = um.get('*')
        return [i for i, t in enumerate(T) if a is None or t[0] in a]
    def score(qt, mt, cand):
        sc = []
        for i in cand:
            v = sum(w * (2 * min(len(r.findall(qt)), 2) + min(len(r.findall(mt)), 2)) for r, w in RX[i])
            if v: sc.append((v, -i, i))
        sc.sort(reverse=True); return sc
    oname = [t[1] for t in O['topics']]
    kids = collections.defaultdict(list)
    for i, t in enumerate(T):
        if len(t) > 3 and t[3]: kids[t[3]].append(i)
    def child(o, qt, mt, cand):
        if o is None or o < 0 or oname[o] not in kids: return None
        ks = [i for i in kids[oname[o]] if i in cand] or kids[oname[o]]
        sc = score(qt, mt, ks)
        return sc[0][2] if sc else ks[0]
    newq = []
    if spec.get('keepq'):
        newq = [(q[5], q[6]) for q in D['qs']]
    for k, q in enumerate(D['qs'] if not spec.get('keepq') else []):
        p = D['papers'][q[0]]; pu = p['u'] + ('/' + p['t'] if p.get('t') else '')
        msec = re.match(r'(?:Option (\w) · )?Section ([A-F]) ·', str(q[1]))
        mopt = re.match(r'Option (\w) ·', str(q[1]))
        pus = ([p['u'] + '§' + msec.group(2)] if msec else []) + ([p['u'] + '§O' + mopt.group(1)] if mopt else [])
        mqn = re.match(r'(\d+)', str(q[1]))
        if mqn: pus = [p['u'] + '#' + mqn.group(1)] + pus
        if p.get('o'): pus = pus + [p['u'] + '/o' + p['o']]
        cand = next((allowed(x) for x in pus + [pu] if x in um), None) or allowed(p['u'])
        qt, mt = (txt.get(str(k)) or ['', ''])
        sc = score(qt or '', mt or '', cand)
        o5, o6 = O['q'][k]
        c5 = child(o5, qt or '', mt or '', cand)
        if c5 is not None:
            c6 = child(o6, qt or '', mt or '', cand)
            if c6 is None or c6 == c5:
                ks = kids[oname[o5]]; s2 = [x for x in score(qt or '', mt or '', ks) if x[2] != c5]
                c6 = s2[0][2] if s2 and s2[0][0] >= 8 else -1
            newq.append((c5, c6)); continue
        if sc:
            a = sc[0][2]; b = sc[1][2] if len(sc) > 1 and sc[1][0] >= max(4, sc[0][0] * 0.6) else -1
        else:
            a = oldmap.get(o5, -1) if o5 is not None and o5 >= 0 else -1
            if a >= 0 and a not in cand: a = -1
            b = -1
        newq.append((a, b))
    for q, (a, b) in zip(D['qs'], newq): q[5] = a; q[6] = b
    D['topics'] = [[t[0], t[1]] for t in T]
    if spec.get('un'): D['unitNames'] = spec['un']
    elif 'unitNames' in D and not any(t[0] in D['unitNames'] for t in T): del D['unitNames']
    json.dump(D, open(jp, 'w'), separators=(',', ':'), ensure_ascii=False)
    # glossary topics
    gl = f'{R}/gloss/{slug}.json'
    if os.path.exists(gl) and O['gtp'] is not None:
        GL = json.load(open(gl))
        if len(GL['terms']) != len(O['gtp']): print('  ! gloss changed since snapshot', slug)
        for j, t in enumerate(GL['terms']):
            rows = [newq[r][0] for r in t.get('r', []) if r < len(newq) and newq[r][0] >= 0]
            c = collections.Counter(rows).most_common(1)
            sc = score(t['t'] + ' ' + t['t'], t.get('d') or '', range(len(T)))
            otp = O['gtp'][j] if j < len(O['gtp']) else t['tp']
            pc = None
            if otp is not None and otp >= 0 and otp < len(oname) and oname[otp] in kids:
                ks = kids[oname[otp]]; s3 = score(t['t'] + ' ' + t['t'], t.get('d') or '', ks); pc = s3[0][2] if s3 else (c[0][0] if c and c[0][0] in ks else ks[0])
            if pc is not None: t['tp'] = pc
            elif sc: t['tp'] = sc[0][2]
            elif c: t['tp'] = c[0][0]
            else: t['tp'] = oldmap.get(otp, -1) if otp is not None and otp >= 0 else -1
            if pc is None and c and sc and c[0][0] != sc[0][2] and len(rows) >= 2 and c[0][1] / len(rows) > .6: t['tp'] = c[0][0]
        json.dump(GL, open(gl, 'w'), separators=(',', ':'), ensure_ascii=False)
    cnt = collections.Counter(a for a, b in newq)
    report.append((slug, len(T), len(newq), cnt.get(-1, 0), max(v for k, v in cnt.items() if k >= 0) if any(k >= 0 for k in cnt) else 0))
    print(slug, 'topics', len(T), 'qs', len(newq), 'mixed', cnt.get(-1, 0), 'largest', report[-1][4])
    if '-v' in os.environ.get('RT', ''):
        for i, n in enumerate(names): print(f'   {cnt.get(i,0):4d}  {T[i][0]:5s} {n}')
