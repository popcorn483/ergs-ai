import re
LAB = re.compile(r"(?:(?<=\s)|^)(\d{1,2}(?=\s+[\(A-Z])|\([a-h]\)|\((?:i|ii|iii|iv|v|vi|vii|viii|ix|x)\))(?=\s)")
ROMAN = {'i','ii','iii','iv','v','vi','vii','viii','ix','x'}
def split(text):
    """-> list of (path, text) e.g. ('1(a)(ii)', '...')"""
    text = text.replace('\t', ' ')
    out = []; cur = ['', '', '']; last = 0; lastpath = ''
    for m in LAB.finditer(text):
        lab = m.group(1)
        seg = text[last:m.start()]
        if seg.strip(): out.append((lastpath, seg))
        if lab[0].isdigit(): cur = [lab, '', '']
        else:
            x = lab[1:-1]
            if x in ROMAN and not (x == 'i' and cur[1] in ('h',)) and (cur[1] or x != 'i' or True):
                # treat (i) as roman unless previous letter part is (h)
                cur[2] = lab
            else: cur[1] = lab; cur[2] = ''
        lastpath = ''.join(cur); last = m.end()
    if text[last:].strip(): out.append((lastpath, text[last:]))
    return out
def ms_answer(ms, path, n=160):
    P = split(ms); best = None
    for p, t in P:
        if p == path: best = t; break
    if best is None:
        # loose: match suffix of path
        for p, t in P:
            if path and p.endswith(path[-5:]) and p[:1] == path[:1]: best = t; break
    if best is None and path:
        last = re.findall(r"\([a-z]+\)", path)
        last = last[-1] if last else path
        for p, t in P:
            if p.endswith(last): best = t; break
    return re.sub(r"\s+", " ", best).strip()[:n] if best else ''
