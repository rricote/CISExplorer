"""Exporta los resultados del MRP para el informe web."""
import json, numpy as np, pandas as pd
import modelo as M
z = np.load('postestrat.npz'); VP0, SE0 = z['VP'], z['SE']
import sys
GROUP = len(sys.argv) > 1 and sys.argv[1] == 'g'
VP, SE = VP0.copy(), SE0.copy()
if GROUP:   # Frente Amplio y confluencias: FA + Compromís + UPC (listas distintas: se suman votos y escaños)
    fa = M.PART.index('FA')
    for k in ('COMPROMIS', 'UPC'):
        VP[:, :, fa] += VP[:, :, M.PART.index(k)]; VP[:, :, M.PART.index(k)] = 0
pr = pd.read_csv('provincias.csv', index_col=0)
iP = [M.PART.index(k) for k in M.PART if k not in ('BLANCO', 'ABST')]; iB = M.PART.index('BLANCO')
parties = [M.PART[i] for i in iP]
if GROUP:
    jf = parties.index('FA')
    for k in ('COMPROMIS', 'UPC'):
        jk = parties.index(k); SE[:, jf] += SE[:, jk]; SE[:, jk] = 0
nac = VP.sum(1); val = nac[:, iP].sum(1) + nac[:, iB]; sh = nac[:, iP] / val[:, None] * 100
q = lambda x, p: np.percentile(x, p, 0)
d = pd.read_parquet('micro.parquet'); v = d[d.voto.notna() & (d.voto != 'ABST')]
direct = (v.groupby('voto').peso.sum() / v.peso.sum() * 100)
cis = {'PSOE': [33.3, 134, 143], 'PP': [25.5, 98, 106], 'VOX': [18.4, 57, 65]}
g23 = {'PP': 33.1, 'PSOE': 31.7, 'VOX': 12.4, 'FA': 12.3, 'ERC': 1.9, 'JUNTS': 1.6, 'BILDU': 1.4, 'PNV': 1.1, 'BNG': 0.6, 'CC': 0.5}
e23 = {'PP': 137, 'PSOE': 121, 'VOX': 33, 'FA': 31, 'ERC': 7, 'JUNTS': 7, 'BILDU': 6, 'PNV': 5, 'BNG': 1, 'CC': 1}
nat = []
for j, p in enumerate(parties):
    if GROUP and p in ('COMPROMIS', 'UPC'): continue
    nat.append(dict(k=p, v=round(sh[:, j].mean(), 2), v5=round(q(sh[:, j], 5), 2), v95=round(q(sh[:, j], 95), 2),
                    e=round(SE[:, j].mean(), 1), e5=int(q(SE[:, j], 5)), e95=int(q(SE[:, j], 95)), emed=int(np.median(SE[:, j])),
                    dir=round(float(direct.get(p, 0) + (direct.get('COMPROMIS', 0) + direct.get('UPC', 0) if GROUP and p == 'FA' else 0)), 2), cis=cis.get(p), g23=g23.get(p), e23=e23.get(p)))
nat.sort(key=lambda r: -r['v'])
blocs = {'PP + Vox': ['PP', 'VOX'],          'Bloque de investidura 2023': ['PSOE', 'FA', 'PODEMOS', 'ERC', 'JUNTS', 'BILDU', 'PNV', 'BNG', 'CC', 'COMPROMIS'],
         'PSOE + FA + Podemos + ERC + Bildu + PNV + BNG + Compromís': ['PSOE', 'FA', 'PODEMOS', 'ERC', 'BILDU', 'PNV', 'BNG', 'COMPROMIS']}
bl = []
for n, ps in blocs.items():
    t = SE[:, [parties.index(x) for x in ps]].sum(1)
    bl.append(dict(n=n, m=round(t.mean(), 1), p5=int(q(t, 5)), p95=int(q(t, 95)), pmaj=round(float((t >= 176).mean()), 3)))
# hist escaños
hist = {p: np.bincount(SE[:, j].astype(int), minlength=1).tolist() for j, p in enumerate(parties) if SE[:, j].max() > 0}
# provincias
pv = []
dhondt_mean = None
for jp, p in enumerate(M.provs):
    vv = VP[:, jp]; vl = vv[:, iP].sum(1) + vv[:, iB]
    rows = []
    for j, i in enumerate(iP):
        if not M.mask[jp, i] or (GROUP and parties[j] in ('COMPROMIS', 'UPC')): continue
        s_ = vv[:, i] / vl * 100
        rows.append([parties[j], round(s_.mean(), 1), round(q(s_, 5), 1), round(q(s_, 95), 1)])
    rows.sort(key=lambda r: -r[1])
    pv.append(dict(id=int(p), n=pr.loc[p, 'NOMBRE'], esc=int(pr.loc[p, 'ESC']), r=rows,
                   pp23=round(pr.loc[p, 'PP23'] * 100, 1), psoe23=round(pr.loc[p, 'PSOE23'] * 100, 1), vox23=round(pr.loc[p, 'VOX23'] * 100, 1)))
# escaños medios por provincia (recalcular)
iO = parties.index('OTROS')
def dh(v, valid, n):
    v = np.where(v >= 0.03 * valid, v, 0.); v = v.copy(); v[iO] = 0
    qq = (v[:, None] / np.arange(1, n + 1)[None, :]).ravel(); idx = np.argsort(-qq)[:n]; return np.bincount(idx // n, minlength=len(v))
for jp, P in enumerate(pv):
    acc = np.zeros(len(parties)); win = {}
    for t in range(len(VP)):
        vp = VP0[t, jp]; s_ = dh(vp[iP], vp[iP].sum() + vp[iB], P['esc']).astype(float)
        if GROUP:
            for k in ('COMPROMIS', 'UPC'): s_[parties.index('FA')] += s_[parties.index(k)]; s_[parties.index(k)] = 0
        acc += s_
    P['s'] = {parties[j]: round(acc[j] / len(VP), 2) for j in range(len(parties)) if acc[j] > 0}
z = np.load('posterior.npz')
out = dict(nat=nat, blocs=bl, hist=hist, prov=pv, ndraws=int(len(VP)), blanco=round(float((nac[:, iB] / val).mean() * 100), 2),
           meta=dict(n_model=40747, celdas=9284, marco=20928, rhat99=1.007, div=3, draws=1000))
json.dump(out, open('/home/claude/mrp/web_%s.json' % ('g' if GROUP else 's'), 'w'), ensure_ascii=False, default=float)
if GROUP:
    s = json.load(open('/home/claude/mrp/web_s.json')); s['nat_g'] = out['nat']; s['prov_g'] = out['prov']
    geo = json.load(open('/home/claude/geo/provincias_svg.json'))
    open('/home/claude/cis/site/data/mrp_3584.js', 'w').write('window.MRP_DATA=' + json.dumps(s, ensure_ascii=False, separators=(',', ':'), default=float) + ';window.MRP_GEO=' + json.dumps(geo, separators=(',', ':')) + ';')
    print('escrito')
