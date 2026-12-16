"""Piezas de Instagram para la cobertura de RD en el Mundial de IESF (WEC26, Mobile Legends).

Misma línea gráfica que las de Patria al Mando: pieza_impacto de 1080×1350 y la historia de 1080×1920 con
la pieza al centro. Como no hay foto oficial de la selección, el fondo es un VS con las dos banderas
(la selección = la bandera; regla de portadas: en noticias de equipo va el equipo o su insignia).

Uso: python3 borradores/wec26_piezas.py  -> fotos/wec26-*.jpg
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "motor"))
import imagen as I  # noqa: E402

W, H = 1080, 1350
AZUL_RD = (0, 45, 98)
ROJO_RD = (206, 17, 38)
ROJO_TR = (227, 10, 23)


def bandera_rd(w, h):
    im = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(im)
    c = max(8, w // 10)  # ancho de la cruz blanca
    cx, cy = w // 2, h // 2
    d.rectangle([0, 0, cx - c // 2, cy - c // 2], fill=AZUL_RD)
    d.rectangle([cx + c // 2, 0, w, cy - c // 2], fill=ROJO_RD)
    d.rectangle([0, cy + c // 2, cx - c // 2, h], fill=ROJO_RD)
    d.rectangle([cx + c // 2, cy + c // 2, w, h], fill=AZUL_RD)
    return im


def bandera_tr(w, h):
    s = 4  # dibujo a 4x y reduzco: bordes suaves
    im = Image.new("RGB", (w * s, h * s), ROJO_TR)
    d = ImageDraw.Draw(im)
    G = h * s  # proporciones oficiales sobre la altura
    cx1 = 0.5 * G
    r1 = 0.25 * G
    d.ellipse([cx1 - r1, G / 2 - r1, cx1 + r1, G / 2 + r1], fill="white")
    cx2 = cx1 + 0.0625 * G
    r2 = 0.2 * G
    d.ellipse([cx2 - r2, G / 2 - r2, cx2 + r2, G / 2 + r2], fill=ROJO_TR)
    ex = cx2 + r2 + 0.333 * G * 0.5 - 0.25 * G * 0.5  # centro de la estrella
    ex = 0.5 * G + 0.0625 * G + 0.2 * G + 0.0625 * G * 0  # aprox.
    ex = (0.5 + 0.333) * G
    rr = 0.125 * G
    pts = []
    for k in range(10):
        a = math.pi + k * math.pi / 5  # una punta hacia la media luna
        r = rr if k % 2 == 0 else rr * 0.382
        pts.append((ex + r * math.cos(a), G / 2 + r * math.sin(a)))
    d.polygon(pts, fill="white")
    return im.resize((w, h), Image.LANCZOS)


def fondo_vs(w=W, h=H):
    """Dos banderas ondeando hacia el centro, partidas en diagonal, con VS."""
    im = Image.new("RGB", (w, h), I.NAVY)
    rd = bandera_rd(int(w * 0.95), int(w * 0.95 * 2 / 3))
    tr = bandera_tr(int(w * 0.95), int(w * 0.95 * 2 / 3))
    # RD arriba a la izquierda, Turquía abajo a la derecha (el titular va abajo y el degradado lo cubre)
    capa = Image.new("RGB", (w, h), I.NAVY)
    capa.paste(rd.rotate(-8, expand=True, fillcolor=I.NAVY), (-160, 40))
    capa2 = Image.new("RGB", (w, h), I.NAVY)
    capa2.paste(tr.rotate(-8, expand=True, fillcolor=I.NAVY), (300, 330))
    mascara = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mascara).polygon([(0, 0), (w, 0), (w, h * 0.30), (0, h * 0.62)], fill=255)
    mascara = mascara.filter(ImageFilter.GaussianBlur(2))
    im = Image.composite(capa, capa2, mascara)
    # oscurecer un poco para que manden los textos y el VS
    im = Image.blend(im, Image.new("RGB", (w, h), I.NAVY), 0.28)
    d = ImageDraw.Draw(im)
    # franja diagonal blanca en el corte
    d.line([(0, h * 0.62), (w, h * 0.30)], fill="white", width=10)
    return im


def sello_vs(im, cx=W // 2, cy=int(H * 0.46)):
    """El VS va encima de todo (después de los degradados de la pieza) para que no se apague."""
    d = ImageDraw.Draw(im)
    d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], fill=I.NAVY, outline="white", width=8)
    d.text((cx, cy + 6), "VS", font=I.fuente(I.TITULAR, 120), fill=I.NARANJA, anchor="mm")


def pie_derecho(im, texto):
    d = ImageDraw.Draw(im)
    d.rectangle([520, 1236, W - 40, 1290], fill=I.NAVY)  # tapa el «Nota completa…»
    d.text((W - 64, 1262), texto, font=I.fuente(I.INTER["b"], 28), fill="white", anchor="rm")


def feed(naranja, blanco, pie, etiqueta="ESPORTS"):
    im = I.pieza_impacto(fondo_vs(), naranja, blanco, etiqueta)
    sello_vs(im)
    pie_derecho(im, pie)
    return im


def historia(pieza, arriba, abajo1, abajo2):
    """1080×1920 como la de Patria: rótulo arriba, la pieza al centro y dos líneas abajo."""
    h = Image.new("RGB", (1080, 1920), I.NAVY)
    d = ImageDraw.Draw(h)
    f = I.fuente(I.TITULAR, 104)
    tw = d.textlength(arriba, font=f)
    x0 = (1080 - tw - 70) / 2
    d.ellipse([x0, 104, x0 + 54, 158], fill=(229, 37, 42))
    d.text((x0 + 70, 131), arriba, font=f, fill=I.NARANJA, anchor="lm")
    h.paste(pieza, (0, 285))
    d.text((540, 1730), abajo1, font=I.fuente(I.INTER["b"], 40), fill="white", anchor="mm")
    d.text((540, 1790), abajo2, font=I.fuente(I.INTER["m"], 36), fill=(225, 231, 242), anchor="mm")
    return h


if __name__ == "__main__":
    os.makedirs(os.path.join(RAIZ, "fotos"), exist_ok=True)
    p = feed("RD vs Turquía", "a todo o nada en el Mundial de Mobile Legends", "JUEVES 17 · 5:00 AM")
    p.save(os.path.join(RAIZ, "fotos", "wec26-previa-feed.jpg"), quality=92)
    historia(p, "JUEVES 5 AM", "Mundial IESF · Mobile Legends",
             "RD vs Turquía · Twitch: iesf_mlbb").save(
        os.path.join(RAIZ, "fotos", "wec26-previa-historia.jpg"), quality=92)
    p2 = feed("RD vs Turquía", "a todo o nada en el Mundial de Mobile Legends", "EN VIVO · 5:00 AM")
    historia(p2, "EN VIVO", "Mundial IESF · Mobile Legends",
             "RD vs Turquía · Twitch: iesf_mlbb · 5:00 AM").save(
        os.path.join(RAIZ, "fotos", "wec26-envivo-historia.jpg"), quality=92)
    print("listo")


def destacada():
    """Imagen destacada de la web (1200×675): solo el VS de banderas, sin textos de la plantilla de Instagram."""
    im = fondo_vs(1200, 1350).crop((0, 330, 1200, 1005))
    sello_vs(im, 600, int(1350 * 0.46) - 330)
    return im


# Fotos oficiales de la ficha de RD en wec.iesf.org (roster-photo), en el orden de la página.
SELECCION = [("junn", "JUNN", "Capitán · Medio"), ("desz", "DESZ", "Jungla"), ("instnct", "INSTNCT", "Experiencia"),
             ("panini", "PANINI.", "Oro"), ("ricky", "RICKY", "Roamer"), ("loyal", "LOYAL", "Entrenador")]


def _cara(clave, lado):
    im = Image.open(os.path.join(RAIZ, "fotos", "wec26", clave + ".webp")).convert("RGB")
    return im.resize((lado, lado), Image.LANCZOS)


def fondo_seleccion(w=W, h=H, cols=3, lado=None, y0=150, margen=40, sep=14):
    """La selección completa en mosaico (regla de portadas: en noticias de equipo va el equipo completo)."""
    im = Image.new("RGB", (w, h), I.NAVY)
    d = ImageDraw.Draw(im)
    lado = lado or (w - 2 * margen - (cols - 1) * sep) // cols
    filas = math.ceil(len(SELECCION) / cols)
    for k, (clave, nick, rol) in enumerate(SELECCION):
        f, c = divmod(k, cols)
        x = margen + c * (lado + sep)
        y = y0 + f * (lado + sep)
        im.paste(_cara(clave, lado), (x, y))
        # rótulo del jugador en la parte baja de la foto
        tira = Image.new("RGBA", (lado, 74), I.NAVY + (215,))
        im.paste(tira, (x, y + lado - 74), tira)
        d.text((x + 16, y + lado - 50), nick, font=I.fuente(I.TITULAR, 30), fill=I.NARANJA, anchor="lm")
        d.text((x + 16, y + lado - 20), rol, font=I.fuente(I.INTER["m"], 20), fill="white", anchor="lm")
    return im


def feed_seleccion(naranja, blanco, pie, etiqueta="ESPORTS"):
    kw = dict(lado=280, margen=106, y0=150)
    im = I.pieza_impacto(fondo_seleccion(**kw), naranja, blanco, etiqueta)
    # se vuelve a pegar el mosaico encima de los degradados (termina en y=724, antes del titular)
    im.paste(fondo_seleccion(**kw).crop((0, 150, W, 726)), (0, 150))
    d = ImageDraw.Draw(im)
    # banderas pequeñas RD vs TUR debajo del mosaico
    rd, tr = bandera_rd(78, 52), bandera_tr(78, 52)
    im.paste(rd, (W // 2 - 128, 746)); im.paste(tr, (W // 2 + 50, 746))
    d.text((W // 2, 772), "VS", font=I.fuente(I.TITULAR, 36), fill="white", anchor="mm")
    pie_derecho(im, pie)
    return im


def destacada_seleccion():
    """1200×675 para la web: los seis en fila, sin textos de plantilla de Instagram."""
    lado = 186
    im = fondo_seleccion(1200, 675, cols=6, lado=lado, y0=192, margen=(1200 - 6 * lado - 5 * 10) // 2, sep=10)
    d = ImageDraw.Draw(im)
    rd, tr = bandera_rd(96, 64), bandera_tr(96, 64)
    y = 192 + lado + 40
    im.paste(rd, (600 - 150, y)); im.paste(tr, (600 + 54, y))
    d.text((600, y + 32), "VS", font=I.fuente(I.TITULAR, 44), fill="white", anchor="mm")
    return im


# ---- Recortes: las fotos oficiales traen fondo morado liso (34,22,51); se quita para fundirlas con la marca ----
FONDO_FOTO = (34, 22, 51)


def recorte(clave, tol=14):
    """RGBA del jugador sin el fondo liso: relleno desde los bordes (no toca ropa oscura del centro) y borde suave."""
    import cv2
    import numpy as np
    carpeta = os.path.join(RAIZ, "fotos", "wec26")
    # orden de preferencia: restaurada en ChatGPT (revisada a mano: misma cara) > escalado fiel x4 (EDSR) > original
    ruta = next(os.path.join(carpeta, clave + suf) for suf in ("_gpt.jpg", "_hd.jpg", ".webp")
                if os.path.exists(os.path.join(carpeta, clave + suf)))
    im = cv2.cvtColor(np.array(Image.open(ruta).convert("RGB")), cv2.COLOR_RGB2BGR)
    h, w = im.shape[:2]
    e = max(1, w // 480)  # escala de los pasos y filtros
    m = np.zeros((h + 2, w + 2), np.uint8)
    flags = 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8)
    for x in range(0, w, 6 * e):
        for y in (0, 2 * e):
            if m[y + 1, x + 1] == 0:
                cv2.floodFill(im, m, (x, y), 0, (tol,) * 3, (tol,) * 3, flags)
    for y in range(0, h - 10 * e, 6 * e):
        for x in (0, w - 1):
            if m[y + 1, x + 1] == 0:
                cv2.floodFill(im, m, (x, y), 0, (tol,) * 3, (tol,) * 3, flags)
    fondo = m[1:-1, 1:-1]
    alfa = 255 - fondo
    alfa = cv2.morphologyEx(alfa, cv2.MORPH_OPEN, np.ones((3 * e, 3 * e), np.uint8))
    # las camisetas negras se confunden con el fondo en los bordes: se cierran las muescas del contorno
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21 * e, 21 * e))
    alfa = cv2.morphologyEx(alfa, cv2.MORPH_CLOSE, k)
    # solo la silueta principal, sin islas sueltas
    n, lab, st, _ = cv2.connectedComponentsWithStats(alfa)
    if n > 1:
        mayor = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        alfa = np.where(lab == mayor, 255, 0).astype(np.uint8)
    alfa = cv2.GaussianBlur(alfa, (4 * e + 1, 4 * e + 1), 0)
    # quitar el tinte morado del borde (descontaminar): donde el alfa es parcial, se resta el color de fondo
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
    a = (alfa.astype(np.float32) / 255)[..., None]
    bg = np.array(FONDO_FOTO, np.float32)
    limpio = np.where(a > 0.05, (rgb - bg * (1 - a)) / np.maximum(a, 0.05), rgb)
    limpio = np.clip(limpio, 0, 255).astype(np.uint8)
    out = Image.fromarray(np.dstack([limpio, alfa]), "RGBA")
    return out


def _brillo(im, cx, cy, r, color, alfa):
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alfa,))
    capa = capa.filter(ImageFilter.GaussianBlur(r * 0.45))
    im.alpha_composite(capa)


ALINEACION = [("desz", "DESZ", "Jungla"), ("instnct", "INSTNCT", "Experiencia"), ("junn", "JUNN", "Capitán"),
              ("panini", "PANINI.", "Oro"), ("ricky", "RICKY", "Roamer")]


def escena(w=W, h=H, base=812, centros=None, tams=None):
    """Fondo de marca (azul NPC con luz naranja y franjas de las banderas) y los cinco en alineación,
    el capitán al centro y delante. Devuelve RGB."""
    import numpy as np
    im = Image.new("RGBA", (w, h), I.NAVY + (255,))
    # degradado vertical sutil
    g = np.linspace(0, 1, h)[:, None]
    arr = (np.array(I.NAVY) * (1 - g * 0.35) + np.array((14, 40, 92)) * (g * 0.35)).astype(np.uint8)
    im = Image.fromarray(np.repeat(arr[:, None, :], w, axis=1).reshape(h, w, 3)).convert("RGBA")
    # franjas diagonales en los colores de RD y Turquía, muy tenues
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for i, col in enumerate([AZUL_RD, (255, 255, 255), ROJO_RD]):
        x = -200 + i * 70
        d.polygon([(x, h), (x + 60, h), (x + 60 + h * 0.55, 0), (x + h * 0.55, 0)], fill=col + (38,))
    for i, col in enumerate([ROJO_TR, (255, 255, 255)]):
        x = w + 60 - i * 70
        d.polygon([(x, h), (x - 60, h), (x - 60 - h * 0.55, 0), (x - h * 0.55, 0)], fill=col + (34,))
    im.alpha_composite(capa)
    _brillo(im, w // 2, int(base * 0.55), int(w * 0.42), I.NARANJA, 110)
    centros = centros or [0.15, 0.32, 0.5, 0.68, 0.85]
    tams = tams or [0.50, 0.55, 0.62, 0.55, 0.50]
    orden = [0, 4, 1, 3, 2]  # de atrás hacia delante
    for k in orden:
        clave = ALINEACION[k][0]
        r = recorte(clave)
        lado = int(w * tams[k])
        r = r.resize((lado, lado), Image.LANCZOS)
        if k != 2:  # los de atrás, un poco más oscuros para dar profundidad
            oscuro = Image.new("RGBA", r.size, (7, 22, 52, 0))
            a = r.split()[3].point(lambda v: int(v * 0.28))
            oscuro.putalpha(a)
            r = Image.alpha_composite(r, oscuro)
        x = int(w * centros[k] - lado / 2)
        im.alpha_composite(r, (x, base - lado))
    # fundido inferior para que los cuerpos entren al titular sin corte
    fund = Image.new("RGBA", (w, 160), (0, 0, 0, 0))
    fa = np.linspace(0, 255, 160).astype(np.uint8)
    fund.putalpha(Image.fromarray(np.repeat(fa[:, None], w, axis=1)))
    fund = Image.composite(Image.new("RGBA", (w, 160), I.NAVY + (255,)), fund, fund.split()[3])
    im.alpha_composite(fund, (0, base - 150))
    if base < h:
        ImageDraw.Draw(im).rectangle([0, base + 10, w, h], fill=I.NAVY)
    return im.convert("RGB")


def nombres(im, base, w=W, centros=None, y=None, tam=28):
    d = ImageDraw.Draw(im)
    centros = centros or [0.15, 0.32, 0.5, 0.68, 0.85]
    y = y or base - 40
    for k, (_, nick, rol) in enumerate(ALINEACION):
        cx = int(w * centros[k])
        d.text((cx, y), nick, font=I.fuente(I.TITULAR, tam if k != 2 else tam + 6), fill=I.NARANJA if k == 2 else "white", anchor="mm")
        d.text((cx, y + tam * 0.95), rol, font=I.fuente(I.INTER["m"], int(tam * 0.68)), fill=(225, 231, 242), anchor="mm")


def feed_alineacion(naranja, blanco, pie, etiqueta="ESPORTS"):
    BASE = 790
    fondo = escena(base=BASE)
    im = I.pieza_impacto(fondo, naranja, blanco, etiqueta)
    im.paste(escena(base=BASE).crop((0, 0, W, BASE + 8)), (0, 0))  # la escena por encima de los degradados
    I._logo_en(im, 56, 48, 132)
    I._pildora(im, etiqueta, W - 56, 64)
    nombres(im, BASE, y=BASE - 62)
    pie_derecho(im, pie)
    return im


def destacada_alineacion():
    w, h = 1200, 675
    BASE = 640
    im = escena(w, h, base=BASE, tams=[0.36, 0.40, 0.46, 0.40, 0.36])
    nombres(im, BASE, w=w, y=BASE - 36, tam=26)
    return im


# ---- Identidad del evento (WEC26 Banten): key visual, logo y banderas oficiales de wec.iesf.org ----
MARCA = os.path.join(RAIZ, "fotos", "wec26", "marca")
ROJO_WEC = (218, 28, 92)   # #da1c5c, color principal de la web del WEC26


def _kv(w, h, foco_y=0.30):
    """Key visual vertical del WEC26 (torre-trofeo, banderines, batik) recortado al tamaño pedido."""
    import numpy as np
    kv = Image.open(os.path.join(MARCA, "kv-m-1280.webp")).convert("RGB")
    esc = w / kv.width
    kv = kv.resize((w, round(kv.height * esc)), Image.LANCZOS)
    y0 = int(max(0, min(kv.height - h, kv.height * foco_y - h * 0.35)))
    kv = kv.crop((0, y0, w, y0 + h))
    # el KV es muy claro: se oscurece y se lleva hacia el azul de NPC abajo para que mande el titular
    arr = np.asarray(kv).astype(np.float32)
    navy = np.array(I.NAVY, np.float32)
    lum = (arr @ np.array([0.299, 0.587, 0.114], np.float32) / 255)[..., None]
    g = np.linspace(0, 1, h)[:, None, None]
    # los blancos del KV se van al azul de NPC y los rojos/negros se conservan (el rojo es la marca del evento)
    peso = np.clip(0.88 - 0.70 * lum ** 1.4 - 0.15 * g, 0.12, 1)
    arr = arr * peso + navy * (1 - peso)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def _logo_wec(ancho):
    lg = Image.open(os.path.join(MARCA, "logo-wec26-white.webp")).convert("RGBA")
    return lg.resize((ancho, round(lg.height * ancho / lg.width)), Image.LANCZOS)


def _bandera_of(cod, ancho):
    b = Image.open(os.path.join(MARCA, f"{cod}-144.webp")).convert("RGB")
    return b.resize((ancho, round(b.height * ancho / b.width)), Image.LANCZOS)


def escena_wec(w=W, h=H, base=812, centros=None, tams=None):
    import numpy as np
    im = _kv(w, h).convert("RGBA")
    _brillo(im, w // 2, int(base * 0.58), int(w * 0.38), I.NARANJA, 70)
    centros = centros or [0.15, 0.32, 0.5, 0.68, 0.85]
    tams = tams or [0.50, 0.55, 0.62, 0.55, 0.50]
    for k in [0, 4, 1, 3, 2]:
        r = recorte(ALINEACION[k][0])
        lado = int(w * tams[k])
        r = r.resize((lado, lado), Image.LANCZOS)
        if k != 2:
            oscuro = Image.new("RGBA", r.size, I.NAVY + (0,))
            oscuro.putalpha(r.split()[3].point(lambda v: int(v * 0.22)))
            r = Image.alpha_composite(r, oscuro)
        im.alpha_composite(r, (int(w * centros[k] - lado / 2), base - lado))
    fund = Image.new("RGBA", (w, 260), I.NAVY + (0,))
    curva = (np.linspace(0, 1, 260) ** 0.8 * 255).astype(np.uint8)
    fund.putalpha(Image.fromarray(np.repeat(curva[:, None], w, axis=1)))
    im.alpha_composite(fund, (0, base - 250))
    if base < h:
        ImageDraw.Draw(im).rectangle([0, base + 10, w, h], fill=I.NAVY)
    return im.convert("RGB")


def feed_wec(naranja, blanco, pie, etiqueta="ESPORTS"):
    BASE = 790
    im = I.pieza_impacto(escena_wec(base=BASE), naranja, blanco, etiqueta)
    im.paste(escena_wec(base=BASE).crop((0, 0, W, BASE + 8)), (0, 0))
    # franja superior oscura para que lean los logos sobre el KV
    import numpy as np
    top = Image.new("RGBA", (W, 190), I.NAVY + (0,))
    top.putalpha(Image.fromarray(np.repeat(np.linspace(200, 0, 190).astype(np.uint8)[:, None], W, axis=1)))
    im = im.convert("RGBA"); im.alpha_composite(top, (0, 0)); im = im.convert("RGB")
    I._logo_en(im, 56, 48, 132)
    I._pildora(im, etiqueta, W - 56, 64)
    lg = _logo_wec(250)
    im.paste(lg, ((W - lg.width) // 2, 44), lg)          # logo del evento al centro
    nombres(im, BASE, y=BASE - 62)
    # banderas oficiales RD vs TUR sobre el acento naranja del titular
    d = ImageDraw.Draw(im)
    rd, tr = _bandera_of("DO", 66), _bandera_of("TR", 66)
    x = W - 64 - 66 * 2 - 70
    im.paste(rd, (x, 806)); im.paste(tr, (x + 66 + 70, 806))
    d.text((x + 66 + 35, 806 + rd.height // 2), "VS", font=I.fuente(I.TITULAR, 30), fill="white", anchor="mm")
    pie_derecho(im, pie)
    return im


def destacada_wec():
    w, h, BASE = 1200, 675, 640
    im = escena_wec(w, h, base=BASE, tams=[0.36, 0.40, 0.46, 0.40, 0.36])
    lg = _logo_wec(230)
    im.paste(lg, ((w - lg.width) // 2, 24), lg)
    nombres(im, BASE, w=w, y=BASE - 36, tam=26)
    return im


def feed_fecha(lineas_naranja, lineas_blancas, fecha, hora, nota_hora="HORA RD", etiqueta="ESPORTS",
               antetitulo="MUNDIAL IESF · MOBILE LEGENDS · GRUPO B", rival="TR"):
    """Versión con la fecha protagonista: franja roja del evento con día y hora en grande."""
    import numpy as np
    BASE = 790
    im = escena_wec(base=BASE).convert("RGBA")
    top = Image.new("RGBA", (W, 190), I.NAVY + (0,))
    top.putalpha(Image.fromarray(np.repeat(np.linspace(200, 0, 190).astype(np.uint8)[:, None], W, axis=1)))
    im.alpha_composite(top, (0, 0))
    im = im.convert("RGB")
    I._logo_en(im, 56, 48, 132)
    I._pildora(im, etiqueta, W - 56, 64)
    lg = _logo_wec(250)
    im.paste(lg, ((W - lg.width) // 2, 44), lg)
    nombres(im, BASE, y=BASE - 62)
    d = ImageDraw.Draw(im)
    # antetítulo + banderas
    d.rectangle([64, 812, 184, 824], fill=I.NARANJA)
    d.text((64, 852), antetitulo, font=I.fuente(I.INTER["b"], 25), fill=(225, 231, 242), anchor="lm")
    rd, tr = _bandera_of("DO", 60), _bandera_of(rival, 60)
    x = W - 64 - 60 * 2 - 62
    im.paste(rd, (x, 832)); im.paste(tr, (x + 60 + 62, 832))
    d.text((x + 60 + 31, 832 + rd.height // 2), "VS", font=I.fuente(I.TITULAR, 28), fill="white", anchor="mm")
    # titular (tamaño fijo, 3 líneas)
    y = 880
    for t, c in [(l, I.NARANJA) for l in lineas_naranja] + [(l, (255, 255, 255)) for l in lineas_blancas]:
        tam = 90
        while d.textlength(t.upper(), font=I.fuente(I.TITULAR, tam)) > W - 128:
            tam -= 2
        d.text((64, y + 90 * 0.8), t.upper(), font=I.fuente(I.TITULAR, tam), fill=c, anchor="ls")
        y += 92
    # la fecha, protagonista: franja con el rojo del WEC26
    y0, y1 = 1190, 1300
    d.rounded_rectangle([56, y0, W - 56, y1], 22, fill=ROJO_WEC)
    fd = I.fuente(I.TITULAR, 64)
    d.text((92, (y0 + y1) // 2 + 2), fecha.upper(), font=fd, fill="white", anchor="lm")
    xh = W - 92
    d.text((xh, (y0 + y1) // 2 - 12), hora.upper(), font=I.fuente(I.TITULAR, 56), fill="white", anchor="rm")
    d.text((xh, (y0 + y1) // 2 + 30), nota_hora, font=I.fuente(I.INTER["b"], 20), fill=(255, 226, 234), anchor="rm")
    sep = xh - max(d.textlength(hora.upper(), font=I.fuente(I.TITULAR, 56)), 120) - 34
    d.line([(sep, y0 + 22), (sep, y1 - 22)], fill=(255, 255, 255), width=3)
    d.text((W // 2, 1325), "NPCLATINO.COM", font=I.fuente(I.INTER["b"], 22), fill=I.NARANJA, anchor="mm")
    return im


def perfil_jugador(clave, nick, rol):
    """Imagen destacada del perfil en la web (1200×675): el jugador recortado sobre el key visual del WEC26."""
    w, h = 1200, 675
    im = _kv(w, h, foco_y=0.25).convert("RGBA")
    _brillo(im, 820, 380, 330, I.NARANJA, 70)
    r = recorte(clave).resize((640, 640), Image.LANCZOS)
    im.alpha_composite(r, (500, h - 640))
    im = im.convert("RGB")
    d = ImageDraw.Draw(im)
    lg = _logo_wec(220)
    im.paste(lg, (64, 52), lg)
    tam = 110
    while d.textlength(nick.upper(), font=I.fuente(I.TITULAR, tam)) > 470:
        tam -= 4
    d.rectangle([64, 300, 184, 312], fill=I.NARANJA)
    d.text((64, 340 + tam * 0.8), nick.upper(), font=I.fuente(I.TITULAR, tam), fill=I.NARANJA, anchor="ls")
    d.text((66, 340 + tam + 34), rol.upper(), font=I.fuente(I.INTER["b"], 30), fill="white", anchor="ls")
    rd = _bandera_of("DO", 72)
    im.paste(rd, (66, 340 + tam + 62))
    d.text((66 + 72 + 16, 340 + tam + 62 + rd.height // 2), "SELECCIÓN DOMINICANA", font=I.fuente(I.INTER["b"], 22),
           fill=(225, 231, 242), anchor="lm")
    return im


def bajar_bandera(cod):
    """Banderas oficiales del WEC26 para otros rivales (MY, MM, ID, EG, KH, NP...)."""
    import urllib.request
    ruta = os.path.join(MARCA, f"{cod}-144.webp")
    if not os.path.exists(ruta):
        urllib.request.urlretrieve(f"https://wec.iesf.org/flags/hd/{cod}-144.webp", ruta)
    return ruta


def feed_resultado(rd_pts, rival_pts, rival_cod, lineas_naranja, lineas_blancas, estado, detalle,
                   antetitulo="MUNDIAL IESF · MOBILE LEGENDS · GRUPO B"):
    """Post de resultado: la franja roja lleva el marcador (RD primero) y lo que sigue.
    Ej.: feed_resultado(2, 1, "TR", ["¡RD sigue vivo!"], ["2-1 a Turquía", "en el Mundial"], "RD 2-1 TUR", "7:00 AM · DECISIVO")"""
    bajar_bandera(rival_cod)
    return feed_fecha(lineas_naranja, lineas_blancas, estado, detalle.split("·")[0].strip(),
                      nota_hora=(detalle.split("·")[1].strip() if "·" in detalle else ""), antetitulo=antetitulo,
                      rival=rival_cod)


def destacada_vs(rival="TR", texto_rival="TURQUÍA", fecha="JUEVES 17 · 5:00 AM (HORA RD)"):
    """Destacada de previa (1200×675), distinta de la del artículo: la selección a la izquierda,
    la bandera del rival ondeando a la derecha y el VS en el centro."""
    import numpy as np
    w, h, BASE = 1200, 675, 600
    im = _kv(w, h, foco_y=0.22).convert("RGBA")
    # bandera del rival grande a la derecha, dibujada en vector (la oficial es de 144 px)
    if rival == "TR":
        b = bandera_tr(620, 413).convert("RGBA")
    else:
        b = Image.open(bajar_bandera(rival)).convert("RGBA").resize((620, 413), Image.LANCZOS)
    b = b.rotate(-6, expand=True, resample=Image.BICUBIC)
    m = Image.new("L", b.size, 0)
    g = np.linspace(0, 1, b.size[0])[None, :] ** 0.7
    m = Image.fromarray((np.repeat(g, b.size[1], axis=0) * 210).astype(np.uint8))
    m = Image.composite(m, Image.new("L", b.size, 0), b.split()[3])
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    capa.paste(b, (w - b.size[0] + 60, 70), m)
    im.alpha_composite(capa)
    # la selección, más compacta, a la izquierda
    centros = [0.10, 0.22, 0.34, 0.46, 0.58]
    tams = [0.30, 0.33, 0.37, 0.33, 0.30]
    for k in [0, 4, 1, 3, 2]:
        r = recorte(ALINEACION[k][0])
        lado = int(w * tams[k])
        r = r.resize((lado, lado), Image.LANCZOS)
        if k != 2:
            osc = Image.new("RGBA", r.size, I.NAVY + (0,))
            osc.putalpha(r.split()[3].point(lambda v: int(v * 0.22)))
            r = Image.alpha_composite(r, osc)
        im.alpha_composite(r, (int(w * centros[k] - lado / 2), BASE - lado))
    fund = Image.new("RGBA", (w, 140), I.NAVY + (0,))
    fund.putalpha(Image.fromarray(np.repeat((np.linspace(0, 1, 140) ** 0.8 * 255).astype(np.uint8)[:, None], w, axis=1)))
    im.alpha_composite(fund, (0, BASE - 130))
    im = im.convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([0, BASE + 10, w, h], fill=I.NAVY)
    # VS al centro-derecha
    cx, cy = 905, 250
    d.ellipse([cx - 78, cy - 78, cx + 78, cy + 78], fill=I.NAVY, outline="white", width=6)
    d.text((cx, cy + 4), "VS", font=I.fuente(I.TITULAR, 78), fill=I.NARANJA, anchor="mm")
    d.text((w - 56, 470), texto_rival, font=I.fuente(I.TITULAR, 64), fill="white", anchor="rs")
    lg = _logo_wec(200)
    im.paste(lg, (w - 56 - lg.width, 40), lg)
    d.text((56, BASE + 42), "RD", font=I.fuente(I.TITULAR, 40), fill=I.NARANJA, anchor="lm")
    d.text((56 + d.textlength("RD ", font=I.fuente(I.TITULAR, 40)), BASE + 42), "· SELECCIÓN DOMINICANA",
           font=I.fuente(I.INTER["b"], 22), fill=(225, 231, 242), anchor="lm")
    d.rounded_rectangle([w - 56 - 420, BASE + 16, w - 56, BASE + 66], 14, fill=ROJO_WEC)
    d.text((w - 56 - 210, BASE + 42), fecha, font=I.fuente(I.INTER["b"], 22), fill="white", anchor="mm")
    return im
