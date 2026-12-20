"""Piezas de la cobertura del torneo de Cinema Oasis (Bonao, 20 dic 2026). Logos eFight + NPC + banner Primus."""
import sys
sys.path.insert(0, '/home/claude/rec')
from fondo_reel import textura, NARANJA
from PIL import Image, ImageDraw, ImageFont
P = '/home/claude/npc-motor/plantilla/'
W, H = 1080, 1920
BL = (255, 255, 255); NAVY = (7, 22, 52)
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
    d.text((W / 2, 499), t, font=fe, fill=BL, anchor='mm')
    # punto rojo + EN VIVO
    ft, tam = ajusta(d, 'EN VIVO', 170, W - 260)
    tw = d.textlength('EN VIVO', font=ft); x = (W - tw) / 2 + 50
    d.ellipse((x - 96, 640 - 34, x - 28, 640 + 34), fill=(230, 30, 40))
    d.text((x, 640), 'EN VIVO', font=ft, fill=BL, anchor='lm')
    y = 790
    for linea, col in (('TORNEO DE', NARANJA), ('CIERRE DE AÑO', NARANJA)):
        ft, tam = ajusta(d, linea, 104, W - 140); d.text((W / 2, y), linea, font=ft, fill=col, anchor='mm'); y += int(tam * 1.02)
    y += 30
    d.text((W / 2, y), 'Smash Ultimate  ·  Marvel Tōkon', font=F(B, 44), fill=BL, anchor='mm'); y += 110
    # caja YouTube
    t1 = 'Míralo en YouTube'; t2 = '@BlizzStars'
    d.rounded_rectangle((140, y, W - 140, y + 200), 30, fill=NAVY, outline=NARANJA, width=4)
    d.text((W / 2, y + 62), t1, font=F(M, 40), fill=BL, anchor='mm')
    d.text((W / 2, y + 138), t2, font=F(BIG, 72), fill=NARANJA, anchor='mm')
    primus(im, 1390, 760)
    im.save(salida, quality=92)


if __name__ == '__main__':
    envivo(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/oasis/oasis-envivo-historia.jpg')
