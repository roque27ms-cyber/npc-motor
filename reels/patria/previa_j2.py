"""Previa de la jornada 2 de Patria al Mando (19 dic 2026): post 1080x1350 e historia 1080x1920."""
import sys
sys.path.insert(0, '/home/claude/rec')
from PIL import Image, ImageDraw
import estilo as C

NOMBRE = {'cross-academy': 'CROSS ACADEMY', 'mentality-og': 'MENTALITY OG',
          'perfect-dark': 'PERFECT DARK', 'salary-man': 'SALARY MEN'}
SERIES = [('mentality-og', 'perfect-dark'), ('cross-academy', 'perfect-dark'), ('mentality-og', 'salary-man')]
TABLA = [('cross-academy', 75, '1-1'), ('mentality-og', 45, '1-0'), ('perfect-dark', 45, '1-0'), ('salary-man', 15, '0-2')]


def tarjeta(im, y, a, b, n, alto=150, W=1080):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, y, W - 60, y + alto), 22, fill=(14, 34, 74), outline=(52, 82, 140), width=2)
    s = alto - 40
    for eq, x in ((a, 90), (b, W - 90 - s)):
        L, m = C.logo(eq, s); im.paste(L, (x, y + 20), m)
    fn = C.F(C.B, 34)
    for eq, x0, x1, al in ((a, 90 + s + 22, W // 2 - 50, 'l'), (b, W // 2 + 50, W - 90 - s - 22, 'r')):
        t = NOMBRE[eq]; f = fn
        while f.getlength(t) > x1 - x0:
            f = C.F(C.B, f.size - 2)
        tx = x0 if al == 'l' else x1 - f.getlength(t)
        d.text((tx, y + alto // 2 - f.size // 2 - 4), t, font=f, fill=C.BL)
    fv = C.F(C.BIG, 46)
    d.text((W // 2 - fv.getlength('VS') / 2, y + alto // 2 - 28), 'VS', font=fv, fill=C.NAR)
    pass


def tabla(im, y, W=1080, fila_alto=66):
    d = ImageDraw.Draw(im)
    d.text((70, y), 'ASÍ LLEGAN', font=C.F(C.B, 30), fill=C.NAR)
    d.text((W - 70 - C.F(C.B, 22).getlength('PTS   SERIES'), y + 6), 'PTS   SERIES', font=C.F(C.B, 22), fill=C.GRIS)
    y += 50
    for i, (eq, pts, ser) in enumerate(TABLA, 1):
        s = fila_alto - 12
        d.text((72, y + 10), str(i), font=C.F(C.BIG, 34), fill=C.NAR)
        L, m = C.logo(eq, s); im.paste(L, (118, y), m)
        d.text((118 + s + 20, y + 10), NOMBRE[eq].title().replace('Og', 'OG'), font=C.F(C.B, 32), fill=C.BL)
        fp = C.F(C.BIG, 36); t = str(pts)
        d.text((W - 70 - 150 - fp.getlength(t), y + 6), t, font=fp, fill=C.BL)
        d.text((W - 70 - C.F(C.B, 28).getlength(ser), y + 12), ser, font=C.F(C.B, 28), fill=C.GRIS)
        y += fila_alto
    return y


def post():
    im = C.textura(23); d = ImageDraw.Draw(im)
    d.text((70, 92), 'PATRIA AL MANDO  ·  LIGA DE SF6', font=C.F(C.B, 26), fill=C.NAR)
    C.badge(im); C.efc(im)
    y = C.titulo(d, ['HOY: JORNADA 2'], 210, s=112)
    d.text((72, y + 6), 'Sábado 19 de diciembre · 2:00 p. m. · TeleRadioAmérica y YouTube', font=C.F(C.M, 29), fill=C.BL)
    y += 70
    for n, (a, b) in enumerate(SERIES, 1):
        tarjeta(im, y, a, b, n, alto=138); y += 156
    tabla(im, y + 14, fila_alto=62)
    d.line([(70, C.H - 120), (C.W - 70, C.H - 120)], fill=(60, 80, 120), width=2)
    d.text((70, C.H - 95), 'NPC LATINO  |  PATRIA AL MANDO', font=C.F(C.B, 22), fill=C.GRIS)
    t = 'efightclubrd.com'
    d.text((C.W - 70 - C.F(C.B, 22).getlength(t), C.H - 95), t, font=C.F(C.B, 22), fill=C.GRIS)
    im.save(C.OUT + 'patria-previa-j2.jpg', quality=92)


def historia():
    W, H = 1080, 1920
    base = C.textura(29).resize((W, H))
    im = base; d = ImageDraw.Draw(im)
    # logos arriba, dentro de la zona segura (más abajo que en el post)
    old_w, old_h = C.W, C.H
    d.text((70, 250), 'PATRIA AL MANDO  ·  LIGA DE SF6', font=C.F(C.B, 30), fill=C.NAR)
    y = 320
    for l in ['HOY:', 'JORNADA 2']:
        f = C.F(C.BIG, 130); d.text((70, y), l, font=f, fill=C.BL); y += 128
    d.text((72, y + 10), '2:00 p. m. · TeleRadioAmérica y YouTube', font=C.F(C.B, 38), fill=C.NAR)
    y += 90
    for n, (a, b) in enumerate(SERIES, 1):
        tarjeta(im, y, a, b, n, alto=160); y += 182
    d.text((72, y + 20), 'Tabla, resultados y perfiles en npclatino.com', font=C.F(C.M, 32), fill=C.BL)
    # logos NPC + eFight
    tmp = Image.new('RGB', (old_w, old_h)); C.badge(tmp); C.efc(tmp)
    zona = tmp.crop((old_w - 150 - 20 - 200, 60, old_w - 40, 172))
    im.paste(zona, (W - 40 - zona.width, 1460))
    im.save(C.OUT + 'patria-previa-j2-historia.jpg', quality=92)


post(); historia()
print('ok')
