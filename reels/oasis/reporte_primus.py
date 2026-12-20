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
i = ImageReader('/home/claude/rep/portada.jpg'); c.saveState(); c.setFillAlpha(0.45); c.drawImage(i, 0, H - W * 625 / 1080, W, W * 625 / 1080); c.restoreState()
c.setFillColor(FONDO); c.setFillAlpha(1); c.rect(0, 0, W, H - W * 625 / 1080 + 2, 0, 1); c.setFillAlpha(1)
img(EFC, M, H - 90, h=52); img(NPC, M + 122, H - 84, h=40)
c.setFillColor(ACENTO); c.roundRect(M, 330, 205, 24, 12, 0, 1); c.setFillColor(FONDO); c.setFont('B', 10); c.drawString(M + 14, 338, 'REPORTE DE COBERTURA')
c.setFillColor(white); c.setFont('Big', 46); c.drawString(M, 270, 'THE DOOMS DAY'); c.setFont('Big', 22); c.setFillColor(ACENTO); c.drawString(M, 240, 'THE OASIS FIGHT CLUB x PRIMUS GAMING')
texto(M, 205, 'Cinema Oasis, Bonao · Domingo 20 de diciembre de 2026', 'M', 12, white)
texto(M, 186, 'Street Fighter 6 · Super Smash Bros. Ultimate · Marvel Tōkon', 'R', 11)
c.setFillColor(TENUE); c.setFont('B', 9); c.drawString(M, 120, 'PREPARADO PARA')
img(PRI, M, 86, w=190)
texto(M, 56, 'Por NPC Latino, medio de esports y videojuegos · @npclatino · npclatino.com', 'R', 9, TENUE)
c.showPage()

# ---------- 2. Resumen
cabecera('RESUMEN DE LA COBERTURA', 'Lo que NPC Latino publicó en Instagram (@npclatino) durante el torneo')
y = H - 205
kpis = [('25', 'piezas publicadas', '8 en el feed y 17 historias'), ('100%', 'con la marca Primus', 'logo o banner en cada pieza'),
        ('8', 'colaboraciones', 'con @primusgamingpi como coautor'), ('3', 'campeones', 'cubiertos en vivo, juego por juego'),
        ('50', 'jugadores', 'inscritos en start.gg'), ('11.4K', 'seguidores', 'de @npclatino')]
cw, ch = (W - 2 * M - 2 * 14) / 3, 92
for k, (n, l, s) in enumerate(kpis):
    x = M + (k % 3) * (cw + 14); yy = y - (k // 3) * (ch + 14) - ch
    c.setFillColor(VERDE); c.roundRect(x, yy, cw, ch, 10, 0, 1)
    c.setFillColor(ACENTO); c.setFont('Big', 30); c.drawString(x + 14, yy + 48, n)
    c.setFillColor(white); c.setFont('B', 10.5); c.drawString(x + 14, yy + 30, l)
    c.setFillColor(GRIS); c.setFont('R', 8.5); c.drawString(x + 14, yy + 15, s)
y -= 2 * ch + 14 + 40
y = texto(M, y, 'CÓMO ESTUVO PRESENTE PRIMUS', 'B', 12, ACENTO) - 4
puntos = [
    'Historia dedicada «Patrocinador oficial» con la imagen de la marca, publicada al inicio de la jornada.',
    'Logo o banner de Primus en las 25 piezas: boletines, historias del directo, reels y posts de campeón.',
    '@primusgamingpi como coautor de los 8 posts del feed y reels, que aparecen también en el perfil de Primus.',
    'Logo de Primus con la etiqueta «PATROCINADOR OFICIAL» en las piezas de los tres campeones (feed e historia).',
    'Marca en el nombre oficial del torneo en start.gg, «The Oasis Fight Club x Primus Gaming: The Dooms Day», y en la transmisión de @BlizzStars en YouTube (más de 3 horas en vivo).',
]
for p in puntos:
    c.setFillColor(ACENTO); c.circle(M + 4, y + 3.5, 2.6, 0, 1)
    y = texto(M + 16, y, p, 'R', 10.5, GRIS, W - 2 * M - 16) - 6
y -= 10
y = texto(M, y, 'ENTREGA EN TIEMPO REAL', 'B', 12, ACENTO) - 4
y = texto(M, y, 'La cobertura se hizo durante el evento, sin esperar al cierre: 7 boletines con resultados de start.gg, historias de las llaves más importantes, 5 reels con los momentos decisivos del directo y los posts de campeón de cada juego minutos después de cada Gran Final.', 'R', 10.5, GRIS, W - 2 * M)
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

# ---------- 5. Detalle
cabecera('DETALLE DE PUBLICACIONES', 'Feed y reels de @npclatino, en colaboración con @primusgamingpi, @efight.clubrd y @blizzstars')
rows = [('12:28', 'Reel', 'Shen-Long a la Winners Final · Marvel Tōkon', 'instagram.com/reel/DhLXgwdHAsJ', '7', '1'),
        ('13:15', 'Reel', 'Larry Hatsu gana el decisivo · Marvel Tōkon', 'instagram.com/reel/DhLa2EWxb2C', '13', '2'),
        ('14:00', 'Reel', 'Star Platinum 3-0 a Bryan-D · SF6', 'instagram.com/reel/DhLf8bphqvq', '24', '0'),
        ('14:50', 'Reel', 'Cierre de la Gran Final · SF6', 'instagram.com/reel/DhLmXZ0P9aa', '25', '1'),
        ('14:56', 'Post', 'Campeón SF6: Star Platinum', 'instagram.com/p/DhLmjFrmrWG', '26', '1'),
        ('15:16', 'Post', 'Campeón Smash: HAPPY', 'instagram.com/p/DhLovMfIDeb', '43', '1'),
        ('16:08', 'Post', 'Campeón Marvel Tōkon: Shen-Long', 'instagram.com/p/DhLuyRVnEQ9', '–', '–'),
        ('18:52', 'Reel', 'Cierre de la Gran Final · Smash', 'instagram.com/reel/DhMCWrfhM7b', '2', '0')]
cols = [M, M + 40, M + 76, M + 268, W - M - 98, W - M - 38]
y = H - 205
c.setFillColor(VERDE); c.rect(M, y - 8, W - 2 * M, 24, 0, 1)
c.setFillColor(ACENTO); c.setFont('B', 8.5)
for x, t in zip(cols, ['HORA', 'TIPO', 'CONTENIDO', 'ENLACE', 'ME GUSTA', 'COMENT.']):
    c.drawRightString({'ME GUSTA': W - M - 62, 'COMENT.': W - M - 8}[t], y, t) if t in ('ME GUSTA', 'COMENT.') else c.drawString(x + 6, y, t)
y -= 26
for r in rows:
    c.setFont('R', 8.8); c.setFillColor(GRIS)
    c.drawString(cols[0] + 6, y, r[0]); c.drawString(cols[1] + 6, y, r[1]); c.setFillColor(white); c.drawString(cols[2] + 6, y, r[2])
    c.setFillColor(ACENTO); c.setFont('R', 8); c.drawString(cols[3] + 6, y, r[3]); c.setFont('R', 8.8); c.linkURL('https://www.' + r[3], (cols[3], y - 3, cols[4] - 20, y + 10))
    c.setFillColor(white); c.drawRightString(W - M - 62, y, r[4]); c.drawRightString(W - M - 8, y, r[5])
    c.setStrokeColor(VERDE); c.setLineWidth(0.6); c.line(M, y - 8, W - M, y - 8); y -= 24
c.setFillColor(white); c.setFont('B', 9); c.drawString(cols[2] + 6, y, 'Total'); c.drawRightString(W - M - 62, y, '140'); c.drawRightString(W - M - 8, y, '6')
y -= 34
y = texto(M, y, 'Historias (17): en vivo, 7 boletines, patrocinador oficial, 4 historias del directo y las piezas de campeón de los tres juegos. Todas llevan el logo o el banner de Primus.', 'R', 10, GRIS, W - 2 * M) - 8
y = texto(M, y, 'Sobre las cifras', 'B', 10, ACENTO)
y = texto(M, y, 'Me gusta y comentarios tomados de la API de Instagram la noche del 20 de diciembre, a pocas horas de publicado. Las publicaciones en colaboración suman también la interacción que reciben desde los perfiles de los coautores. El alcance y las reproducciones se completan cuando las herramientas de analítica terminan de procesar el día.', 'R', 9.5, GRIS, W - 2 * M)
c.showPage(); c.save(); print('ok')
