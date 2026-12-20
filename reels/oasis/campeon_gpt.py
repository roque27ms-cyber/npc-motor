import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import logos, F, ajusta, NARANJA, TXT_ACENTO, BL, B, BIG, M
from PIL import Image, ImageDraw
W = 1080
import json
CFG = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {"src": "/home/claude/oasis/campeon-sf6-gpt.png", "juego": "STREET FIGHTER 6", "nombre": "STAR PLATINUM", "linea": "3-2 a Bryan-D en la Gran Final", "podio": "2° Bryan-D   ·   3° Molina   ·   4° Lord Dimos02", "salida": "sf6"}
src = Image.open(CFG["src"]).convert('RGB')
pl = Image.open('/home/claude/logos/primus-blanco.png')


def texto(im, y, H, grande):
    d = ImageDraw.Draw(im)
    d.text((W / 2, y), CFG.get('titulo','CAMPEÓN INVICTO'), font=F(B, 42 if grande else 36), fill=NARANJA, anchor='mm')
    ft, t = ajusta(d, CFG['nombre'], 150 if grande else 124, W - 70); y += 26 + t * 0.55
    d.text((W / 2 + 5, y + 6), CFG['nombre'], font=ft, fill=(20, 90, 40), anchor='mm'); d.text((W / 2, y), CFG['nombre'], font=ft, fill=BL, anchor='mm')
    y += t * 0.55 + (42 if grande else 34); d.text((W / 2, y), CFG['linea'], font=F(B, 38 if grande else 32), fill=BL, anchor='mm')
    y += 50 if grande else 40; d.text((W / 2, y), CFG['podio'], font=F(M, 30 if grande else 25), fill=(190, 225, 200), anchor='mm')
    y += 46 if grande else 38; d.text((W / 2, y), 'PATROCINADOR OFICIAL', font=F(B, 22 if grande else 18), fill=(150, 200, 165), anchor='mm')
    lw = 400 if grande else 300; lg = pl.resize((lw, int(pl.height * lw / pl.width)), Image.LANCZOS); im.paste(lg, ((W - lw) // 2, int(y + 22)), lg)


def chip(im, y):
    d = ImageDraw.Draw(im); fe = F(B, 28); t = 'THE DOOMS DAY  ·  ' + CFG['juego']; tw = d.textlength(t, font=fe) + 60
    d.rounded_rectangle([(W - tw) / 2, y, (W + tw) / 2, y + 52], 26, fill=NARANJA); d.text((W / 2, y + 26), t, font=fe, fill=TXT_ACENTO, anchor='mm')


# feed 1080x1350
f = Image.new('RGB', (W, 1350), (0, 0, 0)); OF = CFG.get('of', 75); f.paste(src.resize((W, 1350)), (0, OF)); g = Image.new('L', (1, 1350))
for yy in range(1350): g.putpixel((0, yy), int(235 * min(1, max(0, (yy - CFG.get('g', 860)) / 110))))
f.paste(Image.new('RGB', (W, 1350), (0, 0, 0)), (0, 0), g.resize((W, 1350))); logos(f, 24); chip(f, 150); texto(f, CFG.get('t', 968), 1350, False); f.save('/home/claude/oasis/oasis-campeon-' + CFG['salida'] + '-feed.jpg', quality=94)
# historia 1080x1920
h = Image.new('RGB', (W, 1920), (0, 0, 0)); h.paste(src.resize((W, 1350)), (0, 250)); logos(h, 175); chip(h, 305); texto(h, 1300, 1920, True)
h.save('/home/claude/oasis/oasis-campeon-' + CFG['salida'] + '-historia.jpg', quality=94)
