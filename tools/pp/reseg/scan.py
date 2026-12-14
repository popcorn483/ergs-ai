"""Find papers whose question numbering restarts (sections) but whose stored questions only cover the first run."""
import sys, json, re, glob, os
sys.path.insert(0, '/home/claude/g5'); import hist_reseg as H
R = '/home/claude/ergs-ai-repo/papers'
out = {}
slugs = sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(R + '/*.json') if 'index' not in p)
for slug in slugs:
    try: D = json.load(open(f'{R}/{slug}.json'))
    except Exception: continue
    if 'papers' not in D: continue
    H.SLUG = slug
    for pi, P0 in enumerate(D['papers']):
        if not P0.get('f'): continue
        try: P = H.plines(pi, 'q')
        except Exception as e: continue
        nums = []
        for i, L in enumerate(P):
            if i == 0: continue
            for l in L:
                t = l[3].strip()
                if re.fullmatch(r'(SECTION|Section) [B-F]\b.{0,60}', t) and l[2] < 300: nums.append('S')
                elif l[2] < 75 and .06 < l[0] < .93 and (re.fullmatch(r'\d{1,2}', t) or re.match(r'^\d{1,2}\s+(\([a-z]\)\s+)?[A-Z(]', t)) and not re.match(r'^\d{1,2}\s+(hour|minute|mark|page)', t, re.I):
                    nums.append(int(t.split()[0]))
        runs, cur = [], []
        sec = False
        for n in nums:
            if n == 'S': sec = True; continue
            if cur and n < cur[-1] and n == 1:
                if not sec: break
                runs.append(cur); cur = []; sec = False
            if not cur or n >= cur[-1]: cur.append(n)
        if cur: runs.append(cur)
        runs = [r for r in runs if len(set(r)) >= 2]
        stored = len({re.match(r'[A-Za-z ·]*?(\d+)', str(q[1])).group(1) if re.match(r'[A-Za-z ·]*?(\d+)', str(q[1])) else q[1] for q in D['qs'] if q[0] == pi})
        total = sum(len(set(r)) for r in runs)
        if len(runs) > 1 and stored < total * .8:
            out.setdefault(slug, []).append((pi, P0.get('u'), P0.get('y'), stored, [sorted(set(r)) for r in runs]))
    if slug in out: print(slug, len(out[slug]), out[slug][:2], flush=True)
json.dump(out, open('/home/claude/g7/restarts.json', 'w'))
