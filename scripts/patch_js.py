"""Adapta assets/explorer.js del CEO al CIS (partidos y líderes nacionales, textos Congreso)."""
import re
s = open('/home/claude/cis/explorer.js').read()
def rep(a, b, count=None, must=True):
    global s
    n = s.count(a)
    if must and n == 0: raise SystemExit('NO ENCONTRADO: ' + a[:80])
    s = s.replace(a, b) if count is None else s.replace(a, b, count)
rep('/* Explorador de barómetros CEO', '/* Explorador de encuestas CIS (adaptado del explorador CEO)')
# ROLE
rep("int_parlament: 'Intención voto Parlament', rec_cens: 'Recuerdo Parlament (sobre censo)'", "int_parlament: 'Intención voto Congreso', rec_cens: 'Recuerdo generales 2023 (participación + voto)'")
rep("rec_congres: 'Recuerdo Congreso'", "rec_congres: 'Recuerdo generales 2023 (votantes)', ccaa: 'Comunidad autónoma'")
rep("ideologia: 'Ideología 0-10'", "ideologia: 'Ideología 1-10'")
# colores
rep("const PARTY = [", """const PARTY = [
    [/^PSOE|PSC/i, '#e3051b'], [/UPN-PP|^PP$|^PP\\b/i, '#1d7fd6'], [/^VOX/i, '#58b02c'], [/Frente Amplio|Ara M[eé]s|^Sumar/i, '#c2185b'], [/^Podemos/i, '#6a2c91'],
    [/Se Acab[oó]|SALF/i, '#4a4a4a'], [/^ERC/i, '#f2a400'], [/^Junts/i, '#00b8ab'], [/Bildu/i, '#a8b400'], [/PNV/i, '#0b7a3e'], [/^BNG/i, '#5fb8e6'],
    [/Coalici[oó]n Canaria|^CCa?\\b/i, '#e8c200'], [/Compromís/i, '#ef7d00'], [/Adelante Andaluc/i, '#2e9d8f'], [/^UPC/i, '#9c5a33'],
    [/^En blanco|blanco|Nulo/i, '#a89b8c'], [/No votar|No vot[oó]/i, '#8c969e'], [/No ten[ií]a/i, '#b5bcc2'], [/^N\\.S\\.|^N\\.C\\.|No sabe|No recuerda/i, '#c9ced3'],""")
rep("'Ponderación CEO'", "'Ponderación CIS'")
# no partidistas en castellano
rep("if (/blanc|^Nul|\\bnul\\b/i.test(lab)) return 'BLANC';", "if (/blanc|^Nul|\\bnul\\b|nulo/i.test(lab)) return 'BLANC';")
rep("if (/No votaria|No votar|Abstenci|No va votar|No aniria/i.test(lab)) return 'ABST';", "if (/No votaria|No votar|No vot[oó]|Abstenci|No va votar|No aniria/i.test(lab)) return 'ABST';")
rep("if (ns || /No ho sap|No contesta|Ns\\s*\\/?\\s*Nc|NS\\/NC|Encara no|Indecis/i.test(lab)) return 'NSNC';", "if (ns || /No ho sap|No contesta|Ns\\s*\\/?\\s*Nc|NS\\/NC|Encara no|Indecis|No sabe|^N\\.S\\.|^N\\.C\\.|No recuerda|^Ninguno/i.test(lab)) return 'NSNC';")
rep("if (/podr[ií]a votar|pod[ií]a votar|No podia/i.test(lab)) return 'NOP';", "if (/podr[ií]a votar|pod[ií]a votar|No podia|No ten[ií]a/i.test(lab)) return 'NOP';")
rep("const keyName = k => PN[k] ? (I.ref === '2015' && k === 'JXCAT' ? 'JxSí' : PN[k][0]) : TRX[k][0];", "const keyName = k => PN[k] ? PN[k][0] : TRX[k][0];")
rep("const NONPARTY = /(Ns\\s*\\/?\\s*Nc|No votaria|No votar|No ho sap|No contesta|No podria|Nul|blanc|^Altres|^Cap|Abstenci)/i;",
    "const NONPARTY = /(Ns\\s*\\/?\\s*Nc|No votaria|No votar|No ho sap|No contesta|No podria|Nul|blanc|^Altres|^Cap|Abstenci|^Otro|No sabe|^N\\.S\\.|^N\\.C\\.|Ninguno)/i;")
# partidos
s = re.sub(r"const PN = \{.*?\};\n  const PORDER", """const PN = { PODEMOS: ['Podemos', '#6a2c91'], FA: [window.FA_GROUP ? 'FA y confluencias' : 'Sumar / FA', '#c2185b'], BILDU: ['EH Bildu', '#a8b400'], BNG: ['BNG', '#5fb8e6'], ERC: ['ERC', '#f2a400'],
    COMPROMIS: ['Compromís', '#ef7d00'], AA: ['Adelante And.', '#2e9d8f'], PSOE: ['PSOE', '#e3051b'], UPC: ['UPC', '#9c5a33'], PNV: ['PNV', '#0b7a3e'], JUNTS: ['Junts', '#00b8ab'],
    CC: ['CC', '#e8c200'], PP: ['PP', '#1d7fd6'], SALF: ['SALF', '#4a4a4a'], VOX: ['Vox', '#58b02c'] };
  const PORDER""", s, flags=re.S)
s = re.sub(r"const ROWRE = \[.*?\]\];", """const ROWRE = [['PSOE', /^PSOE|^PSC/i], ['PP', /^PP$|^PP\\b|UPN/i], ['VOX', /^VOX/i], ['FA', /Frente Amplio|Ara M[eé]s|^Sumar/i], ['PODEMOS', /^Podemos/i],
    ['SALF', /Se Acab[oó]|SALF/i], ['ERC', /^ERC/i], ['JUNTS', /^Junts/i], ['BILDU', /Bildu/i], ['PNV', /PNV/i], ['BNG', /^B\\.?N\\.?G/i], ['CC', /Coalici[oó]n Canaria|^CCa?\\b/i],
    ['COMPROMIS', /Compromís/i], ['AA', /Adelante Andaluc/i], ['UPC', /^UPC/i]];""", s, flags=re.S)
# líderes
s = re.sub(r"const LDICT = \[.*?\]\];", "const LDICT = [['SANCHEZ', 'PSOE'], ['FEIJOO', 'PP'], ['ABASCAL', 'VOX'], ['COLAU', 'FA'], ['DELGADO', 'FA'], ['RUFIAN', 'ERC'], ['MONTERO', 'PODEMOS']];", s, flags=re.S)
rep("if (v.t !== 'scale' || !/^(val_|VAL_|P\\d+B_)/.test(v.n)", "if (v.t !== 'scale' || !/^(val_|VAL_|P\\d+B_|LIDERESVALORA_)/.test(v.n)")
rep("const nm = deacc(v.n);", "const nm = deacc(v.n + ' ' + v.l);")
rep("const full = v.l.split(/l[ií]ders:|Valoraci[oó]:?/i).pop().trim()", "const full = v.l.split(/l[ií]ders:|Valoraci[oó]n?( \\(1-10\\))?:?/i).pop().trim()")
rep("if (hit[0] === 'SANCHEZ') party = /Pedro/i.test(full) ? 'PSC' : 'JXCAT';", "")
rep("out.forEach(o => { if (!has(o.party) && o.party === 'ERC' && has('JXCAT')) { o.party = 'JXCAT'; o.note = 'JxSí'; } });", "")
rep("L.party === 'PSC'", "L.party === 'PSOE'"); rep("L.party === 'ERC'", "L.party === 'PP'")
# perfil del elector ideal: atributos del CIS
s = re.sub(r"add\(keyOf\('sentimiento'\).*?\n    \[\['CAT_0_10'.*?\n", """add(byName.EDAD_5GR, 'Edad', c => c[2] ? NaN : c[0] / 4);
    add(byName.ESTUDIOS, 'Estudios', c => (c[2] || c[0] > 6) ? NaN : (c[0] - 1) / 5);
    add(byName.RELIGION, 'Religiosidad', c => c[2] ? NaN : c[0] === 1 ? 1 : c[0] === 2 ? .66 : c[0] === 3 ? .5 : c[0] <= 6 ? 0 : NaN);
    add(byName.CLASESUB, 'Clase subjetiva (alta=1)', c => (c[2] || c[0] > 5) ? NaN : (5 - c[0]) / 4);
""", s, flags=re.S)
rep("const num10 = c => (c[2] || typeof c[0] !== 'number' || c[0] > 10) ? NaN : c[0] / 10;", "const num10 = c => (c[2] || typeof c[0] !== 'number' || c[0] > 10 || c[0] < 1) ? NaN : (c[0] - 1) / 9;")
rep("'Ideología (0-10)', num10", "'Ideología (1-10)', num10", must=False)
rep("ideologia: 'Ideología (0 izquierda – 10 derecha)'", "ideologia: 'Ideología (1 izquierda – 10 derecha)'")
rep("Sentimiento: 0 = solo español, 1 = solo catalán. Relación: 0 = región, 1 = estado independiente. Lengua: 0 = castellano, 1 = catalán.", "Ideología: 0 = izquierda, 1 = derecha. Religiosidad: 1 = católico practicante. Clase: 1 = alta.")
rep("Escalas 0-1 salvo las 0-10.", "Escalas 0-1.")
# palancas de los posibles: quitar ítems catalanes
for pat in [r"\n\s*add\('% se siente solo o más catalán'.*", r"\n\s*add\('% tan catalán como español'.*", r"\n\s*add\('% catalán lengua propia'.*",
            r"\n\s*add\('Valoración del Govern de la Generalitat.*", r"\n\s*add\('Valoración del Gobierno español \(0-10\)'.*"]:
    s = re.sub(pat, '', s)
# textos Parlament → Congreso
rep("intención de voto al Parlament", "intención de voto al Congreso")
rep("Intención de voto al Parlament ahora", "Intención de voto al Congreso ahora")
rep("I.eleccion.replace('Parlament ', '')", "I.eleccion.replace('Generales ', '')")
rep("Recuerdo de voto en las últimas elecciones al Parlament e intención directa de voto al Parlament.", "Recuerdo de voto en las generales de 2023 e intención directa de voto al Congreso.")
rep("intención de voto al Parlament.</p>", "intención de voto al Congreso.</p>", must=False)
rep("'Intención directa Parlament'", "'Intención directa Congreso'")
rep("o intención de voto al Congreso.</p>", "o intención de voto.</p>", must=False)
rep("add(`Valoración de ${M.L.short} (0-10)`", "add(`Valoración de ${M.L.short} (1-10)`")
rep("add('Ideología (0-10)', scaleF(keyOf('ideologia')), false);", "add('Ideología (1-10)', scaleF(keyOf('ideologia')), false);")
s = re.sub(r"\n\s*add\('% se siente solo o más español'.*", '', s)
s = s.replace('Extrema esquerra', 'Extrema izquierda').replace('Extrema dreta', 'Extrema derecha')
s = s.replace('Valoración de líderes 0-10', 'Valoración de líderes 1-10').replace('Media 0-10 entre quienes conocen', 'Media 1-10 entre quienes conocen').replace('escala 0-10', 'escala 1-10')
s = s.replace("if (k('sentimiento') && k('edad_gr'))", "if (k('int_parlament') && k('ccaa')) P.push(['Intención × comunidad', { row: k('int_parlament'), col: k('ccaa'), chart: 'heat' }]);\n    if (k('int_parlament') && byName.EDAD_5GR) P.push(['Intención × edad', { row: k('int_parlament'), col: 'EDAD_5GR', chart: 'stacked' }]);\n    if (k('sentimiento') && k('edad_gr'))")
s = s.replace('gráfico 6 permite', 'gráfico 3 permite').replace('gráfico 7, solo', 'gráfico 4, solo').replace('gráficos 7 y 8', 'gráficos 4 y 5')
s = s.replace('al Parlament', 'al Congreso').replace('Parlament', 'Congreso')
open('/home/claude/cis/site/assets/explorer.js', 'w').write(s)
print('ok', len(s)); import subprocess; print(subprocess.run(['node', '--check', '/home/claude/cis/site/assets/explorer.js'], capture_output=True, text=True).stderr or 'sintaxis ok')
