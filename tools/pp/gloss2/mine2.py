import json, glob, re, collections, sys
sys.path.insert(0, '/home/claude/g2'); import parts
exec(open('/home/claude/g2/mine.py').read().split("out = {}")[0])
REV = re.compile(r"(?:what (?:\w+ )?term|give the (?:\w+ )?term|name the (?:\w+ )?term|state the (?:\w+ )?term|which (?:\w+ )?term|what (?:\w+ )?name is given|what is the (?:\w+ )?name (?:given )?(?:to|for) (?:th(?:is|ese|e) )?(?:process|type|condition|structure|movement)|name (?:this|the) (?:process|type of|condition)|what word (?:is used to )?describes?|(?:is|are) (?:known|called|referred to) as\s*[:_.]|the (?:\w+ )?term (?:used )?(?:to describe|for)\b|(?:is|are) called\s*[:_.]|is (?:the )?name (?:given )?(?:to|for)|(?:is|are) (?:defined|described) as\s*[:_.]|this (?:is|was) (?:known|called) as|name (?:given|used) (?:to|for) (?:a|an|the|this))", re.I)
ANS = re.compile(r"^\s*(?:\[\d\]\s*)?([A-Za-z][A-Za-z \-’'()]{1,50}?)\s*(?:[;/,\[]|\bor\b|\(|$)")
def ans(a):
    a = re.sub(r"^(?:\d+\s*)?(?:Any|Award|Accept|Indicative content)\b.*", "", a)
    m = ANS.match(a)
    if not m: return ''
    t = m.group(1).strip()
    if len(t.split()) > 5 or re.match(r"(?i)^(any|award|accept|one|two|the answer|candidates|max|a|b|c|d|e)$", t): return ''
    return t
out = {}
for f in sorted(glob.glob('/home/claude/qtm2/*.json')):
    s = f.split('/')[-1][:-5]; T = json.load(open(f)); terms = {}
    def add(t, r, kind, ctx='', path=''):
        t = clean(t)
        if len(t) < 3 or STOP.search(t) or len(t.split()) > 7: return
        e = terms.setdefault(t.lower(), {'t': t, 'rows': [], 'k': [], 'ctx': [], 'hits': []})
        if [r, path, kind] not in e['hits']: e['hits'].append([r, path, kind])
        if kind not in e['k']: e['k'].append(kind)
        if r not in e['rows']: e['rows'].append(r)
        if ctx and len(e['ctx']) < 3: e['ctx'].append(ctx)
    for r, (qt, ms) in T.items():
        r = int(r)
        for path, seg in parts.split(qt):
            for rx, kind in PATS:
                for m in rx.finditer(seg):
                    t = clean(m.group(1))
                    if kind == 'whatis' and (len(t.split()) > 4 or re.search(r"\b(value|reading|mass|number|total|difference|reason|purpose|name|effect|cost|percentage|probability|ratio|area|volume|speed|time|length|resistance|current|voltage|energy|power|force)\b", t, re.I)): continue
                    add(t, r, kind, ms and parts.ms_answer(ms, path, 220), path)
            if REV.search(seg) and ms:
                raw = parts.ms_answer(ms, path, 300); raw = raw.split(':')[-1] if re.search(r'(?:as|called|is|are|by)\s*:', raw) else raw; raw = raw[:120]; a = ans(raw)
                L = re.match(r"^\s*(?:\[\d\]\s*)?([A-D])\b", raw)
                L = L or re.match(r"^\s*([A-D])\s+([a-z][A-Za-z \-’']{1,40}?)\s*(?:\(|\[|;|$)", raw)
                if L and L.lastindex == 2: a = L.group(2).strip(); L = None
                if L:
                    seg1 = re.sub(r"[_\s]+", " ", seg)
                    mm = re.search(r"(?:^|\s)" + L.group(1) + r"\s+([a-z][A-Za-z \-’']{1,40}?)(?=\s+[A-D]\s|\s*\[|\s*$)", seg1)
                    a = mm.group(1).strip() if mm else ''
                if a: add(a, r, 'rev', re.sub(r"[_\s]+", " ", seg).strip()[:220], path)
    out[s] = terms
json.dump(out, open('/home/claude/g2/mined2.json', 'w'), ensure_ascii=False)
for s, v in out.items(): print(s, len(v), sum(1 for e in v.values() if 'rev' in e['k']))
print('total', sum(len(v) for v in out.values()))
