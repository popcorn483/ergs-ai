import os, re, json, subprocess, tempfile, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
K = AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode('jsTC70mVZJH1oXP1liyuCA=='), iterations=200000).derive(os.environ['ERGS_KEY'].encode()))
out = {}
for slug in ['gcse-moving-image-arts', 'gce-moving-image-arts']:
    D = json.load(open(f'/home/claude/ergs-ai-repo/papers/{slug}.json'))
    for pi, P in enumerate(D['papers']):
        b = open(f'/home/claude/ergs-papers-5/papers/pdf/{slug}/{pi}-m.bin', 'rb').read()
        with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
            f.write(K.decrypt(b[:12], b[12:], None)); f.flush()
            t = subprocess.run(['pdftotext', '-layout', f.name, '-'], capture_output=True, text=True).stdout
        out[f'{slug}|{pi}'] = t
json.dump(out, open('/home/claude/g5/mstext.json', 'w'))
