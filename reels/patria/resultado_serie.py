"""Post de resultado de una serie de Patria al Mando (1080x1350)."""
import sys, json
sys.path.insert(0, '/home/claude/rec')
from PIL import ImageDraw
import estilo as C

NOMBRE = {'cross-academy': 'CROSS ACADEMY', 'mentality-og': 'MENTALITY OG',
          'perfect-dark': 'PERFECT DARK', 'salary-man': 'SALARY MEN'}


def post(serie, n_serie, salida, jornada=2):
    s = json.load(open(serie))
    a, b = s['a'], s['b']
    pa = sum(e['pts'] for e in s['encuentros'] if e['gana'] == 'a')
    pb = sum(e['pts'] for e in s['encuentros'] if e['gana'] == 'b')
    gan = a if pa > pb else b
    im = C.textura(31 + n_serie); d = ImageDraw.Draw(im)
    d.text((70, 92), f'PATRIA AL MANDO  ·  JORNADA {jornada}', font=C.F(C.B, 26), fill=C.NAR)
    C.badge(im); C.efc(im)
    y = C.titulo(d, [f'GANA {NOMBRE[gan]}'], 220, s=96)
    # marcador grande
    y += 30; s_logo = 150
    for eq, x in ((a, 90), (b, C.W - 90 - s_logo)):
        L, m = C.logo(eq, s_logo); im.paste(L, (x, y), m)
    fm = C.F(C.BIG, 120); t = f'{pa}-{pb}'
    d.text((C.W / 2 - fm.getlength(t) / 2, y + 8), t, font=fm, fill=C.BL)
    fn = C.F(C.B, 26)
    for eq, x in ((a, 90 + s_logo / 2), (b, C.W - 90 - s_logo / 2)):
        d.text((x - fn.getlength(NOMBRE[eq]) / 2, y + s_logo + 14), NOMBRE[eq], font=fn, fill=C.BL)
    y += s_logo + 80
    for e in s['encuentros']:
        alto = 108
        d.rounded_rectangle((60, y, C.W - 60, y + alto), 18, fill=(14, 34, 74), outline=(52, 82, 140), width=2)
        etq = ('DESEMPATE · ' if e.get('desempate') else '') + f"{e['pts']} PTS"
        d.text((90, y + 12), etq, font=C.F(C.B, 20), fill=C.NAR if e.get('desempate') or e['pts'] == 30 else C.GRIS)
        for lado, x0, al in (('a', 90, 'l'), ('b', C.W - 90, 'r')):
            gana = e['gana'] == lado
            nom = e[lado]; per = e['p' + lado]
            f1 = C.F(C.B, 34); f2 = C.F(C.M, 24)
            col = C.BL if gana else (150, 165, 195)
            if al == 'l':
                d.text((x0, y + 40), nom, font=f1, fill=col); d.text((x0, y + 78), per, font=f2, fill=C.GRIS)
            else:
                d.text((x0 - f1.getlength(nom), y + 40), nom, font=f1, fill=col)
                d.text((x0 - f2.getlength(per), y + 78), per, font=f2, fill=C.GRIS)
        cen = e.get('marcador') or 'GANA ' + ('◀' if e['gana'] == 'a' else '▶')
        if not e.get('marcador'):
            cen = '◀ GANA' if e['gana'] == 'a' else 'GANA ▶'
        fc = C.F(C.BIG, 44) if e.get('marcador') else C.F(C.B, 28)
        d.text((C.W / 2 - fc.getlength(cen) / 2, y + 34), cen, font=fc, fill=C.NAR)
        if e.get('remontada'):
            fr = C.F(C.B, 18); t = 'REMONTADA'
            d.rounded_rectangle((C.W / 2 - fr.getlength(t) / 2 - 10, y + 82, C.W / 2 + fr.getlength(t) / 2 + 10, y + 104), 8, fill=C.NAR)
            d.text((C.W / 2 - fr.getlength(t) / 2, y + 83), t, font=fr, fill=C.BL)
        y += alto + 14
    d.line([(70, C.H - 120), (C.W - 70, C.H - 120)], fill=(60, 80, 120), width=2)
    d.text((70, C.H - 95), f'NPC LATINO  |  SERIE {n_serie} DE LA JORNADA {jornada}', font=C.F(C.B, 22), fill=C.GRIS)
    t = 'efightclubrd.com'
    d.text((C.W - 70 - C.F(C.B, 22).getlength(t), C.H - 95), t, font=C.F(C.B, 22), fill=C.GRIS)
    im.save(salida, quality=92)


if __name__ == '__main__':
    post(sys.argv[1], int(sys.argv[2]), sys.argv[3])
    print('ok')
