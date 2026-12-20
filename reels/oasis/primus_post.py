import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import logos, F, ajusta, NARANJA, TXT_ACENTO, BL, B, BIG, M
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
src = Image.open('/home/claude/npc-motor/reels/curiosidades/clips/primus-New_Banner-Home-top-DK.png').convert('RGB')
k = H / src.height; big = src.resize((round(src.width * k), H), Image.LANCZOS)
cx = round(560 * k); bg = big.crop((cx - W // 2, 0, cx + W // 2, H))
# oscurecer arriba y abajo para el texto
g = Image.new('L', (1, H))
for y in range(H):
    t = y / H; a = 220 if t < 0.24 else int(220 * max(0, (0.42 - t) / 0.18)) if t < 0.42 else int(235 * max(0, (t - 0.52) / 0.22)) if t > 0.52 else 0
    g.putpixel((0, y), min(235, a))
osc = Image.new('RGB', (W, H), (3, 14, 8)); bg = Image.composite(osc, bg, g.resize((W, H)))
d = ImageDraw.Draw(bg)
logos(bg, 250)
fe = F(B, 28); chip = 'THE DOOMS DAY  ·  CINEMA OASIS, BONAO'; tw = d.textlength(chip, font=fe) + 60
d.rounded_rectangle([(W - tw) / 2, 395, (W + tw) / 2, 449], 27, fill=NARANJA); d.text((W / 2, 422), chip, font=fe, fill=TXT_ACENTO, anchor='mm')
ft, t1 = ajusta(d, 'PATROCINADOR', 118, W - 110); d.text((W / 2, 525), 'PATROCINADOR', font=ft, fill=BL, anchor='mm')
ft, t2 = ajusta(d, 'OFICIAL', 150, W - 110); d.text((W / 2, 525 + t1 * 0.62 + t2 * 0.55), 'OFICIAL', font=ft, fill=NARANJA, anchor='mm')
# lockup de Primus (del banner oficial)
lk = src.crop((1412, 222, 1858, 468)); lk = lk.resize((int(lk.width * 1.45), int(lk.height * 1.45)), Image.LANCZOS)
pan = lk
mk = Image.new('L', pan.size); ImageDraw.Draw(mk).rounded_rectangle((0, 0, pan.width - 1, pan.height - 1), 26, fill=255)
px = (W - pan.width) // 2; py = H - pan.height - 420
bg.paste(pan, (px, py), mk); d.rounded_rectangle((px, py, px + pan.width - 1, py + pan.height - 1), 26, outline=NARANJA, width=4)
d.text((W / 2, H - 360), 'Gracias a Primus Gaming por hacer posible este torneo', font=F(B, 32), fill=BL, anchor='mm')
d.text((W / 2, H - 300), '@primusgamingpi   @efight.clubrd', font=F(BIG, 40), fill=NARANJA, anchor='mm')
d.text((W / 2, H - 245), 'NPC LATINO  |  THE DOOMS DAY', font=F(B, 22), fill=(170, 210, 180), anchor='mm')
bg.save('/home/claude/oasis/oasis-primus-patrocinador-historia.jpg', quality=93)
