"""Re-split current-spec GCSE History papers by Section / Option / question number (Section B numbering restarts), match mark schemes, and file each question under a key issue of its own option."""
import sys, json, re, os
sys.path.insert(0, '/home/claude/g5'); import hist_reseg as H
H.SLUG = SLUG = 'gcse-history'; R = '/home/claude/ergs-ai-repo/papers'
S = {}; exec(open('/home/claude/g3/specs/zz_history.py').read(), {'S': S}); SP = S[SLUG]
exec(open('/home/claude/g3/retopic.py').read().split('R = ')[0])  # alts()
TOP = [(t[0], t[1], alts(t[2])) for t in SP['T']]
def score(txt, units):
    sc = []
    for i, (u, n, rx) in enumerate(TOP):
        if u not in units: continue
        v = sum(w * min(len(r.findall(txt)), 2) for r, w in rx)
        sc.append((v, -i, i))
    sc.sort(reverse=True); return sc
def marks(P):
    out = []
    for i, L in enumerate(P):
        if i == 0 or i == len(P) - 1: continue
        for l in L:
            t = l[3].strip()
            if '\x07' in t: continue
            if re.fullmatch(r'Section [AB]', t) and l[0] < .15 and l[2] > 150: out.append(('sec', t[-1], i, l[0]))
            elif re.match(r'^Option \d\s*:\s*\S.{8,}', t) and l[0] < .2 and l[2] > 40: out.append(('opt', int(t[7]), i, l[0]))
            elif ((l[2] < 70 and re.match(r'^\d{1,2}(\s|$)', t)) or (l[2] < 95 and re.fullmatch(r'\d{1,2}', t))) and l[0] < .93 and not re.match(r'^\d{1,2}\s+(hour|minutes)', t): out.append(('q', int(t.split()[0]), i, l[0]))
    out.sort(key=lambda m: (m[2], m[3])); return out
def items(P):
    M = marks(P); sec, opt, res = 'A', 0, []
    for j, m in enumerate(M):
        if m[0] == 'sec':
            if m[1] != sec: opt = 0
            sec = m[1]; continue
        if m[0] == 'opt': opt = m[1]; continue
        nx = next(((x[2], x[3]) for x in M[j + 1:] if x[0] in ('q', 'opt') or (x[0] == 'sec' and x[1] != sec)), None)
        res.append((sec, opt, m[1], (m[2], m[3]), nx))
    return res
D = json.load(open(f'{R}/{SLUG}.json')); T = json.load(open(f'/home/claude/qtm2/{SLUG}.json'))
old = D['qs']; new, texts = [], {}
for pi, P0 in enumerate(D['papers']):
    mine = [k for k, q in enumerate(old) if q[0] == pi]
    if P0.get('ga') or P0['t'] or not P0.get('f'):
        for k in mine: texts[len(new)] = T.get(str(k), ['', '']); new.append(old[k])
        continue
    P = H.plines(pi, 'q'); its = items(P)
    M = H.plines(pi, 'm') if P0.get('ms') else None
    msd = {}
    if M:
        mi = items(M)
        mre = len({(x[0], x[2]) for x in mi}) < len({(x[0], x[1], x[2]) for x in mi})
        for (sec, opt, n, st, nx) in mi: msd.setdefault((sec, opt if mre else 0, n), H.bands_between(M, st, nx))
    merged = {}
    restart = len({(x[0], x[2]) for x in its}) < len({(x[0], x[1], x[2]) for x in its if x[1]})
    for (sec, opt, n, st, nx) in its:
        b = H.bands_between(P, st, nx)
        if not b: continue
        key = (sec, opt if restart else 0, n)
        if key in merged:   # same question printed twice (e.g. 6(a) / 6(b)): extend it
            q = merged[key]; q[7] = sorted(q[7] + [x for x in b if x not in q[7]]); continue
        txt = '\n'.join(l[3] for pg, t0, t1 in b for l in P[pg - 1] if t0 <= l[0] <= t1)
        mk = sum(int(x) for x in re.findall(r'\[(\d{1,2})\]', txt))
        ms = msd.get((sec, opt if restart else 0, n)) or msd.get((sec, 0, n)) or []
        units = ['2'] if P0['u'] == '2' else [('1A' if sec == 'A' else '1B') + str(opt or 1)]
        sc = score(txt, units)
        a = sc[0][2] if sc and sc[0][0] > 0 else [i for i, t in enumerate(TOP) if t[0] == units[0]][0]
        b2 = sc[1][2] if len(sc) > 1 and sc[1][0] >= max(4, sc[0][0] * .6) else -1
        lab = f'Section {sec} · Option {opt} · Q{n}' if restart else f'Section {sec} · Q{n}'
        q = [pi, lab, b[0][0], mk, ms[0][0] if ms else 0, a, b2, b, 0, ms, []]
        texts[len(new)] = [txt, '\n'.join(l[3] for pg, t0, t1 in ms for l in M[pg - 1] if t0 <= l[0] <= t1) if ms else '']
        new.append(q); merged[key] = q
    P0['nq'] = sum(1 for q in new if q[0] == pi)
print('old', len(old), 'new', len(new))
for pi in (9, 3):
    print(D['papers'][pi]['y'], D['papers'][pi]['u'], [(q[1], q[3], len(q[7]), len(q[9]), SP['T'][q[5]][1][:30]) for q in new if q[0] == pi])
if '-w' in sys.argv:
    D['qs'] = new; json.dump(D, open(f'{R}/{SLUG}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    json.dump({str(k): v for k, v in texts.items()}, open(f'/home/claude/qtm2/{SLUG}.json', 'w'), ensure_ascii=False)
    gp = f'{R}/gloss/{SLUG}.json'; G = json.load(open(gp))
    for t in G['terms']:
        c = t.get('c')
        if c and c['s'] in ('ms', 'q'):
            hit = [k for k, q in enumerate(new) if q[0] == c['p'] and any(bb[0] == cb[0] and bb[1] <= cb[1] + .02 and cb[2] <= bb[2] + .02 for bb in (q[9] if c['s'] == 'ms' else q[7]) for cb in c['b'])]
            if hit: c['r'] = hit[0]
            else: del t['c']
        t['r'] = []
    json.dump(G, open(gp, 'w'), separators=(',', ':'), ensure_ascii=False)
    print('written')
