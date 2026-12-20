import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import logos, F, ajusta, NARANJA, TXT_ACENTO, BL, B, BIG, M
from PIL import Image, ImageDraw
W = 1080
src = Image.open('/home/claude/oasis/campeon-sf6-gpt.png').convert('RGB')
pl = Image.open('/home/claude/logos/primus-blanco.png')


def texto(im, y, H, grande):
    d = ImageDraw.Draw(im)
    d.text((W / 2, y), 'CAMPEÓN INVICTO', font=F(B, 42 if grande else 36), fill=NARANJA, anchor='mm')
    ft, t = ajusta(d, 'STAR PLATINUM', 150 if grande else 124, W - 70); y += 26 + t * 0.55
    d.text((W / 2 + 5, y + 6), 'STAR PLATINUM', font=ft, fill=(20, 90, 40), anchor='mm'); d.text((W / 2, y), 'STAR PLATINUM', font=ft, fill=BL, anchor='mm')
    y += t * 0.55 + (42 if grande else 34); d.text((W / 2, y), '3-2 a Bryan-D en la Gran Final', font=F(B, 38 if grande else 32), fill=BL, anchor='mm')
    y += 50 if grande else 40; d.text((W / 2, y), '2° Bryan-D   ·   3° Molina   ·   4° Lord Dimos02', font=F(M, 30 if grande else 25), fill=(190, 225, 200), anchor='mm')
    y += 46 if grande else 38; d.text((W / 2, y), 'PATROCINADOR OFICIAL', font=F(B, 22 if grande else 18), fill=(150, 200, 165), anchor='mm')
    lw = 400 if grande else 300; lg = pl.resize((lw, int(pl.height * lw / pl.width)), Image.LANCZOS); im.paste(lg, ((W - lw) // 2, int(y + 22)), lg)


def chip(im, y):
    d = ImageDraw.Draw(im); fe = F(B, 28); t = 'THE DOOMS DAY  ·  STREET FIGHTER 6'; tw = d.textlength(t, font=fe) + 60
    d.rounded_rectangle([(W - tw) / 2, y, (W + tw) / 2, y + 52], 26, fill=NARANJA); d.text((W / 2, y + 26), t, font=fe, fill=TXT_ACENTO, anchor='mm')


# feed 1080x1350
f = Image.new('RGB', (W, 1350), (0, 0, 0)); f.paste(src.resize((W, 1350)), (0, 75)); g = Image.new('L', (1, 1350))
for yy in range(1350): g.putpixel((0, yy), int(235 * min(1, max(0, (yy - 860) / 110))))
f.paste(Image.new('RGB', (W, 1350), (0, 0, 0)), (0, 0), g.resize((W, 1350))); logos(f, 24); chip(f, 150); texto(f, 968, 1350, False); f.save('/home/claude/oasis/oasis-campeon-sf6-feed-v4.jpg', quality=94)
# historia 1080x1920
h = Image.new('RGB', (W, 1920), (0, 0, 0)); h.paste(src.resize((W, 1350)), (0, 250)); logos(h, 175); chip(h, 305); texto(h, 1300, 1920, True)
h.save('/home/claude/oasis/oasis-campeon-sf6-historia-v4.jpg', quality=94)
