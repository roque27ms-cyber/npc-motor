"""Arte de Feliz Año Nuevo 2027 de NPC Latino: post 1080x1350 e historia 1080x1920."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
P = '/home/claude/npc-motor/plantilla/'
OUT = '/home/claude/npc-motor/fotos/'
NAVY = (8, 20, 48); NAR = (255, 106, 19); BL = (255, 255, 255); GRIS = (150, 165, 195)
F = lambda n, s: ImageFont.truetype(P + n, s)

def fondo(W, H):
    im = Image.new('RGB', (W, H), NAVY)
    # degradado suave
    g = Image.new('L', (1, H))
    for y in range(H): g.putpixel((0, y), int(40 * y / H))
    im = Image.composite(Image.new('RGB', (W, H), (20, 40, 90)), im, g.resize((W, H)))
    d = ImageDraw.Draw(im)
    # rejilla de pixeles tenue
    for x in range(0, W, 36): d.line([(x, 0), (x, H)], fill=(16, 32, 70))
    for y in range(0, H, 36): d.line([(0, y), (W, y)], fill=(16, 32, 70))
    # confeti de pixeles (cuadritos)
    random.seed(2027)
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c = ImageDraw.Draw(capa)
    for _ in range(170):
        x = random.randrange(0, W // 18) * 18; y = random.randrange(0, H // 18) * 18
        s = random.choice([12, 18, 18, 24])
        col = random.choice([NAR + (230,), NAR + (150,), BL + (120,), (255, 190, 60, 200)])
        c.rectangle([x, y, x + s, y + s], fill=col)
    im.paste(capa, (0, 0), capa)
    return im

def centrado(d, y, txt, f, col, W):
    d.text((W / 2, y), txt, font=f, fill=col, anchor='mm')

def pieza(W, H, nombre, ytop):
    im = fondo(W, H)
    # panel central oscuro para que respire el texto
    pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    pd.rounded_rectangle([70, ytop - 40, W - 70, ytop + 800], 40, fill=(6, 14, 36, 235))
    im.paste(pan, (0, 0), pan)
    d = ImageDraw.Draw(im)
    lg = Image.open(P + 'logo.png').convert('RGBA'); lg.thumbnail((150, 150))
    im.paste(lg, ((W - lg.width) // 2, ytop + 10), lg)
    y = ytop + 210
    centrado(d, y, '▶  PRESS START', F('MonaspaceKrypton-Bold.otf', 46), NAR, W)
    # 2027 grande con sombra naranja desplazada (estilo arcade)
    f2027 = F('BasementGrotesque-Black.otf', 300)
    centrado(d, y + 205, '2027', f2027, NAR, W)
    d.text((W / 2 - 10, y + 195), '2027', font=f2027, fill=BL, anchor='mm')
    centrado(d, y + 400, 'FELIZ AÑO NUEVO', F('BasementGrotesque-Black.otf', 74), BL, W)
    centrado(d, y + 480, 'Nueva partida, nuevos récords.', F('Inter-Medium.otf', 38), GRIS, W)
    centrado(d, y + 530, 'Gracias por jugar este 2026 con nosotros.', F('Inter-Medium.otf', 38), GRIS, W)
    centrado(d, H - 90, 'NPC LATINO  |  NOTICIAS DE VIDEOJUEGOS Y ESPORTS', F('Inter-Bold.otf', 26), BL, W)
    im.save(OUT + nombre, quality=93)
    return im

a = pieza(1080, 1350, 'npc-anio-nuevo-2027.jpg', 280)
b = pieza(1080, 1920, 'npc-anio-nuevo-2027-historia.jpg', 560)
m = Image.new('RGB', (1080, 960)); m.paste(a.resize((540, 675)), (0, 0)); m.paste(b.resize((540, 960)), (540, 0)); m.save('/tmp/an.jpg')
