import fs from 'node:fs';
import { loadData, IND_EVENTS, pca, kmeans, athleteFeatures, FEATURE_NAMES, gini, lorenz, mean } from '../web/js/core.js';

const url = (process.argv[2] || 'http://127.0.0.1:8080/') + 'data/natacao.json';
const db = await loadData(url);
const grupo = (xs, f) => { const m = new Map(); for (const x of xs) { const k = f(x); if (!m.has(k)) m.set(k, []); m.get(k).push(x); } return m; };

function recorte(sex) {
  const R = db.results.filter(r => r.status === 'OK' && IND_EVENTS.includes(r.code) && (sex === 'A' || r.sex === sex) && !r.demo);
  const RI = R.filter(r => !r.relay);
  const byAth = grupo(RI, r => r.ath); byAth.delete(-1);
  const pts = [...byAth].map(([id, rs]) => ({ id, f: athleteFeatures(db.athletes[id], rs), rs })).filter(d => d.f);
  const P = pca(pts.map(d => d.f), 2); pts.forEach((d, i) => { d.p = P.coords[i]; });
  const K = Math.min(4, Math.max(2, Math.floor(pts.length / 6)));
  const km = kmeans(pts.map(d => d.p), K, 5); pts.forEach((d, i) => { d.cl = km.labels[i]; });
  const Z = pts.map(d => d.f.map((v, j) => (v - P.mu[j]) / P.sd[j]));
  const grupos = Array.from({ length: K }, (_, k) => {
    const idx = pts.map((d, i) => d.cl === k ? i : -1).filter(i => i >= 0);
    const zc = FEATURE_NAMES.map((_, j) => mean(idx.map(i => Z[i][j])));
    const lvl = zc[0] > 0.55 ? 'Elite' : zc[0] < -0.45 ? 'Base' : 'Intermediário';
    const strokes = ['Livre', 'Costas', 'Peito', 'Borboleta', 'Medley']; let bj = 1; for (let j = 2; j <= 5; j++) if (zc[j] > zc[bj]) bj = j;
    const tag = zc[6] > 0.7 ? 'Fundo' : (zc[7] > 0.8 ? 'Versáteis' : strokes[bj - 1]);
    return { lvl, tag, st: strokes[bj - 1], n: idx.length, zc, itMedio: mean(idx.map(i => pts[i].f[0] * 100)) };
  });
  grupos.forEach(g => { const dup = grupos.filter(o => o.lvl === g.lvl && o.tag === g.tag).length > 1; g.nome = `${g.lvl} · ${dup && g.tag !== g.st ? g.tag + ' · ' + g.st : g.tag}`; });
  const byTeam = grupo(RI, r => r.team);
  const equipes = [...byTeam].map(([t, rs]) => {
    const pa = new Map(); for (const r of rs) pa.set(r.ath, (pa.get(r.ath) || 0) + (r.pts || 0));
    const vals = [...pa.values()]; const tot = vals.reduce((a, b) => a + b, 0);
    const ord = [...vals].sort((a, b) => b - a); let acc = 0, k20 = 0; for (const v of ord) { if (acc >= 0.5 * tot) break; acc += v; k20++; }
    return { t, comp: rs[0].comp, tot, n: vals.length, gini: gini(vals), L: lorenz(vals), metade: k20 };
  }).filter(d => d.tot > 0 && d.n >= 3).sort((a, b) => b.tot - a.tot);
  return {
    resultados: RI.length, atletas: byAth.size, atletasPerfis: pts.length,
    pca: { explicada: P.explained, vetores: P.vecs, variaveis: FEATURE_NAMES },
    grupos, pontos: pts.map(d => [+d.p[0].toFixed(3), +d.p[1].toFixed(3), d.cl]),
    equipes: equipes.slice(0, 7), todasEquipes: equipes.map(({ L, ...e }) => e)
  };
}

const out = { gerado: new Date().toISOString().slice(0, 10), A: recorte('A'), M: recorte('M'), F: recorte('F') };
out.sigma = db.sigma;
fs.writeFileSync(new URL('../entregas/etapa2/numeros.json', import.meta.url), JSON.stringify(out, null, 1));
for (const s of ['A', 'M', 'F']) {
  const o = out[s];
  console.log(s, o.resultados, 'res', o.atletas, 'atl', o.atletasPerfis, 'perfis', 'PC', o.pca.explicada.map(x => (x * 100).toFixed(0)).join('/'));
  console.log('  grupos:', o.grupos.map(g => `${g.nome} (${g.n})`).join('; '));
  console.log('  gini:', o.equipes.map(e => `${e.t} ${e.gini.toFixed(2)} n${e.n} metade${e.metade}`).join('; '));
}
