import json, re, importlib.util
D = {}
for f in ('defs1', 'defs2', 'defs3'):
    sp = importlib.util.spec_from_file_location(f, f'/home/claude/{f}.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for s, v in m.D.items(): D.setdefault(s, {}).update(v)
JUNK = re.compile(r"^(following|each|this|these|words in bold|your answer|its|statement|term ic$|in bold|discrim$|fragmentati$|n term|k w$|and give|and describe|movement pattern|how a message|history …|the media|human reason|ethnicity (requires|in britain)|quality using|break-even using|leasing using|flow production using|sustainability states|a in the|p in the|rotor collected|high solids|dil$|saying the|to beckon|first party|protected bonus|cost and profit|class |float and|ear in relation|dry matter|weaned$|internal$|involuntary$|asymmetric$|hydrated$|calcined$|soluble$|toxic$|finite$|synthetic$|exceeding|stakeholder to|digital trading to|marketing to|data information)", re.I)
def norm(t):
    t = t.lower().strip()
    t = re.sub(r"^(what is meant by( the term)?|word|term)\s+", "", t)
    t = re.sub(r"^(a|an|the)\s+", "", t)
    t = re.sub(r"\s+(and give.*|and its .*|and why.*|and provide.*|and what.*|and describe.*|with an example|in terms of .*|by completing.*|by adding.*|in this context|in the workplace|in a graph|in relation to .*|of a wind turbine|of an object|of an enzyme|of a material|of a converging lens|in production.*|about a fixed point|and explain.*)$", "", t)
    t = re.sub(r"^relative in the term ", "", t)
    return t.strip(' .,')
T2 = json.load(open('terms2.json')); old = json.load(open('terms_clean.json'))
out = {s: {k: list(v) for k, v in d.items()} for s, d in old.items()}
need = {}
for s, terms in T2.items():
    defs = D.get(s, {})
    for raw, rows in terms.items():
        if JUNK.search(raw.strip()): continue
        k = norm(raw)
        if len(k) < 3: continue
        # match an existing key loosely
        cand = [k, 'a ' + k, 'an ' + k, re.sub(r's$', '', k)]
        hit = next((c for c in cand if c in defs or c in out.get(s, {})), None)
        key = hit or k
        e = out.setdefault(s, {}).setdefault(key, [])
        for r in rows:
            if r not in e: e.append(r)
        if key not in defs: need.setdefault(s, []).append(key)
json.dump(out, open('terms_clean2.json', 'w'), indent=0, ensure_ascii=False)
for s, v in need.items(): print(s, sorted(set(v)))
print(sum(len(set(v)) for v in need.values()))
