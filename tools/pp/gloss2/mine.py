import json, glob, re, collections, sys
Q = "[‘'\"“]"; QE = "[’'\"”]"
TERM = r"([A-Za-z][A-Za-z0-9 \-’'/()]{1,60}?)"
END = r"(?=\s*(?:[.?:;,\[]|\(\d|\s+(?:in|as|when|with|for|and give|and explain|using|to|of a|of an)\b|$))"
PATS = [
 (r"(?:define|definition of|what is meant by|meaning of|explain the term|explain what is meant by|state what is meant by|describe what is meant by|give the meaning of|explain the meaning of|what do you understand by|explain the concept of|define the concept of)\s+(?:the\s+)?(?:key\s+)?(?:terms?|phrase|word|concept|expression)?\s*" + Q + r"([^’'\"”]{2,70})" + QE, 'def'),
 (r"(?:the\s+)?(?:key\s+)?terms?\s+" + Q + r"([^’'\"”]{2,70})" + QE, 'def'),
 (r"(?:define|definition of|what is meant by|meaning of|explain the term|explain what is meant by|state what is meant by|describe what is meant by|give the meaning of|explain the meaning of)\s+(?:the\s+)?(?:terms?\s+|phrase\s+|word\s+)?(?:an?\s+)?" + TERM + END, 'def'),
 (r"(?:state|write down|give|recall)\s+(?:the\s+)?(?:principle of|law of|definition of)\s+" + TERM + END, 'law'),
 (r"(?:state|write down|give|recall)\s+([A-Z][a-z’']+(?:[’']s)?\s+(?:first\s+|second\s+|third\s+)?(?:law|principle|rule|theorem)(?:\s+of [a-z ]+)?)", 'law'),
 (r"complete the (?:following )?definition of\s+(?:the\s+)?(?:an?\s+)?" + TERM + END, 'def'),
 (r"what is (?:an?|the)\s+" + TERM + r"\s*\?", 'whatis'),
]
PATS = [(re.compile(p, re.I), k) for p, k in PATS]
STOP = re.compile(r"^(this|it|these|those|them|each|following|above|below|word|term|terms|phrase|value|answer|statement|your|its|that|which|one|two|three)\b", re.I)
def clean(t):
    t = re.sub(r"\s+", " ", t).strip(" .,:;’'\"”“‘")
    t = re.sub(r"^(?:the|an?)\s+", "", t, flags=re.I)
    return t
out = {}
for f in sorted(glob.glob('/home/claude/qtm2/*.json')):
    s = f.split('/')[-1][:-5]; T = json.load(open(f)); terms = collections.defaultdict(lambda: {'rows': [], 'k': set()})
    for r, (qt, ms) in T.items():
        qt = qt.replace('\t', ' ')
        for rx, kind in PATS:
            for m in rx.finditer(qt):
                t = clean(m.group(1))
                if len(t) < 3 or STOP.search(t) or len(t.split()) > 7: continue
                if kind == 'whatis' and (len(t.split()) > 4 or re.search(r"\b(value|reading|mass|number|total|difference|reason|purpose|name|effect|cost|percentage|probability|ratio|area|volume|speed|time|length|resistance|current|voltage|energy|power|force)\b", t, re.I)): continue
                e = terms[t.lower()]; e['k'].add(kind)
                if int(r) not in e['rows']: e['rows'].append(int(r))
    out[s] = {k: {'rows': v['rows'], 'k': sorted(v['k'])} for k, v in terms.items()}
json.dump(out, open('/home/claude/g2/mined.json', 'w'), ensure_ascii=False)
for s, v in out.items(): print(s, len(v))
print('total', sum(len(v) for v in out.values()))
