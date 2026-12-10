import sys, json, collections
slug = sys.argv[1]; sys.argv = ['x']; exec(open('/home/claude/g2/build.py').read())
J, out, miss, other = build_all(slug)
json.dump({'out': out, 'miss': miss, 'other': other}, open(f'/home/claude/g2/out/{slug}.json', 'w'), ensure_ascii=False)
c = collections.Counter(o.get('c', {}).get('s', 'own') for o in out)
print(slug, len(out), dict(c), 'spec', sum(1 for o in out if o.get('sp')), 'examined', sum(1 for o in out if o['r']), 'unmatched-mined', len(miss))
