/* Sección MRP del informe CIS: estimación por regresión multinivel y postestratificación */
(function () {
  'use strict';
  const M = window.MRP_DATA, G = window.MRP_GEO; if (!M) return;
  const $ = s => document.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const f1 = x => x == null ? '–' : Number(x).toLocaleString('es-ES', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const P = {
    PSOE: ['PSOE', '#e3051b'], PP: ['PP', '#1d7fd6'], VOX: ['Vox', '#58b02c'], FA: [window.FA_GROUP ? 'FA y confluencias' : 'Sumar / FA', '#c2185b'], PODEMOS: ['Podemos', '#6a2c91'], SALF: ['SALF', '#4a4a4a'],
    ERC: ['ERC', '#f2a400'], JUNTS: ['Junts', '#00b8ab'], BILDU: ['EH Bildu', '#a8b400'], PNV: ['PNV', '#0b7a3e'], BNG: ['BNG', '#5fb8e6'], CC: ['CC', '#e8c200'],
    COMPROMIS: ['Compromís', '#ef7d00'], AA: ['Adelante And.', '#2e9d8f'], UPC: ['UPC', '#9c5a33'], OTROS: ['Otros', '#8f8a94']
  };
  // orden aproximado izquierda → derecha para el hemiciclo
  const HEMI = ['PODEMOS', 'FA', 'BILDU', 'BNG', 'ERC', 'COMPROMIS', 'AA', 'UPC', 'PSOE', 'PNV', 'JUNTS', 'CC', 'PP', 'SALF', 'VOX'];
  const nm = k => (P[k] || [k])[0], col = k => (P[k] || [0, '#999'])[1];

  function tiles() {
    const top = M.nat.slice(0, 3), b = M.blocs[0];
    return `<div class="mrp-tiles">${top.map(r => `<div class="mrp-tile" style="border-top:4px solid ${col(r.k)}">
      <span class="eyebrow">${esc(nm(r.k))}</span><b>${f1(r.v)}%</b><span class="muted">${r.e5}–${r.e95} escaños · 2023: ${f1(r.g23)}%</span></div>`).join('')}
      <div class="mrp-tile" style="border-top:4px solid #1d4f91"><span class="eyebrow">${esc(b.n)}</span><b>${Math.round(b.m)}</b>
      <span class="muted">escaños (${b.p5}–${b.p95}) · mayoría en el ${Math.round(100 * b.pmaj)}% de las simulaciones</span></div></div>`;
  }

  function hemicycle() {
    const seats = {}; M.nat.forEach(r => seats[r.k] = r.emed);
    // ajustar a 350 con medianas
    let tot = Object.values(seats).reduce((a, b) => a + b, 0);
    const byMean = M.nat.slice().sort((a, b) => (b.e - b.emed) - (a.e - a.emed));
    let i = 0; while (tot !== 350 && i < 200) { const r = byMean[i % byMean.length]; if (tot < 350 && r.e > r.emed) { seats[r.k]++; tot++; } else if (tot > 350 && r.e < r.emed && seats[r.k] > 0) { seats[r.k]--; tot--; } i++; }
    const order = HEMI.filter(k => seats[k] > 0), W = 560, H = 300, cx = W / 2, cy = H - 14, rows = 12, r0 = 105, r1 = 268;
    const pts = [];
    for (let rI = 0; rI < rows; rI++) { const rad = r0 + (r1 - r0) * rI / (rows - 1); const n = Math.round(Math.PI * rad / (Math.PI * (r0 + r1) / 2) * 350 / rows); for (let k = 0; k < n; k++) { const a = Math.PI * (1 - k / (n - 1)); pts.push({ a, rad }); } }
    pts.sort((p, q) => q.a - p.a || p.rad - q.rad);
    const use = pts.slice(0, 350); while (use.length < 350) use.push(pts[0]);
    let svg = '', j = 0;
    order.forEach(k => { for (let s = 0; s < seats[k]; s++, j++) { const p = use[j]; svg += `<circle cx="${(cx + p.rad * Math.cos(p.a)).toFixed(1)}" cy="${(cy - p.rad * Math.sin(p.a)).toFixed(1)}" r="6.6" fill="${col(k)}"><title>${esc(nm(k))}: ${seats[k]}</title></circle>`; } });
    svg += `<line x1="${cx}" y1="${cy - r1 - 12}" x2="${cx}" y2="${cy - r0 + 20}" stroke="var(--ink)" stroke-dasharray="3 3" opacity=".5"/><text x="${cx}" y="${cy - 30}" text-anchor="middle" font-size="26" font-weight="600" fill="var(--ink)" font-family="var(--f-display)">350</text><text x="${cx}" y="${cy - 8}" text-anchor="middle" font-size="12" fill="var(--muted)">mayoría: 176</text>`;
    const leg = order.map(k => `<span><i style="background:${col(k)}"></i>${esc(nm(k))} <b>${seats[k]}</b></span>`).join('');
    return `<div class="mrp-hemi"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Hemiciclo con el reparto mediano de escaños">${svg}</svg><div class="legend mrp-leg">${leg}</div>
      <p class="note">Reparto mediano de las ${M.ndraws} simulaciones, ajustado para sumar 350.</p></div>`;
  }

  function natTable() {
    const mx = Math.max(...M.nat.map(r => r.v95)) * 1.05;
    const bar = r => `<svg width="190" height="18" aria-hidden="true"><rect x="0" y="4" width="${190 * r.v / mx}" height="10" fill="${col(r.k)}" rx="2"/><line x1="${190 * r.v5 / mx}" x2="${190 * r.v95 / mx}" y1="9" y2="9" stroke="var(--ink)" stroke-width="1.5"/>${r.dir ? `<circle cx="${190 * r.dir / mx}" cy="9" r="3.2" fill="none" stroke="var(--ink)" stroke-width="1.3"/>` : ''}${r.g23 ? `<line x1="${190 * r.g23 / mx}" x2="${190 * r.g23 / mx}" y1="1" y2="17" stroke="var(--ink)" stroke-width="1" stroke-dasharray="2 2"/>` : ''}</svg>`;
    const rows = M.nat.map(r => `<tr><td style="text-align:left"><i class="sw" style="background:${col(r.k)}"></i>${esc(nm(r.k))}</td><td>${bar(r)}</td>
      <td><b>${f1(r.v)}</b> <span class="muted">${f1(r.v5)}–${f1(r.v95)}</span></td><td><b>${r.k === 'OTROS' ? '–' : Math.round(r.e)}</b> <span class="muted">${r.k === 'OTROS' ? '' : r.e5 + '–' + r.e95}</span></td>
      <td>${f1(r.dir)}</td><td>${r.cis ? f1(r.cis[0]) + ' <span class="muted">' + r.cis[1] + '–' + r.cis[2] + '</span>' : '–'}</td><td>${f1(r.g23)} <span class="muted">${r.e23 ?? ''}</span></td></tr>`).join('');
    return `<div class="tablewrap"><table class="mrp-t"><thead><tr><th style="text-align:left">Partido</th><th>MRP · IC 90% · ○ directa · ┆ 2023</th><th>MRP % (IC 90%)</th><th>Escaños (IC 90%)</th><th>Directa CIS %</th><th>Estimación oficial CIS</th><th>Generales 2023 % · esc.</th></tr></thead><tbody>${rows}</tbody></table></div>
      <p class="note">% sobre voto válido (incluye blanco, ${f1(M.blanco)}%). «Directa»: voto + simpatía con el peso del CIS, sin indecisos. La estimación oficial del CIS solo se recoge para los tres primeros partidos. ${window.FA_GROUP ? 'FA y confluencias = Frente Amplio + Compromís + UPC (votos y escaños sumados; Podemos aparte); en 2023, Sumar.' : 'Sumar / FA en 2023 = Sumar.'} «Otros» agrupa candidaturas menores y no recibe escaños en la simulación.</p>`;
  }

  function blocs() {
    return `<div class="tablewrap"><table class="mrp-t"><thead><tr><th style="text-align:left">Suma</th><th>Escaños (media)</th><th>IC 90%</th><th>P(≥ 176)</th></tr></thead><tbody>${M.blocs.map(b => `<tr><td style="text-align:left">${esc(b.n)}</td><td><b>${f1(b.m)}</b></td><td>${b.p5}–${b.p95}</td><td>${Math.round(100 * b.pmaj)}%</td></tr>`).join('')}</tbody></table></div>`;
  }

  const MS = { mode: 'win', party: 'PP', sel: 28 };
  function provColor(p) {
    if (MS.mode === 'win') { const w = p.r.filter(r => r[0] !== 'OTROS')[0]; return col(w[0]); }
    const r = p.r.find(x => x[0] === MS.party); if (!r) return 'var(--soft)';
    const t = Math.min(1, r[1] / (MS.party === 'PP' || MS.party === 'PSOE' ? 45 : MS.party === 'VOX' ? 32 : 40));
    return `color-mix(in srgb, ${col(MS.party)} ${Math.round(12 + 88 * t)}%, var(--panel))`;
  }
  function map() {
    const byId = {}; M.prov.forEach(p => byId[p.id] = p);
    const paths = G.p.map(g => { const p = byId[g.id]; if (!p) return ''; return `<path d="${g.d}" data-id="${g.id}" fill="${provColor(p)}" stroke="var(--panel)" stroke-width="${g.id === MS.sel ? 2.4 : .7}" ${g.id === MS.sel ? 'style="stroke:var(--ink)"' : ''}><title>${esc(p.n)}</title></path>`; }).join('');
    const opts = ['PP', 'PSOE', 'VOX', 'FA', 'PODEMOS', 'SALF'].map(k => `<option value="${k}" ${MS.mode === 'party' && MS.party === k ? 'selected' : ''}>${esc(nm(k))}</option>`).join('');
    return `<div class="row" style="gap:10px"><div class="seg" id="mrpMode"><button data-m="win" aria-pressed="${MS.mode === 'win'}">Partido más votado</button><button data-m="party" aria-pressed="${MS.mode === 'party'}">Voto de un partido</button></div>
      <select id="mrpParty" ${MS.mode === 'party' ? '' : 'hidden'}>${opts}</select><span class="note">Pasa el ratón o toca una provincia para ver el detalle.</span></div>
      <div class="mrp-mapgrid"><svg viewBox="0 0 ${G.w} ${G.h}" class="mrp-map" role="img" aria-label="Mapa provincial de la estimación MRP">${paths}<path d="${G.box}" fill="none" stroke="var(--line)"/></svg><div id="mrpProv"></div></div>`;
  }
  function provDetail() {
    const p = M.prov.find(x => x.id === MS.sel); if (!p) return '';
    const mx = Math.max(...p.r.map(r => r[3]));
    const rows = p.r.filter(r => r[1] >= .3).map(r => `<tr><td style="text-align:left"><i class="sw" style="background:${col(r[0])}"></i>${esc(nm(r[0]))}</td>
      <td><svg width="120" height="14"><rect y="3" height="8" width="${120 * r[1] / mx}" fill="${col(r[0])}" rx="2"/><line x1="${120 * r[2] / mx}" x2="${120 * r[3] / mx}" y1="7" y2="7" stroke="var(--ink)"/></svg></td>
      <td><b>${f1(r[1])}</b> <span class="muted">${f1(r[2])}–${f1(r[3])}</span></td><td><b>${p.s[r[0]] ? f1(p.s[r[0]]) : r[0] === 'OTROS' ? '–' : '0'}</b></td></tr>`).join('');
    return `<h3 style="margin:0;font-family:var(--f-display)">${esc(p.n)} <span class="muted" style="font-size:.85rem;font-family:var(--f-body)">${p.esc} escaños</span></h3>
      <div class="tablewrap"><table class="mrp-t"><thead><tr><th style="text-align:left">Partido</th><th></th><th>% (IC 90%)</th><th>Escaños medios</th></tr></thead><tbody>${rows}</tbody></table></div>
      <p class="note">2023: PP ${f1(p.pp23)}% · PSOE ${f1(p.psoe23)}% · Vox ${f1(p.vox23)}%. Los escaños medios pueden ser fraccionarios: son la media de ${M.ndraws} simulaciones con D'Hondt y umbral del 3%.</p>`;
  }
  function bindMap() {
    const box = $('#mrp-map'); box.innerHTML = map(); $('#mrpProv').innerHTML = provDetail();
    box.querySelectorAll('path[data-id]').forEach(el => { const h = () => { MS.sel = +el.dataset.id; bindMap(); }; el.addEventListener('click', h); el.addEventListener('mouseenter', () => { if (matchMedia('(hover:hover)').matches) { MS.sel = +el.dataset.id; $('#mrpProv').innerHTML = provDetail(); box.querySelectorAll('path[data-id]').forEach(q => { const on = +q.dataset.id === MS.sel; q.setAttribute('stroke-width', on ? 2.4 : .7); q.style.stroke = on ? 'var(--ink)' : ''; }); } }); });
    box.querySelectorAll('#mrpMode button').forEach(b => b.onclick = () => { MS.mode = b.dataset.m; bindMap(); });
    const s = $('#mrpParty'); if (s) s.onchange = () => { MS.party = s.value; bindMap(); };
  }

  function init() {
    const box = $('#rep-mrp'); if (!box) return;
    box.innerHTML = tiles() + `<div class="mrp-two">${hemicycle()}<div style="display:grid;gap:8px;align-content:start"><h3 class="mrp-h">Sumas de escaños</h3>${blocs()}
      <p class="note">Probabilidades dentro del modelo: no incluyen el error de la encuesta (quién contesta, ocultación del voto, cambios de última hora), que es mayor.</p></div></div>
      <h3 class="mrp-h">Estimación nacional</h3>${natTable()}<h3 class="mrp-h">Por provincias</h3><div id="mrp-map"></div>`;
    bindMap();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
