import sys
sys.path.insert(0, '/home/claude/rec')
import estilo as C
from PIL import Image, ImageDraw
def pie(ruta, tabla):
    im = Image.open(ruta).convert('RGB'); d = ImageDraw.Draw(im)
    f = C.F(C.B, 26); t = 'TABLA: ' + '  ·  '.join(f'{n} {p}' for n, p in tabla)
    d.text((C.W / 2 - f.getlength(t) / 2, 935), t, font=f, fill=C.BL)
    C.primus(im, 985, 600)
    im.save(ruta, quality=92)
if __name__ == '__main__':
    F = '/home/claude/npc-motor/fotos/'
    pie(F + 'patria-j3-serie1.jpg', [('MOG', 195), ('CA', 120), ('PD', 105), ('SM', 15)])
    pie(F + 'patria-j3-serie2.jpg', [('MOG', 195), ('CA', 120), ('PD', 120), ('SM', 60)])
    Image.open(F + 'patria-j3-serie2.jpg').resize((540, 675)).save('/tmp/s2.jpg')
