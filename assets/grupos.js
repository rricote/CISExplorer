/* Interruptor «Frente Amplio y confluencias» (como en el Poll of polls 29N):
   agrupa Frente Amplio (con Ara Més-Front Ampli), Compromís y UPC en una sola opción; Podemos va aparte.
   Por defecto, agrupados. Se aplica a los datos antes de que arranquen el explorador y la sección MRP. */
(function () {
  'use strict';
  const KEY = 'cis-fa-grupo';
  let on = true;
  try { const s = localStorage.getItem(KEY); if (s === '0') on = false; } catch (e) { }
  if (location.hash === '#fa-separado') on = false; else if (location.hash === '#fa-agrupado') on = true;
  window.FA_GROUP = on;
  const LABEL = 'Frente Amplio y confluencias';
  const FA = /^Frente Amplio/i, CONF = /^Ara M[eé]s|Compromís|^UPC\b/i;

  const D = window.CEO_DATA;
  if (on && D && D.vars) {
    const ALPH = D.alph, LUT = {}; for (let k = 0; k < ALPH.length; k++) LUT[ALPH[k]] = k;
    D.vars.forEach(v => {
      if (!v.c || !v.d || v.t === 'num') return;
      const fa = v.c.findIndex(c => FA.test(String(c[1])));
      const conf = v.c.map((c, k) => k).filter(k => k !== fa && CONF.test(String(v.c[k][1])));
      if (fa < 0 || !conf.length) return;
      const drop = new Set(conf), map = new Array(v.c.length); let j = 0;
      v.c.forEach((c, k) => { if (!drop.has(k)) map[k] = j++; });
      conf.forEach(k => map[k] = map[fa]);
      const nc = v.c.filter((c, k) => !drop.has(k)).map(c => c.slice());
      nc[map[fa]][1] = LABEL;
      let s = '';
      for (let i = 0; i < v.d.length; i++) { const ch = v.d[i]; s += ch === ' ' ? ' ' : ALPH[map[LUT[ch]]]; }
      v.c = nc; v.d = s; v.faGrouped = 1;
    });
  }
  const M = window.MRP_DATA;
  if (M && on && M.nat_g) { M.nat = M.nat_g; M.prov = M.prov_g; }

  // control en la barra de cada página
  function mount() {
    const box = document.getElementById('fa-ctl'); if (!box) return;
    box.innerHTML = `<span class="eyebrow">Frente Amplio y confluencias</span><div class="seg" role="group" aria-label="Frente Amplio y confluencias">
      <button type="button" data-g="1" aria-pressed="${on}">Agrupados</button><button type="button" data-g="0" aria-pressed="${!on}">Por separado</button></div>`;
    box.title = 'Agrupados: Frente Amplio (incluye Ara Més-Front Ampli), Compromís y UPC suman como una sola opción. Podemos va siempre aparte.';
    box.querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
      const v = b.dataset.g === '1'; if (v === on) return;
      try { localStorage.setItem(KEY, v ? '1' : '0'); } catch (e) { }
      const u = location.href.split('#')[0]; location.replace(u + (v ? '#fa-agrupado' : '#fa-separado')); location.reload();
    }));
    // los enlaces entre informe y explorador conservan la opción
    document.querySelectorAll('a[href$=".html"]').forEach(a => { if (/informe_|explorador_/.test(a.getAttribute('href'))) a.href = a.getAttribute('href').split('#')[0] + (on ? '#fa-agrupado' : '#fa-separado'); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
