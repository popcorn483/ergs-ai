"""For questions that refer to Source/Resource/Extract X printed elsewhere in the paper, store the bands of that material as q[11]."""
import os, re, sys, json, glob, html, subprocess, tempfile, functools
sys.path.insert(0, '/home/claude/g5'); from pdump import pdf_bytes
R = '/home/claude/ergs-ai-repo/papers'
@functools.lru_cache(maxsize=8)
def plines(slug, pi):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(pdf_bytes(slug, pi)); f.flush()
        out = subprocess.run(['pdftotext', '-bbox-layout', f.name, '-'], capture_output=True, text=True).stdout
    P = []
    for pg in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', out, re.S):
        H = float(pg.group(2)); L = []
        for ln in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', pg.group(3), re.S):
            t = ' '.join(html.unescape(w) for w in re.findall(r'<word[^>]*>(.*?)</word>', ln.group(5)))
            L.append((float(ln.group(2)) / H, float(ln.group(4)) / H, float(ln.group(1)), t))
        L.sort(key=lambda x: (round(x[0], 3), x[2])); P.append(L)
    return P
KIND = r'(Source|Resource|Extract|Document)'
def refs(t):
    out = set()
    ID = r'(?:\d{1,2}[A-Z]?|[A-Z])'
    for m in re.finditer(KIND + r's?\s+(' + ID + r'(?:\s*(?:,|and|&)\s*' + ID + r')*)\b', t):
        for x in re.findall(r'\b' + ID + r'\b', m.group(2)): out.add((m.group(1), x))
    return out
STOP = re.compile(r'^(\(?[a-h]\)\s|\(?(i|ii|iii|iv)\)\s|Study |Using |Use |Explain |How |Why |Describe |What |Look at|Answer |Examiner Only|Section [A-Z]\b|Option \d|_{5,})')
def band_for(P, kind, x, before):
    hits = []
    for pi, L in enumerate(P):
        for li, l in enumerate(L):
            if re.match(r'^' + kind + r'\s+' + x + r'(\s*(:|–|-|\.(?!\.))|\s*$|\s+(is|shows|below|\())', l[3]) and '©' not in l[3] and not re.search(r'\.{3}', l[3]): hits.append((pi, li))
    if not hits: return None
    prior = [h for h in hits if h < before]
    pi, li = (prior or hits)[-1] if prior else hits[0]
    bands, top, p, i = [], P[pi][li][0], pi, li + 1
    for _ in range(3):
        L = P[p]; end = None
        while i < len(L):
            t = L[i][3]
            if (re.match(r'^' + KIND + r'\s+(\d{1,2}[A-Z]?|[A-Z])\b', t) and i > 0) or STOP.match(t) or (re.match(r'^\d{1,2}(\s|$)', t) and L[i][2] < 80) or re.search(r'Turn over|\*\d+\w+\*|©', t): end = L[i][0]; break
            i += 1
        content = [l for l in L if top - .001 <= l[0] < (end if end is not None else 1) and not re.search(r'Turn over|\*\d+\w+\*|^\d+$|Examiner Only|Marks Remark', l[3])]
        bot = max([l[1] for l in content], default=top + .02)
        bands.append([p + 1, round(max(0, top - .006), 4), round(min(1, bot + .008), 4)])
        if end is not None or p + 1 >= len(P): break
        p += 1; i = 0; top = min([l[0] for l in P[p] if not re.search(r'\*\d+\w+\*', l[3])] or [.06])
        if P[p] and (STOP.match(P[p][0][3]) or re.match(r'^' + KIND + r'\s+[A-Z]\b', P[p][0][3])): break
    return bands
def inside(bands, qb):
    return any(b[0] == c[0] and b[1] >= c[1] - .01 and b[2] <= c[2] + .01 for b in bands for c in qb)
def run(slug, dry=False):
    p = f'{R}/{slug}.json'; D = json.load(open(p)); T = json.load(open(f'/home/claude/qtm2/{slug}.json'))
    n = 0
    for k, q in enumerate(D['qs']):
        while len(q) < 12: q.append(None)
        q[11] = None
        t = (T.get(str(k)) or [''])[0] or ''
        rs = refs(t)
        if not rs or not D['papers'][q[0]].get('f') or not q[7]: continue
        own = set(re.findall(KIND + r'\s+(\d{1,2}[A-Z]?|[A-Z])\s*[:.]', t))
        need = sorted((kd, x) for kd, x in rs if x not in own)
        if not need: continue
        try: P = plines(slug, q[0])
        except Exception as e: print('  !', slug, q[0], e); continue
        start = (q[7][0][0] - 1, 0)
        for l_i, l in enumerate(P[start[0]] if start[0] < len(P) else []):
            if l[0] >= q[7][0][1] - .005: start = (start[0], l_i); break
        ctx = []
        for kd, x in need:
            b = band_for(P, kd, x, start)
            if b and not inside(b, q[7]): ctx += [bb for bb in b if bb not in ctx]
        if ctx: q[11] = sorted(ctx); n += 1
    for q in D['qs']:
        while q and q[-1] is None and len(q) > 11: q.pop()
    if not dry: json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
    return n
if __name__ == '__main__':
    slugs = sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(R + '/*.json') if not f.endswith('index.json'))
    for s in slugs:
        if not os.path.exists(f'/home/claude/qtm2/{s}.json'): continue
        n = run(s, dry='-n' in os.environ.get('CTX', ''))
        if n: print(s, 'questions given their sources:', n)
