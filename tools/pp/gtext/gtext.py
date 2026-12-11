"""Pull CCEA's wording (as text) for every glossary cut-out. Output g4/out/<slug>.json = {term index: text}."""
import os, re, json, sys, glob, html, subprocess, tempfile, base64, functools
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
K = AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode('jsTC70mVZJH1oXP1liyuCA=='), iterations=200000).derive(os.environ['ERGS_KEY'].encode()))
R = '/home/claude/ergs-ai-repo/papers'
def local(url):
    m = re.match(r'https://popcorn483\.github\.io/([^/]+)/(.*)', url)
    if m: return f'/home/claude/{m.group(1)}/{m.group(2)}'
    return f'/home/claude/ergs-ai-repo/{url}'
@functools.lru_cache(maxsize=48)
def words(path):
    p, _, n = path.partition('#')
    try: b = b''.join(open(f'{p}.{i}', 'rb').read() for i in range(int(n))) if n else open(p, 'rb').read()
    except FileNotFoundError: return None
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(K.decrypt(b[:12], b[12:], None)); f.flush()
        out = subprocess.run(['pdftotext', '-bbox', f.name, '-'], capture_output=True, text=True).stdout
    pages = []
    for pg in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', out, re.S):
        ws = [(float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), html.unescape(m.group(5))) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pg.group(3))]
        pages.append((float(pg.group(1)), float(pg.group(2)), ws))
    return pages
JUNK = re.compile(r'\bAVAILABLE\b|\bMARKS\b|\[\s*\d+\s*\]|\(\s*\d+\s*marks?\s*\)|\bAO\d\b|\[?Turn over\]?|_{3,}|\(?Questions? continues?[^)\n]*\)?|BLANK PAGE|©\s*CCEA[^\n]*', re.I)
LIG = re.compile(r'\b(\w*?)(fi|fl|ff|ffi) (?=[a-z]{2,})')
def norm(t): return re.sub(r'\s+', ' ', t.lower())
def keys(term):
    t = term.lower(); ks = {t}
    m = re.search(r'\(([^)]+)\)', t)
    if m: ks.add(m.group(1).strip()); ks.add(re.sub(r'\s*\([^)]*\)', '', t).strip())
    base = re.sub(r'\s*\([^)]*\)', '', t).strip()
    ks.add(re.sub(r'(ies|es|s)$', '', base))
    return {k for k in ks if len(k) >= 2}
def has(term, txt):
    n = norm(txt)
    return any(re.search(r'(?<![a-z])' + re.escape(k), n) for k in keys(term))
def lines_of(ws, W):
    ws = sorted(ws, key=lambda w: (round(w[1] / 4), w[0])); L = []
    for w in ws:
        if L and abs(L[-1][0] - w[1]) < 4: L[-1][1].append(w)
        else: L.append([w[1], [w]])
    out = []
    for y, lw in L:
        lw.sort(key=lambda w: w[0]); s = ''
        for i, w in enumerate(lw): s += (' ' if i else '') + w[4]
        out.append((y, lw[-1][3], s))
    return out
def text(path, bands, tr, term, kind):
    P = words(path)
    if not P: return None
    out = []
    for bi, (pn, t, bt) in enumerate(bands):
        if pn < 1 or pn > len(P): continue
        W, H, ws = P[pn - 1]
        l, r = (0, 1) if (t == 0 and bt == 1) else tr
        page = [w for w in ws if w[0] >= l * W - 1 and w[2] <= r * W + 1]
        band = [w for w in page if w[1] >= t * H - 2 and w[3] <= bt * H + 2]
        if not band: continue
        col = None
        if kind in ('ff', 'gl'):
            lo, hi = int(.3 * W), int(.7 * W); cov = [0] * (hi - lo + 1)
            zone = [w for w in page if w[1] >= t * H - 2 and w[3] <= bt * H + 70]
            for w in zone:
                for xx in range(max(lo, int(w[0])), min(hi, int(w[2])) + 1): cov[xx - lo] = 1
            best, run, st = (0, 0), 0, 0
            for j, v in enumerate(cov + [1]):
                if not v: run += 1
                else:
                    if run > best[0]: best = (run, lo + j - run)
                    run = 0
            if best[0] >= 8:
                g = best[1] + best[0] / 2
                left = [w for w in band if w[2] <= g]; right = [w for w in band if w[0] >= g]
                if left and right:
                    lt, rt = ' '.join(w[4] for w in left), ' '.join(w[4] for w in right)
                    col = 'L' if has(term, lt) and not has(term, rt) else 'R' if has(term, rt) and not has(term, lt) else ('L' if len(left) >= len(right) else 'R')
                    band = left if col == 'L' else right
                    page = [w for w in page if (w[2] <= g if col == 'L' else w[0] >= g)]
        Ls = lines_of(band, W)
        if kind in ('ff', 'gl') and bi == len(bands) - 1:   # run on to the end of the sentence
            after = [x for x in lines_of([w for w in page if w[1] > (Ls[-1][0] if Ls else bt * H) + 3], W)]
            k = 0
            while Ls and not re.search(r'[.!?:]["’”)]?$', Ls[-1][2]) and k < len(after) and k < 6 and after[k][0] - Ls[-1][0] < 40 and not after[k][2].lstrip().startswith(('•', '–', '-')):
                Ls.append(after[k]); k += 1
        out += [x[2] for x in Ls]
    s = '\n'.join(out)
    import unicodedata; s = unicodedata.normalize('NFKC', s)
    s = JUNK.sub(' ', s); s = LIG.sub(lambda m: m.group(1) + m.group(2), s)
    s = re.sub(r'[ \t]+', ' ', s); s = re.sub(r' *\n *', '\n', s)
    s = re.sub(r'^\s*(\(?[a-h]\)|\(?[ivx]+\)|\d{1,2}(?=\s))(\s*(\([a-h]\)|\([ivx]+\)))*\s*', '', s)   # part labels
    s = re.sub(r'(?m)^[\s·•\d]*$\n?', '', s)
    s = re.sub(r'(?m)^\s*(Total|NB\b.*|Max(imum)?\s*\d*|\d+(\s*\.)?)\s*$', '', s); s = re.sub(r'\n{2,}', '\n', s)
    s = re.sub(r'[\s·]+$', '', s); s = re.sub(r'(\s\d{1,2})+$', '', s)
    s = s.replace('for a maximum of :', '').replace(' :', ':').strip()
    if kind in ('ff', 'gl', 'q'):
        flat = re.sub(r'(?<![.:!?])\n', ' ', s)
        sents = re.split(r'(?<=[.!?])\s+(?=[A-Z‘“"(])', flat)
        i = next((j for j, x in enumerate(sents) if has(term, x)), None)
        if i is None and kind != 'q': i = 0
        if i is None: return s[:400]
        if kind != 'q' and not re.search(r'(?<![a-z])(' + '|'.join(map(re.escape, keys(term))) + ')', norm(sents[i])[:70]): return None
        s = ' '.join(sents[i:i + (2 if kind == 'q' else 3)]).strip()
        if s.startswith(('•', '–')): s = re.split(r'\s•\s', s[1:], maxsplit=1)[0].strip()
        s = s.rstrip(':')
    return s.strip()
def allw(term, t):
    ws = [w for w in re.findall(r"[a-z']{4,}", term.lower()) if w not in ('principle', 'motion', 'with', 'from', 'that', 'this')]
    n = norm(t); return bool(ws) and all(re.sub(r"'s$", '', w) in n for w in ws)
STOP = set('that this with from which their there have been when where what into used will they them than then also more most such each other about these those make made being does only between through'.split())
def overlap(a, b):
    f = lambda t: {w[:5] for w in re.findall(r'[a-z]{4,}', t.lower()) if w not in STOP}
    return len(f(a) & f(b))
def ok(term, txt, kind, qtext, mtext='', d=''):
    if not txt or len(txt) < 8: return False
    if kind in ('ff', 'gl') and (re.match(r'[–\-]', txt) or (re.match(r'[a-z]', txt) and not has(term, txt[:40]))): return False
    if has(term, txt): return True
    if kind in ('ff', 'gl') and (len(txt) < 25 or not re.search(r'\b(is|are|means?|refers?|describes?|was|were)\b|:|–', txt)): return False
    if kind == 'ms' and re.match(r'(Statement of|Reference to|Correct |Any valid)', txt): return False
    if re.search(r'Sample answer|Indicative content|Getty|Level [1-4]\b|\[\d+\]\s*$|Candidates? (should|must|may)|NB Answer', txt, re.I): return False
    if not has(term, txt) and d and overlap(txt, d + ' ' + term) == 0: return False
    if kind == 'q' and mtext and has(term, mtext[:600]) and len(txt) < 400: return True
    if kind == 'ms' and qtext and allw(term, qtext) and re.search(r'\b(state|statement|define|meant by|what is|explain what|describe what)\b', qtext, re.I): return True
    if kind == 'ms' and qtext:
        n = norm(qtext)
        for k in keys(term):
            if re.search(r'(meant by|define|definition of|what is|what are|stand for|describe what|explain what|name (of|given)|term)\W{0,4}(the term |an? |the )?\W?' + re.escape(k), n): return True
    return False
def run(slug):
    gp = f'{R}/gloss/{slug}.json'; G = json.load(open(gp)); D = json.load(open(f'{R}/{slug}.json'))
    res = {}; bad = []
    QT = json.load(open(f'/home/claude/qtm2/{slug}.json')) if os.path.exists(f'/home/claude/qtm2/{slug}.json') else {}
    for i, t in enumerate(G['terms']):
        c = t.get('c')
        if not c: continue
        if c['s'] in ('ms', 'q'):
            P = D['papers'][c['p']]; base = (P.get('h') or D.get('host') or '') + f'papers/pdf/{slug}/{c["p"]}'
            url = base + ('-m.bin' + ('#' + str(P['sm']) if P.get('sm') else '') if c['s'] == 'ms' else '-q.bin' + ('#' + str(P['sq']) if P.get('sq') else ''))
            tr = (.075, .925)
        else:
            url = c['u']; tr = (.02, .98)
        x = text(local(url), c['b'], tr, t['t'], c['s'])
        qq = QT.get(str(c.get('r'))) or ['', ''] if c['s'] in ('ms', 'q') else ['', '']
        if ok(t['t'], x, c['s'], qq[0] or '', qq[1] or '', t.get('d') or ''): res[i] = x
        else: bad.append((t['t'], c['s'], (x or '')[:80]))
    os.makedirs('/home/claude/g4/out', exist_ok=True)
    json.dump(res, open(f'/home/claude/g4/out/{slug}.json', 'w'), ensure_ascii=False, indent=0)
    n = sum(1 for t in G['terms'] if t.get('c'))
    json.dump(bad, open(f'/home/claude/g4/out/{slug}.bad.json', 'w'), ensure_ascii=False, indent=0)
    print(slug, 'cut-outs', n, 'text', len(res), 'dropped', len(bad))
if __name__ == '__main__':
    for s in sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(R + '/gloss/*.json') if not os.path.basename(f).startswith('_')): run(s)
