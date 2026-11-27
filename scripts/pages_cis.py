"""Páginas del explorador CIS a partir de las plantillas del explorador CEO (pages_ceo.py)."""
import json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import pages_ceo as P
SITE = '/home/claude/cis/site'
P.METODO = """
<p>Ponderación «Recuerdo de voto» (<b>raking</b>, ajuste iterativo de márgenes), partiendo del peso del CIS (PESO):</p>
<ol>
<li><b>Recuerdo de voto en las generales de julio de 2023</b> (variable RECUERDO: participación + voto), agrupado en las candidaturas con representación: PP (con UPN), PSOE, Vox, Sumar, ERC, Junts, EH Bildu, PNV, BNG y CC, más <i>Otros, blanco y nulo</i>, <i>Abstención</i>, <i>NS/NC</i> y <i>No podía votar</i> (no tenía edad o derecho a voto).</li>
<li>Objetivo: resultado oficial sobre el censo de <b>residentes</b> (sin CERA). Quienes no recuerdan o no contestan y quienes no podían votar conservan su peso; el resto se reparte según el resultado real, abstención incluida.</li>
<li>Se mantienen los márgenes del peso del CIS para sexo, edad (6 grupos), estudios y provincia.</li>
<li>Pesos recortados al intervalo 0,1–8. La n efectiva (Kish) cae mucho porque en la muestra solo un 9% dice no haber votado en 2023, frente al 27% real.</li>
</ol>
<p>«Ponderación CIS» es el peso PESO del propio CIS (ajuste por estudios). La sección de estimación MRP no usa estos pesos: modeliza el voto y lo proyecta sobre la población (ver el informe).</p>
<p class="note">Limitaciones: el recuerdo es una variable de opinión que se deforma con el tiempo (ocultación, ajuste a la preferencia actual); véase Alaminos y Alaminos-Fernández (2025), <i>REIS</i> 192. Compara siempre con los datos sin ponderar.</p>
"""
MRP_SECTION = """
    <section class="panel" style="display:grid;gap:6px">
      <div><span class="eyebrow">Estimación MRP</span><h2>0 · Regresión multinivel y postestratificación</h2></div>
      <p class="note" style="max-width:90ch">Un modelo bayesiano estima la probabilidad de votar a cada partido según sexo, edad, estudios, recuerdo de voto de 2023, provincia y comunidad (con efectos aleatorios que permiten estimar provincias con poca muestra). Después se aplica a la población de cada provincia, cuadrada con el resultado real de 2023 incluida la abstención, y se reparten escaños con D'Hondt. Se excluye a los indecisos: se supone que votarán como los decididos de su mismo perfil y recuerdo.</p>
      <details><summary>Detalles del modelo</summary><ul class="note">
        <li>Logit multinomial con 18 categorías (15 partidos, otros, blanco y abstención); partidos regionales solo en su comunidad. 40.747 entrevistas en 9.284 celdas.</li>
        <li>Efectos aleatorios por provincia, comunidad y recuerdo × comunidad; covariables provinciales: voto de 2023 y, para Podemos y SALF, europeas de 2024.</li>
        <li>NUTS (numpyro), 2 cadenas × 500 muestras: R-hat ≤ 1,01 en el 99% de los parámetros, 3 divergencias.</li>
        <li>Marco: 20.928 celdas provincia × sexo × edad × estudios × recuerdo (36,4 millones de electores); estructura demográfica a partir de PESOPROV del CIS y raking del recuerdo a los resultados oficiales de residentes.</li>
        <li>Reparto de escaños de 2026: Madrid 38, Cádiz 8. Los intervalos solo recogen la incertidumbre del modelo; el error real de una encuesta es de ±2-3 puntos para los partidos grandes.</li>
      </ul></details>
    </section>
    <article class="panel" style="display:grid;gap:14px"><div id="rep-mrp" style="display:grid;gap:14px"></div></article>
"""
d = {'info': json.loads(re.search(r'"info":(\{.*?"organismo":"CIS"\})', open(SITE + '/data/cis_3584.js').read()).group(1))}
i = d['info']
TITULO = i['titulo']
P.OLA = {}
def fix(h, report):
    h = h.replace(re.search(r'<script>window\.CEO_DATA=.*?</script>', h, re.S).group(0), '<script src="../data/cis_3584.js"></script>' + ('<script src="../data/mrp_3584.js"></script>' if report else '') + '<script src="../assets/grupos.js"></script>')
    h = h.replace("Centre d'Estudis d'Opinió · BOP 3584", 'Centro de Investigaciones Sociológicas · Estudio 3584')
    h = h.replace('BOP 3584', 'Estudio 3584').replace('bop_3584', 'explorador_3584')
    h = h.replace('Enquesta 3584', TITULO).replace('Ponderación CEO', 'Ponderación CIS').replace(f"Encuesta 3584", i['titulo'])
    h = h.replace('(resultado de Generales 2023 sobre censo', '(resultado de las generales de 2023 sobre el censo de residentes')
    h = h.replace('p. ej. independ, VAL_, Illa', 'p. ej. LIDERES, PROB, ideol').replace('el CEO trabaja con cuotas', 'el CIS trabaja con cuotas').replace('Illa', 'Sánchez')
    h = h.replace('<title>', '<title>CIS · ').replace('../index.html">← Todas las encuestas', '../index.html">← Todas las encuestas')
    h = h.replace('<div class="seg" id="wseg" role="group" aria-label="Ponderación">', '<div class="row" id="fa-ctl" style="gap:6px"></div>\n    <div class="seg" id="wseg" role="group" aria-label="Ponderación">', 1)
    if report:
        h = re.sub(r'<section class="panel" style="display:grid;gap:6px">\s*<div><span class="eyebrow">Polarización afectiva.*?</section>\s*<article[^>]*><h2>2 · Matriz.*?</article>\s*<article[^>]*><h2>3 · Mapa de bloques.*?</article>', '', h, flags=re.S)
        h = h.replace('<div class="row" id="rep-aff-ctl"></div>', '')
        h = h.replace('<script src="../assets/afectiva.js"></script>', '<script src="../assets/mrp.js"></script>')
        h = h.replace('<main style="display:grid;gap:16px;min-width:0">', '<main style="display:grid;gap:16px;min-width:0">' + MRP_SECTION, 1)
        h = h.replace('las últimas elecciones al Parlament', 'las generales de 2023').replace('al Parlament', 'al Congreso')
        h = h.replace('valoren mejor al Govern', 'valoren mejor al Gobierno').replace('Recuerdo Generales 2023', 'Recuerdo generales 2023')
        h = h.replace('(ideología, sentimiento de pertenencia, independencia, relación Cataluña-España, lengua y escalas de catalanismo y españolismo si existen)', '(ideología, edad, estudios, religiosidad y clase subjetiva)')
        h = h.replace('<h2>5 · Valoración', '<h2>2 · Valoración').replace('<h2>6 · Ambivalencia', '<h2>3 · Ambivalencia').replace('<h2>7 · Mapa de votantes', '<h2>4 · Mapa de votantes').replace('<h2>8 · Solidez', '<h2>5 · Solidez').replace('9 · Trabajar', '6 · Trabajar')
        h = h.replace('la simpatía hacia los votantes de su partido (15%)', 'la simpatía hacia los votantes de su partido (15%, no disponible en el CIS)')
    return h
os.makedirs(SITE + '/encuestas', exist_ok=True)
open(SITE + '/encuestas/explorador_3584.html', 'w').write(fix(P.page(d), False))
open(SITE + '/encuestas/informe_3584.html', 'w').write(fix(P.report_page(d), True))
idx = P.index([dict(id='3584', titulo=TITULO, campo=i['campo'], n=i['n'], nvars=i['nvars'], eleccion=i['eleccion'], kish=i['kish'], claves=i['claves'], anyo_ola=2026)], True)
idx = idx.replace("Centre d'Estudis d'Opinió · Baròmetres d'Opinió Política", 'Centro de Investigaciones Sociológicas').replace('<h1>Baròmetres CEO</h1>', '<h1>Encuestas CIS</h1>').replace('<title>Baròmetres CEO</title>', '<title>Encuestas CIS</title>')
idx = re.sub(r'<p class="lead">.*?</p>', '<p class="lead">Macroencuestas del CIS con informe detallado (estimación MRP, transferencias, ideología, líderes y solidez del voto) y explorador con todas sus variables. Ponderación por recuerdo de voto de las generales de 2023.</p>', idx, flags=re.S)
open(SITE + '/index.html', 'w').write(idx)
print('ok')
