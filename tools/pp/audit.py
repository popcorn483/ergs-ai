"""Check every question cut-out: drop blank / 'do not write' page segments, and give follow-on parts the
question's intro (and the earlier material they refer back to).
usage: ERGS_KEY=... python3 -I audit.py <subject.json> <pdfdir> <out.json>"""
import sys, os, re, json, base64, subprocess, tempfile, html
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
K = AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode('jsTC70mVZJH1oXP1liyuCA=='), iterations=200000).derive(os.environ['ERGS_KEY'].encode()))
D = json.load(open(sys.argv[1])); pdir = sys.argv[2]
cache = {}
def pages(name):
    if name not in cache:
        try:
            b = open(f'{pdir}/{name}', 'rb').read()
            with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
                f.write(K.decrypt(b[:12], b[12:], None)); f.flush()
                out = subprocess.run(['pdftotext', '-bbox', f.name, '-'], capture_output=True, text=True).stdout
            P = []
            for pg in re.finditer(r'<page width="[\d.]+" height="([\d.]+)">(.*?)</page>', out, re.S):
                h = float(pg.group(1))
                P.append([(float(m.group(1)) / h, html.unescape(m.group(2))) for m in re.finditer(r'<word xMin="[\d.]+" yMin="([\d.]+)"[^>]*>(.*?)</word>', pg.group(2))])
            cache[name] = P
        except Exception:
            cache[name] = None
    return cache[name]
def seg_text(P, s):
    pn, t, b = s
    if not P or pn < 1 or pn > len(P): return None
    return ' '.join(w for y, w in P[pn - 1] if t <= y <= b)
FILL = re.compile(r'\b(blank page|do not write on this page|questions? continues? overleaf|turn over|page \d+|examiner only|marks remark|this page is intentionally|(?:left )?blank|\d{5}\.\d{2})\b', re.I)
CODE = re.compile(r'\b[A-Z]{1,3}\d{2,}[A-Z]?\b|\[\w+\]|\b\d{5,}\b')
INK = {}
def ink(name, s):
    # share of dark pixels inside the segment (watermark margins excluded), from a low-res render
    pn, t, b = s; k = (name, pn)
    if k not in INK:
        try:
            bb = open(f'{pdir}/{name}', 'rb').read()
            with tempfile.TemporaryDirectory() as d:
                open(d + '/x.pdf', 'wb').write(K.decrypt(bb[:12], bb[12:], None))
                subprocess.run(['pdftoppm', '-r', '30', '-gray', '-f', str(pn), '-l', str(pn), d + '/x.pdf', d + '/p'], capture_output=True)
                fn = [f for f in os.listdir(d) if f.startswith('p')][0]
                raw = open(d + '/' + fn, 'rb').read()
                parts = raw.split(b'\n', 3); w, h = map(int, parts[1].split()); INK[k] = (w, h, parts[3])
        except Exception:
            INK[k] = None
    if not INK[k]: return 1
    w, h, px = INK[k]; y0, y1 = int(max(t, .075) * h), int(min(b, .925) * h); x0, x1 = int(.06 * w), int(.94 * w)
    n = dark = 0
    for y in range(y0, y1):
        row = px[y * w + x0: y * w + x1]; n += len(row); dark += sum(1 for v in row if v < 160)
    return dark / n if n else 0
def blank(txt, name=None, s=None):
    if txt is None: return False
    rest = CODE.sub(' ', FILL.sub(' ', txt))
    words = len(re.findall(r'[A-Za-z]{3,}', rest))
    if re.search(r'blank page|do not write on this page|intentionally (left )?blank', txt, re.I) and words < 8: return True
    if words == 0 and not re.search(r'\d', rest) and name: return ink(name, s) < 0.004
    return False
END = re.compile(r'end of (?:the )?(?:question paper|paper|test|examination|mark scheme|assessment)|(?:this is the )?end of the question', re.I)
BACK = re.compile(r"for examiner.?s use only|examiner number|total marks|permission to reproduce|question number marks|copyright material has been applied", re.I)
def seg_words(P, s):
    pn, t, b = s
    if not P or pn < 1 or pn > len(P): return None
    return [(y, w) for y, w in P[pn - 1] if t <= y <= b]
def clean(segs, P, name=None):
    if not segs: return segs, 0
    keep = []; stop = False
    for s in segs:
        if stop: break
        W = seg_words(P, s); txt = None if W is None else ' '.join(w for y, w in W)
        if txt is not None:
            m = END.search(txt)
            if m:
                # keep only what comes before the end-of-paper line
                pre = len(txt[:m.start()].split()); y = W[pre][0] if pre < len(W) else s[2]
                if y - s[1] > 0.03 and len(re.findall(r'[A-Za-z]{3,}', CODE.sub(' ', FILL.sub(' ', txt[:m.start()])))) >= 1:
                    keep.append([s[0], s[1], round(y - 0.006, 4)])
                stop = True; continue
            if BACK.search(txt):
                rest = BACK.sub(' ', CODE.sub(' ', FILL.sub(' ', txt)))
                if len(re.findall(r'[A-Za-z]{3,}', rest)) < 12: continue
        if blank(txt, name, s): continue
        keep.append(s)
    changed = keep != segs
    return (keep if keep else segs[:1]), (len(segs) - len(keep) if changed and len(segs) != len(keep) else (1 if changed else 0))

REF = re.compile(r'\b(above|opposite|(?:in|from|using|to|of) (?:part )?\([a-h]\)(?:\([ivx]+\))?|your answer to (?:part )?\([a-h]\)|(?:fig(?:ure)?|table|source|resource|extract|passage|graph|diagram|photograph|map|chart|item|stimulus|insert)\.?\s+(?-i:[A-Z]\b|\d{1,2}(?:\.\d+)?\b))', re.I)
qnum = lambda lab: re.match(r'(T?\d+)', str(lab)).group(1) if re.match(r'(T?\d+)', str(lab)) else None
before = lambda a, b: (a[0], a[1]) < (b[0], b[1])
res = {}; stats = {'blankQ': 0, 'blankM': 0, 'blankS': 0, 'ctx': 0, 'stemAdded': 0}
groups = {}; byPaper = {}
for i, q in enumerate(D['qs']):
    if D['papers'][q[0]].get('f') and q[7]: byPaper.setdefault(q[0], []).append(i)
for i, q in enumerate(D['qs']):
    p = D['papers'][q[0]]
    if not p.get('f') or not q[7]: continue
    groups.setdefault((q[0], qnum(q[1])), []).append(i)
for (pi, qn), rows in groups.items():
    P = pages(f'{pi}-q.bin'); M = pages(f'{pi}-m.bin') if D['papers'][pi].get('ms') else None
    def start(i):
        q = D['qs'][i]; c = (q[8] or []) + q[7]
        return min((s[0], s[1]) for s in c)
    qtop = min(start(i) for i in rows)
    first = min(rows, key=lambda i: (D['qs'][i][7][0][0], D['qs'][i][7][0][1]))
    for i in rows:
        q = D['qs'][i]; fix = {}
        c7, n = clean(q[7], P, f'{pi}-q.bin'); stats['blankQ'] += n
        if n: fix['7'] = c7
        if q[9]:
            c9, n = clean(q[9], M, f'{pi}-m.bin'); stats['blankM'] += n
            if n: fix['9'] = c9
        own0 = (c7[0][0], c7[0][1])
        order = sorted(byPaper[pi], key=lambda r: start(r))
        k = order.index(i); prevStart = start(order[k - 1]) if k else None
        base = qtop if (i != first and before(qtop, own0)) else (prevStart if prevStart and before(prevStart, own0) and prevStart[0] == own0[0] else None)
        if base and own0[0] - base[0] > 1: base = (own0[0] - 1, 0.04)
        if base:
            qtop_ = qtop; qtop = base
            own = ' '.join(filter(None, (seg_text(P, s) for s in c7)))
            # region from the question's start up to where this part begins
            ctx = []
            for pg in range(qtop[0], own0[0] + 1):
                t = qtop[1] if pg == qtop[0] else 0.04
                b = own0[1] if pg == own0[0] else 0.95
                if b - t > 0.01: ctx.append([pg, round(t, 4), round(b, 4)])
            ctx, n = clean(ctx, P, f'{pi}-q.bin'); stats['blankS'] += n
            earlier = ' '.join(filter(None, (seg_text(P, s) for s in ctx)))
            refs = [m.group(0) for m in REF.finditer(own) if len(own[:m.start()].split()) < 25 or not re.match(r'(above|opposite)', m.group(0), re.I)]
            need = False
            myl = re.search(r'\(([a-h])\)', str(q[1])); myl = myl.group(1) if myl else 'z'
            refs = [r for r in refs if not (re.search(r'\(([a-h])\)', r) and re.search(r'\(([a-h])\)', r).group(1) >= myl)]
            for r in refs:
                lab = re.search(r'(fig(?:ure)?|table|source|resource|extract|passage|graph|diagram|photograph|map|chart|text|item|stimulus|insert)\s+([A-Z0-9]{1,2})\b', r, re.I)
                if lab:
                    pat = re.compile(re.escape(lab.group(1)[:3]) + r'\w*\s+' + re.escape(lab.group(2)) + r'\b', re.I)
                    if pat.search(earlier) and len(pat.findall(own)) < 2: need = True
                else: need = True
                if need: break
            if need:
                if ctx and ctx != (q[8] or []): fix['8'] = ctx; stats['ctx'] += 1
            elif not q[8] and i != first:
                # the question's intro: from the question number down to where part (a) (or (i)) starts
                cut = None
                for sgi in ctx:
                    W = seg_words(P, sgi) or []
                    for y, w in W:
                        if re.fullmatch(r'\(a\)', w) and (sgi[0], y) > (qtop[0], qtop[1] + 0.01): cut = (sgi[0], y); break
                    if cut: break
                if cut:
                    intro = []
                    for pg in range(qtop[0], cut[0] + 1):
                        t = qtop[1] if pg == qtop[0] else 0.04
                        b = cut[1] - 0.006 if pg == cut[0] else 0.95
                        if b - t > 0.01: intro.append([pg, round(t, 4), round(b, 4)])
                    intro, _ = clean(intro, P, f'{pi}-q.bin')
                    words = ' '.join(filter(None, (seg_text(P, s) for s in intro)))
                    tall = sum(x[2] - x[1] for x in intro)
                    if tall <= 0.45 and len(re.findall(r'[A-Za-z]{3,}', CODE.sub(' ', FILL.sub(' ', words)))) >= 6: fix['8'] = intro; stats['stemAdded'] += 1
        if base: qtop = qtop_
        if fix: res[i] = fix
json.dump({'fix': res, 'stats': stats}, open(sys.argv[3], 'w'))
print(os.path.basename(sys.argv[1]), stats)
