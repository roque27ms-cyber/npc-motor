"""Historia «En vivo ahora» de la jornada 3 de Patria al Mando (26 dic 2026)."""
import sys
sys.path.insert(0, '/home/claude/rec')
from PIL import Image, ImageDraw
import estilo as C
import importlib.util
spec = importlib.util.spec_from_file_location('pv', '/home/claude/rec/previa_j2.py')
src = open('/home/claude/rec/previa_j2.py').read().replace("post(); historia()\nprint('ok')", '')
pv = {}; exec(src, pv)
SERIES = [('mentality-og', 'cross-academy'), ('perfect-dark', 'salary-man'), ('salary-man', 'cross-academy')]
W, H = 1080, 1920
im = C.textura(31).resize((W, H)); d = ImageDraw.Draw(im)
d.text((70, 250), 'PATRIA AL MANDO  ·  LIGA DE SF6', font=C.F(C.B, 30), fill=C.NAR)
d.rounded_rectangle((70, 300, 70 + C.F(C.B, 34).getlength('● EN VIVO AHORA') + 44, 360), 12, fill=(214, 40, 40))
d.text((92, 309), '● EN VIVO AHORA', font=C.F(C.B, 34), fill=C.BL)
y = 390
for l in ['JORNADA 3']:
    d.text((70, y), l, font=C.F(C.BIG, 130), fill=C.BL); y += 140
d.text((72, y), 'YouTube: TRA Podcast Studios (@trapodcastrd)', font=C.F(C.B, 34), fill=C.NAR); y += 48
d.text((72, y), 'y TeleRadioAmérica', font=C.F(C.B, 34), fill=C.NAR); y += 80
for n, (a, b) in enumerate(SERIES, 1):
    pv['tarjeta'](im, y, a, b, n, alto=150); y += 170
tmp = Image.new('RGBA', (C.W, C.H), (0, 0, 0, 0)); C.badge(tmp); C.efc(tmp)
zona = tmp.crop((C.W - 150 - 20 - 200, 60, C.W - 40, 172))
im.paste(zona, ((W - zona.width) // 2, y + 10), zona)
C.primus(im, y + 150, 760)
im.save(C.OUT + 'patria-envivo-j3-historia.jpg', quality=92)
im.resize((540, 960)).save('/tmp/envivo.jpg')
