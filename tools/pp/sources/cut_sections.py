"""Stop question crops at the next 'Section X' / 'Option N:' heading (a question must not run into another section/option), then rebuild question text."""
import sys, json, re
sys.path.insert(0, '/home/claude/g5'); import ctx
slug = sys.argv[1]; R = '/home/claude/ergs-ai-repo/papers'
D = json.load(open(f'{R}/{slug}.json')); T = json.load(open(f'/home/claude/qtm2/{slug}.json'))
H = re.compile(r'^(Section [A-C]\b|Option \d\s*:)')
n = 0
for k, q in enumerate(D['qs']):
    if not D['papers'][q[0]].get('f') or not q[7]: continue
    P = ctx.plines(slug, q[0]); out = []
    for i, b in enumerate(q[7]):
        L = P[b[0] - 1] if b[0] - 1 < len(P) else []
        hit = [l[0] for l in L if H.match(l[3].strip()) and '....' not in l[3] and l[0] > b[1] + (0.02 if i == 0 else -0.01) and l[0] < b[2]]
        if hit:
            if hit[0] - b[1] > .03: out.append([b[0], b[1], round(hit[0] - .005, 4)])
            break
        out.append(b)
    if out != q[7]:
        n += 1; q[7] = out
        T[str(k)][0] = '\n'.join(l[3] for pg, t0, t1 in out for l in P[pg - 1] if t0 <= l[0] <= t1)
json.dump(D, open(f'{R}/{slug}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
json.dump(T, open(f'/home/claude/qtm2/{slug}.json', 'w'), ensure_ascii=False)
print(slug, 'questions cut at a section/option boundary:', n)
