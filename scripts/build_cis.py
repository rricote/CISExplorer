"""Datos del CIS 3584 en el formato del explorador (mismo esquema que el del CEO).
Ponderación 'rec': raking de recuerdo de voto generales 2023 (resultado oficial de residentes sobre censo)
partiendo del PESO del CIS y manteniendo sus márgenes de sexo, edad, estudios y provincia."""
import pyreadstat, re, json, sys, os
import numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/mrp')
from leer_elecciones import leer
SAV = "/mnt/user-data/uploads/Claude E/MRP/MD3584/3584.sav"
OUT = '/home/claude/cis/site/data'
OTROS, ABST, NOP, NSNC = 'Otros, blanco y nulo', 'Abstención', 'No podía votar', 'NS/NC'
NSNC_RE = re.compile(r"(^N\.S\.|^N\.C\.|No sabe|No recuerda|No contesta|No procede|No conoce|^NS|^NC)", re.I)
ALPH = ''.join(chr(c) for c in range(35, 127) if chr(c) not in '\\')

df, meta = pyreadstat.read_sav(SAV)
L = meta.column_names_to_labels; VL = meta.variable_value_labels; N = len(df)

# ---- objetivo de recuerdo: generales 2023, residentes, sobre censo
t23, v23, _ = leer('/home/claude/elec/c23')
cen = t23.censo_esc.sum(); vot = (t23.blancos + t23.nulos + t23.a_cand).sum()
PART = [('PP', ['PP', 'U.P.N.']), ('PSOE', ['PSOE']), ('VOX', ['VOX']), ('Sumar', ['SUMAR']), ('ERC', ['ERC']), ('Junts', ['JxCAT - JUNTS']),
        ('EH Bildu', ['EH Bildu']), ('EAJ-PNV', ['EAJ-PNV']), ('BNG', ['B.N.G.']), ('CCa', ['CCa'])]
off = {p: v23[c].sum().sum() / cen for p, c in PART}
off[OTROS] = (vot - sum(v23[c].sum().sum() for _, c in PART)) / cen
off[ABST] = (cen - vot) / cen
MAPA = {2: 'PP', 1501: 'PP', 1: 'PSOE', 3: 'VOX', 21: 'Sumar', 901: 'ERC', 902: 'Junts', 1602: 'EH Bildu', 1601: 'EAJ-PNV', 1201: 'BNG', 503: 'CCa'}
def grp(v):
    if pd.isna(v): return NSNC
    v = int(v)
    if v in MAPA: return MAPA[v]
    if v == 9997: return ABST
    if v in (9995, 9996): return NOP
    if v in (9998, 9999): return NSNC
    return OTROS
rec = df.RECUERDO.map(grp)
rec_cats = [p for p, _ in PART] + [OTROS, ABST, NSNC, NOP]
rc = rec.map({c: i for i, c in enumerate(rec_cats)}).to_numpy()

w0 = df.PESO.to_numpy(float).copy(); w0 = w0 / w0.mean()
sh = lambda codes, c: w0[codes == c].sum() / w0.sum()
fixed = sh(rc, rec_cats.index(NSNC)) + sh(rc, rec_cats.index(NOP))
tgt = {rec_cats.index(k): v * (1 - fixed) for k, v in off.items()}
tgt[rec_cats.index(NSNC)] = sh(rc, rec_cats.index(NSNC)); tgt[rec_cats.index(NOP)] = sh(rc, rec_cats.index(NOP))
age = pd.cut(df.EDADEXACTA, [17, 24, 34, 44, 54, 64, 200], labels=False).fillna(-1).astype(int).to_numpy()
margins = []
for c in [df.SEXO.fillna(-1).astype(int).to_numpy(), age, df.ESTUDIOS.fillna(-1).astype(int).to_numpy(), df.PROV.astype(int).to_numpy()]:
    margins.append((c, {v: sh(c, v) for v in np.unique(c)}))
margins.append((rc, tgt))
w = w0.copy()
for it in range(300):
    md = 0
    for codes, t in margins:
        tot = w.sum()
        for c, s in t.items():
            m = codes == c; cur = w[m].sum() / tot
            if cur > 0: f = s / cur; w[m] *= f; md = max(md, abs(f - 1))
    w = np.clip(w / w.mean(), 0.1, 8)
    if md < 1e-6: break
w /= w.mean(); kish = w.sum() ** 2 / (w ** 2).sum()
diag = []
for i, c in enumerate(rec_cats):
    m = rc == i
    diag.append(dict(cat=c, n=int(m.sum()), muestra=round(100 * sh(rc, i), 2), objetivo=round(100 * tgt.get(i, 0), 2),
                     ponderado=round(100 * w[m].sum() / w.sum(), 2), oficial_censo=round(100 * off[c], 2) if c in off else None,
                     peso_medio=round(float(w[m].mean()), 3) if m.any() else None))

# ---- variables
SKIP = re.compile(r'^(ESTU|REGISTRO|CUES|ENTREV|MUN|IA_|V2_|V3$|TIPO_TEL|PESO|INTENCIONG$|INTENCIONGALTER$|SIMPATIA$|PARTIDOCAPAZ$|PARTIDOGANA$|PARTIDOGUSTAR$|CERCANIA$|PREFPTE$|RECUVOTOG$|PAISNAC2|CNO11$)')
def enc_cat(name, series, labels_map, label, extra=None):
    codes = sorted(set(float(v) for v in series.dropna().unique()))
    if len(codes) < 2 or len(codes) > 60: return None
    lab = {float(k): str(v) for k, v in (labels_map or {}).items()}
    cats = []
    for c in codes:
        lb = lab.get(c, str(int(c)) if float(c).is_integer() else str(c))
        flag = 1 if (NSNC_RE.search(lb) or (c >= 96 and c <= 99 and 'Otro' not in lb)) else 0
        cats.append([int(c) if float(c).is_integer() else c, lb, flag])
    idx = {c: i for i, c in enumerate(codes)}
    s = ''.join(' ' if pd.isna(v) else ALPH[idx[float(v)]] for v in series)
    is_scale = sum(1 for c in codes if 0 <= c <= 10) >= 9 and all((0 <= c <= 10) or c >= 90 for c in codes)
    d = dict(n=name, l=label, t='scale' if is_scale else 'cat', c=cats, d=s)
    if extra: d.update(extra)
    return d
vars_out = [dict(n='REC_AGRUPADO', l='Recuerdo de voto generales 2023 (agrupado para ponderar)', t='cat',
                 c=[[i, c, 1 if c == NSNC else 0] for i, c in enumerate(rec_cats)], d=''.join(ALPH[i] for i in rc), derived=1)]
ag5 = pd.cut(df.EDADEXACTA, [17, 24, 34, 49, 64, 200], labels=False)
vars_out.append(enc_cat('EDAD_5GR', ag5, {0: '18-24', 1: '25-34', 2: '35-49', 3: '50-64', 4: '65 y más'}, 'Edad en 5 grupos (derivada)', {'derived': 1}))
for c in meta.column_names:
    if SKIP.search(c): continue
    s = df[c]
    if s.dtype == object or s.notna().sum() < 20: continue
    lab = L.get(c) or c
    if c.startswith('PROBPARTIDOS_'): lab = f'Probabilidad de votar (0-10): {lab}'
    if c.startswith('LIDERESVALORA_'): lab = f'Valoración (1-10): {lab}'
    if c.startswith('LIDERESCONOCE_'): lab = f'Conoce a: {lab}'
    if c in ('MEDIO_1', 'MEDIO_2'): lab = f'Medio para informarse de política: {lab}'
    if c in ('RAZON1', 'RAZON2'): lab = f'Razón del voto: {lab}'
    vl = VL.get(c)
    if (not vl) and s.nunique() > 25:
        vars_out.append(dict(n=c, l=lab, t='num', v=[None if pd.isna(v) else (int(v) if float(v).is_integer() else round(float(v), 2)) for v in s])); continue
    v = enc_cat(c, s, vl, lab)
    if v: vars_out.append(v)
K = dict(sexo='SEXO', edad='EDADEXACTA', provincia='PROV', ccaa='CCAA', habitat='TAMUNI', rec_cens='RECUERDO', int_parlament='INTENCIONGR',
         simpatia='SIMPATIAR', ideologia='ESCIDEOL', rec_congres='RECUVOTOGR')
for v in vars_out:
    for k, kv in K.items():
        if v['n'] == kv: v['key'] = k
info = dict(id='3584', anyo=2026, mes=10, n=N, nvars=len(vars_out), ref='2023', eleccion='Generales 2023', eleccion_fecha='2023-07-23',
            claves=K, diag=diag, kish=round(kish, 1), wmin=round(float(w.min()), 3), wmax=round(float(w.max()), 3), pondera_constante=False,
            titulo='Macroencuesta preelectoral · Generales 2026', campo='octubre-noviembre 2026', organismo='CIS')
data = dict(info=info, w={'rec': [round(float(x), 3) for x in w], 'ceo': [round(float(x), 3) for x in w0]}, vars=vars_out, alph=ALPH)
os.makedirs(OUT, exist_ok=True)
js = 'window.CEO_DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
open(f'{OUT}/cis_3584.js', 'w').write(js)
print('N', N, 'vars', len(vars_out), 'kish', round(kish), 'w', w.min().round(2), w.max().round(2), 'MB', round(len(js) / 1e6, 2))
for r in diag: print(f"  {r['cat']:22s} muestra {r['muestra']:5.1f} → ponderado {r['ponderado']:5.1f} (obj {r['objetivo']:5.1f})")
