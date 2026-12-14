"""Re-split papers whose question numbering restarts per Section / Option (only the first run was captured before).
usage: ERGS_KEY=... python3 -I reseg.py <slug> <paper idx,...|auto> [-w]"""
import sys, json, re, os
sys.path.insert(0, '/home/claude/g5'); import hist_reseg as H
R = '/home/claude/ergs-ai-repo/papers'
STOP = re.compile(r'^(Permission to reproduce|Insert for use|Sources?:|THIS IS THE END|Formula|Formulae|Acknowledg|List of Film|Appendix)', re.I)
def marks(P, kind):
    out = []
    for i, L in enumerate(P):
        if i == 0: continue
        for l in L:
            t = l[3].strip()
            if '....' in t or '©' in t: continue
            if re.match(r'^(SECTION|Section)\s+([A-F])\b', t) and len(t) < 110: out.append(('sec', re.match(r'^\w+\s+([A-F])', t).group(1), i, l[0]))
            elif re.match(r'^(OPTION|Option)\s+([A-D1-9])\s*[:\-–]', t): out.append(('opt', re.match(r'^\w+\s+(\w)', t).group(1), i, l[0]))
            elif STOP.match(t) and kind == 'q': out.append(('end', 0, i, l[0]))
            elif l[2] < 75 and .025 < l[0] < .93 and (re.fullmatch(r'\d{1,2}', t) or re.match(r'^\d{1,2}\s+(\([a-z]\)\s*)?(\([ivx]+\)\s*)?["“‘(A-Z]', t)) and not re.match(r'^\d{1,2}\s+(hour|minute|mark|page)', t, re.I):
                out.append(('q', int(t.split()[0]), i, l[0], l[2]))
    import collections
    xs = collections.Counter(round(m[4]) for m in out if m[0] == 'q')
    if xs:
        x0 = xs.most_common(1)[0][0]
        out = [m[:4] for m in out if m[0] != 'q' or abs(m[4] - x0) <= 4]
    out.sort(key=lambda m: (m[2], m[3]))
    return out
def items(P, kind):
    M = marks(P, kind)
    if kind == 'm':
        first = next((j for j, m in enumerate(M) if m[0] in ('sec', 'opt')), None)
        if first is not None:
            q1 = next((j for j, m in enumerate(M) if m[0] == 'q' and m[1] == 1), first)
            M = M[min(first, q1):]
    opt, sec, res, last = '', '', [], 0
    head = None
    for j, m in enumerate(M):
        if m[0] == 'end':
            if res: break
            continue
        if m[0] == 'opt':
            if m[1] != opt: sec = ''
            opt = m[1]; last = 0; head = (m[2], m[3]); continue
        if m[0] == 'sec': sec = m[1]; head = (m[2], m[3]); continue
        n = m[1]
        if n < last and n != 1 and kind == 'q': continue          # stray number inside a question
        nx = next(((x[2], x[3]) for x in M[j + 1:] if x[0] in ('q', 'opt', 'end') or (x[0] == 'sec' and x[1] != sec)), None)
        res.append([opt, sec, n, (m[2], m[3]), nx, head]); head = None; last = n
    # drop duplicate keys (e.g. a number repeated on the next page): merge into the first
    return res
def keyer(its):
    """Decide which of option / section is needed to make question numbers unique."""
    by_opt = {}
    for o, s, n, *_ in its: by_opt.setdefault(o, []).append((s, n))
    secnum = any(len({n for s, n in v}) < len(v) for v in by_opt.values())
    multi_opt = len(by_opt) > 1
    return lambda o, s, n: (o if multi_opt else '', s if secnum else '', n), multi_opt, secnum
def label(k, multi_opt, secnum):
    o, s, n = k
    return ' · '.join(([f'Option {o}'] if multi_opt and o else []) + ([f'Section {s}'] if secnum and s else []) + [f'Q{n}' if (multi_opt or secnum) else str(n)])
def run(slug, pis, write):
    H.SLUG = slug
    D = json.load(open(f'{R}/{slug}.json')); T = json.load(open(f'/home/claude/qtm2/{slug}.json'))
    old = D['qs']; new, texts, changed = [], {}, []
    pis = set(pis)
    for pi, P0 in enumerate(D['papers']):
        mine = [k for k, q in enumerate(old) if q[0] == pi]
        if pi not in pis or not P0.get('f'):
            for k in mine: texts[len(new)] = T.get(str(k), ['', '']); new.append(old[k])
            continue
        P = H.plines(pi, 'q'); its = items(P, 'q')
        K, mo, sn = keyer(its)
        M = H.plines(pi, 'm') if P0.get('ms') else None
        msd = {}
        if M:
            mi = items(M, 'm'); KM, _, _ = keyer(mi)
            for o, s, n, st, nx, *_ in mi:
                for kk in {KM(o, s, n), K(o, s, n)}: msd.setdefault(kk, H.bands_between(M, st, nx))
        oldlab = {str(old[k][1]): old[k] for k in mine}
        merged = {}
        pre = None
        for o, s, n, st, nx, hd in its:
            if hd is not None:
                pre = H.bands_between(P, hd, st) if (hd[0], hd[1]) < (st[0], st[1]) else None
                if pre:
                    ptxt = ' '.join(l[3] for pg, t0, t1 in pre for l in H.content(P[pg - 1]) if t0 <= l[0] <= t1)
                    if not re.search(r'\b(Source|Extract|Resource|Passage|Text|Article|Case Study)\b', ptxt, re.I) or len(ptxt) < 120: pre = None
            b = H.bands_between(P, st, nx)
            if not b: continue
            k = K(o, s, n)
            if k in merged:
                q = merged[k]; q[7] = sorted(q[7] + [x for x in b if x not in q[7]]); continue
            txt = '\n'.join(l[3] for pg, t0, t1 in b for l in H.content(P[pg - 1]) if t0 <= l[0] <= t1)
            mk = sum(int(x) for x in re.findall(r'\[(\d{1,2})\]', txt))
            ms = msd.get(k) or []
            lab = label(k, mo, sn)
            oq = oldlab.get(lab) if lab == str(n) else None
            q = [pi, lab, b[0][0], mk, ms[0][0] if ms else 0, -1, -1, b, 0, ms, (oq[10] if oq and len(oq) > 10 and oq[10] else 0)]
            if pre and re.search(r'\b(the )?(Source|Extract|Resource|Passage|Article|Case Study)\b', txt, re.I): q.append(sorted(pre))
            texts[len(new)] = [txt, '\n'.join(l[3] for pg, t0, t1 in ms for l in M[pg - 1] if t0 <= l[0] <= t1) if ms else '']
            new.append(q); merged[k] = q
        got = [q for q in new if q[0] == pi]
        changed.append((pi, P0.get('u'), P0.get('y'), len(mine), len(got), [(q[1], q[3], len(q[9])) for q in got]))
        P0['nq'] = len(got)
    for c in changed: print(c)
    print(slug, 'old', len(old), 'new', len(new))
    if write:
        D['qs'] = new; json.dump(D, open(f'{R}/{slug}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
        json.dump({str(k): v for k, v in texts.items()}, open(f'/home/claude/qtm2/{slug}.json', 'w'), ensure_ascii=False)
        gp = f'{R}/gloss/{slug}.json'
        if os.path.exists(gp):
            G = json.load(open(gp))
            for t in G['terms']:
                c = t.get('c')
                if c and c.get('s') in ('ms', 'q'):
                    hit = [k for k, q in enumerate(new) if q[0] == c['p'] and any(bb[0] == cb[0] and bb[1] <= cb[1] + .02 and cb[2] <= bb[2] + .02 for bb in (q[9] if c['s'] == 'ms' else q[7]) for cb in c['b'])]
                    if hit: c['r'] = hit[0]
                    elif c.get('p') in pis: del t['c']
                # remap question references by object identity
                t['r'] = [new.index(old[r]) for r in t.get('r', []) if r < len(old) and old[r] in new]
            json.dump(G, open(gp, 'w'), separators=(',', ':'), ensure_ascii=False)
        op = f'/home/claude/g3/orig/{slug}.json'
        if os.path.exists(op): os.remove(op)
        print('written')
if __name__ == '__main__':
    slug = sys.argv[1]
    pis = [int(x) for x in sys.argv[2].split(',')] if sys.argv[2] != 'auto' else [p[0] for p in json.load(open('/home/claude/g7/restarts.json')).get(slug, [])]
    run(slug, pis, '-w' in sys.argv)
