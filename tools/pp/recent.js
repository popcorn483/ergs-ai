/* Papers on CCEA's subject pages that are newer than the download packs (e.g. Summer 2026).
   Adds only papers the app doesn't have; skips Irish-medium and modified (MV) versions.
   Output: localStorage 'new:<slug>' = {papers, qs} (topics stored by name) and ENC[slug+'-new'] encrypted files. */
const IRISH = /Uimhir L[áa]rionaid|Iarrth[óo]ra|\bCeist\b|\bFreagair\b/;
const MODV = /\bMV\s?\d+|large print|braille|modified version/i;
const pkey = p => [p.y, p.s, p.t, p.u, p.b, p.o].join('|');
const mkey = m => [m.y, m.ser, m.tier, m.unit, m.bk, m.opt].join('|');
window.recentList = async (base) => {
  const html = await window.getC(base + '/past-papers-mark-schemes', true);
  const id = (html.match(/qualification\/(\d+)\.json/) || [])[1]; if (!id) throw new Error('no qualification id');
  const J = JSON.parse(await window.getC('https://ccea.org.uk/sites/default/files/qualification/' + id + '.json', true));
  const seen = new Set();
  return J.filter(x => x.type === 'Standard' && x.archive !== '1' && x.field_document_cloud)
    .map(x => ({ t: `${x.field_title_paper_ms} ${x.tier || ''} ${x.series} ${x.year}`.replace(/\s+/g, ' '), ms: x.mark_scheme === '1', y: +x.year, url: new URL(x.field_document_cloud, 'https://ccea.org.uk').href }))
    .filter(x => !seen.has(x.url) && seen.add(x.url));
};
window.recentJob = async (key, slug, base, appUrl) => {
  const S = window.ST['new ' + key] = { state: 'list', done: 0, total: 0, err: '', added: [] };
  try {
    const D = await (await fetch(appUrl + 'papers/' + slug + '.json?x=' + Date.now(), { cache: 'no-store' })).json();
    const have = new Set(D.papers.filter(p => !p.ga && !p.mv).map(pkey));
    const topics = window.TOP[key]; if (!topics) throw new Error('no topics');
    const list = await window.recentList(base);
    const ents = list.map(x => ({ name: x.t + ' pdf', ft: x.t, isMs: x.ms, url: x.url, get: async function () { return this._b || (this._b = new Uint8Array(await window.getC(this.url, false))); } }));
    for (const e of ents) { e.m = window.meta(e); e.kind = e.isMs ? 'MS' : /insert|resource|source booklet|data leaflet|formula/i.test(e.ft) ? '' : 'QP'; }
    const want = ents.filter(e => e.kind === 'QP' && !have.has(mkey(e.m)));
    S.total = want.length; S.state = 'papers';
    const out = { papers: [], qs: [] }, files = [], seen = new Set();
    for (const e of want) {
      try {
        const m = e.m; if (seen.has(mkey(m))) { S.done++; continue; }
        const qb = await e.get(); const t = (await window.pages(qb, 2)).flat().map(l => l.t).join(' ');
        if (IRISH.test(t) || MODV.test(t)) { S.done++; continue; }
        seen.add(mkey(m));
        const ms = ents.find(x => x.kind === 'MS' && mkey(x.m) === mkey(m));
        const P = await window.pages(qb); const seg = window.segment(P, false); const lastQ = seg.length ? seg[seg.length - 1].last : null;
        let MP = null, mseg = [], mb = null;
        if (ms) { try { mb = await ms.get(); MP = await window.pages(mb); mseg = window.segment(MP, true); } catch (x) {} }
        const pi = D.papers.length + out.papers.length;
        out.papers.push({ y: m.y, s: m.ser, t: m.tier, u: m.unit, b: m.bk, o: m.opt, np: P.n, ms: !!ms, nq: seg.length, mk: seg.reduce((a, q) => a + q.marks, 0), f: 1 });
        files.push({ name: pi + '-q.bin', bytes: await window.enc(qb) }); if (mb) files.push({ name: pi + '-m.bin', bytes: await window.enc(mb) });
        const mLast = mseg.length ? mseg[mseg.length - 1].last : null;
        for (const q of seg) {
          const stem = q.parts.length ? window.band(P, { p: q.p, top: q.top }, { p: q.parts[0].p, top: q.parts[0].top }, null) : null;
          for (const r of window.rows(q, topics, m.unit)) {
            const cp = window.cropFor(P, seg, q.q, r.ls, lastQ), st = (r.ls && stem && stem.length) ? stem : null, cm = MP ? window.cropFor(MP, mseg, q.q, r.ls, mLast) : null;
            out.qs.push([pi, r.lab, r.p, r.mk, cm && cm[0] ? cm[0][0] : 0, r.t1 >= 0 ? topics[r.t1][1] : '', r.t2 >= 0 ? topics[r.t2][1] : '', cp || 0, st || 0, cm || 0]);
          }
        }
        S.added.push(pi + ':' + mkey(m) + ':' + seg.length + 'q');
      } catch (x) { S.err += ' ' + x.message.slice(0, 60); }
      S.done++;
    }
    out.base = D.papers.length;
    localStorage.setItem('new:' + slug, JSON.stringify(out)); window.ENC[slug + '-new'] = files; S.state = 'done';
  } catch (x) { S.state = 'error'; S.err = x.message; }
};
export default 1;
