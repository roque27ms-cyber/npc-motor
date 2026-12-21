"""Reporte de cobertura de Patria al Mando, jornadas 1 y 2 (PDF A4), en la línea azul y naranja de la liga."""
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader

R = '/home/claude/rep/'
F = R + 'fonts/'
for n, f in [('Big', 'Basement.ttf'), ('B', 'Inter-Bold.ttf'), ('M', 'Inter-Medium.ttf'), ('R', 'Inter-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(n, F + f))
W, H = A4
FONDO = HexColor('#071634'); AZUL = HexColor('#0B2A5C'); AZUL2 = HexColor('#064C9C'); NAR = HexColor('#FF6A13'); GRIS = HexColor('#C8D2E6'); TENUE = HexColor('#8796B8')
FOT = '/home/claude/npc-motor/fotos/'; EFC = R + 'efc-alpha.png'; NPC = '/home/claude/npc-motor/plantilla/logo.png'; PRI = R + 'primus-blanco.png'
D = json.load(open(R + 'datos.json'))
OUT = R + 'Reporte-Patria-al-Mando-J1-J2.pdf'
c = canvas.Canvas(OUT, pagesize=A4)
c.setTitle('Reporte de cobertura · Patria al Mando, jornadas 1 y 2'); c.setAuthor('NPC Latino')
M = 46
pag = [0]
sm = lambda L, k: sum(o[k] for o in L)
mil = lambda n: (f'{n/1000:.1f}K'.replace('.0K', 'K').replace('.', ',')) if n >= 1000 else str(n)
n_ = lambda v: f'{int(v):,}'.replace(',', '.') if v else '–'
J1 = [o for o in D if o['j'] == 'J1']; J2 = [o for o in D if o['j'] == 'J2']
FEED = [o for o in D if o['tipo'] != 'Historia']; HIS = [o for o in D if o['tipo'] == 'Historia']; REEL = [o for o in D if o['tipo'] == 'Reel']
YT = {'J1': 3200, 'J2': 1600}


def img(p, x, y, w=None, h=None):
    i = ImageReader(p); iw, ih = i.getSize()
    if w and not h: h = w * ih / iw
    if h and not w: w = h * iw / ih
    c.drawImage(i, x, y, w, h, mask='auto'); return w, h


def fondo():
    c.setFillColor(FONDO); c.rect(0, 0, W, H, 0, 1)
    c.setFillColor(AZUL); p = c.beginPath(); p.moveTo(0, H); p.lineTo(W, H); p.lineTo(W, H - 70); p.lineTo(0, H - 110); p.close(); c.drawPath(p, 0, 1)
    c.setFillColor(NAR); c.rect(0, H - 110, 6, 40, 0, 1)


def cabecera(titulo, sub=None):
    fondo(); pag[0] += 1
    img(EFC, M, H - 62, h=34); img(NPC, M + 80, H - 58, h=26)
    c.setFillColor(NAR); c.setFont('Big', 26); c.drawString(M, H - 150, titulo)
    if sub: c.setFillColor(GRIS); c.setFont('M', 11); c.drawString(M, H - 170, sub)
    c.setFillColor(TENUE); c.setFont('R', 8); c.drawString(M, 26, 'NPC Latino · Reporte de cobertura · Patria al Mando, Liga Dominicana de Street Fighter 6 · Jornadas 1 y 2')
    c.drawRightString(W - M, 26, str(pag[0]))


def texto(x, y, s, f='R', t=10.5, col=GRIS, ancho=None, lead=None):
    c.setFillColor(col); c.setFont(f, t); lead = lead or t * 1.45
    if not ancho: c.drawString(x, y, s); return y - lead
    linea = ''
    for pal in s.split():
        prueba = (linea + ' ' + pal).strip()
        if pdfmetrics.stringWidth(prueba, f, t) > ancho: c.drawString(x, y, linea); y -= lead; linea = pal
        else: linea = prueba
    if linea: c.drawString(x, y, linea); y -= lead
    return y


def punto(x, y, s, ancho):
    c.setFillColor(NAR); c.circle(x + 4, y + 3.5, 2.6, 0, 1)
    return texto(x + 16, y, s, 'R', 10, GRIS, ancho - 16) - 3


# ---------- 1. Portada
fondo(); pag[0] += 1
ph = W * 797 / 1080
c.drawImage(ImageReader(R + 'portada.jpg'), 0, H - ph, W, ph)
c.setFillColor(FONDO); c.rect(0, 0, W, H - ph + 1, 0, 1)
c.setFillColor(NAR); c.rect(0, H - ph - 4, W, 4, 0, 1)
img(EFC, M, H - 90, h=52); img(NPC, M + 122, H - 84, h=40)
c.setFillColor(NAR); c.roundRect(M, 330, 205, 24, 12, 0, 1); c.setFillColor(white); c.setFont('B', 10); c.drawString(M + 14, 338, 'REPORTE DE COBERTURA')
c.setFillColor(white); c.setFont('Big', 44); c.drawString(M, 272, 'PATRIA AL MANDO')
c.setFont('Big', 20); c.setFillColor(NAR); c.drawString(M, 244, 'LIGA DOMINICANA DE STREET FIGHTER 6')
texto(M, 210, 'Jornada 1 · sábado 12 de diciembre de 2026', 'M', 12, white)
texto(M, 192, 'Jornada 2 · sábado 19 de diciembre de 2026', 'M', 12, white)
texto(M, 168, 'Cobertura de NPC Latino en Instagram y npclatino.com · cifras al 21 de diciembre', 'R', 10.5, GRIS)
c.setFillColor(TENUE); c.setFont('B', 8.5); c.drawString(M, 118, 'ORGANIZAN')
texto(M, 102, 'eFight Club RD y TeleRadioAmérica (@canaltrard)', 'M', 10.5, white)
c.setFillColor(TENUE); c.setFont('B', 8.5); c.drawString(M + 300, 118, 'PATROCINAN')
texto(M + 300, 102, 'Primus Gaming · Blink · NPC Latino', 'M', 10.5, white)
texto(M, 56, 'Por NPC Latino, medio de esports y videojuegos · @npclatino · npclatino.com', 'R', 9, TENUE)
c.showPage()

# ---------- 2. Resumen
cabecera('RESUMEN DE LA COBERTURA', 'Instagram de @npclatino en las dos primeras jornadas')
y = H - 205
kpis = [(mil(sm(D, 'vis')), 'visualizaciones', 'entre posts, reels e historias'),
        (mil(sm(D, 'alcance')), 'alcance acumulado', 'suma del alcance de cada pieza'),
        (n_(sm(D, 'inter')), 'interacciones', f"{sm(D,'likes')} me gusta · {sm(D,'comp')} compartidos"),
        (str(len(D)), 'publicaciones', f"{len(FEED) - len(REEL)} posts, {len(REEL)} reels, {len(HIS)} historias"),
        (mil(sm(REEL, 'vis')), 'vistas de reels', f'{len(REEL)} reels con jugadas clave de la liga'),
        (mil(sum(YT.values())), 'vistas en YouTube', 'transmisiones en el canal de TRA')]
cw, ch = (W - 2 * M - 2 * 14) / 3, 84
for k, (n, l, s_) in enumerate(kpis):
    x = M + (k % 3) * (cw + 14); yy = y - (k // 3) * (ch + 14) - ch
    c.setFillColor(AZUL); c.roundRect(x, yy, cw, ch, 10, 0, 1)
    c.setFillColor(NAR); c.setFont('Big', 30); c.drawString(x + 14, yy + 44, n)
    c.setFillColor(white); c.setFont('B', 10.5); c.drawString(x + 14, yy + 27, l)
    c.setFillColor(GRIS); c.setFont('R', 8.3); c.drawString(x + 14, yy + 13, s_)
y = y - 2 * (ch + 14) - 18

# Comparación por jornada
y = texto(M, y, 'POR JORNADA', 'B', 12, NAR) - 6
filas = [('Publicaciones', len(J1), len(J2)), ('Visualizaciones', sm(J1, 'vis'), sm(J2, 'vis')), ('Alcance acumulado', sm(J1, 'alcance'), sm(J2, 'alcance')),
         ('Interacciones', sm(J1, 'inter'), sm(J2, 'inter')), ('Vistas de la transmisión (YouTube TRA)', YT['J1'], YT['J2'])]
xs = [M, W - M - 190, W - M - 80]
c.setFillColor(TENUE); c.setFont('B', 8); c.drawRightString(xs[1] + 60, y, 'JORNADA 1 · 12 DIC'); c.drawRightString(xs[2] + 80, y, 'JORNADA 2 · 19 DIC'); y -= 20
for t, a, b in filas:
    c.setFillColor(GRIS); c.setFont('M', 10); c.drawString(M, y, t)
    c.setFillColor(white); c.setFont('B', 10.5); c.drawRightString(xs[1] + 60, y, n_(a)); c.drawRightString(xs[2] + 80, y, n_(b))
    c.setStrokeColor(AZUL); c.setLineWidth(0.6); c.line(M, y - 7, W - M, y - 7); y -= 22
y -= 4
y = texto(M, y, 'La jornada 1 lleva nueve días acumulando vistas y la jornada 2, dos; sus cifras seguirán subiendo durante la semana. Además, el día después de la J1 salieron cuatro reels más con jugadas de esa noche.', 'R', 8.8, TENUE, W - 2 * M) - 10

y = texto(M, y, 'LO QUE APORTÓ LA COBERTURA', 'B', 12, NAR) - 4
for p_ in [
    'Las 23 piezas del feed se publicaron en colaboración con @efight.clubrd, 19 de ellas también con @canaltrard y, desde los reels de la jornada 2, con @primusgamingpi: aparecen en el perfil de cada coautor.',
    'Logo de eFight Club RD junto al de NPC en las piezas desde el 13 de diciembre, y el banner de Primus Gaming en todos los reels y carruseles desde la jornada 2.',
    'Jugadores etiquetados en sus jugadas y en los logros de su equipo (9 cuentas verificadas), lo que lleva cada pieza a la comunidad de cada jugador.',
    'Resultados verificados partida por partida en el marcador de pantalla, publicados el mismo día, serie por serie en la jornada 2.',
    'Sección propia en npclatino.com con tabla, crónicas y perfiles de los cuatro equipos, enlazada al sitio oficial efightclubrd.com.']:
    y = punto(M, y, p_, W - 2 * M)
c.showPage()

# ---------- 3. La liga
cabecera('LA LIGA EN DOS JORNADAS', 'Resultados oficiales · formato Street Fighter League, 4 equipos de 4')
y = H - 200
LOG = {'Cross Academy': 'cross-academy', 'Mentality OG': 'mentality-og', 'Perfect Dark': 'perfect-dark', 'Salary Men': 'salary-man'}
tabla = [('Mentality OG', 135, '45 · 90'), ('Cross Academy', 120, '75 · 45'), ('Perfect Dark', 105, '45 · 60'), ('Salary Men', 15, '15 · 0')]
c.setFillColor(AZUL); c.roundRect(M, y - 190, W - 2 * M, 200, 10, 0, 1)
texto(M + 16, y - 12, 'TABLA TRAS LA JORNADA 2', 'B', 10, NAR)
c.setFillColor(TENUE); c.setFont('B', 8); c.drawRightString(W - M - 120, y - 32, 'J1 · J2'); c.drawRightString(W - M - 20, y - 32, 'PUNTOS')
yy = y - 64
for k, (eq, pts, det) in enumerate(tabla):
    c.setFillColor(NAR if k == 0 else TENUE); c.setFont('Big', 18); c.drawString(M + 18, yy, str(k + 1))
    img(FOT + f'patria-logo-{LOG[eq]}.png', M + 46, yy - 8, h=28)
    c.setFillColor(white); c.setFont('B', 13); c.drawString(M + 86, yy, eq)
    c.setFillColor(GRIS); c.setFont('R', 10); c.drawRightString(W - M - 120, yy, det)
    c.setFillColor(white if k else NAR); c.setFont('Big', 18); c.drawRightString(W - M - 20, yy, str(pts))
    yy -= 36
y -= 214

col = (W - 2 * M - 14) / 2
j1 = ['Cross Academy terminó líder con 75 puntos, con el primer 60-0 de la liga ante Salary Men.',
      'Mentality OG y Perfect Dark cerraron empatados en 45; Salary Men sumó 15.',
      'Momentos: Lilo vence a Crossover en el primer duelo de 30 puntos; Droker remonta en los últimos segundos.',
      'MVP de la noche (NPC Latino): SaneFox, de Cross Academy.']
j2 = ['Perfect Dark 45-30 Mentality OG: Droker remonta 2-1 el desempate con Sagat.',
      'Cross Academy 45-15 Perfect Dark: Crossover RD gana el duelo de 30 con C. Viper.',
      'Mentality OG 60-0 Salary Men: segunda barrida de la liga y nuevo líder.',
      'MVP (NPC Latino): Luiman20, 2 victorias y 45 puntos; invicto en la temporada.']
for k, (tit, L) in enumerate([('JORNADA 1 · 12 DE DICIEMBRE', j1), ('JORNADA 2 · 19 DE DICIEMBRE', j2)]):
    x = M + k * (col + 14)
    c.setFillColor(AZUL); c.roundRect(x, y - 230, col, 240, 10, 0, 1)
    yy = texto(x + 14, y - 14, tit, 'B', 10, NAR) - 4
    for s in L: yy = punto(x + 14, yy, s, col - 28) - 2
y -= 252
y = texto(M, y, 'PRÓXIMAS FECHAS', 'B', 10, NAR)
y = texto(M, y, 'Jornada 3: sábado 26 de diciembre · Jornada 4 y playoffs: 23 de enero de 2027 (según el calendario oficial en efightclubrd.com).', 'R', 9.5, GRIS, W - 2 * M)
c.showPage()

# ---------- 4. Piezas
cabecera('LAS PIEZAS', 'Una muestra de lo publicado, en la línea gráfica de la liga')
y = H - 196
c.setFillColor(NAR); c.setFont('B', 10); c.drawString(M, y, 'POSTS Y CARRUSELES'); y -= 8
ps = [('patria-al-mando-feed.jpg', 'Previa J1'), ('patria-datos-j1-1.jpg', 'Los números de la J1'), ('patria-j2-serie3.jpg', 'Serie 3 de la J2'), ('patria-j2-tabla-final.jpg', 'Tabla tras la J2')]
pw = (W - 2 * M - 3 * 10) / 4; phh = pw * 1350 / 1080
for k, (f, t) in enumerate(ps):
    img(FOT + f, M + k * (pw + 10), y - phh, w=pw, h=phh)
    c.setFillColor(TENUE); c.setFont('R', 8); c.drawString(M + k * (pw + 10), y - phh - 12, t)
y -= phh + 36
c.setFillColor(NAR); c.setFont('B', 10); c.drawString(M, y, 'REELS CON LAS JUGADAS DE LA NOCHE'); y -= 8
rs = [('th/reel-1-intro-presentador.jpg', 'Así arrancó la liga'), ('th/reel-6-crossover-60-0.jpg', 'El primer 60-0'), ('th/reel-2-lilo-crossover.jpg', 'Lilo vs Crossover'), ('th/reel-3-droker.jpg', 'Droker le da vuelta'), ('th/v2-la-grasa.jpg', 'La Grasa abre la cuenta')]
rw = (W - 2 * M - 4 * 10) / 5; rh = rw * 1920 / 1080
for k, (f, t) in enumerate(rs):
    img(R + f, M + k * (rw + 10), y - rh, w=rw, h=rh)
    c.setFillColor(TENUE); c.setFont('R', 8); c.drawString(M + k * (rw + 10), y - rh - 12, t)
y -= rh + 34
y = texto(M, y, 'Fotos de la jornada 2: un carrusel de nueve láminas con el ambiente en el estudio de TeleRadioAmérica, la narración y las estaciones de juego.', 'R', 9, GRIS, W - 2 * M)
c.showPage()

# ---------- 5. Detalle del feed
cabecera('PUBLICACIONES DEL FEED', f'Los {len(FEED)} posts, carruseles y reels de las dos jornadas · Metricool')


def tabla_(y, encab, filas, xs, der, tam=8.3, alto=16):
    c.setFillColor(NAR); c.setFont('B', 7.5)
    for x, t, d in zip(xs, encab, der): c.drawRightString(x, y, t) if d else c.drawString(x, y, t)
    y -= 18
    for f in filas:
        neg = f[0] in ('Total', 'Jornada 1', 'Jornada 2')
        for k, (x, t, d) in enumerate(zip(xs, f, der)):
            c.setFont('B' if neg else ('R' if k else 'M'), tam); c.setFillColor(NAR if f[0] in ('Jornada 1', 'Jornada 2') else (white if (neg or d) else GRIS))
            c.drawRightString(x, y, t) if d else c.drawString(x, y, t)
        if not neg: c.setStrokeColor(AZUL); c.setLineWidth(0.5); c.line(M, y - 5, W - M, y - 5)
        y -= alto
    return y


xs = [M + 4, M + 60, W - M - 236, W - M - 176, W - M - 120, W - M - 64, W - M - 4]; der = [0, 0, 1, 1, 1, 1, 1]
orden = {'Post': 0, 'Carrusel': 1, 'Reel': 2}
filas = []
for j, nom in [('J1', 'Jornada 1'), ('J2', 'Jornada 2')]:
    filas.append([nom, '', '', '', '', '', ''])
    for o in sorted([o for o in FEED if o['j'] == j], key=lambda o: (orden[o['tipo']], -o['vis'])):
        filas.append([o['tipo'], o['nombre'][:44], n_(o['vis']), n_(o['alcance']), n_(o['likes']), n_(o['comp']), n_(o['inter'])])
filas.append(['Total', '', n_(sm(FEED, 'vis')), n_(sm(FEED, 'alcance')), n_(sm(FEED, 'likes')), n_(sm(FEED, 'comp')), n_(sm(FEED, 'inter'))])
y = tabla_(H - 200, ['TIPO', 'PUBLICACIÓN', 'VISUALIZ.', 'ALCANCE', 'ME GUSTA', 'COMPART.', 'INTERACC.'], filas, xs, der, alto=15.5)
y -= 8
ret = sum(o['reten'] for o in REEL) / len(REEL)
texto(M, y, 'Tiempo promedio de visualización de los reels: ' + f'{ret:.1f}'.replace('.', ',') + ' segundos. El que más retuvo fue «El primer 60-0», con 22,7 segundos.', 'R', 8.8, TENUE, W - 2 * M)
c.showPage()

# ---------- 6. Historias, web y transmisión
cabecera('HISTORIAS, WEB Y TRANSMISIÓN', 'Lo que acompañó a las publicaciones del feed')
y = H - 205
y = texto(M, y, 'HISTORIAS DE INSTAGRAM', 'B', 12, NAR) - 4
xs = [M + 4, M + 90, W - M - 150, W - M - 80, W - M - 4]; der = [0, 0, 1, 1, 1]
filas = [[o['hora'], o['nombre'], n_(o['vis']), n_(o['alcance']), n_(o['inter'])] for o in HIS]
filas.append(['Total', '', n_(sm(HIS, 'vis')), n_(sm(HIS, 'alcance')), n_(sm(HIS, 'inter'))])
y = tabla_(y, ['FECHA', 'HISTORIA', 'VISUALIZ.', 'ALCANCE', 'INTERACC.'], filas, xs, der, alto=16)
y = texto(M, y - 2, 'Meta Business Suite. Un alcance en «–» es una historia que Instagram no llegó a procesar.', 'R', 8.5, TENUE, W - 2 * M) - 16

y = texto(M, y, 'EN NPCLATINO.COM', 'B', 12, NAR) - 4
for p_ in ['Página de seguimiento de la liga (npclatino.com/patria-al-mando) con tabla, resultados, calendario y dónde verla; en el menú principal de la web.',
           'Crónicas de la jornada 1 y la jornada 2, con los resultados verificados y enlace al sitio oficial efightclubrd.com.',
           'Perfiles de los cuatro equipos (Cross Academy, Mentality OG, Perfect Dark y Salary Men), que se actualizan con cada jornada.',
           'Sección «Patria al Mando» dentro de Escena Latina; el sitio oficial de la liga también publicó nuestras notas en su sección de noticias.']:
    y = punto(M, y, p_, W - 2 * M)
y -= 14
y = texto(M, y, 'LA TRANSMISIÓN EN YOUTUBE', 'B', 12, NAR) - 4
c.setFillColor(AZUL); c.roundRect(M, y - 64, W - 2 * M, 72, 10, 0, 1)
for k, (t, v, d) in enumerate([('Jornada 1', '3,2K', '2 h 53 min'), ('Jornada 2', '1,6K', '2 h 33 min')]):
    x = M + 16 + k * 240
    c.setFillColor(NAR); c.setFont('Big', 26); c.drawString(x, y - 34, v)
    c.setFillColor(white); c.setFont('B', 10); c.drawString(x + 80, y - 22, t)
    c.setFillColor(GRIS); c.setFont('R', 8.5); c.drawString(x + 80, y - 36, f'vistas · {d}')
y -= 80
texto(M, y, 'Canal TRA Podcast Studios Canal 79 / UHF 42.2 (@trapodcastrd), al 21 de diciembre. En Instagram respondimos a quienes preguntaban dónde ver la liga con este canal.', 'R', 8.8, TENUE, W - 2 * M)
c.showPage(); c.save(); print('ok')
