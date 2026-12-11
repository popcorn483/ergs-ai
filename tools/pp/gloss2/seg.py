import json, re, sys
sys.path.insert(0, '/home/claude/g2'); import crop
M = json.load(open('/home/claude/mia/meta.json'))
QN = re.compile(r"^\s*(\d{1,2})\s+(?=[A-Z\[(“\"‘])")
QL = re.compile(r"^\s*Q(\d{1,2})([a-h])?\s+(?=[A-Z])")
PT = re.compile(r"^\s*\(([a-h])\)\s*")
MK = re.compile(r"\[(\d{1,2})\]")
AVM = re.compile(r"Available Marks:\s*\[(\d{1,2})\]")
ANS = re.compile(r"^\s*(Award|Answers may include|Accept|Mark Scheme Expectations|Examples of|Indicative|The response|Level \d|\[\d\] to|Candidates)", re.I)
XS = {}
def segment(path):
    P = crop.lines(path); out = []; cur = None; section = ''; seqn = 0
    start = None
    for pn, (h, L) in enumerate(P, 1):
        txt = ' '.join(l[3] for l in L)
        if start is None and (re.search(r"Section A|Q1 |\b1\s+(Spend|Study|Choose|Name|Identify|Watch|Describe|List|Explain|Analyse|Read)", txt)) and pn > 1: start = pn
        if start is None: continue
        for (y0, y1, x, t) in L:
            t = t.strip()
            if re.match(r"^(\d{4,5}\.\d+|[\d.]+ ?[A-Z]? ?\d*$|\d+$)", t) or y0 / h > .95: continue
            if re.match(r"^Section [AB]\b", t): section = t; continue
            m = QN.match(t)
            if m and x < 60 and cur and cur['q'].isdigit() and int(m.group(1)) < int(cur['q']) - 1: return P, [r for r in out if not (any(o['q'] == r['q'] and o['p'] for o in out) and not r['p'])]
            if m and x < 60 and int(m.group(1)) <= 12 and (cur is None or (cur['q'].isdigit() and int(m.group(1)) == int(cur['q']) + 1)):
                cur = {'q': m.group(1), 'p': '', 'sec': section, 'lines': [], 'stem': []}; out.append(cur)
                cur['lines'].append((pn, y0 / h, y1 / h, t)); XS.setdefault(id(cur), []).append(x); continue
            ml = QL.match(t)
            if ml and x < 100:
                if cur and int(ml.group(1)) == 1 and int(cur['q'].lstrip('ABC')) > 1: seqn += 1
                ml_q = 'ABC'[min(seqn, 2)] + ml.group(1)
                if cur is None or ml_q != cur['q'] or not ml.group(2) or ('(' + ml.group(2) + ')') != cur['p']:
                    cur = {'q': ml_q, 'p': '(' + ml.group(2) + ')' if ml.group(2) else '', 'sec': section, 'lines': [], 'stem': []}; out.append(cur)
                cur['lines'].append((pn, y0 / h, y1 / h, t)); continue
            m2 = PT.match(t)
            if m2 and cur and 55 < x < 80:
                cur = {'q': cur['q'], 'p': '(' + m2.group(1) + ')', 'sec': section, 'lines': [], 'stem': cur['stem'] if cur['p'] else cur['lines']}; out.append(cur)
            if cur: cur['lines'].append((pn, y0 / h, y1 / h, t)); XS.setdefault(id(cur), []).append(x)
    # drop parent rows that only hold the stem of their parts
    res = []
    for i, r in enumerate(out):
        has_parts = any(o['q'] == r['q'] and o['p'] for o in out)
        if has_parts and not r['p']: continue
        res.append(r)
    return P, res
def bands(lines):
    out = []
    for pn, a, b, t in lines:
        if out and out[-1][0] == pn: out[-1][2] = round(b + .006, 4)
        else: out.append([pn, round(max(0, a - .008), 4), round(b + .006, 4)])
    return out
if __name__ == '__main__':
    for m in M:
        if m['k'] != 'ms': continue
        P, R = segment(f"/home/claude/mia/raw/mia-{m['lvl']}__ms-{m['i']}.bin")
        print(m['i'], m['y'], m['t'][:20], ' '.join(r['q'] + r['p'] for r in R))
