import json, re, os, shutil, sys
sys.argv = ['x']; exec(open('/home/claude/mia/seg.py').read().split("if __name__")[0])
REPO = '/home/claude/ergs-ai-repo'; EP5 = '/home/claude/ergs-papers-5'; H5 = 'https://popcorn483.github.io/ergs-papers-5/'
TOP = {
 'gcse': ['Camera: shots, angles and movement', 'Editing', 'Sound', 'Mise-en-scène and lighting', 'Genre and narrative', 'Representation and audience', 'Planning: storyboards, scripts and shot lists', 'Animation', 'Industry, roles and production management'],
 'gce': ['AS: Classical Hollywood Style and Hitchcock', 'AS: Analysing suspense sequences', 'AS: German Expressionism, Film Noir and Soviet Montage', 'AS: Analysing expressionist sequences', 'A2: Realism – narrative and visual style', 'A2: Poetic realism', 'A2: Directing a script page', 'A2: Comparing two sequences'],
}
KW = [(0, r"(?<!screen )\bshot\b|(?<!screen )shots|camera|angle|framing|close-up|tracking|pan\b|tilt|zoom|handheld|composition"), (1, r"edit|cut\b|cuts|montage|transition|pace|continuity|match"), (2, r"sound|music|diegetic|foley|soundtrack|dialogue|voice-over"),
      (3, r"mise-en-sc|lighting|costume|props|set\b|setting|colour|location|make-up"), (4, r"genre|narrat|trope|plot|story|character|conventions"), (5, r"represent|audience|stereotyp|impression|viewer"),
      (6, r"storyboard|script|shot list|prop list|planning|synopsis|treatment|pitch"), (7, r"animat|stop[- ]motion|claymation|cel\b|cgi"), (8, r"industry|professional role|producer|production designer|responsibilit|hazard|precaution|budget|funding|distribut|exhibit|health and safety|risk|legal|copyright|release form|location scout")]
for lvl, slug, sk, lab in (('gcse', 'gcse-moving-image-arts', 'gcse-moving-image-arts-2017', 'GCSE'), ('gce', 'gce-moving-image-arts', 'gce-moving-image-arts-2016', 'A Level')):
    papers, qs = [], []
    d = f'{EP5}/papers/pdf/{slug}'; os.makedirs(d, exist_ok=True)
    for m in sorted([m for m in M if m['k'] == 'ms' and m['lvl'] == lvl], key=lambda m: (-m['y'], m['t'])):
        src = f"/home/claude/mia/raw/mia-{lvl}__ms-{m['i']}.bin"; P, R = segment(src)
        if not R: continue
        t = m['t']
        u = 'AS2' if t.startswith('AS') else 'A22' if t.startswith('A2') else ('U3' if 'Unit 3' in t else 'C1')
        pi = len(papers)
        dup = any(p['y'] == m['y'] and p['u'] == u for p in papers)
        p = {'y': m['y'], 's': m['s'], 't': '', 'u': u, 'b': '', 'o': '', 'np': len(P), 'ms': True, 'nq': len(R), 'mk': 0, 'f': 1}
        if dup: p['dup'] = 1
        papers.append(p)
        shutil.copy(src, f'{d}/{pi}-q.bin'); shutil.copy(src, f'{d}/{pi}-m.bin')
        mk_tot = 0
        for r in R:
            L = r['lines']; txt = ' '.join(x[3] for x in L)
            ai = next((k for k, x in enumerate(L) if k > 0 and ANS.match(x[3])), len(L))
            if lvl == 'gcse' and not r['q'][0].isalpha():
                xs = XS[id(r)]
                ai = min(ai, next((k for k in range(1, len(L)) if (xs[k] < 60 and not QN.match(L[k][3])) or re.match(r"^\s*[A-Z•\d]", L[k][3])), len(L)))
            qb = bands(L[:max(1, ai)]); mb = bands(L)
            mm = AVM.search(txt) or None
            mk = int(mm.group(1)) if mm else (int(MK.findall(txt)[-1]) if MK.findall(txt) else (int(re.search(r"\((\d+) marks?\)", txt).group(1)) if re.search(r"\((\d+) marks?\)", txt) else 0))
            mk_tot += mk
            stem = bands(r['stem']) if r['stem'] else 0
            qtxt = ' '.join(x[3] for x in L[:ai]) + ' ' + ' '.join(x[3] for x in r['stem'])
            if lvl == 'gce':
                n = int(re.sub(r'\D', '', r['q']) or 1); t1 = (n - 1) + (4 if u == 'A22' else 0); t2 = -1
            else:
                ptxt = ' '.join(x[3] for x in L[:ai]); stx = ' '.join(x[3] for x in r['stem'])
                atx = ' '.join(x[3] for x in L[ai:ai + 12])
                sc = sorted(((3 * len(re.findall(rx, ptxt, re.I)) + 2 * len(re.findall(rx, stx, re.I)) + len(re.findall(rx, atx, re.I)), k) for k, rx in KW), reverse=True)
                t1 = sc[0][1] if sc[0][0] else -1; t2 = sc[1][1] if len(sc) > 1 and sc[1][0] else -1
            qs.append([pi, r['q'] + r['p'], qb[0][0], mk, mb[0][0], t1, t2, qb, stem, mb, 0])
        p['mk'] = mk_tot
    J = {'l': lab, 's': 'Moving Image Arts', 'host': H5, 'topics': [['*', n] for n in TOP[lvl]], 'papers': papers, 'qs': qs}
    json.dump(J, open(f'{REPO}/papers/{slug}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    print(slug, len(papers), len(qs), [sum(1 for q in qs if q[5] == i) for i in range(len(TOP[lvl]))], sum(1 for q in qs if q[5] < 0))
