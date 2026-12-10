/* Add the standard English papers that were dropped because an Irish-medium or modified (MV) copy was taken instead.
   Keeps every existing paper index (reports and audio stay linked); new papers go on the end. */
const IRISH = /Uimhir L[áa]rionaid|Iarrth[óo]ra|\bCeist\b|\bFreagair\b/;
const MODV = /\bMV\s?\d+|large print|braille|modified version/i;
const mkey = m => [m.y, m.ser, m.tier, m.unit, m.bk, m.opt].join('|');
const pkey = p => [p.y, p.s, p.t, p.u, p.b, p.o].join('|');
window.textOf = async (bytes, n) => (await window.pages(bytes, n || 2)).flat().map(l => l.t).join(' ');
window.appendJob = async (key, slug, flags) => {
  const S = window.ST['add ' + key] = { state: 'fetch', done: 0, total: 0, err: '', added: [] };
  try {
    const R = JSON.parse(localStorage.getItem('pp:' + key));
    Object.entries(flags || {}).forEach(([pi, f]) => { const p = R.papers[+pi]; if (!p) return; if (f === 'ga') p.ga = 1; if (f === 'mv') p.mv = 1; });
    const have = new Set(R.papers.filter(p => !p.ga && !p.mv).map(pkey));
    const topics = window.TOP[key];
    const z = window.unzip(await window.getZip(R.zip));
    const ents = z.filter(e => /\.pdf$/i.test(e.name) || /pdf _/.test(e.name));
    S.total = ents.length; S.state = 'scan';
    const ok = [];
    for (const e of ents) {
      try {
        e.m0 = window.meta(e); if (e.m0.mv) { S.done++; continue; }
        e.kind = await window.kindOf(e); e.m = window.meta(e);
        if (e.kind === 'QP' || e.kind === 'MS') {
          const t = await window.textOf(await e.get(), 2);
          if (IRISH.test(t) || (e.kind === 'QP' && MODV.test(t))) { S.done++; continue; }
          ok.push(e);
        }
      } catch (x) { S.err += ' ' + x.message.slice(0, 40); }
      S.done++;
    }
    const files = [], seen = new Set();
    const qp = ok.filter(e => e.kind === 'QP' && !have.has(mkey(e.m)) && !seen.has(mkey(e.m)) && seen.add(mkey(e.m)));
    S.state = 'papers'; S.done = 0; S.total = qp.length;
    for (const e of qp) {
      try {
        const m = e.m;
        const ms = ok.find(x => x.kind === 'MS' && mkey(x.m) === mkey(m));
        const qb = await e.get(); const P = await window.pages(qb); const seg = window.segment(P, false);
        const lastQ = seg.length ? seg[seg.length - 1].last : null;
        let MP = null, mseg = [], mb = null;
        if (ms) { try { mb = await ms.get(); MP = await window.pages(mb); mseg = window.segment(MP, true); } catch (x) {} }
        const pi = R.papers.length;
        R.papers.push({ y: m.y, s: m.ser, t: m.tier, u: m.unit, b: m.bk, o: m.opt, np: P.n, ms: !!ms, nq: seg.length, mk: seg.reduce((a, q) => a + q.marks, 0), f: 1 });
        files.push({ name: pi + '-q.bin', bytes: await window.enc(qb) });
        if (mb) files.push({ name: pi + '-m.bin', bytes: await window.enc(mb) });
        const mLast = mseg.length ? mseg[mseg.length - 1].last : null;
        for (const q of seg) {
          const stem = q.parts.length ? window.band(P, { p: q.p, top: q.top }, { p: q.parts[0].p, top: q.parts[0].top }, null) : null;
          for (const r of window.rows(q, topics, m.unit)) {
            const cp = window.cropFor(P, seg, q.q, r.ls, lastQ);
            const st = (r.ls && stem && stem.length) ? stem : null;
            const cm = MP ? window.cropFor(MP, mseg, q.q, r.ls, mLast) : null;
            R.qs.push([pi, r.lab, r.p, r.mk, cm && cm[0] ? cm[0][0] : 0, r.t1, r.t2, cp || 0, st || 0, cm || 0, 0]);
          }
        }
        S.added.push(pi + ':' + mkey(m) + ':' + seg.length + 'q');
      } catch (x) { S.err += ' ' + x.message.slice(0, 60); }
      S.done++;
    }
    localStorage.setItem('pp:' + key, JSON.stringify(R));
    window.ENC[slug + '-add'] = files;
    S.state = 'done';
  } catch (x) { S.state = 'error'; S.err = x.message; }
};
export default 1;
