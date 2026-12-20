"""Piezas de la cobertura del torneo de Cinema Oasis (Bonao, 20 dic 2026). Logos eFight + NPC + banner Primus."""
import sys
import random
from PIL import ImageFilter
# Línea del evento (Doomsday / Doctor Doom): verdes en vez del azul de Patria al Mando.
VERDE = (16, 58, 34); VERDE_CLARO = (46, 120, 66); VERDE_OSCURO = (6, 30, 16); FONDO = (4, 18, 10)
NARANJA = (124, 255, 79)   # acento del evento (verde Doom); se llama igual para no tocar el resto
TXT_ACENTO = (4, 18, 10)   # texto sobre el acento


def textura():
    rnd = random.Random(11)
    im = Image.new('RGB', (1080, 1920), VERDE)
    capa = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for _ in range(1300):
        x, y = rnd.randint(-100, 1080), rnd.randint(-100, 1920)
        largo, ancho = rnd.randint(40, 220), rnd.randint(2, 7)
        dx = largo * rnd.uniform(0.6, 1.0); dy = largo * rnd.uniform(-0.5, 0.5)
        color = VERDE_CLARO + (rnd.randint(40, 110),) if rnd.random() < 0.6 else VERDE_OSCURO + (rnd.randint(60, 140),)
        d.line([(x, y), (x + dx, y + dy)], fill=color, width=ancho)
    capa = capa.filter(ImageFilter.GaussianBlur(0.8)); im.paste(capa, (0, 0), capa)
    im = Image.blend(im, Image.new('RGB', (1080, 1920), FONDO), 0.4)
    d = ImageDraw.Draw(im)
    for i in range(0, 300, 24):
        d.line([(1080 - 300 + i, 1690), (1080 - 300 + i, 1920)], fill=(60, 140, 80), width=1)
        d.line([(780, 1690 + i), (1080, 1690 + i)], fill=(60, 140, 80), width=1)
    d.polygon([(0, 1800), (360, 1825), (760, 1880), (1080, 1930), (0, 1930)], fill=NARANJA)
    return im
from PIL import Image, ImageDraw, ImageFont
P = '/home/claude/npc-motor/plantilla/'
W, H = 1080, 1920
BL = (255, 255, 255); NAVY = (6, 24, 14)
F = lambda n, s: ImageFont.truetype(P + n, s)
BIG, B, M = 'BasementGrotesque-Black.otf', 'Inter-Bold.otf', 'Inter-Medium.otf'


def logos(im, y, cx=W // 2):
    d = ImageDraw.Draw(im)
    E = Image.open('/home/claude/logos/efc-crop.png').convert('RGB'); E = E.crop((4, 4, E.width - 4, E.height - 4))
    ew = 200; E = E.resize((ew, int(E.height * ew / E.width)), Image.LANCZOS); eh = E.height
    m = Image.new('L', (ew, eh)); ImageDraw.Draw(m).rounded_rectangle((0, 0, ew - 1, eh - 1), 18, fill=255)
    s = 112; tot = ew + 24 + s; x = cx - tot // 2
    im.paste(E, (x, y + (s - eh) // 2), m); d.rounded_rectangle((x, y + (s - eh) // 2, x + ew - 1, y + (s - eh) // 2 + eh - 1), 18, outline=NARANJA, width=3)
    lg = Image.open(P + 'logo.png').convert('RGBA'); lg.thumbnail((96, 96)); bx = x + ew + 24
    d.ellipse((bx, y, bx + s, y + s), fill=NAVY, outline=NARANJA, width=3)
    im.paste(lg, (bx + s // 2 - lg.width // 2, y + s // 2 - lg.height // 2), lg)


def primus(im, y, bw=860):
    d = ImageDraw.Draw(im)
    bn = Image.open(P + 'primus-banner.jpg').convert('RGB'); bh = round(bn.height * bw / bn.width)
    bn = bn.resize((bw, bh), Image.LANCZOS)
    mk = Image.new('L', (bw, bh)); ImageDraw.Draw(mk).rounded_rectangle((0, 0, bw - 1, bh - 1), 22, fill=255)
    bx = (W - bw) // 2; im.paste(bn, (bx, y), mk)
    d.rounded_rectangle((bx, y, bx + bw - 1, y + bh - 1), 22, outline=NARANJA, width=3)
    return bh


def ajusta(d, t, tam, ancho):
    while d.textlength(t, font=F(BIG, tam)) > ancho: tam -= 4
    return F(BIG, tam), tam


def envivo(salida):
    im = textura().convert('RGB'); d = ImageDraw.Draw(im)
    logos(im, 290)
    fe = F(B, 30); t = 'CINEMA OASIS  ·  BONAO'; tw = d.textlength(t, font=fe) + 64
    d.rounded_rectangle([(W - tw) / 2, 470, (W + tw) / 2, 528], 29, fill=NARANJA)
    d.text((W / 2, 499), t, font=fe, fill=TXT_ACENTO, anchor='mm')
    # punto rojo + EN VIVO
    ft, tam = ajusta(d, 'EN VIVO', 170, W - 260)
    tw = d.textlength('EN VIVO', font=ft); x = (W - tw) / 2 + 50
    d.ellipse((x - 96, 640 - 34, x - 28, 640 + 34), fill=(230, 30, 40))
    d.text((x, 640), 'EN VIVO', font=ft, fill=BL, anchor='lm')
    y = 790
    for linea, col in (('TORNEO DE', NARANJA), ('CIERRE DE AÑO', NARANJA)):
        ft, tam = ajusta(d, linea, 104, W - 140); d.text((W / 2, y), linea, font=ft, fill=col, anchor='mm'); y += int(tam * 1.02)
    y += 30
    d.text((W / 2, y), 'Smash Ultimate  ·  SF6  ·  Marvel Tōkon', font=F(B, 40), fill=BL, anchor='mm'); y += 110
    # caja YouTube
    t1 = 'Míralo en YouTube'; t2 = '@BlizzStars'
    d.rounded_rectangle((140, y, W - 140, y + 200), 30, fill=NAVY, outline=NARANJA, width=4)
    d.text((W / 2, y + 62), t1, font=F(M, 40), fill=BL, anchor='mm')
    d.text((W / 2, y + 138), t2, font=F(BIG, 72), fill=NARANJA, anchor='mm')
    primus(im, 1390, 760)
    im.save(salida, quality=92)


if __name__ == '__main__':
    envivo(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/oasis/oasis-envivo-historia.jpg')


def boletin(n, hora, bloques, salida, titular=('THE DOOMS DAY', 'ASÍ VA EL TORNEO'), pie='Bracket en vivo: start.gg  ·  The Oasis Fight Club x Primus Gaming'):
    """bloques: [(juego, sub, [(ganador, marcador, perdedor, ronda), ...]), ...]"""
    im = textura().convert('RGB'); d = ImageDraw.Draw(im)
    logos(im, 250)
    fe = F(B, 30); t = f'BOLETÍN #{n}  ·  {hora}'; tw = d.textlength(t, font=fe) + 64
    d.rounded_rectangle([(W - tw) / 2, 392, (W + tw) / 2, 450], 29, fill=NARANJA)
    d.text((W / 2, 421), t, font=fe, fill=TXT_ACENTO, anchor='mm')
    ft, tam = ajusta(d, titular[0], 104, W - 140); d.text((W / 2, 520), titular[0], font=ft, fill=NARANJA, anchor='mm')
    ft, tam2 = ajusta(d, titular[1], 64, W - 140); d.text((W / 2, 520 + tam * 0.9), titular[1], font=ft, fill=BL, anchor='mm')
    y = 660
    for juego, sub, filas in bloques:
        h = 70 + 52 * len(filas)
        d.rounded_rectangle((60, y, W - 60, y + h), 26, fill=NAVY, outline=(46, 120, 66), width=2)
        d.text((92, y + 38), juego, font=F(BIG, 36), fill=NARANJA, anchor='lm')
        d.text((W - 92, y + 38), sub, font=F(B, 24), fill=(170, 210, 180), anchor='rm')
        yy = y + 92
        for g, m, p, r in filas:
            d.text((92, yy), g, font=F(B, 30), fill=BL, anchor='lm')
            x = 92 + d.textlength(g, font=F(B, 30)) + 16
            d.text((x, yy), m, font=F(BIG, 30), fill=NARANJA, anchor='lm'); x += d.textlength(m, font=F(BIG, 30)) + 16
            d.text((x, yy), p, font=F(M, 30), fill=(200, 215, 205), anchor='lm')
            d.text((W - 92, yy), r, font=F(M, 22), fill=(150, 190, 160), anchor='rm')
            yy += 52
        y += h + 22
    d.text((W / 2, y + 8), pie, font=F(M, 24), fill=(200, 225, 205), anchor='mm')
    primus(im, y + 40, 560)
    im.save(salida, quality=92)
    return y


def foto_historia(foto, chip, linea1, linea2, salida, pie='Míralo en vivo · YouTube @BlizzStars'):
    im = textura().convert('RGB'); d = ImageDraw.Draw(im)
    logos(im, 250)
    fe = F(B, 30); tw = d.textlength(chip, font=fe) + 64
    d.rounded_rectangle([(W - tw) / 2, 392, (W + tw) / 2, 450], 29, fill=NARANJA)
    d.text((W / 2, 421), chip, font=fe, fill=TXT_ACENTO, anchor='mm')
    ft, tam = ajusta(d, linea1, 92, W - 120); d.text((W / 2, 530), linea1, font=ft, fill=NARANJA, anchor='mm')
    ft, t2 = ajusta(d, linea2, 64, W - 120); d.text((W / 2, 515 + tam * 0.55 + t2 * 0.6 + 14), linea2, font=ft, fill=BL, anchor='mm')
    f = Image.open(foto).convert('RGB'); fw = W - 80; fh = round(f.height * fw / f.width); f = f.resize((fw, fh), Image.LANCZOS)
    y = 700; m = Image.new('L', (fw, fh)); ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, fh - 1), 24, fill=255)
    im.paste(f, (40, y), m); d.rounded_rectangle((40, y, 40 + fw - 1, y + fh - 1), 24, outline=NARANJA, width=4)
    d.text((W / 2, y + fh + 50), pie, font=F(B, 34), fill=BL, anchor='mm')
    primus(im, y + fh + 110, 560)
    im.save(salida, quality=92)
