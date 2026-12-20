"""Post de campeón con el jugador recortado (línea Doomsday)."""
import sys, random, numpy as np
sys.path.insert(0, '/home/claude/oasis')
from piezas import logos, primus, F, ajusta, NARANJA, TXT_ACENTO, BL, B, BIG, M
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy import ndimage
W = 1080
VERDE = NARANJA  # acento verde Doom


def limpiar(png):
    im = Image.open(png).convert('RGBA'); a = np.array(im)[:, :, 3]
    lab, n = ndimage.label(a > 40); tam = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    keep = lab == (np.argmax(tam) + 1); a2 = np.where(keep, a, 0).astype('uint8')
    arr = np.array(im); arr[:, :, 3] = a2; im = Image.fromarray(arr, 'RGBA'); return im.crop(im.getbbox())


def fondo(H, semilla=3):
    rnd = random.Random(semilla)
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = W / 2, H * 0.42
    r = np.sqrt(((xx - cx) / W) ** 2 + ((yy - cy) / H * 1.4) ** 2)
    glow = np.clip(1 - r * 1.9, 0, 1) ** 1.6
    base = np.zeros((H, W, 3)); base[:] = (3, 12, 7)
    col = np.array([40, 170, 70]); base += glow[..., None] * col
    im = Image.fromarray(np.clip(base, 0, 255).astype('uint8'))
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for _ in range(26):  # rayos diagonales de energía
        x = rnd.randint(-400, W + 200); w = rnd.randint(4, 40); a = rnd.randint(18, 60)
        d.polygon([(x, 0), (x + w, 0), (x + w - 700, H), (x - 700, H)], fill=(124, 255, 79, a))
    capa = capa.filter(ImageFilter.GaussianBlur(3)); im.paste(capa, (0, 0), capa)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):  # trama fina
        d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)
    return Image.blend(im, Image.new('RGB', (W, H), (3, 12, 7)), 0.15)


def pieza(salida, H, jugador_png):
    im = fondo(H); d = ImageDraw.Draw(im)
    # palabra gigante detrás
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
    tam = 300
    while F(BIG, tam).getlength('CAMPEÓN') > W - 30: tam -= 6
    ft = F(BIG, tam)
    yb = int(H * (0.25 if H == 1920 else 0.20))
    for i, a in enumerate((120, 70, 35)):
        dc.text((W / 2, yb + i * tam * 0.86), 'CAMPEÓN', font=ft, fill=(0, 0, 0, 0), stroke_width=4, stroke_fill=(124, 255, 79, a), anchor='mm')
    im.paste(capa, (0, 0), capa)
    # jugador recortado con brillo verde
    p = limpiar(jugador_png); alto_j = int(H * (0.58 if H == 1920 else 0.585)); k = alto_j / p.height
    p = p.resize((int(p.width * k), alto_j), Image.LANCZOS)
    px = (W - p.width) // 2; py = H - alto_j - (330 if H == 1920 else 250)
    a = p.split()[3]; halo = Image.new('RGBA', p.size, (124, 255, 79, 0)); halo.putalpha(a.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.9)))
    im.paste(halo, (px, py), halo); im.paste(halo, (px, py), halo)
    im.paste(p, (px, py), p)
    # sombra abajo para el texto
    g = Image.new('L', (1, H))
    for y in range(H):
        t = (y - H * 0.60) / (H * 0.22); g.putpixel((0, y), int(255 * min(1, max(0, t))))
    im.paste(Image.new('RGB', (W, H), (3, 12, 7)), (0, 0), g.resize((W, H)))
    top = Image.new('L', (1, 360))
    for y in range(360): top.putpixel((0, y), int(200 * max(0, 1 - y / 360)))
    im.paste(Image.new('RGB', (W, 360), (3, 12, 7)), (0, 0), top.resize((W, 360)))
    d = ImageDraw.Draw(im)
    ly = 230 if H == 1920 else 46; logos(im, ly)
    fe = F(B, 28); chip = 'THE DOOMS DAY  ·  STREET FIGHTER 6'; tw = d.textlength(chip, font=fe) + 60
    cy = ly + 150; d.rounded_rectangle([(W - tw) / 2, cy, (W + tw) / 2, cy + 52], 26, fill=VERDE); d.text((W / 2, cy + 26), chip, font=fe, fill=TXT_ACENTO, anchor='mm')
    # bloque inferior
    y = H - (560 if H == 1920 else 400)
    d.text((W / 2, y), 'CAMPEÓN INVICTO', font=F(B, 40 if H == 1920 else 34), fill=VERDE, anchor='mm')
    ft, t = ajusta(d, 'STAR PLATINUM', 150 if H == 1920 else 128, W - 70); y += 30 + t * 0.55
    d.text((W / 2 + 5, y + 6), 'STAR PLATINUM', font=ft, fill=(20, 90, 40), anchor='mm')
    d.text((W / 2, y), 'STAR PLATINUM', font=ft, fill=BL, anchor='mm')
    y += t * 0.55 + 46
    d.text((W / 2, y), '3-2 a Bryan-D en la Gran Final', font=F(B, 38 if H == 1920 else 32), fill=BL, anchor='mm')
    y += 56
    d.text((W / 2, y), '2° Bryan-D   ·   3° Molina   ·   4° Lord Dimos02', font=F(M, 30 if H == 1920 else 26), fill=(190, 225, 200), anchor='mm')
    lg = Image.open('/home/claude/logos/primus-blanco.png'); lw = 420 if H == 1920 else 340
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    d.text((W / 2, int(y + 52)), 'PATROCINADOR OFICIAL', font=F(B, 22), fill=(150, 200, 165), anchor='mm')
    im.paste(lg, ((W - lw) // 2, int(y + 78)), lg)
    im.save(salida, quality=94)


if __name__ == '__main__':
    j = '/home/claude/oasis/sp-562bef45.png'
    pieza('/home/claude/oasis/oasis-campeon-sf6-historia-v3.jpg', 1920, j)
    pieza('/home/claude/oasis/oasis-campeon-sf6-feed-v3.jpg', 1350, j)
