"""Parse each MIA mark scheme's 'List of Film Sequence References' into D['clips'] = {paper index: [ {q, sec, seq, f, y, d, tc, ed} ]}."""
import json, re
O = json.load(open('/home/claude/g5/mstext.json'))
T1 = r'\d{1,3}[:.]\d{2}(?:[:.]\d{2})?'
TC = re.compile(r'(?<![\d:.])' + T1 + r'(?:\s*(?:[–\-]|to)\s*' + T1 + r')?(?:\s*/\s*' + T1 + r'(?:\s*(?:[–\-]|to)\s*' + T1 + r')?)*(?![\d])')
def parse(t):
    i = max(t.lower().rfind('list of film sequence reference'), t.lower().rfind('film sequence references'))
    if i < 0: return []
    L = [re.sub(r'\s+', ' ', l).strip() for l in t[i:].split('\n')[1:]]
    L = [l for l in L if l and not re.match(r'^[\d.]+\s*[A-Z]?\s*\d*$', l) and not re.match(r'^\d+$', l)]
    res, q, sec, cur, buf, seq = [], None, None, None, [], None
    for l in L:
        m = re.match(r'^(Sequence \d+)$', l)
        if m: seq = m.group(1); continue
        m = re.match(r'^Section ([A-Z])\b', l)
        if m: sec = m.group(1); q = None; continue
        m = re.match(r'^Question (\d+)\s*(.*)$', l)
        if m: q = m.group(1); l = m.group(2).strip(); buf = []
        if not l: continue
        m = re.match(r'^(?:(Sequence \d+)\s*:\s*)?(.+?)\s*\((\d{4})\)\s*(.*)$', l)
        if m and not re.match(r'^(DVD |Blu.?ray |Time ?code)', l, re.I) and (not TC.match(l) or re.search(r'[A-Za-z]{3,}.*\(\d{4}\)', l)):
            cur = {'q': q, 'sec': sec, 'seq': m.group(1) or seq, 'f': m.group(2).strip(' :'), 'y': int(m.group(3))}; seq = None; buf = []
            rest = m.group(4)
            dm = re.match(r'(?:Director:\s*)?([^:]+?)(?:\s+Time ?code:.*)?$', rest)
            if rest and dm and not TC.search(rest[:8]): cur['d'] = dm.group(1).strip(' .')
            res.append(cur)
            tm = TC.search(rest)
            if tm: cur['tc'] = tm.group(0)
            continue
        tm0 = TC.search(l)
        if tm0 and buf and (cur is None or cur.get('tc')):
            cur = {'q': q, 'sec': sec, 'f': buf[0]}; 
            if len(buf) > 1: cur['ed'] = ' '.join(buf[1:])
            res.append(cur); buf = []
            cur['tc'] = tm0.group(0); continue
        if not cur or cur.get('tc'):
            if cur and l.startswith('('): cur['ed'] = (cur.get('ed', '') + ' ' + l).strip(); continue
            if not tm0 and not l.startswith('Director'): buf.append(l)
            continue
        if l.startswith('Director:'): cur['d'] = l.split(':', 1)[1].strip(); continue
        if l.startswith('(') and 'tc' not in cur and not TC.search(l): cur['ed'] = l.strip('()'); continue
        tm = TC.search(l)
        if tm:
            cur['tc'] = (cur.get('tc', '') + ' / ' if cur.get('tc') else '') + tm.group(0)
            ed = re.sub(r'Time ?code:?', '', TC.sub('', l), flags=re.I).strip(' ()–-:')
            if ed: cur['ed'] = (cur.get('ed', '') + ' ' + ed).strip()
            continue
        if 'd' not in cur and re.match(r"^[A-Z][\w.’'\- ]+$", l) and len(l) < 40: cur['d'] = l; continue
        if re.match(r'^(Series|Episode|Season|\(Short)', l): cur['f'] += ' – ' + l.strip('()'); continue
    for c in res:
        c['tc'] = c.get('tc', '')
        for _ in range(3): c['tc'] = re.sub(r'(\d)\.(\d{2})', r'\1:\2', c['tc'])
        c['tc'] = re.sub(r'\s+to\s+', ' – ', c['tc'])
        m = re.match(r'^(Screenshot|Sequence|Still)\s*:\s*(.+)$', c['f'])
        if m: c['k'] = 'still' if m.group(1) in ('Screenshot', 'Still') else 'seq'; c['f'] = m.group(2)
        d = c.get('d', '')
        d = re.sub(r'^(Directed by|Director:?)\s*', '', d).strip(' .')
        if re.search(r'Chapter|Episode|Series|DVD|Blu', d): c['ed'] = (d + ' ' + c.get('ed', '')).strip(); d = ''
        c['d'] = d
        if 'ed' in c: c['ed'] = re.sub(r'\b(DVD)\s+\1\b', r'\1', re.sub(r'^[\s.:]+|[\s(]+$', '', re.sub(r'Time ?code:?', '', c['ed'], flags=re.I))).strip(' ()–-:')
        if 'ed' in c:
            e = c['ed'].strip(' /'); e = e[1:] if e.startswith('(') and ')' not in e else e
            if e.count('(') > e.count(')'): e += ')'
            if e.count(')') > e.count('('): e = e.replace(')', '')
            c['ed'] = e.strip()
        c['tc'] = re.sub(r'\s*-\s*', ' – ', re.sub(r'\s*–\s*', ' – ', c.get('tc', ''))).strip()
        if 'ed' in c: c['ed'] = re.sub(r'\s+', ' ', c['ed']).strip()
        for k in list(c):
            if c[k] in (None, ''): del c[k]
    return res
if __name__ == '__main__':
    import sys
    tot = 0
    for slug in ['gcse-moving-image-arts', 'gce-moving-image-arts']:
        p = f'/home/claude/ergs-ai-repo/papers/{slug}.json'; D = json.load(open(p)); C = {}
        for pi in range(len(D['papers'])):
            r = parse(O[f'{slug}|{pi}'])
            if r: C[str(pi)] = r; tot += len(r)
            if '-v' in sys.argv:
                print('==', slug, pi, D['papers'][pi]['y'], D['papers'][pi]['u'])
                for c in r: print('   ', c)
        D['clips'] = C
        if '-w' in sys.argv: json.dump(D, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
    print('clips', tot)
