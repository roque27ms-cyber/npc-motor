import sys
sys.path.insert(0, '/home/claude/rec')
import estilo
from estilo import *
from PIL import Image, ImageDraw, ImageEnhance
estilo.TOTAL = 5
ET = 'PATRIA AL MANDO  ·  JORNADA 3'
CAJA = (14, 34, 76); BORDE = (50, 80, 140)


def envolver(d, txt, x, y, ancho, fuente, color, salto):
    lin = ''
    for p in txt.split():
        prueba = (lin + ' ' + p).strip()
        if fuente.getlength(prueba) > ancho:
            d.text((x, y), lin, font=fuente, fill=color); y += salto; lin = p
        else:
            lin = prueba
    d.text((x, y), lin, font=fuente, fill=color)
    return y + salto


# ---------- 1. Portada: MVP Luiman20 ----------
def s1(foto):
    fr = Image.open(foto).convert('RGB')
    w0, h0 = fr.size
    cw = int(h0 * 864 / 1020); x0 = (w0 - cw) // 2
    c = fr.crop((x0, 0, x0 + cw, h0)).resize((W, int(W * h0 / cw)), Image.LANCZOS)
    im = Image.new('RGB', (W, H), NAVY); im.paste(c, (0, 0))
    g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H):
        gd.line([(0, y), (W, y)], fill=int(max(0, min(255, (y - 560) * 0.6))))
    im = Image.composite(Image.new('RGB', (W, H), NAVY), im, g)
    top = Image.new('L', (W, H)); td = ImageDraw.Draw(top)
    for y in range(260):
        td.line([(0, y), (W, y)], fill=int(170 * (1 - y / 260)))
    im = Image.composite(Image.new('RGB', (W, H), NAVY), im, top)
    d = ImageDraw.Draw(im)
    L, lm = logo('salary-man', 110); im.paste(L, (70, 800), lm)
    d.rounded_rectangle((70, 935, 70 + F(B, 30).getlength('MVP DE LA JORNADA 3') + 44, 987), 10, fill=NAR)
    d.text((92, 942), 'MVP DE LA JORNADA 3', font=F(B, 30), fill=BL)
    y = titulo(d, ['LORD DIMOS'], 1005, s=130)
    d.text((72, y + 8), 'Los números de la tercera noche de Patria al Mando', font=F(M, 32), fill=BL)
    d.text((72, y + 52), 'Desliza →', font=F(B, 30), fill=NAR)
    d.text((70, 92), 'PATRIA AL MANDO  ·  LIGA DE SF6', font=F(B, 26), fill=NAR)
    badge(im); efc(im)
    im.save(OUT + 'patria-datos-j3-1.jpg', quality=92)


# ---------- 2. Ranking de puntos ----------
def s2():
    im = textura(13); d = ImageDraw.Draw(im); marco(im, 2, ET)
    y = titulo(d, ['RANKING DE', 'PUNTOS'], 170)
    d.text((72, y + 6), 'Puntos que cada jugador le dio a su equipo', font=F(M, 30), fill=GRIS)
    filas = [('salary-man', 'Lord Dimos', '60', 'ganó los dos duelos de 30 · MVP', True),
             ('salary-man', 'Klauis2915', '30', '2 victorias', False),
             ('mentality-og', 'Lilo', '30', 'ganó un duelo de 30', False),
             ('mentality-og', 'Luiman20', '15', None, False),
             ('mentality-og', 'HorakyRD', '15', None, False),
             ('salary-man', 'Sigalrd', '15', None, False),
             ('perfect-dark', 'Oscuridad', '15', None, False)]
    yy = y + 70
    for eq, n, p, sub, r in filas:
        fila(im, yy, eq, n, p, sub, s=70, resalta=r); yy += 92
    d.text((72, yy + 6), 'Salary Men sumó 105 de los 180 puntos de la noche.', font=F(M, 28), fill=GRIS)
    im.save(OUT + 'patria-datos-j3-2.jpg', quality=92)


# ---------- 3. Personajes ----------
def s3():
    im = textura(29); d = ImageDraw.Draw(im); marco(im, 3, ET)
    y = titulo(d, ['INGRID Y JP:', 'INVICTOS'], 170, s=96)
    d.rounded_rectangle((60, y + 30, W - 60, y + 250), 22, fill=CAJA, outline=NAR, width=3)
    d.text((95, y + 56), 'LOS PERSONAJES DE LA NOCHE', font=F(B, 26), fill=NAR)
    envolver(d, 'Lord Dimos ganó sus dos duelos de 30 con Ingrid y Klauis2915 sus dos encuentros con JP. Los dos juegan para Salary Men.',
             95, y + 100, W - 230, F(M, 32), BL, 44)
    yy = y + 310
    d.text((70, yy), '12 PERSONAJES EN 9 ENCUENTROS', font=F(B, 30), fill=BL); yy += 70
    lista = [('2-0', 'Ingrid (Lord Dimos) y JP (Klauis2915)'), ('1-0', 'Dhalsim, Alex y Kimberly'),
             ('1-1', 'Sagat y Blanka'), ('0-2', 'Dee Jay y C. Viper'), ('0-1', 'Rashid, Jamie y Cammy')]
    for t, v in lista:
        d.text((70, yy), t, font=F(BIG, 44), fill=NAR)
        d.text((230, yy + 6), v, font=F(M, 34), fill=BL)
        yy += 88
    im.save(OUT + 'patria-datos-j3-3.jpg', quality=92)


# ---------- 4. Barridas y capitanes ----------
def s4():
    im = textura(37); d = ImageDraw.Draw(im); marco(im, 4, ET)
    y = titulo(d, ['DOS BARRIDAS', 'Y CAPITANES'], 178, s=84)
    yy = y + 24
    for eq, n, mar, txt in [('mentality-og', 'Mentality OG', '60-0', 'Ante Cross Academy. Es su segunda barrida seguida: en la jornada 2 le ganó 60-0 a Salary Men.'),
                            ('salary-man', 'Salary Men', '60-0', 'También ante Cross Academy, para cerrar la noche. Antes le ganó 45-15 a Perfect Dark.')]:
        d.rounded_rectangle((60, yy, W - 60, yy + 192), 22, fill=CAJA, outline=BORDE, width=2)
        L, m = logo(eq, 80); im.paste(L, (88, yy + 24), m)
        d.text((190, yy + 32), n, font=F(BIG, 50), fill=BL)
        fd = F(BIG, 62); d.text((W - 96 - fd.getlength(mar), yy + 26), mar, font=fd, fill=NAR)
        envolver(d, txt, 90, yy + 116, W - 190, F(M, 27), BL, 35)
        yy += 204
    d.text((70, yy + 6), 'LOS CAPITANES', font=F(B, 30), fill=NAR); yy += 56
    for eq, n, rec, sub, r in [('salary-man', 'Klauis2915', '2-0', None, True),
                                ('mentality-og', 'Luiman20', '1-0', '4-0 en la temporada', False),
                                ('perfect-dark', 'Oscuridad', '1-0', None, False),
                                ('cross-academy', 'Crossover RD', '0-2', None, False)]:
        fila(im, yy, eq, n, rec, sub, s=66, resalta=r); yy += 84
    im.save(OUT + 'patria-datos-j3-4.jpg', quality=92)


# ---------- 5. Tabla ----------
def s5():
    im = textura(73); d = ImageDraw.Draw(im); marco(im, 5, ET)
    y = titulo(d, ['TRIPLE EMPATE', 'EN 120'], 170, s=92)
    yy = y + 40
    d.text((70, yy), 'TABLA TRAS LA JORNADA 3', font=F(B, 28), fill=NAR); yy += 50
    for i, (eq, n, p, sub) in enumerate([('mentality-og', 'Mentality OG', '195', '+60 en la jornada'),
                                         ('perfect-dark', 'Perfect Dark', '120', '+15'),
                                         ('salary-man', 'Salary Men', '120', '+105'),
                                         ('cross-academy', 'Cross Academy', '120', '+0')]):
        fila(im, yy, eq, n, p, sub, s=70, resalta=(i == 0)); yy += 92
    d.text((72, yy + 10), 'Jornada 4: 23 de enero de 2027', font=F(B, 30), fill=BL)
    d.text((72, yy + 56), 'Tabla y perfiles en npclatino.com', font=F(M, 28), fill=GRIS)
    primus(im, yy + 104, 680)
    im.save(OUT + 'patria-datos-j3-5.jpg', quality=92)


if __name__ == '__main__':
    s1(sys.argv[1]); s2(); s3(); s4(); s5(); print('ok')
