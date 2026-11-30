"""Pieza de Instagram en la plantilla de noticias de NPC Latino (1080×1350).

Si existe plantilla/fondo.png (el fondo exportado del diseño original, sin foto ni titular), se usa tal cual.
Si no, se dibuja una versión fiel con los mismos elementos: fondo azul con pinceladas, etiqueta naranja,
foto con esquinas redondeadas y franja blanca, logo, titular naranja/blanco, pie y franja naranja.
"""
import io
import os
import random

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

RAIZ = os.path.join(os.path.dirname(__file__), "..", "plantilla")
W, H = 1080, 1350
AZUL = (6, 76, 156)
AZUL_CLARO = (52, 112, 196)
AZUL_OSCURO = (8, 52, 110)
NARANJA = (255, 106, 19)
BLANCO = (255, 255, 255)
FOTO = (60, 110, 1020, 810)  # caja de la foto
RADIO = 28
CAJA = (64, 108, 1025, 806)  # caja de la foto en plantilla/fondo.png
PILDORA = (419, 84, 666, 130)  # etiqueta «NOTICIAS» en plantilla/fondo.png


TITULAR = "BasementGrotesque-Black.otf"   # titular (tipografía de la marca)
DETALLE = "MonaspaceKrypton-ExtraLight.otf"  # etiqueta y pie


def fuente(archivo, tam):
    return ImageFont.truetype(os.path.join(RAIZ, archivo), tam)


def _fondo():
    rnd = random.Random(7)
    im = Image.new("RGB", (W, H), AZUL)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(900):  # pinceladas
        x, y = rnd.randint(-100, W), rnd.randint(-100, H)
        largo, ancho = rnd.randint(40, 220), rnd.randint(2, 7)
        dx = largo * rnd.uniform(0.6, 1.0)
        dy = largo * rnd.uniform(-0.5, 0.5)
        color = AZUL_CLARO + (rnd.randint(40, 120),) if rnd.random() < 0.6 else AZUL_OSCURO + (rnd.randint(60, 140),)
        d.line([(x, y), (x + dx, y + dy)], fill=color, width=ancho)
    capa = capa.filter(ImageFilter.GaussianBlur(0.8))
    im.paste(capa, (0, 0), capa)
    d = ImageDraw.Draw(im)
    # cuadrícula abajo a la derecha
    for i in range(0, 260, 22):
        d.line([(W - 260 + i, H - 190), (W - 260 + i, H)], fill=(70, 120, 200), width=1)
        d.line([(W - 260, H - 190 + i), (W, H - 190 + i)], fill=(70, 120, 200), width=1)
    # barras blancas a la derecha
    for k, (y, largo) in enumerate([(420, 95), (452, 70), (484, 95), (516, 45)]):
        d.rectangle([W - largo, y, W, y + 14], fill=BLANCO)
    # radar naranja arriba a la izquierda
    cx, cy = 62, 112
    for r in (70, 52, 36):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NARANJA, width=3)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=NARANJA)
    return im


def _franja_naranja(im):
    d = ImageDraw.Draw(im)
    d.polygon([(0, 1196), (300, 1222), (700, 1290), (1080, 1350), (0, 1350)], fill=NARANJA)


def _foto(im, foto):
    x0, y0, x1, y1 = FOTO
    ph = ImageOps.fit(foto.convert("RGB"), (x1 - x0, y1 - y0), Image.LANCZOS, centering=(0.5, 0.3))
    mascara = Image.new("L", ph.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, ph.size[0] - 1, ph.size[1] - 1], RADIO, fill=255)
    im.paste(ph, (x0, y0), mascara)
    # franja blanca diagonal (como en el diseño original)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.polygon([(330, 0), (1080, 140), (1080, 205), (380, 40)], fill=(255, 255, 255, 245))
    d.polygon([(760, 150), (1080, 222), (1080, 238), (790, 170)], fill=(255, 255, 255, 230))
    im.paste(capa, (0, 0), capa)


def _etiqueta(im, texto):
    d = ImageDraw.Draw(im)
    f = fuente(TITULAR, 26)
    t = " ".join(texto.upper())
    ancho = d.textlength(t, font=f) + 70
    x0 = (W - ancho) / 2
    d.rounded_rectangle([x0, 92, x0 + ancho, 136], 22, fill=NARANJA)
    d.text((W / 2, 114), t, font=f, fill=BLANCO, anchor="mm")


def _logo(im):
    logo = Image.open(os.path.join(RAIZ, "logo.png")).convert("RGBA")
    ancho = 150
    logo = logo.resize((ancho, round(logo.size[1] * ancho / logo.size[0])), Image.LANCZOS)
    im.paste(logo, ((W - ancho) // 2, 840), logo)


def _titular(im, naranja, blanco):
    """Titular en mayúsculas: primero la parte naranja y sigue la blanca, centrado, ajustando el tamaño."""
    d = ImageDraw.Draw(im)
    palabras = [(w, NARANJA) for w in naranja.upper().split()] + [(w, BLANCO) for w in blanco.upper().split()]
    for tam in range(62, 34, -2):
        f = fuente(TITULAR, tam)
        esp = d.textlength(" ", font=f)
        lineas, actual, ancho = [], [], 0
        for w, c in palabras:
            lw = d.textlength(w, font=f)
            if actual and ancho + esp + lw > 940:
                lineas.append(actual)
                actual, ancho = [], 0
            actual.append((w, c, lw))
            ancho += (esp if len(actual) > 1 else 0) + lw
        if actual:
            lineas.append(actual)
        alto = len(lineas) * tam * 1.12
        if len(lineas) <= 3 and alto <= 260:
            break
    y = 1100 - alto / 2 + tam * 0.56
    for linea in lineas:
        total = sum(lw for _, _, lw in linea) + esp * (len(linea) - 1)
        x = (W - total) / 2
        for w, c, lw in linea:
            d.text((x, y), w, font=f, fill=c, anchor="lm")
            x += lw + esp
        y += tam * 1.12


def _pie(im, seccion):
    d = ImageDraw.Draw(im)
    f = fuente(TITULAR, 24)
    d.text((W / 2, 1255), f"NPC LATINO  |  {seccion.upper()}", font=f, fill=BLANCO, anchor="mm")


def bajar_foto(url):
    r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0 (NPC Latino motor)"})
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content))


def _con_plantilla(foto, etiqueta):
    """Usa el fondo exportado del diseño (plantilla/fondo.png) y las franjas que van sobre la foto (encima.png)."""
    im = Image.open(os.path.join(RAIZ, "fondo.png")).convert("RGB")
    x0, y0, x1, y1 = CAJA
    ph = ImageOps.fit(foto.convert("RGB"), (x1 - x0, y1 - y0), Image.LANCZOS, centering=(0.5, 0.3))
    mascara = Image.new("L", ph.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, ph.size[0] - 1, ph.size[1] - 1], 46, fill=255)
    im.paste(ph, (x0, y0), mascara)
    encima = Image.open(os.path.join(RAIZ, "encima.png")).convert("RGBA")
    im.paste(encima, (0, 0), encima)
    # la etiqueta «NOTICIAS» de la plantilla va por encima de la foto
    fondo = Image.open(os.path.join(RAIZ, "fondo.png")).convert("RGB")
    px0, py0, px1, py1 = PILDORA
    m = Image.new("L", (px1 - px0, py1 - py0), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, px1 - px0 - 1, py1 - py0 - 1], 20, fill=255)
    im.paste(fondo.crop(PILDORA), (px0, py0), m)
    if etiqueta.upper() != "NOTICIAS":  # la plantilla ya trae «NOTICIAS»
        _etiqueta(im, etiqueta)
    return im


def pieza(foto, naranja, blanco, etiqueta="NOTICIAS", seccion="ESPORTS"):
    """Devuelve el PNG (bytes) listo para Instagram."""
    if os.path.exists(os.path.join(RAIZ, "fondo.png")):
        im = _con_plantilla(foto, etiqueta)
    else:
        im = _fondo()
        _franja_naranja(im)
        _foto(im, foto)
        _etiqueta(im, etiqueta)
        _logo(im)
    _titular(im, naranja, blanco)
    _pie(im, seccion)
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()
