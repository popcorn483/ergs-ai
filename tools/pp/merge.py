import json, os, sys, glob
REPO = '/home/claude/ergs-ai-repo'; UN = '/home/claude/unpack'
EP2 = 'https://popcorn483.github.io/ergs-papers-2/'; EPG = 'https://popcorn483.github.io/ergs-papers-gcse/'
write = len(sys.argv) > 1 and sys.argv[1] == 'write'
key = lambda p: (p['y'], p['s'], p['t'], p['u'], p['b'], p['o'])
idx = json.load(open(f'{REPO}/papers/index.json'))
report = []
for q in idx['quals']:
    s = q['k']; jf = f'{REPO}/papers/{s}.json'; J = json.load(open(jf))
    rf = f'{UN}/json/{s}/record.json'
    if not os.path.exists(rf): report.append((s, 'NO RECORD')); continue
    R = json.load(open(rf))
    nJ, nR = len(J['papers']), len(R['papers'])
    bad = [i for i in range(min(nJ, nR)) if key(J['papers'][i]) != key(R['papers'][i])]
    rowsOK = len(R['qs']) >= len(J['qs']) and all(R['qs'][i][:5] == J['qs'][i][:5] and R['qs'][i][7] == J['qs'][i][7] for i in range(len(J['qs'])))
    if bad or nR < nJ or not rowsOK:
        report.append((s, f'MISMATCH papers {nJ}->{nR} badkeys {bad[:5]} rowsOK {rowsOK} rows {len(J["qs"])}->{len(R["qs"])}')); continue
    M = dict(R)
    for f in ('l', 's', 'zip', 'unitNames', 'paperUnitNames', 'gloss'):
        if f in J: M[f] = J[f]
    # app-side fields kept from the current file: hosts, flags, audio
    newF = sum(1 for p in R['papers'] if p.get('f')) and not J.get('host') and not any(p.get('f') for p in J['papers'])
    M['host'] = J.get('host') or (EP2 if newF and os.path.isdir(f'/home/claude/ergs-papers-2/papers/pdf/{s}') else None)
    if not M['host']: M.pop('host', None)
    for i, p in enumerate(M['papers']):
        if i < nJ:
            for f in ('ga', 'mv', 'au', 'ai', 'sp'):
                if f in J['papers'][i]: p[f] = J['papers'][i][f]
                else: p.pop(f, None)
            if J['papers'][i].get('f'): p['f'] = 1
    # topics: keep the current list; existing rows keep current topics, new rows mapped by name
    if R['topics'] != J['topics']:
        names = {t[1]: k for k, t in enumerate(J['topics'])}
        for i, row in enumerate(M['qs']):
            if i < len(J['qs']): row[5], row[6] = J['qs'][i][5], J['qs'][i][6]
            else:
                row[5] = names.get(R['topics'][row[5]][1], -1) if row[5] >= 0 else -1
                row[6] = names.get(R['topics'][row[6]][1], -1) if row[6] >= 0 else -1
        M['topics'] = J['topics']
    nrep = len(R.get('reps') or [])
    repfiles = sorted(glob.glob(f'{UN}/rep/{s}/r*.bin'))
    have = {os.path.basename(f) for f in repfiles} | {os.path.basename(f) for f in glob.glob(f'/home/claude/ergs-papers-2/papers/pdf/{s}/r*.bin')}
    missing = [r for r in range(nrep) if f'r{r}.bin' not in have]
    if nrep or any(p.get('au') for p in M['papers']): M['xhost'] = EP2
    er = sum(1 for row in M['qs'] if len(row) > 10 and row[10])
    adds = sorted(os.listdir(f'{UN}/add/{s}')) if os.path.isdir(f'{UN}/add/{s}') else []
    # every paper marked f must have its -q file somewhere
    hostdir = {EP2: '/home/claude/ergs-papers-2', EPG: '/home/claude/ergs-papers-gcse'}.get(M.get('host'), REPO)
    lackq = [i for i, p in enumerate(M['papers']) if p.get('f') and not os.path.exists(f'{hostdir}/papers/pdf/{s}/{i}-q.bin') and f'{i}-q.bin' not in adds]
    report.append((s, f'papers {nJ}->{nR} rows {len(J["qs"])}->{len(M["qs"])} reps {nrep} er-rows {er} repmissing {missing[:4]} adds {len(adds)} host {(M.get("host") or "own")[24:40]} f {sum(1 for p in M["papers"] if p.get("f"))} lackq {lackq[:5]}'))
    if write:
        json.dump(M, open(jf, 'w'), separators=(',', ':'), ensure_ascii=False)
        os.makedirs(f'/home/claude/ergs-papers-2/papers/pdf/{s}', exist_ok=True)
        for f in repfiles: os.replace(f, f'/home/claude/ergs-papers-2/papers/pdf/{s}/' + os.path.basename(f))
        if adds:
            os.makedirs(f'{hostdir}/papers/pdf/{s}', exist_ok=True)
            for a in adds: os.replace(f'{UN}/add/{s}/{a}', f'{hostdir}/papers/pdf/{s}/{a}')
for r in report: print(*r)
