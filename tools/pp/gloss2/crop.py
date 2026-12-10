"""Locate a sub-part (e.g. '3(c)(ii)') inside a question's mark-scheme or paper crop and return tight bands."""
import os, re, json, base64, subprocess, tempfile, html, functools
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
K = AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode('jsTC70mVZJH1oXP1liyuCA=='), iterations=200000).derive(os.environ['ERGS_KEY'].encode()))
@functools.lru_cache(maxsize=64)
def lines(path):
    """-> list of pages: (height, [(top, bottom, x0, text)]) grouped into lines"""
    try: b = open(path, 'rb').read()
    except FileNotFoundError: return None
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(K.decrypt(b[:12], b[12:], None)); f.flush()
        out = subprocess.run(['pdftotext', '-bbox', f.name, '-'], capture_output=True, text=True).stdout
    pages = []
    for pg in re.finditer(r'<page width="[\d.]+" height="([\d.]+)">(.*?)</page>', out, re.S):
        ws = [(float(m.group(2)), float(m.group(4)), float(m.group(1)), html.unescape(m.group(5))) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pg.group(2))]
        ws.sort(key=lambda w: (round(w[0] / 3), w[2])); L = []
        for w in ws:
            if L and abs(L[-1][0] - w[0]) < 3: L[-1] = (min(L[-1][0], w[0]), max(L[-1][1], w[1]), L[-1][2], L[-1][3] + ' ' + w[3])
            else: L.append(w)
        pages.append((float(pg.group(1)), L))
    return pages
LAB = re.compile(r"^(\d{1,2})\b|^\(([a-h])\)|^\((i|ii|iii|iv|v|vi|vii|viii|ix|x)\)")
def find(path, bands, part):
    """bands: [[page, top, bottom], ...]; part like '3(c)(ii)'. Returns tighter bands or None."""
    P = lines(path)
    if not P or not part: return None
    want = re.findall(r"\d+|\([a-z]+\)", part)
    seq = []  # (page, top, bottom, text)
    for pn, t, b in bands:
        if pn < 1 or pn > len(P): continue
        h, L = P[pn - 1]
        for (y0, y1, x, txt) in L:
            if t * h - 2 <= y0 and y1 <= b * h + 2: seq.append((pn, y0 / h, y1 / h, txt.strip()))
    if not seq: return None
    cur = ['', '', '']; start = None; end = None
    def path_of(c): return re.findall(r"\d+|\([a-z]+\)", ''.join(c))
    for i, (pn, y0, y1, txt) in enumerate(seq):
        # labels may appear several at line start: "3 (c) (ii) ..."
        rest = txt; changed = False
        while True:
            m = LAB.match(rest)
            if not m: break
            if m.group(1) and not changed and int(m.group(1)) > 30: break
            if m.group(1): cur = [m.group(1), '', '']
            elif m.group(2) and not (m.group(2) == 'i' and cur[1] == '(h)'): cur[1] = '(' + m.group(2) + ')'; cur[2] = ''
            else: cur[2] = '(' + m.group(3) + ')'
            changed = True; rest = rest[m.end():].lstrip()
        if changed:
            p = path_of(cur)
            match = p[-len(want):] == want[-len(p):] if p else False
            # require suffix agreement on the deepest labels we know
            ok = p[1:] == want[1:] if len(want) > 1 and len(p) == len(want) else (p == want or (len(p) >= 1 and p[-1] == want[-1] and len(p) == len(want) - 1 and p[-2:] == want[-2:-0][-len(p):]))
            if start is None and (p == want or (len(want) > 1 and p[1:] == want[1:]) or (len(want) > 1 and len(p) == len(want) - 1 and p == want[1:])):
                start = i
            elif start is not None and end is None: end = i; break
    if start is None: return None
    seg = seq[start:end]
    out = []
    for pn, y0, y1, _ in seg:
        if out and out[-1][0] == pn: out[-1][2] = max(out[-1][2], y1 + .004)
        else: out.append([pn, max(0, y0 - .006), y1 + .004])
    return [[p, round(a, 4), round(b, 4)] for p, a, b in out]
