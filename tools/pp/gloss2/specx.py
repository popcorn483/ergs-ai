import json, re, collections
S = json.load(open('/home/claude/spec/specs.json'))
KEYHEAD = re.compile(r"^(?:key\s+(?:[a-z]+\s+){0,2}(?:terms?|terminology|vocabulary|words|concepts)|(?:subject[- ]specific\s+)?(?:terms|terminology|vocabulary)\s*:?|glossary(?: of (?:key )?terms)?)\s*:?\s*$", re.I)
DEFLINE = re.compile(r"\b(define|definitions? of|recall (?:the )?definitions?|meaning of (?:the )?(?:terms?|following)|what is meant by|understand (?:and use )?the (?:following )?terms?|use (?:the )?(?:following )?(?:key )?terms|know (?:and use )?the (?:following )?terms?|explain the (?:following )?terms?|terms?\s*:)", re.I)
def items(txt):
    txt = re.sub(r"\s+", " ", txt)
    parts = re.split(r"\s*(?:;|,|•|–(?=\s)| and (?=[a-z]))\s*", txt)
    out = []
    for p in parts:
        p = re.sub(r"\(.*?\)", "", p).strip(" .:;,-–•")
        p = re.sub(r"^(?:and|or|the|an?|including|e\.g\.)\s+", "", p, flags=re.I).strip()
        if 2 < len(p) <= 45 and len(p.split()) <= 6 and not re.search(r"\b(students?|should|able|following|demonstrate|knowledge|understanding|including|example|using|within|such as)\b", p, re.I):
            out.append(p)
    return out
R = {}
for k, v in S.items():
    terms = collections.OrderedDict()
    for pi, lines in enumerate(v['pages']):
        i = 0
        while i < len(lines):
            l = lines[i]
            if KEYHEAD.match(l.strip()) or re.match(r"^key [a-z ]*terms?\b", l, re.I):
                blk = []; j = i + 1
                while j < len(lines) and j < i + 25 and not re.match(r"^(Content|Learning Outcomes|Theme|Unit|Students|\d+(\.\d+)*\s)", lines[j]):
                    blk.append(lines[j]); j += 1
                for t in items(' '.join(blk)): terms.setdefault(t.lower(), (t, pi + 1, 'key'))
                i = j; continue
            if DEFLINE.search(l):
                rest = l[DEFLINE.search(l).end():]
                blk = [rest]; j = i + 1
                while j < len(lines) and j < i + 12 and (re.match(r"^\s*[–-]\s", lines[j]) or (not re.match(r"^\s*•", lines[j]) and len(blk) < 3)):
                    if re.match(r"^\s*•", lines[j]): break
                    blk.append(lines[j]); j += 1
                for t in items(' '.join(blk)): terms.setdefault(t.lower(), (t, pi + 1, 'def'))
            i += 1
    R[k] = [list(x) for x in terms.values()]
json.dump(R, open('/home/claude/spec/specterms.json', 'w'), ensure_ascii=False)
for k, v in R.items(): print(k, len(v), '|', '; '.join(x[0] for x in v[:25]))
print('TOTAL', sum(len(v) for v in R.values()))
