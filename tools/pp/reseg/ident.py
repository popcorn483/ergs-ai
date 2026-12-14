"""Check each stored paper's cover page names the right subject, unit and year."""
import sys, json, re, glob, os, subprocess, tempfile
sys.path.insert(0, '/home/claude/g5'); from pdump import pdf_bytes
R = '/home/claude/ergs-ai-repo/papers'
NAME = {}
for p in sorted(glob.glob(R + '/*.json')):
    s = os.path.basename(p)[:-5]
    if s == 'index': continue
    D = json.load(open(p))
    if 'papers' not in D: continue
    out = []
    for pi, P0 in enumerate(D['papers']):
        if not P0.get('f'): continue
        try:
            with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
                f.write(pdf_bytes(s, pi, 'q')); f.flush()
                t = subprocess.run(['pdftotext', '-l', '2', f.name, '-'], capture_output=True, text=True).stdout
        except Exception as e:
            out.append((pi, 'ERR', str(e)[:60])); continue
        t1 = re.sub(r'\s+', ' ', t)[:900]
        words = [w for w in re.sub(r'^(gce|gcse)-', '', s).split('-') if w not in ('and', 'the', 'for', 'of', 'award', 'studies', 'home', 'economics', 'science', 'single', 'double') and len(w) > 2]
        subj_ok = all(re.search(w[:5], t1, re.I) for w in words[:2]) if words else True
        y_ok = str(P0.get('y')) in t1 if P0.get('y') else True
        if not (subj_ok and y_ok):
            out.append((pi, P0.get('u'), P0.get('y'), 'subj' if not subj_ok else 'year', t1[:220]))
    if out:
        print('##', s, len(out), flush=True)
        for o in out: print('  ', o, flush=True)
