"""Drop question bands that contain only answer lines (rows of underscores/dots) and page furniture, so crops and PDFs skip blank writing space."""
import os, re, sys, json, glob
sys.path.insert(0, '/home/claude/g5'); import ctx
R = '/home/claude/ergs-ai-repo/papers'
FURN = re.compile(r'^(Use the (lines|space) below if required\.?|Answer space for|Continue on the lines below.*|_{3,}|\.{6,}|…+|Examiner Only|Marks Remark|Marks|Remark|\d{1,2}|\*\w+\*|\[Turn over\]|Turn over|BLANK PAGE|DO NOT WRITE ON THIS PAGE|\d{4,6}(\.\d+)?)$')
def blank(L, b):
    inb = [l for l in L if b[1] - .002 <= l[0] and l[1] <= b[2] + .004]
    lines = sum(1 for l in inb if re.fullmatch(r'[_.…\s]{6,}(\[\d+\])?', l[3].strip()))
    other = [l for l in inb if not FURN.match(l[3].strip()) and not re.fullmatch(r'[_.…\s]+(\[\d+\])?', l[3].strip())]
    return lines >= 4 and not other
def run(slug):
    p = f'{R}/{slug}.json'; D = json.load(open(p)); n = 0
    for q in D['qs']:
        if not D['papers'][q[0]].get('f') or not q[7] or len(q[7]) < 2: continue
        try: P = ctx.plines(slug, q[0])
        except Exception: continue
        keep = [b for i, b in enumerate(q[7]) if i == 0 or not (b[0] - 1 < len(P) and blank(P[b[0] - 1], b))]
        if len(keep) < len(q[7]): n += len(q[7]) - len(keep); q[7] = keep
        for b in q[7]:   # cut a run of 4+ empty answer lines off the bottom of a band
            if b[0] - 1 >= len(P): continue
            inb = [l for l in P[b[0] - 1] if b[1] - .002 <= l[0] and l[1] <= b[2] + .004]
            real = [l for l in inb if not FURN.match(l[3].strip()) and not re.fullmatch(r'[_.…\s]+(\[\d+\])?', l[3].strip())]
            if not real: continue
            tail = [l for l in inb if l[0] > max(r[1] for r in real)]
            if sum(1 for l in tail if re.fullmatch(r'[_.…\s]{6,}(\[\d+\])?', l[3].strip())) >= 4 and all(FURN.match(l[3].strip()) or re.fullmatch(r'[_.…\s]+(\[\d+\])?', l[3].strip()) for l in tail):
                nb = round(max(r[1] for r in real) + .015, 4)
                if nb < b[2] - .03: b[2] = nb; n += 1
    if n: json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
    return n
if __name__ == '__main__':
    for s in sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(R + '/*.json') if not f.endswith('index.json')):
        n = run(s)
        if n: print(s, 'blank answer-line bands removed:', n)
