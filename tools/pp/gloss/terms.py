import json, glob, re, sys, collections
MIN = 10
DEF = re.compile(r"\b(define|definition of|what is meant by|explain what is meant by|state what is meant by|give the meaning of|meaning of the term|explain the term|describe what is meant by|the term)\b", re.I)
PAT = [
 r"(?:what is meant by|meaning of|explain the term|define|definition of|describe what is meant by)\s+(?:the\s+)?(?:terms?|phrase|word|concept)?\s*[‘'\"“]([^’'\"”]{2,60})[’'\"”]",
 r"(?:the\s+)?terms?\s+[‘'\"“]([^’'\"”]{2,60})[’'\"”]",
 r"(?:what is meant by|define|definition of|explain the term|describe what is meant by)\s+(?:the\s+)?(?:terms?\s+|phrase\s+)?([a-z][a-z \-]{2,50}?)\s*(?:[.?:(\[]|$| in the context| as used| with reference| when| for )",
]
STOP = {'this', 'it', 'the', 'a', 'an', 'each', 'following', 'these', 'those', 'them'}
out = {}
for f in sorted(glob.glob('/home/claude/qtm/*.json')):
    s = f.split('/')[-1][:-5]; T = json.load(open(f))
    hits = {k: v for k, v in T.items() if DEF.search(v[0])}
    if len(hits) < MIN: continue
    terms = collections.defaultdict(list)
    for k, (qt, ms) in hits.items():
        found = []
        for m in re.finditer(r"(?:define|what is meant by|meaning of|the term|explain the term|describe what is meant by|definition of)", qt, re.I):
            seg = qt[m.start(): m.start() + 140]
            for p in PAT:
                mm = re.search(p, seg, re.I)
                if mm:
                    t = re.sub(r'\s+', ' ', mm.group(1)).strip(' .,;:-').lower()
                    if t and t not in STOP and len(t) > 2 and not re.match(r'^(is|are|by|of)\b', t): found.append(t)
                    break
        for t in dict.fromkeys(found): terms[t].append(int(k))
    out[s] = {t: v for t, v in terms.items()}
json.dump(out, open('/home/claude/terms.json', 'w'), indent=0, ensure_ascii=False)
for s, t in out.items(): print(s, len(t), list(t)[:12])
print('total', sum(len(t) for t in out.values()))
