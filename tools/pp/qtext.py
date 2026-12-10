"""Extract the text of each question row (paper crop + stem) from the encrypted papers.
usage: python3 -I qtext.py <json> <pdfdir> <out.json> [ms]"""
import sys, os, json, base64, io
import pdfplumber
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
K = AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode('jsTC70mVZJH1oXP1liyuCA=='), iterations=200000).derive(os.environ['ERGS_KEY'].encode()))  # staff password from the environment, never stored in the repo
D = json.load(open(sys.argv[1])); pdir = sys.argv[2]; ms = len(sys.argv) > 4
cache = {}
import subprocess, re, tempfile, html
def words(pi, kind):
    k = (pi, kind)
    if k not in cache:
        try:
            b = open(f'{pdir}/{pi}-{kind}.bin', 'rb').read()
            with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
                f.write(K.decrypt(b[:12], b[12:], None)); f.flush()
                out = subprocess.run(['pdftotext', '-bbox', f.name, '-'], capture_output=True, text=True).stdout
            pages = []
            for pg in re.finditer(r'<page width="[\d.]+" height="([\d.]+)">(.*?)</page>', out, re.S):
                ws = [{'top': float(m.group(1)), 'text': html.unescape(m.group(2))} for m in re.finditer(r'<word xMin="[\d.]+" yMin="([\d.]+)"[^>]*>(.*?)</word>', pg.group(2))]
                pages.append((float(pg.group(1)), ws))
            cache[k] = pages
        except Exception as e:
            cache[k] = None
    return cache[k]
def region(pi, kind, C):
    W = words(pi, kind); out = []
    if not W or not C: return ''
    for pn, t, b in C:
        if pn < 1 or pn > len(W): continue
        h, ws = W[pn - 1]
        out += [w['text'] for w in ws if t * h <= w['top'] <= b * h]
    return ' '.join(out)
res = {}
for i, q in enumerate(D['qs']):
    pi = q[0]
    if not D['papers'][pi].get('f') or not q[7]: continue
    t = region(pi, 'q', (q[8] or []) + q[7])
    m = region(pi, 'm', q[9]) if ms and q[9] else ''
    res[i] = [t, m] if ms else t
json.dump(res, open(sys.argv[3], 'w'), ensure_ascii=False)
print(len(res), 'rows')
