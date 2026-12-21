from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader

F = '/home/claude/rep/fonts/'
for n, f in [('Big', 'Basement.ttf'), ('B', 'Inter-Bold.ttf'), ('SB', 'Inter-SemiBold.ttf'), ('M', 'Inter-Medium.ttf'), ('R', 'Inter-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(n, F + f))
W, H = A4
FONDO = HexColor('#04120A'); VERDE = HexColor('#103A22'); ACENTO = HexColor('#7CFF4F'); GRIS = HexColor('#BFE0C8'); TENUE = HexColor('#7FA88C')
FOT = '/home/claude/npc-motor/fotos/'; EFC = '/home/claude/logos/efc-alpha.png'; NPC = '/home/claude/npc-motor/plantilla/logo.png'; PRI = '/home/claude/logos/primus-blanco.png'
c = canvas.Canvas('/home/claude/rep/Reporte-Primus-The-Dooms-Day.pdf', pagesize=A4)
c.setTitle('Reporte de cobertura para Primus Gaming · The Dooms Day'); c.setAuthor('NPC Latino')
M = 46
pag = [0]


def img(p, x, y, w=None, h=None):
    i = ImageReader(p); iw, ih = i.getSize()
    if w and not h: h = w * ih / iw
    if h and not w: w = h * iw / ih
    c.drawImage(i, x, y, w, h, mask='auto'); return w, h


def fondo():
    c.setFillColor(FONDO); c.rect(0, 0, W, H, 0, 1)
    c.setFillColor(VERDE); p = c.beginPath(); p.moveTo(0, H); p.lineTo(W, H); p.lineTo(W, H - 70); p.lineTo(0, H - 110); p.close(); c.drawPath(p, 0, 1)


def cabecera(titulo, sub=None):
    fondo(); pag[0] += 1
    img(EFC, M, H - 62, h=34); img(NPC, M + 80, H - 58, h=26)
    img(PRI, W - M - 120, H - 52, w=120)
    c.setFillColor(ACENTO); c.setFont('Big', 26); c.drawString(M, H - 150, titulo)
    if sub: c.setFillColor(GRIS); c.setFont('M', 11); c.drawString(M, H - 170, sub)
    c.setFillColor(TENUE); c.setFont('R', 8); c.drawString(M, 26, 'NPC Latino · Reporte para Primus Gaming · The Dooms Day, Cinema Oasis, Bonao · 20 de diciembre de 2026')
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


# ---------- 1. Portada
fondo(); pag[0] += 1
i = ImageReader('/home/claude/rep/portada.jpg'); c.saveState(); c.setFillAlpha(1); c.drawImage(i, 0, H - W * 1000 / 1240, W, W * 1000 / 1240); c.restoreState()
c.setFillColor(FONDO); c.setFillAlpha(1); c.rect(0, 0, W, H - W * 1000 / 1240 + 2, 0, 1); c.setFillAlpha(1)
img(EFC, M, H - 90, h=52); img(NPC, M + 122, H - 84, h=40)
c.setFillColor(ACENTO); c.roundRect(M, 330, 205, 24, 12, 0, 1); c.setFillColor(FONDO); c.setFont('B', 10); c.drawString(M + 14, 338, 'REPORTE DE COBERTURA')
c.setFillColor(white); c.setFont('Big', 46); c.drawString(M, 270, 'THE DOOMS DAY'); c.setFont('Big', 22); c.setFillColor(ACENTO); c.drawString(M, 240, 'THE OASIS FIGHT CLUB x PRIMUS GAMING')
texto(M, 205, 'Cinema Oasis, Bonao · Domingo 20 de diciembre de 2026', 'M', 12, white)
texto(M, 186, 'Street Fighter 6 · Super Smash Bros. Ultimate · Marvel Tōkon', 'R', 11)
texto(M, 166, 'Reporte elaborado el mismo día del evento', 'M', 10, ACENTO)
c.setFillColor(TENUE); c.setFont('B', 9); c.drawString(M, 120, 'PREPARADO PARA')
img(PRI, M, 86, w=190)
texto(M, 56, 'Por NPC Latino, medio de esports y videojuegos · @npclatino · npclatino.com', 'R', 9, TENUE)
c.showPage()

# ---------- 2. Resumen
import csv
DAT = list(csv.reader(open('/home/claude/rep/mbs.txt')))
HIS = [r for r in DAT if r[1] == 'Historia']; FEED = [r for r in DAT if r[1] != 'Historia']
sm = lambda L, i: sum(int(r[i] or 0) for r in L)
mil = lambda n: f'{n/1000:.1f}K'.replace('.0K', 'K') if n >= 1000 else str(n)
cabecera('RESUMEN DE LA COBERTURA', 'Instagram de @npclatino el 20 de diciembre · cifras de Meta Business Suite')
y = H - 205
kpis = [(mil(sm(DAT, 6)), 'visualizaciones', 'entre feed, reels e historias'), (mil(sm(DAT, 3)), 'alcance acumulado', 'suma del alcance de cada pieza'),
        (str(sm(DAT, 7)), 'interacciones', f'{sm(DAT, 5)} me gusta · {sm(DAT, 4)} veces compartido'), (str(len(DAT)), 'publicaciones', f'{len(FEED)} en el feed y {len(HIS)} historias'),
        (str(len(FEED)), 'colaboraciones', 'con @primusgamingpi como coautor'), ('3', 'campeones', 'cubiertos en vivo, juego por juego')]
cw, ch = (W - 2 * M - 2 * 14) / 3, 92
for k, (n, l, s_) in enumerate(kpis):
    x = M + (k % 3) * (cw + 14); yy = y - (k // 3) * (ch + 14) - ch
    c.setFillColor(VERDE); c.roundRect(x, yy, cw, ch, 10, 0, 1)
    c.setFillColor(ACENTO); c.setFont('Big', 30); c.drawString(x + 14, yy + 48, n)
    c.setFillColor(white); c.setFont('B', 10.5); c.drawString(x + 14, yy + 30, l)
    c.setFillColor(GRIS); c.setFont('R', 8.5); c.drawString(x + 14, yy + 15, s_)
y -= 2 * ch + 14 + 22
c.setFillColor(ACENTO); c.roundRect(M, y - 50, W - 2 * M, 58, 10, 0, 1)
texto(M + 14, y - 12, 'REPORTE DEL MISMO DÍA DEL EVENTO', 'B', 10, FONDO)
texto(M + 14, y - 27, 'Estas cifras se tomaron la noche del 20 de diciembre, horas después de publicar. Van a seguir subiendo durante', 'M', 9, FONDO)
texto(M + 14, y - 40, 'la semana: todo el contenido del feed queda publicado en @npclatino de forma permanente y no se archivará.', 'M', 9, FONDO)
y -= 82
y = texto(M, y, 'CÓMO ESTUVO PRESENTE PRIMUS', 'B', 12, ACENTO) - 4
puntos = [
    'Historia dedicada «Patrocinador oficial» con la imagen de la marca, y una historia que lleva a los productos «disponibles en @primusgamingpi».',
    'Logo o banner de Primus en todas las piezas diseñadas por NPC: boletines, historias del directo, reels y posts de campeón.',
    f'@primusgamingpi como coautor de los {len(FEED)} posts y reels del feed, que aparecen también en el perfil de Primus. Solo ellos suman {mil(sm(FEED, 6))} visualizaciones.',
    'Logo de Primus con la etiqueta «PATROCINADOR OFICIAL» en las piezas de los campeones (feed e historia).',
    'Crónica del torneo publicada en npclatino.com, con Primus Gaming como patrocinador oficial y enlace a su perfil.',
    'Marca en el nombre oficial del torneo en start.gg, «The Oasis Fight Club x Primus Gaming: The Dooms Day», y en la transmisión de @BlizzStars en YouTube (más de 3 horas en vivo).',
]
for p_ in puntos:
    c.setFillColor(ACENTO); c.circle(M + 4, y + 3.5, 2.6, 0, 1)
    y = texto(M + 16, y, p_, 'R', 10, GRIS, W - 2 * M - 16) - 3
y -= 10
y = texto(M, y, 'ENTREGA EN TIEMPO REAL', 'B', 12, ACENTO) - 4
y = texto(M, y, f'Desde las 10:12 a. m. en Cinema Oasis hasta el cierre: {len(HIS)} historias (boletines de start.gg, momentos del directo y clips del lugar), {sum(1 for r in FEED if r[1]=="Reel")} reels y los posts de campeón minutos después de cada Gran Final.', 'R', 10, GRIS, W - 2 * M)
c.showPage()

# ---------- 3. Resultados
cabecera('LOS CAMPEONES', 'Resultados oficiales de start.gg')
juegos = [('STREET FIGHTER 6', 'Star Platinum', 'Invicto · 3-2 a Bryan-D en la Gran Final', ['Star Platinum', 'Bryan-D', 'Molina', 'Lord Dimos02'], 19, 'oasis-campeon-sf6-feed-v4.jpg'),
          ('SUPER SMASH BROS. ULTIMATE', 'HAPPY', 'Invicto · 3-1 a Zapata en la Gran Final', ['HAPPY', 'Zapata', 'PUNISHER', 'EstebanGamer'], 30, 'oasis-campeon-smash-feed.jpg'),
          ('MARVEL TŌKON', 'Shen-Long', 'Invicto · 2-0 a HAPPY en la Gran Final', ['Shen-Long', 'HAPPY', '3000', 'Star Platinum'], 13, 'oasis-campeon-mtk-feed.jpg')]
y = H - 200; bh = 178
for j, (jg, cam, lin, pod, ins, foto) in enumerate(juegos):
    yy = y - bh; c.setFillColor(VERDE); c.roundRect(M, yy, W - 2 * M, bh - 10, 10, 0, 1)
    iw = (bh - 26) * 1080 / 1350; img(FOT + foto, M + 8, yy + 8, w=iw, h=bh - 26)
    x = M + iw + 26
    c.setFillColor(ACENTO); c.setFont('B', 9); c.drawString(x, yy + bh - 34, jg + f'  ·  {ins} INSCRITOS')
    c.setFillColor(white); c.setFont('Big', 26); c.drawString(x, yy + bh - 64, cam.upper())
    c.setFillColor(GRIS); c.setFont('M', 10.5); c.drawString(x, yy + bh - 84, lin)
    for k, p in enumerate(pod):
        c.setFillColor(ACENTO if k == 0 else TENUE); c.setFont('B', 10); c.drawString(x, yy + bh - 110 - k * 15, f'{k + 1}°')
        c.setFillColor(white if k == 0 else GRIS); c.setFont('SB' if k == 0 else 'R', 10); c.drawString(x + 22, yy + bh - 110 - k * 15, p)
    y = yy
c.showPage()

# ---------- 4. Piezas
cabecera('LAS PIEZAS', 'Una muestra de lo publicado, con la línea gráfica verde del evento')
y = H - 196
c.setFillColor(ACENTO); c.setFont('B', 10); c.drawString(M, y, 'HISTORIAS'); y -= 8
hs = ['oasis-primus-patrocinador-historia.jpg', 'oasis-envivo-historia.jpg', 'oasis-boletin-4.jpg', 'oasis-h-sf6-wf.jpg', 'oasis-campeon-smash-historia.jpg']
hw = (W - 2 * M - 4 * 10) / 5; hh = hw * 1920 / 1080
for k, h in enumerate(hs): img(FOT + h, M + k * (hw + 10), y - hh, w=hw, h=hh)
c.setFillColor(TENUE); c.setFont('R', 8)
for k, t in enumerate(['Patrocinador oficial', 'En vivo', 'Boletín de start.gg', 'Historia del directo', 'Campeón']): c.drawString(M + k * (hw + 10), y - hh - 12, t)
y -= hh + 40
c.setFillColor(ACENTO); c.setFont('B', 10); c.drawString(M, y, 'REELS (con @primusgamingpi como coautor)'); y -= 8
rs = [('reel-mtk-shenlong.jpg', 'Shen-Long · MTK'), ('reel-mtk-larry.jpg', 'Larry Hatsu · MTK'), ('reel-sf6-starplatinum.jpg', 'Star Platinum · SF6'), ('reel-sf6-gf.jpg', 'Gran Final · SF6'), ('reel-smash-gf.jpg', 'Gran Final · Smash')]
for k, (r, t) in enumerate(rs):
    img('/home/claude/rep/' + r, M + k * (hw + 10), y - hh, w=hw, h=hh)
    c.setFillColor(TENUE); c.setFont('R', 8); c.drawString(M + k * (hw + 10), y - hh - 12, t)
c.showPage()

# ---------- 5. Feed
cabecera('FEED Y REELS', 'En colaboración con @primusgamingpi, @efight.clubrd y @blizzstars')
LINK = {'Reel cierre Gran Final Smash': 'instagram.com/reel/DhMCWrfhM7b', 'Campeón Smash: HAPPY': 'instagram.com/p/DhLovMfIDeb', 'Campeón SF6: Star Platinum': 'instagram.com/p/DhLmjFrmrWG',
        'Reel cierre Gran Final SF6': 'instagram.com/reel/DhLmXZ0P9aa', 'Reel Star Platinum 3-0 a Bryan-D': 'instagram.com/reel/DhLf8bphqvq', 'Reel Larry Hatsu': 'instagram.com/reel/DhLa2EWxb2C', 'Reel Shen-Long': 'instagram.com/reel/DhLXgwdHAsJ'}


def tabla(y, encab, filas, xs, der, tam=8.8, alto=22):
    c.setFillColor(VERDE); c.rect(M, y - 8, W - 2 * M, 24, 0, 1); c.setFillColor(ACENTO); c.setFont('B', 8)
    for x, t, d in zip(xs, encab, der): c.drawRightString(x, y, t) if d else c.drawString(x, y, t)
    y -= 24
    for f in filas:
        for k, (x, t, d) in enumerate(zip(xs, f, der)):
            neg = f[0] == 'Total'
            c.setFont('B' if neg else ('R' if k else 'M'), tam); c.setFillColor(white if (neg or d) else GRIS)
            c.drawRightString(x, y, t) if d else c.drawString(x, y, t)
        if f[0] != 'Total': c.setStrokeColor(VERDE); c.setLineWidth(0.6); c.line(M, y - 7, W - M, y - 7)
        y -= alto
    return y


n = lambda v: f'{int(v):,}'.replace(',', '.') if v else '–'
xs = [M + 6, M + 46, W - M - 250, W - M - 190, W - M - 130, W - M - 70, W - M - 6]
der = [0, 0, 1, 1, 1, 1, 1]
filas = [[r[0], r[8], n(r[6]), n(r[3]), n(r[5]), n(r[4]), n(r[7])] for r in sorted(FEED, key=lambda r: [int(x) for x in r[0].split(':')])]
filas.append(['Total', '', n(sm(FEED, 6)), n(sm(FEED, 3)), n(sm(FEED, 5)), n(sm(FEED, 4)), n(sm(FEED, 7))])
y = tabla(H - 205, ['HORA', 'PUBLICACIÓN', 'VISUALIZ.', 'ALCANCE', 'ME GUSTA', 'COMPART.', 'INTERACC.'], filas, xs, der, alto=24)
y -= 16
y = texto(M, y, 'Enlaces', 'B', 10, ACENTO)
for r in sorted(FEED, key=lambda r: [int(x) for x in r[0].split(':')]):
    c.setFillColor(GRIS); c.setFont('R', 8.5); c.drawString(M, y, r[8]); c.setFillColor(ACENTO); c.drawString(M + 190, y, LINK[r[8]]); c.linkURL('https://www.' + LINK[r[8]], (M + 190, y - 3, M + 400, y + 9)); y -= 14
y -= 22
c.setFillColor(VERDE); c.roundRect(M, y - 128, W - 2 * M, 140, 10, 0, 1)
img('/home/claude/npc-motor/fotos/oasis-campeon-smash-feed.jpg', M + 10, y - 118, h=120)
x = M + 10 + 96 + 16
texto(x, y - 8, 'EN LA WEB · NPCLATINO.COM', 'B', 9, ACENTO)
yy = texto(x, y - 26, 'The Dooms Day en Cinema Oasis: Star Platinum, HAPPY y Shen-Long, campeones invictos', 'B', 12, white, W - M - x - 12, 15)
yy = texto(x, yy - 2, 'Crónica con los resultados de los tres juegos, el camino de cada campeón, los reels del torneo y a Primus Gaming como patrocinador oficial, con enlace a @primusgamingpi. Publicada el 20 de diciembre.', 'R', 9, GRIS, W - M - x - 12)
u = 'npclatino.com/uncategorized/2026/the-dooms-day-cinema-oasis-resultados'
c.setFillColor(ACENTO); c.setFont('R', 8.5); c.drawString(x, yy - 4, u); c.linkURL('https://' + u + '/', (x, yy - 8, W - M, yy + 6))
c.showPage()

# ---------- 6. Historias
cabecera('HISTORIAS', f'Las {len(HIS)} historias del día: las diseñadas por NPC y los clips grabados en Cinema Oasis')
xs = [M + 6, M + 46, W - M - 250, W - M - 175, W - M - 100, W - M - 6]; der = [0, 0, 1, 1, 1, 1]
orden = sorted(HIS, key=lambda r: [int(x) for x in r[0].split(':')])
lab = lambda r: (('Clip / foto en el lugar' if r[2] else 'Pieza de NPC') + (' · ' + r[8] if r[8] else ''))[:42]
filas = [[r[0], lab(r), n(r[6]), n(r[3]), n(r[4]), n(r[7])] for r in orden]
filas.append(['Total', '', n(sm(HIS, 6)), n(sm(HIS, 3)), n(sm(HIS, 4)), n(sm(HIS, 7))])
y = tabla(H - 200, ['HORA', 'HISTORIA', 'VISUALIZ.', 'ALCANCE', 'COMPART.', 'INTERACC.'], filas, xs, der, tam=8, alto=15.2)
y -= 10
texto(M, y, 'Cifras de Meta Business Suite la noche del 20 de diciembre, el mismo día del evento; las historias siguen sumando vistas hasta 24 horas después de publicadas. El alcance acumulado suma el de cada pieza, así que una misma cuenta puede contar más de una vez. Una historia sin alcance (–) es una que Instagram aún no había procesado.', 'R', 8.5, TENUE, W - 2 * M)
c.showPage(); c.save(); print('ok')
