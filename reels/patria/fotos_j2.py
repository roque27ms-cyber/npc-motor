import sys
sys.path.insert(0, '/home/claude/rec')
import estilo
from estilo import *
from PIL import Image, ImageDraw
D = '/home/claude/rec/fotosj2/'
N = 9
# (archivo, centro x en el cuadro 1920, texto pequeño, texto grande)
FOTOS = [
    ('droker_189.jpg', 1250, None, None),
    ('npc-j2-foto-350.jpg', 1000, 'LA BIENVENIDA', 'Arranca la segunda noche de Patria al Mando'),
    ('npc-j2-foto-452.jpg', -1, 'EN LA NARRACIÓN', 'Malazunto y Dantelinkx'),
    ('npc-j2-foto-700.jpg', -1, 'EL PRIMER CRUCE', 'HorakyRD vs Oscuridad abrió la noche'),
    ('npc-j2-foto-750.jpg', 820, 'EN LAS ESTACIONES', '10 encuentros en 3 series'),
    ('droker_186.jpg', 1050, 'SERIE 1', 'La remontada de Droker cierra la serie 1'),
    ('crossover_90.jpg', 1150, 'SERIE 2', 'Crossover RD gana el duelo de 30'),
    ('luiman_141.jpg', 900, 'SERIE 3', 'Mentality OG cierra la barrida 60-0'),
]


def foto(arch, cx, chico, grande, n):
    fr = Image.open(D + arch).convert('RGB')
    fr = fr.resize((1920, 1080), Image.LANCZOS) if fr.size != (1920, 1080) else fr
    if cx < 0:
        im = textura(17 + n); t = fr.resize((W, 608), Image.LANCZOS)
        ImageDraw.Draw(im).rectangle((0, 300, W, 300 + 608 + 20), fill=NAR); im.paste(t, (0, 310))
    else:
        cw = 864; x0 = max(0, min(1920 - cw, cx - cw // 2))
        im = fr.crop((x0, 0, x0 + cw, 1080)).resize((W, H), Image.LANCZOS)
    g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H):
        a = 0
        if y > 820: a = min(235, (y - 820) * 0.62)
        if y < 230: a = max(a, 150 * (1 - y / 230))
        gd.line([(0, y), (W, y)], fill=int(a))
    im = Image.composite(Image.new('RGB', (W, H), NAVY), im, g)
    d = ImageDraw.Draw(im)
    badge(im); efc(im)
    d.text((70, 92), 'PATRIA AL MANDO  ·  JORNADA 2', font=F(B, 26), fill=NAR)
    if n == 1:
        d.rounded_rectangle((70, 975, 70 + F(B, 30).getlength('FOTOS DE LA JORNADA 2') + 44, 1027), 10, fill=NAR)
        d.text((92, 982), 'FOTOS DE LA JORNADA 2', font=F(B, 30), fill=BL)
        y = titulo(d, ['ASÍ SE VIVIÓ'], 1045, s=110)
        d.text((72, y + 6), 'Desliza →', font=F(B, 30), fill=NAR)
    else:
        d.text((72, 1130), chico, font=F(B, 28), fill=NAR)
        y = 1172
        f = F(BIG, 50)
        lin = ''
        for p in grande.split():
            if f.getlength((lin + ' ' + p).strip()) > W - 150:
                d.text((70, y), lin, font=f, fill=BL); y += 60; lin = p
            else:
                lin = (lin + ' ' + p).strip()
        d.text((70, y), lin, font=f, fill=BL)
        fp = F(M, 24); t = f'{n}/{N}'
        d.text((W - 70 - fp.getlength(t), 1290), t, font=fp, fill=GRIS)
    im.save(OUT + f'patria-fotos-j2-{n}.jpg', quality=92)


def cierre():
    fr = Image.open(D + 'npc-j2-foto-8700.jpg').convert('RGB')
    im = textura(91); d = ImageDraw.Draw(im)
    badge(im); efc(im)
    d.text((70, 92), 'PATRIA AL MANDO  ·  JORNADA 2', font=F(B, 26), fill=NAR)
    y = titulo(d, ['ASÍ QUEDÓ', 'LA TABLA'], 170, s=96)
    t = fr.crop((300, 265, 1620, 905)).resize((900, 436), Image.LANCZOS)
    m = Image.new('L', t.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, t.width - 1, t.height - 1), 20, fill=255)
    im.paste(t, (90, y + 30), m)
    d.text((72, y + 500), 'Jornada 3: sábado 26 de diciembre', font=F(B, 30), fill=BL)
    primus(im, y + 570, 700)
    fp = F(M, 24); tx = f'{N}/{N}'
    d.text((W - 70 - fp.getlength(tx), 1290), tx, font=fp, fill=GRIS)
    im.save(OUT + f'patria-fotos-j2-{N}.jpg', quality=92)


if __name__ == '__main__':
    for i, (a, cx, c, g) in enumerate(FOTOS, 1): foto(a, cx, c, g, i)
    cierre()
    from PIL import Image as I
    ims = [I.open(OUT + f'patria-fotos-j2-{i}.jpg').resize((360, 450)) for i in range(1, N + 1)]
    mm = I.new('RGB', (1080, 1350)); [mm.paste(x, ((i % 3) * 360, (i // 3) * 450)) for i, x in enumerate(ims)]; mm.save('/tmp/fotos.jpg')
