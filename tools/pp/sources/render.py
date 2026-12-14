import sys, json, subprocess, tempfile, os
sys.path.insert(0, '/home/claude/g5'); from pdump import pdf_bytes
from PIL import Image
def render(slug, pi, bands, out, kind='q'):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.pdf', 'wb').write(pdf_bytes(slug, pi, kind)); ims = []
        for pg, t, b in bands:
            subprocess.run(['pdftoppm', '-f', str(pg), '-l', str(pg), '-r', '60', '-png', d + '/a.pdf', d + '/p'], check=True)
            f = [x for x in os.listdir(d) if x.startswith('p')][0]; im = Image.open(d + '/' + f); os.remove(d + '/' + f)
            W, H = im.size; ims.append(im.crop((int(.05 * W), int(t * H), int(.95 * W), int(b * H))))
        W = max(i.width for i in ims); H = sum(i.height + 6 for i in ims); c = Image.new('RGB', (W, H), 'white'); y = 0
        for i in ims: c.paste(i, (0, y)); y += i.height + 6
        c.save(out)
if __name__ == '__main__':
    slug = sys.argv[1]; D = json.load(open(f'/home/claude/ergs-ai-repo/papers/{slug}.json'))
    ks = [k for k, q in enumerate(D['qs']) if len(q) > 11 and q[11]][:int(sys.argv[2]) if len(sys.argv) > 2 else 1]
    for k in ks:
        q = D['qs'][k]; render(slug, q[0], q[11], f'/home/claude/ctx_{slug}_{k}.png'); print(k, q[1], D['papers'][q[0]]['y'], q[11])
