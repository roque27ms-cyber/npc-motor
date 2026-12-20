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




def primus(im, y, w=760):
    """Banner oficial de Primus Gaming (patrocinador de Patria al Mando), centrado."""
    bn = Image.open('/home/claude/logos/primus-banner.jpg').convert('RGB'); h = round(bn.height * w / bn.width)
    bn = bn.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=255)
    x = (im.width - w) // 2; im.paste(bn, (x, y), m)
    ImageDraw.Draw(im).rounded_rectangle((x, y, x + w - 1, y + h - 1), 20, outline=NAR, width=3)
    return y + h
