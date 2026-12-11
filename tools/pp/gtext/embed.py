"""Embed CCEA wording (encrypted) into papers/gloss/*.json as 'wx'; terms whose wording couldn't be verified lose their cut-out."""
import os, re, json, glob, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
K = AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode('jsTC70mVZJH1oXP1liyuCA=='), iterations=200000).derive(os.environ['ERGS_KEY'].encode()))
R = '/home/claude/ergs-ai-repo/papers/gloss'
def points(s, kind):
    L = [l.strip() for l in s.split('\n') if l.strip()]
    if kind != 'ms': return re.sub(r'\s+', ' ', ' '.join(L)).strip()
    out = []
    for l in L:
        l = re.sub(r'^[•\-–]\s*', '', l)
        if out and (re.match(r'[a-z(]', l) or re.search(r'([,/]|\b(or|and|of|the|a|to|in|by|that|which|be|is|are|with|for))$', out[-1])): out[-1] += ' ' + l
        else: out.append(l)
    return '\n'.join(x.rstrip(' ;') for x in out)
tot = kept = 0
for gp in sorted(glob.glob(R + '/*.json')):
    slug = os.path.basename(gp)[:-5]
    if slug.startswith('_'): continue
    op = f'/home/claude/g4/out/{slug}.json'
    if not os.path.exists(op): continue
    G = json.load(open(gp)); O = json.load(open(op)); W = {}
    for i, t in enumerate(G['terms']):
        c = t.get('c')
        if not c: continue
        tot += 1
        if str(i) in O: W[i] = points(O[str(i)], c['s']); kept += 1
        else: del t['c']
    if W:
        iv = os.urandom(12); G['wx'] = base64.b64encode(iv + K.encrypt(iv, json.dumps(W, ensure_ascii=False).encode(), None)).decode()
    else: G.pop('wx', None)
    json.dump(G, open(gp, 'w'), separators=(',', ':'), ensure_ascii=False)
print('cut-outs', tot, 'now text', kept)
