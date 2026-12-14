import os, re, sys, json, subprocess, tempfile, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
K = AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode('jsTC70mVZJH1oXP1liyuCA=='), iterations=200000).derive(os.environ['ERGS_KEY'].encode()))
def local(url):
    m = re.match(r'https://popcorn483\.github\.io/([^/]+)/(.*)', url); r = m.group(1); return f'/home/claude/{"ergs-ai-repo" if r == "ergs-ai" else r}/{m.group(2)}'
def pdf_bytes(slug, pi, kind='q'):
    D = json.load(open(f'/home/claude/ergs-ai-repo/papers/{slug}.json')); P = D['papers'][pi]
    base = (P.get('h') or D.get('host') or 'https://popcorn483.github.io/ergs-ai/') + f'papers/pdf/{slug}/{pi}-{kind}.bin'; n = P.get('sq' if kind == 'q' else 'sm')
    p = local(base); b = b''.join(open(f'{p}.{i}', 'rb').read() for i in range(n)) if n else open(p, 'rb').read()
    return K.decrypt(b[:12], b[12:], None)
def pages(slug, pi, kind='q'):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(pdf_bytes(slug, pi, kind)); f.flush()
        t = subprocess.run(['pdftotext', '-layout', f.name, '-'], capture_output=True, text=True).stdout
    return t.split('\f')
if __name__ == '__main__':
    slug, pi = sys.argv[1], int(sys.argv[2])
    for i, p in enumerate(pages(slug, pi)):
        ls = [re.sub(r'\s+', ' ', l).strip() for l in p.split('\n') if l.strip()]
        print(f'--- p{i+1}:', ' | '.join(ls[:6])[:260])
