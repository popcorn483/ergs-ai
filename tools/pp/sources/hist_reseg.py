"""Re-split GCE History papers: every option's questions (numbering restarts per option), with their sources/interpretations, and matching mark-scheme sections."""
import os, re, sys, json, subprocess, tempfile, html
sys.path.insert(0, '/home/claude/g5'); from pdump import pdf_bytes
SLUG = 'gce-history'; R = '/home/claude/ergs-ai-repo/papers'
def plines(pi, kind):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(pdf_bytes(SLUG, pi, kind)); f.flush()
        out = subprocess.run(['pdftotext', '-bbox-layout', f.name, '-'], capture_output=True, text=True).stdout
    P = []
    for pg in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', out, re.S):
        H = float(pg.group(2)); L = []
        for ln in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', pg.group(3), re.S):
            L.append((float(ln.group(2)) / H, float(ln.group(4)) / H, float(ln.group(1)), ' '.join(html.unescape(w) for w in re.findall(r'<word[^>]*>(.*?)</word>', ln.group(5)))))
        L.sort(key=lambda x: (round(x[0], 3), x[2])); P.append(L)
    return P
FOOT = re.compile(r'Turn over|^\*\w+\*$|^\d{4,6}(\.\d+)?$|^\[Turn|^BLANK PAGE|DO NOT WRITE|Examiner Only|Marks Remark|^\d{1,2}$')
def content(L): return [l for l in L if not (FOOT.search(l[3]) and (l[0] > .9 or l[0] < .05 or l[2] > 250))]
def segments(P, kind):
    """Return [(option_no, qno, start(page,y), [subheads])] in reading order."""
    marks = []
    for i, L in enumerate(P):
        for l in L:
            t = l[3].strip()
            if kind == 'q' and re.match(r'^Option \d\b', t) and '....' not in t and '©' not in t and l[0] < .2: marks.append(('opt', int(t.split()[1][0]), i, l[0]))
            elif l[2] < 52 and re.fullmatch(r'\d{1,2}', t) and l[0] < .93: marks.append(('q', int(t), i, l[0]))
            elif kind == 'q' and re.match(r'^(Source \d|Interpretation [A-Z])\b', t) and '....' not in t and '©' not in t: marks.append(('src', 0, i, l[0]))
    marks.sort(key=lambda m: (m[2], m[3]))
    out, opt, last_q = [], 0, 99
    pending = None
    for m in marks:
        if m[0] == 'opt':
            opt = m[1]; last_q = 0
            C = content(P[m[2]]); top = min([l[0] for l in C] or [m[3]])
            pending = (m[2], top if m[3] < .25 else m[3]); continue
        if m[0] == 'src':
            if pending is None: pending = (m[2], m[3])
            continue
        if m[1] <= last_q and kind != 'q': opt += 1
        if kind == 'q' and m[1] <= last_q and pending is None: continue
        st = pending if pending else (m[2], m[3])
        out.append([opt, m[1], st]); pending = None; last_q = m[1]
    return out
def bands_between(P, a, b):
    """a, b = (page, y); b exclusive (or None = end)."""
    res = []
    last = b[0] if b else len(P) - 1
    for p in range(a[0], last + 1):
        C = content(P[p])
        top = a[1] if p == a[0] else min([l[0] for l in C] or [1])
        endy = b[1] if (b and p == b[0]) else 1.01
        sel = [l for l in C if top - .002 <= l[0] < endy - .002]
        if not sel: continue
        res.append([p + 1, round(max(0, top - .008), 4), round(min(1, max(l[1] for l in sel) + .01), 4)])
    return res
def build():
    p = f'{R}/{SLUG}.json'; D = json.load(open(p)); old = D['qs']
    oldbyp = {}
    for q in old: oldbyp.setdefault(q[0], []).append(q)
    new, texts = [], {}
    for pi, P0 in enumerate(D['papers']):
        if not P0.get('f'): new += oldbyp.get(pi, []); continue
        P = plines(pi, 'q'); seg = segments(P, 'q')
        M = plines(pi, 'm') if P0.get('ms') else None; mseg = segments(M, 'm') if M else []
        msd = {}
        for j, (o, n, st) in enumerate(mseg):
            nx = mseg[j + 1][2] if j + 1 < len(mseg) else None
            msd[(o, n)] = bands_between(M, st, nx)
        for j, (o, n, st) in enumerate(seg):
            nx = seg[j + 1][2] if j + 1 < len(seg) else None
            b = bands_between(P, st, nx)
            if not b: continue
            txt = '\n'.join(l[3] for pg, t0, t1 in b for l in content(P[pg - 1]) if t0 <= l[0] <= t1)
            mk = sum(int(x) for x in re.findall(r'\[(\d{1,2})\]', txt))
            ms = msd.get((o, n), [])
            lab = f'{n}' if max(x[0] for x in seg) <= 1 else f'O{o} Q{n}'
            er = 0
            if o == 1:
                for oq in oldbyp.get(pi, []):
                    if re.match(r'^' + str(n) + r'(\(|$)', str(oq[1])) and oq[10]: er = oq[10]; break
            q = [pi, lab, b[0][0], mk, ms[0][0] if ms else 0, -1, -1, b, 0, ms, er or []]
            texts[len(new)] = [txt, '\n'.join(l[3] for pg, t0, t1 in ms for l in content(M[pg - 1]) if t0 <= l[0] <= t1) if ms else '']
            new.append(q)
        P0['nq'] = len([1 for q in new if q[0] == pi])
    return D, old, new, texts
if __name__ == '__main__':
    D, old, new, texts = build()
    import collections
    print('old', len(old), 'new', len(new))
    for pi in range(3):
        print(D['papers'][pi]['y'], D['papers'][pi]['u'], [(q[1], q[3], len(q[7]), len(q[9])) for q in new if q[0] == pi])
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
