"""Sistema de portadas variadas para el feed de NPC Latino (dic 2026).

Idea (referencia: feed de IGN): misma tipografía y los mismos elementos en todas las piezas, pero el color de
fondo sale de la foto y el acomodo cambia entre varios diseños. El feed se ve variado y a la vez armónico.
Diseños: «arriba» (titular arriba, foto abajo), «abajo» (foto arriba, titular abajo), «circulos» (foto + caras
en círculo para duelos), «completa» (foto entera con degradado del color de la foto).
"""
import colorsys
import os

from PIL import Image, ImageDraw, ImageFilter, ImageOps

RAIZ = os.path.join(os.path.dirname(__file__), "..", "plantilla")
W, H = 1080, 1350
NARANJA = (255, 106, 19)
BLANCO = (255, 255, 255)
DISENOS = ["arriba", "completa", "abajo", "circulos"]


def _f(nombre, tam):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(RAIZ, nombre), tam)


TIT = "BasementGrotesque-Black.otf"
INTER_B = "Inter-Bold.otf"
INTER_M = "Inter-Medium.otf"


def color_de(foto):
    """Color dominante y vivo de la foto, oscurecido para que el texto blanco se lea."""
    p = foto.convert("RGB").resize((72, 72))
    cubos = {}
    for r, g, b in p.getdata():
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < 0.35 or v < 0.25:
            continue
        k = int(h * 24) % 24
        peso = s * v
        c = cubos.setdefault(k, [0, 0, 0, 0])
        c[0] += r * peso; c[1] += g * peso; c[2] += b * peso; c[3] += peso
    if not cubos:
        return (22, 30, 52)
    r, g, b, w = max(cubos.values(), key=lambda c: c[3])
    h, s, v = colorsys.rgb_to_hsv(r / w / 255, g / w / 255, b / w / 255)
    r, g, b = colorsys.hsv_to_rgb(h, min(0.85, max(0.55, s)), 0.42)
    return (int(r * 255), int(g * 255), int(b * 255))


def acento_para(fondo):
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in fondo))
    return (255, 214, 64) if 0.0 <= h <= 0.12 or h >= 0.95 else NARANJA  # sobre rojo/naranja, amarillo


def _cubrir(foto, size, centro=(0.5, 0.4)):
    return ImageOps.fit(foto.convert("RGB"), size, Image.LANCZOS, centering=centro)


def _fundido(im, y0, y1, color, desde_alfa, hasta_alfa):
    capa = Image.new("RGBA", (W, y1 - y0))
    d = ImageDraw.Draw(capa)
    for i in range(y1 - y0):
        a = int(desde_alfa + (hasta_alfa - desde_alfa) * i / max(1, y1 - y0 - 1))
        d.line([(0, i), (W, i)], fill=color + (a,))
    im.paste(capa, (0, y0), capa)


def _envolver(d, palabras, f, ancho):
    lineas, actual, w = [], [], 0
    esp = d.textlength(" ", font=f)
    for pal, col in palabras:
        lw = d.textlength(pal, font=f)
        if actual and w + esp + lw > ancho:
            lineas.append(actual); actual, w = [], 0
        actual.append((pal, col, lw)); w += (esp if w else 0) + lw
    if actual:
        lineas.append(actual)
    return lineas, esp


def _titular(d, acento, naranja, blanco, caja, alinear="c", max_lineas=4, tam_max=104):
    x0, y0, x1, y1 = caja
    palabras = [(p, acento) for p in naranja.upper().split()] + [(p, BLANCO) for p in blanco.upper().split()]
    for tam in range(tam_max, 40, -4):
        f = _f(TIT, tam)
        lineas, esp = _envolver(d, palabras, f, x1 - x0)
        alto = tam * 1.02 * len(lineas)
        if len(lineas) <= max_lineas and alto <= (y1 - y0):
            break
    y = y0 + ((y1 - y0) - alto) / 2
    for li in lineas:
        tot = sum(l for _, _, l in li) + esp * (len(li) - 1)
        x = x0 + ((x1 - x0) - tot) / 2 if alinear == "c" else x0
        for pal, col, lw in li:
            d.text((x, y + tam * 0.84), pal, font=f, fill=col, anchor="ls")
            x += lw + esp
        y += tam * 1.02
    return y


def _etiqueta(d, texto, x, y, acento, alinear="c"):
    t = "  ".join(texto.upper())
    f = _f(INTER_B, 20)
    d.text((x, y), t, font=f, fill=acento, anchor="mm" if alinear == "c" else "lm")


def _pie(d, texto, x, y, alinear="c"):
    f = _f(INTER_M, 21)
    d.text((x, y), texto.upper(), font=f, fill=(235, 238, 245), anchor="mm" if alinear == "c" else "lm")


def _insignia(im, x, y, d_=92):
    logo = Image.open(os.path.join(RAIZ, "logo.png")).convert("RGBA")
    lw = int(d_ * 0.74)
    logo = logo.resize((lw, round(logo.size[1] * lw / logo.size[0])), Image.LANCZOS)
    c = Image.new("RGBA", (d_, d_), (0, 0, 0, 0))
    ImageDraw.Draw(c).ellipse([0, 0, d_ - 1, d_ - 1], fill=(10, 16, 32, 230))
    c.paste(logo, ((d_ - lw) // 2, (d_ - logo.size[1]) // 2), logo)
    im.paste(c, (x, y), c)


def _circulo(im, foto, cx, cy, r, centro=(0.5, 0.35), borde=BLANCO):
    cara = _cubrir(foto, (2 * r, 2 * r), centro)
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=borde)
    im.paste(cara, (cx - r, cy - r), m)


def portada(diseno, foto, naranja, blanco, etiqueta="NOTICIAS", pie="NPC LATINO", caras=None, centro=(0.5, 0.4)):
    fondo = color_de(foto)
    acento = acento_para(fondo)
    im = Image.new("RGB", (W, H), fondo)
    d = ImageDraw.Draw(im)
    if diseno == "arriba":
        ph = _cubrir(foto, (W, 820), centro)
        im.paste(ph, (0, H - 820))
        _fundido(im, H - 820, H - 520, fondo, 255, 0)
        d = ImageDraw.Draw(im)
        _etiqueta(d, etiqueta, W / 2, 96, acento)
        yfin = _titular(d, acento, naranja, blanco, (70, 130, W - 70, 470))
        _pie(d, pie, W / 2, yfin + 34)
    elif diseno == "abajo":
        ph = _cubrir(foto, (W, 860), centro)
        im.paste(ph, (0, 0))
        _fundido(im, 560, 860, fondo, 0, 255)
        d = ImageDraw.Draw(im)
        _etiqueta(d, etiqueta, W / 2, 900, acento)
        yfin = _titular(d, acento, naranja, blanco, (70, 930, W - 70, 1230))
        _pie(d, pie, W / 2, min(1290, yfin + 34))
    elif diseno == "circulos":
        ph = _cubrir(foto, (W, 780), centro)
        im.paste(ph, (0, 0))
        _fundido(im, 560, 780, fondo, 0, 255)
        if caras:
            r = 150
            pos = [(250, 760), (W - 250, 760)] if len(caras) > 1 else [(W // 2, 760)]
            for (cx, cy), (img, c) in zip(pos, caras):
                _circulo(im, img, cx, cy, r, c, acento)
            if len(caras) > 1:
                d = ImageDraw.Draw(im)
                d.text((W / 2, 768), "VS", font=_f(TIT, 74), fill=BLANCO, anchor="mm", stroke_width=4, stroke_fill=fondo)
        d = ImageDraw.Draw(im)
        _etiqueta(d, etiqueta, W / 2, 960, acento)
        yfin = _titular(d, acento, naranja, blanco, (70, 990, W - 70, 1240), max_lineas=3, tam_max=92)
        _pie(d, pie, W / 2, min(1290, yfin + 30))
    else:  # completa
        ph = _cubrir(foto, (W, H), centro)
        im.paste(ph, (0, 0))
        _fundido(im, 420, 900, fondo, 0, 235)
        _fundido(im, 900, H, fondo, 235, 255)
        d = ImageDraw.Draw(im)
        _etiqueta(d, etiqueta, 70, 880, acento, "l")
        yfin = _titular(d, acento, naranja, blanco, (70, 910, W - 70, 1220), alinear="l")
        _pie(d, pie, 70, min(1290, yfin + 34), "l")
    _insignia(im, W - 92 - 36, 36)
    return im
