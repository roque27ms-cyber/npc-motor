"""Carrusel «Los números de la jornada 1» de Patria al Mando (1080x1350)."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

P = '/home/claude/npc-motor/plantilla/'
LOG = '/home/claude/logos/'
OUT = '/home/claude/npc-motor/fotos/'
W, H = 1080, 1350
NAVY = (7, 22, 52); NAR = (255, 106, 19); BL = (255, 255, 255); GRIS = (190, 200, 220)
AZUL = (6, 76, 156); AZUL_CLARO = (52, 112, 196); AZUL_OSCURO = (8, 52, 110)
TOTAL = 7


def F(n, s):
    return ImageFont.truetype(P + n, s)


BIG = 'BasementGrotesque-Black.otf'; B = 'Inter-Bold.otf'; M = 'Inter-Medium.otf'


def textura(semilla=7, oscuro=0.45):
    rnd = random.Random(semilla)
    im = Image.new('RGB', (W, H), AZUL)
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for _ in range(1300):
        x, y = rnd.randint(-100, W), rnd.randint(-100, H)
        largo, ancho = rnd.randint(40, 220), rnd.randint(2, 7)
        dx = largo * rnd.uniform(0.6, 1.0); dy = largo * rnd.uniform(-0.5, 0.5)
        color = AZUL_CLARO + (rnd.randint(40, 120),) if rnd.random() < 0.6 else AZUL_OSCURO + (rnd.randint(60, 140),)
        d.line([(x, y), (x + dx, y + dy)], fill=color, width=ancho)
    capa = capa.filter(ImageFilter.GaussianBlur(0.8)); im.paste(capa, (0, 0), capa)
    return Image.blend(im, Image.new('RGB', (W, H), NAVY), oscuro)


def badge(im):
    d = ImageDraw.Draw(im)
    lg = Image.open(P + 'logo.png').convert('RGBA'); lg.thumbnail((92, 92))
    bx, by = W - 150, 60
    d.ellipse((bx, by, bx + 110, by + 110), fill=NAVY, outline=NAR, width=3)
    im.paste(lg, (bx + 55 - lg.width // 2, by + 55 - lg.height // 2), lg)


def efc(im):
    """Logo de eFight Club RD (organizador), sacado de la transmisión, junto al de NPC."""
    L = Image.open('/home/claude/logos/efc-raw.png').convert('RGB')
    w, h = 200, 110
    L = L.resize((w, int(L.height * w / L.width)), Image.LANCZOS)
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=255)
    caja = Image.new('RGB', (w, h), (20, 8, 10)); caja.paste(L, (0, (h - L.height) // 2))
    x, y = W - 150 - 20 - w, 60
    im.paste(caja, (x, y), m)
    ImageDraw.Draw(im).rounded_rectangle((x, y, x + w - 1, y + h - 1), 18, outline=NAR, width=3)


def marco(im, n, etiqueta='PATRIA AL MANDO  ·  JORNADA 1'):
    d = ImageDraw.Draw(im)
    d.text((70, 92), etiqueta, font=F(B, 26), fill=NAR)
    badge(im); efc(im)
    d.line([(70, H - 120), (W - 70, H - 120)], fill=(60, 80, 120), width=2)
    d.text((70, H - 95), 'NPC LATINO  |  LOS NÚMEROS DE LA JORNADA', font=F(B, 22), fill=GRIS)
    t = f'{n}/{TOTAL}'
    d.text((W - 70 - F(B, 22).getlength(t), H - 95), t, font=F(B, 22), fill=GRIS)


def titulo(d, lineas, y, s=104, color=BL):
    for l in lineas:
        tam = s
        while F(BIG, tam).getlength(l) > W - 140: tam -= 4
        d.text((70, y), l, font=F(BIG, tam), fill=color); y += int(tam * 1.0)
    return y


def logo(eq, s):
    L = Image.open(LOG + eq + '.png').convert('RGB').resize((s, s), Image.LANCZOS)
    m = Image.new('L', (s, s)); ImageDraw.Draw(m).ellipse((2, 2, s - 2, s - 2), fill=255)
    return L, m


def fila(im, y, eq, nombre, dato, sub=None, s=84, resalta=False):
    d = ImageDraw.Draw(im)
    if resalta:
        d.rounded_rectangle((60, y - 12, W - 60, y + s + 12), 18, fill=(20, 44, 92))
    L, m = logo(eq, s); im.paste(L, (78, y), m)
    d.ellipse((78, y, 78 + s, y + s), outline=NAR if resalta else (90, 110, 150), width=3)
    x = 78 + s + 28
    d.text((x, y + (2 if sub else 18)), nombre, font=F(B, 40), fill=BL)
    if sub:
        d.text((x, y + 50), sub, font=F(M, 26), fill=GRIS)
    fd = F(BIG, 54)
    d.text((W - 80 - fd.getlength(dato), y + s // 2 - 30), dato, font=fd, fill=NAR)


# ---------- 1. Portada: MVP ----------
def s1():
    fr = Image.open('/mnt/user-data/uploads/Downloads/npc-f-sane2.png').convert('RGB')
    # Akuma en pose de victoria, al centro del cuadro
    c = fr.crop((528, 60, 1392, 1080)).resize((W, int(W * 1020 / 864)), Image.LANCZOS)
    im = Image.new('RGB', (W, H), NAVY); im.paste(c, (0, 0))
    # degradado inferior a navy
    g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H):
        gd.line([(0, y), (W, y)], fill=int(max(0, min(255, (y - 520) * 0.55))))
    im = Image.composite(Image.new('RGB', (W, H), NAVY), im, g)
    top = Image.new('L', (W, H)); td = ImageDraw.Draw(top)
    for y in range(260):
        td.line([(0, y), (W, y)], fill=int(170 * (1 - y / 260)))
    im = Image.composite(Image.new('RGB', (W, H), NAVY), im, top)
    d = ImageDraw.Draw(im)
    # foto oficial (pantalla de alineación de la transmisión)
    o = Image.open('/mnt/user-data/uploads/Downloads/npc-f-orden.png').convert('RGB')
    hs = ImageEnhance.Sharpness(o.crop((160, 513, 300, 653)).resize((250, 250), Image.LANCZOS)).enhance(1.4)
    m = Image.new('L', (250, 250)); ImageDraw.Draw(m).ellipse((0, 0, 250, 250), fill=255)
    hx, hy = 70, 660
    d.ellipse((hx - 8, hy - 8, hx + 258, hy + 258), fill=NAR)
    im.paste(hs, (hx, hy), m)
    L, lm = logo('cross-academy', 96); im.paste(L, (hx + 178, hy + 172), lm)
    d.ellipse((hx + 178, hy + 172, hx + 274, hy + 268), outline=NAR, width=4)
    d.rounded_rectangle((70, 930, 70 + F(B, 30).getlength('MVP DE LA JORNADA 1') + 44, 982), 10, fill=NAR)
    d.text((92, 937), 'MVP DE LA JORNADA 1', font=F(B, 30), fill=BL)
    y = titulo(d, ['SANEFOX'], 1000, s=150)
    d.text((72, y + 8), 'Los números de la primera noche de Patria al Mando', font=F(M, 32), fill=BL)
    d.text((72, y + 52), 'Desliza →', font=F(B, 30), fill=NAR)
    d.text((70, 92), 'PATRIA AL MANDO  ·  LIGA DE SF6', font=F(B, 26), fill=NAR)
    badge(im); efc(im)
    im.save(OUT + 'patria-datos-j1-1.jpg', quality=92)


# ---------- 2. MVP en detalle ----------
def s2():
    im = textura(11); d = ImageDraw.Draw(im); marco(im, 2)
    y = titulo(d, ['EL MVP:', 'SANEFOX'], 170)
    d.text((72, y + 10), 'Cross Academy · el único jugador con dos victorias', font=F(M, 32), fill=GRIS)
    datos = [('2-0', 'encuentros ganados'), ('4-1', 'en partidas'), ('30', 'puntos para su equipo'),
             ('2', 'personajes: C. Viper y Akuma')]
    yy = y + 110
    for i, (n, t) in enumerate(datos):
        x = 70 if i % 2 == 0 else 560
        if i % 2 == 0 and i: yy += 290
        d.rounded_rectangle((x, yy, x + 450, yy + 260), 22, fill=(14, 34, 76), outline=(50, 80, 140), width=2)
        d.text((x + 34, yy + 26), n, font=F(BIG, 120), fill=NAR)
        # texto envuelto
        palabras = t.split(); lin = ''; ly = yy + 168
        for p in palabras:
            prueba = (lin + ' ' + p).strip()
            if F(M, 28).getlength(prueba) > 390:
                d.text((x + 36, ly), lin, font=F(M, 28), fill=BL); ly += 36; lin = p
            else:
                lin = prueba
        d.text((x + 36, ly), lin, font=F(M, 28), fill=BL)
    d.text((72, yy + 300), 'Venció a HorakyRD con C. Viper (2-0) y a Klauis2915 con Akuma (2-1).',
           font=F(M, 28), fill=GRIS)
    im.save(OUT + 'patria-datos-j1-2.jpg', quality=92)


# ---------- 3. Ranking de puntos ----------
def s3():
    im = textura(23); d = ImageDraw.Draw(im); marco(im, 3)
    y = titulo(d, ['RANKING DE', 'PUNTOS'], 170)
    d.text((72, y + 6), 'Puntos que cada jugador le dio a su equipo', font=F(M, 30), fill=GRIS)
    filas = [('cross-academy', 'SaneFox', '30', '2 victorias', True),
             ('mentality-og', 'Lilo', '30', 'ganó el duelo de 30', False),
             ('perfect-dark', 'Neshhero', '30', 'ganó el duelo de 30', False),
             ('cross-academy', 'Crossover RD', '30', 'ganó el duelo de 30', False),
             ('mentality-og', 'Luiman20', '15', None, False),
             ('salary-man', 'Lord Dimos', '15', None, False),
             ('perfect-dark', 'Droker', '15', None, False),
             ('cross-academy', 'La Grasa', '15', None, False)]
    yy = y + 70
    for eq, n, p, sub, r in filas:
        fila(im, yy, eq, n, p, sub, s=70, resalta=r); yy += 88
    d.text((72, yy + 6), '8 de los 14 jugadores que jugaron sumaron puntos.', font=F(M, 28), fill=GRIS)
    im.save(OUT + 'patria-datos-j1-3.jpg', quality=92)


# ---------- 4. Remontadas ----------
def s4():
    im = textura(31); d = ImageDraw.Draw(im); marco(im, 4)
    y = titulo(d, ['4 REMONTADAS'], 195)
    d.text((72, y + 4), '4 de los 9 encuentros los ganó quien perdió la primera partida', font=F(M, 29), fill=GRIS)
    bloques = [('mentality-og', 'Luiman20', '2-1', 'Edgon ganó la primera. Luiman20 ganó las dos siguientes y los primeros 15 puntos de la liga.'),
               ('mentality-og', 'Lilo', '3-2', 'Crossover RD iba 1-0 y 2-1. Lilo ganó las dos últimas: el único encuentro que llegó a la quinta.'),
               ('perfect-dark', 'Droker', '2-1', 'Sovy ganó la primera. Droker ganó las dos siguientes y sumó 15 puntos.'),
               ('perfect-dark', 'Neshhero', '3-1', 'Klauis2915 ganó la primera. Neshhero ganó tres seguidas y 30 puntos.')]
    yy = y + 62
    for eq, n, mar, txt in bloques:
        d.rounded_rectangle((60, yy, W - 60, yy + 192), 22, fill=(14, 34, 76), outline=(50, 80, 140), width=2)
        L, m = logo(eq, 80); im.paste(L, (88, yy + 24), m)
        d.text((190, yy + 32), n, font=F(BIG, 54), fill=BL)
        fd = F(BIG, 62); d.text((W - 96 - fd.getlength(mar), yy + 26), mar, font=fd, fill=NAR)
        palabras = txt.split(); lin = ''; ly = yy + 116
        for p in palabras:
            prueba = (lin + ' ' + p).strip()
            if F(M, 27).getlength(prueba) > W - 190:
                d.text((90, ly), lin, font=F(M, 27), fill=BL); ly += 35; lin = p
            else:
                lin = prueba
        d.text((90, ly), lin, font=F(M, 27), fill=BL)
        yy += 208
    im.save(OUT + 'patria-datos-j1-4.jpg', quality=92)


# ---------- 5. Personajes ----------
def s5():
    im = textura(43); d = ImageDraw.Draw(im); marco(im, 5)
    y = titulo(d, ['14 PERSONAJES', 'EN 9 ENCUENTROS'], 170, s=96)
    d.rounded_rectangle((60, y + 40, W - 60, y + 330), 22, fill=(14, 34, 76), outline=NAR, width=3)
    d.text((95, y + 66), 'EL MÁS USADO', font=F(B, 26), fill=NAR)
    d.text((95, y + 100), 'C. VIPER', font=F(BIG, 96), fill=BL)
    d.text((95, y + 215), 'Dos veces, dos victorias: SaneFox y Crossover RD.', font=F(M, 30), fill=BL)
    d.text((95, y + 258), 'Invicta en la jornada: 2-0.', font=F(M, 30), fill=GRIS)
    yy = y + 400
    lista = [('Ganaron', 'Alex, Akuma, Dee Jay, Dhalsim, Jamie'), ('1-1', 'Ingrid y Sagat'),
             ('Perdieron', 'Blanka, Kimberly, Lily, Luke, Rashid'), ('0-2', 'JP, las dos veces con Klauis2915')]
    for t, v in lista:
        d.text((70, yy), t, font=F(B, 36), fill=NAR)
        d.text((300, yy), v, font=F(M, 36), fill=BL)
        yy += 95
    im.save(OUT + 'patria-datos-j1-5.jpg', quality=92)


# ---------- 6. Capitanes ----------
def s6():
    im = textura(57); d = ImageDraw.Draw(im); marco(im, 6)
    y = titulo(d, ['LA NOCHE DE', 'LOS CAPITANES'], 170, s=96)
    d.text((72, y + 6), 'Entre los cuatro: 2 victorias y 4 derrotas', font=F(M, 30), fill=GRIS)
    yy = y + 90
    for eq, n, rec, sub, r in [('mentality-og', 'Luiman20', '1-0', 'Abrió la liga: los primeros 15 puntos', True),
                                ('cross-academy', 'Crossover RD', '1-1', 'Perdió con Lilo, venció a Lord Dimos', False),
                                ('perfect-dark', 'Oscuridad', '0-1', 'Cayó 2-0 ante Lord Dimos', False),
                                ('salary-man', 'Klauis2915', '0-2', 'Ante Neshhero y SaneFox', False)]:
        fila(im, yy, eq, n, rec, sub, s=110, resalta=r); yy += 175
    im.save(OUT + 'patria-datos-j1-6.jpg', quality=92)


# ---------- 7. La noche en números + tabla ----------
def s7():
    im = textura(71); d = ImageDraw.Draw(im); marco(im, 7)
    y = titulo(d, ['LA NOCHE', 'EN NÚMEROS'], 170)
    nums = [('3', 'series'), ('9', 'encuentros'), ('28', 'partidas'), ('1', 'barrida: 60-0')]
    x = 70
    for n, t in nums:
        d.text((x, y + 40), n, font=F(BIG, 110), fill=NAR)
        d.text((x, y + 165), t, font=F(M, 26), fill=BL)
        x += 240
    yy = y + 250
    d.text((70, yy), 'TABLA', font=F(B, 28), fill=NAR); yy += 50
    for i, (eq, n, p) in enumerate([('cross-academy', 'Cross Academy', '75'), ('mentality-og', 'Mentality OG', '45'),
                                    ('perfect-dark', 'Perfect Dark', '45'), ('salary-man', 'Salary Man', '15')]):
        fila(im, yy, eq, n, p, None, s=70, resalta=(i == 0)); yy += 92
    d.text((72, yy + 10), 'Perfiles y números de cada jugador en npclatino.com', font=F(B, 30), fill=BL)
    im.save(OUT + 'patria-datos-j1-7.jpg', quality=92)


for f in (s1, s2, s3, s4, s5, s6, s7):
    f()
print('ok')
