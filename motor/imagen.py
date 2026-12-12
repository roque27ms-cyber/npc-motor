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
        if len(lineas) <= 3 and alto <= 260 and _ancho_max(lineas, esp) <= 940:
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


NAVEGADOR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                           "Chrome/131.0 Safari/537.36", "Accept": "image/avif,image/webp,image/*,*/*;q=0.8"}


def bajar_foto(url):
    """Baja la foto. Algunos sitios (p. ej. Capcom) rechazan descargas automáticas: si falla, se pide a través
    de un proxy público de imágenes (images.weserv.nl), que además la entrega en JPEG."""
    from urllib.parse import quote
    errores = []
    for intento in (url, "https://images.weserv.nl/?w=1600&output=jpg&q=88&url=" + quote(url.split("://", 1)[-1], safe="")):
        try:
            r = requests.get(intento, timeout=40, headers=NAVEGADOR)
            r.raise_for_status()
            im = Image.open(io.BytesIO(r.content))
            im.load()
            return im
        except Exception as e:
            errores.append(f"{e.__class__.__name__}")
    raise RuntimeError(f"no se pudo bajar la foto ({', '.join(errores)}): {url[:120]}")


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


# ======================= Plantillas alternas (se rotan con la clásica) =======================
# «impacto»: foto a sangre con titular gigante abajo (estilo portada de medio deportivo / Dexerto).
# «post»: tarjeta tipo publicación de red social de @npclatino con la foto debajo (formato muy compartido).
PLANTILLAS = ["clasica", "impacto", "post", "arriba", "completa", "abajo", "circulos"]  # se pueden pedir con «plantilla»
# Desde el 12 dic 2026 (pedido de Roque, referencia: feed de IGN): portadas variadas y armónicas (motor/portadas.py).
# Se turnan los diseños y el color de fondo sale de cada foto.
ROTACION = ["arriba", "completa", "abajo"]
NUEVAS = {"arriba", "completa", "abajo", "circulos"}
NAVY = (7, 22, 52)
TEXTO_OSCURO = (15, 20, 30)
GRIS = (96, 104, 118)
INTER = {"r": "Inter-Regular.otf", "m": "Inter-Medium.otf", "b": "Inter-Bold.otf"}


def _cubrir(foto, size, centering=(0.5, 0.35)):
    return ImageOps.fit(foto.convert("RGB"), size, Image.LANCZOS, centering=centering)


def _degradado(im, y0, y1, color, a0, a1):
    """Capa de color que va de opacidad a0 (en y0) a a1 (en y1)."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        a = int(a0 + (a1 - a0) * (t ** 0.9))
        d.line([(0, y), (W, y)], fill=color + (a,))
    im.paste(capa, (0, 0), capa)


def _logo_en(im, x, y, ancho):
    logo = Image.open(os.path.join(RAIZ, "logo.png")).convert("RGBA")
    logo = logo.resize((ancho, round(logo.size[1] * ancho / logo.size[0])), Image.LANCZOS)
    im.paste(logo, (x, y), logo)
    return logo.size


def _pildora(im, texto, x_der, y, fondo=NARANJA, color=BLANCO, tam=24):
    d = ImageDraw.Draw(im)
    f = fuente(TITULAR, tam)
    t = " ".join(texto.upper())
    ancho = d.textlength(t, font=f) + 56
    d.rounded_rectangle([x_der - ancho, y, x_der, y + tam + 22], (tam + 22) // 2, fill=fondo)
    d.text((x_der - ancho / 2, y + (tam + 22) / 2), t, font=f, fill=color, anchor="mm")


def _envolver(d, palabras, f, ancho_max):
    esp = d.textlength(" ", font=f)
    lineas, actual, ancho = [], [], 0
    for w, c in palabras:
        lw = d.textlength(w, font=f)
        if actual and ancho + esp + lw > ancho_max:
            # Equilibrio visual: las palabras cortas («de», «la», «y»…) no se quedan colgando al final de
            # una línea; bajan con la palabra que las sigue («CAMPEÓN / DE LA ERA», no «CAMPEÓN DE / LA ERA»).
            arrastre = []
            while len(actual) > 1 and _corta(actual[-1][0]) and any(not _corta(x[0]) for x in actual[:-1]):
                arrastre.insert(0, actual.pop())
            lineas.append(actual)
            actual = arrastre
            ancho = sum(x[2] for x in actual) + esp * max(len(actual) - 1, 0)
        actual.append((w, c, lw))
        ancho += (esp if len(actual) > 1 else 0) + lw
    if actual:
        lineas.append(actual)
    return lineas, esp


CORTAS = {"de", "del", "la", "las", "el", "los", "y", "e", "o", "u", "a", "al", "en", "con", "por", "para",
          "un", "una", "que", "su", "sus", "lo", "se", "sin", "tu", "mi", "ni", "the", "of", "and", "vs"}


def _desequilibrio(lineas):
    """Cuántas líneas (salvo la última) terminan en palabra corta o son solo palabras cortas."""
    malas = 0
    for k, l in enumerate(lineas):
        if all(_corta(w) for w, _, _ in l):
            malas += 1
        elif k < len(lineas) - 1 and _corta(l[-1][0]):
            malas += 1
    return malas


def _corta(palabra):
    return palabra.strip("¿¡?!.,:;«»\"'").lower() in CORTAS


def _ancho_max(lineas, esp):
    """Ancho de la línea más larga (una palabra sola muy larga puede pasarse del cuadro)."""
    return max((sum(lw for _, _, lw in l) + esp * (len(l) - 1) for l in lineas), default=0)


def _encuadre(foto, size, foco=0.5, zoom=1.0, centro=(0.5, 0.5)):
    """Recorte de la foto para la portada. zoom > 1 acerca la imagen: centro = (x, y) de 0 a 1 dentro del cuadro
    que saldría sin zoom (el mismo que se ve en la vista previa), para dejar solo al protagonista."""
    if zoom <= 1:
        return _cubrir(foto, size, (foco, 0.35))
    foto = foto.convert("RGB")
    sw, sh = foto.size
    w, h = size
    if sw / sh > w / h:
        bw, bh = sh * w / h, sh
        bx, by = (sw - bw) * foco, 0
    else:
        bw, bh = sw, sw * h / w
        bx, by = 0, (sh - bh) * 0.35
    cw, ch = bw / zoom, bh / zoom
    x0 = min(max(bx + centro[0] * bw - cw / 2, 0), sw - cw)
    y0 = min(max(by + centro[1] * bh - ch / 2, 0), sh - ch)
    return foto.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def _encuadre_de(nota):
    return dict(foco=float(nota.get("foco_x", 0.5)), zoom=float(nota.get("zoom", 1) or 1),
                centro=(float(nota.get("zoom_x", 0.5)), float(nota.get("zoom_y", 0.5))))


def pieza_impacto(foto, naranja, blanco, etiqueta="NOTICIAS", desliza=False, foco=0.5, zoom=1.0, centro=(0.5, 0.5)):
    im = _encuadre(foto, (W, H), foco, zoom, centro)
    _degradado(im, 0, 300, NAVY, 170, 0)          # arriba, para que se lea el logo
    _degradado(im, 360, 900, NAVY, 0, 238)        # abajo, para el titular (se lee aunque la foto sea clara)
    _degradado(im, 900, H, NAVY, 238, 250)
    _logo_en(im, 56, 48, 132)
    _pildora(im, etiqueta, W - 56, 64)
    d = ImageDraw.Draw(im)
    palabras = [(w, NARANJA) for w in naranja.upper().split()] + [(w, BLANCO) for w in blanco.upper().split()]
    # Se toma el tamaño más grande que quepa (4 líneas máx.) y, entre ese y unos pasos más chicos, el primero
    # sin palabras cortas colgando ni líneas de una sola palabra corta: el bloque se ve equilibrado.
    opciones = []
    for tam in range(118, 58, -4):
        f = fuente(TITULAR, tam)
        lineas, esp = _envolver(d, palabras, f, W - 128)
        if len(lineas) <= 4 and _ancho_max(lineas, esp) <= W - 128:
            opciones.append((tam, f, lineas, esp))
            if len(opciones) >= 5:
                break
    elegida = next((o for o in opciones if _desequilibrio(o[2]) == 0), opciones[0] if opciones else None)
    if elegida:
        tam, f, lineas, esp = elegida
    alto_linea = tam * 1.02
    y = 1188 - alto_linea * len(lineas)
    d.rectangle([64, y - 34, 184, y - 22], fill=NARANJA)  # acento sobre el titular
    for linea in lineas:
        x = 64
        for w, c, lw in linea:
            d.text((x, y + tam * 0.8), w, font=f, fill=c, anchor="ls")
            x += lw + esp
        y += alto_linea
    fp = fuente(INTER["b"], 26)
    d.text((64, 1262), "NPCLATINO.COM", font=fp, fill=NARANJA, anchor="lm")
    if desliza:  # portada de carrusel: invita a pasar a la siguiente lámina
        _pildora(im, "Desliza  >", W - 64, 1238, fondo=BLANCO, color=NAVY, tam=22)
    else:
        d.text((W - 64, 1262), "Nota completa en el link de la bio", font=fuente(INTER["m"], 26),
               fill=(225, 231, 242), anchor="rm")
    return im


def _palomita(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NARANJA)
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)],
           fill=BLANCO, width=max(3, r // 4), joint="curve")


def pieza_post(foto, titulo, etiqueta="NOTICIAS"):
    # fondo: la textura de la marca, oscurecida
    if os.path.exists(os.path.join(RAIZ, "fondo.png")):
        im = Image.open(os.path.join(RAIZ, "fondo.png")).convert("RGB").filter(ImageFilter.GaussianBlur(6))
        capa = Image.new("RGBA", (W, H), NAVY + (205,))
        im.paste(capa, (0, 0), capa)
    else:
        im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    x0, x1 = 54, W - 54
    pad = 48
    ancho_txt = x1 - x0 - 2 * pad
    # texto de la publicación (titular en tono de oración), se ajusta el tamaño para que quepa
    palabras = [(w, TEXTO_OSCURO) for w in titulo.split()]
    for tam in range(56, 36, -2):
        f = fuente(INTER["m"], tam)
        lineas, esp = _envolver(d, palabras, f, ancho_txt)
        if len(lineas) <= 5 and _ancho_max(lineas, esp) <= ancho_txt:
            break
    alto_txt = len(lineas) * tam * 1.28
    foto_w = x1 - x0 - 2 * pad
    foto_h = 560 if len(lineas) <= 3 else 500
    cab = 112
    alto_card = pad + cab + 26 + alto_txt + 40 + foto_h + 30 + 40 + pad
    y0 = max(70, (H - 80 - alto_card) / 2)
    y1 = y0 + alto_card
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([x0, y0 + 14, x1, y1 + 14], 44, fill=(0, 0, 0, 120))
    sombra = sombra.filter(ImageFilter.GaussianBlur(18))
    im.paste(sombra, (0, 0), sombra)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1, y1], 44, fill=BLANCO)
    # cabecera: avatar, nombre, palomita y usuario
    ax, ay, ar = x0 + pad + 46, y0 + pad + 46, 46
    d.ellipse([ax - ar, ay - ar, ax + ar, ay + ar], fill=AZUL)
    logo = Image.open(os.path.join(RAIZ, "logo.png")).convert("RGBA")
    lw = 70
    logo = logo.resize((lw, round(logo.size[1] * lw / logo.size[0])), Image.LANCZOS)
    im.paste(logo, (int(ax - lw / 2), int(ay - logo.size[1] / 2)), logo)
    fn = fuente(INTER["b"], 38)
    nx = ax + ar + 22
    d.text((nx, ay - 20), "NPC Latino", font=fn, fill=TEXTO_OSCURO, anchor="lm")
    _palomita(d, nx + d.textlength("NPC Latino", font=fn) + 26, ay - 20, 15)
    d.text((nx, ay + 24), f"@npclatino · {etiqueta.capitalize()}", font=fuente(INTER["r"], 28), fill=GRIS, anchor="lm")
    # texto
    y = y0 + pad + cab + 26
    for linea in lineas:
        x = x0 + pad
        for w, c, lw_ in linea:
            d.text((x, y + tam), w, font=f, fill=c, anchor="ls")  # misma línea base para todas las palabras
            x += lw_ + esp
        y += tam * 1.28
    # foto
    y += 40 - tam * 0.05
    ph = _cubrir(foto, (int(foto_w), int(foto_h)), (0.5, 0.4))
    m = Image.new("L", ph.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.size[0] - 1, ph.size[1] - 1], 28, fill=255)
    im.paste(ph, (int(x0 + pad), int(y)), m)
    y += foto_h + 30
    d.text((x0 + pad, y + 20), "Nota completa en npclatino.com", font=fuente(INTER["m"], 28), fill=GRIS, anchor="lm")
    d.text((x1 - pad, y + 20), "NPC LATINO", font=fuente(TITULAR, 24), fill=NARANJA, anchor="rm")
    return im


def _png(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def _acercar(foto, nota):
    """Aplica zoom/zoom_x/zoom_y de la nota antes de encuadrar (para que salga solo el protagonista)."""
    z = float(nota.get("zoom", 1) or 1)
    if z <= 1:
        return foto
    w, h = foto.size
    cw, ch = int(w / z), int(h / z)
    cx, cy = float(nota.get("zoom_x", 0.5)) * w, float(nota.get("zoom_y", 0.5)) * h
    x0 = int(min(max(cx - cw / 2, 0), w - cw)); y0 = int(min(max(cy - ch / 2, 0), h - ch))
    return foto.crop((x0, y0, x0 + cw, y0 + ch))


def portada_nueva(diseno, foto, nota, etiqueta=None):
    import portadas
    et = etiqueta or nota.get("etiqueta", "NOTICIAS")
    pie = nota.get("pie") or f"NPC LATINO  |  {nota.get('tema') or nota.get('etiqueta', 'NOTICIAS')}"
    caras = None
    if diseno == "circulos":
        caras = [(bajar_foto(u), (0.5, 0.35)) for u in nota.get("caras", [])[:2]] or None
        if not caras:
            diseno = "abajo"
    centro = (float(nota.get("foco_x", nota.get("zoom_x", 0.5))), 0.4)
    return portadas.portada(diseno, _acercar(foto, nota), nota["titular_naranja"], nota["titular_blanco"], et, pie,
                            caras=caras, centro=centro)


def pieza_con(plantilla, foto, nota):
    """Arma la pieza con la plantilla indicada. nota: titular_naranja, titular_blanco, titulo, etiqueta."""
    et = nota.get("etiqueta", "NOTICIAS")
    if plantilla in NUEVAS:
        return _png(portada_nueva(plantilla, foto, nota))
    if plantilla == "impacto":
        return _png(pieza_impacto(foto, nota["titular_naranja"], nota["titular_blanco"], et, **_encuadre_de(nota)))
    if plantilla == "post":
        return _png(pieza_post(foto, nota.get("titulo") or f"{nota['titular_naranja']} {nota['titular_blanco']}", et))
    return pieza(foto, nota["titular_naranja"], nota["titular_blanco"], etiqueta=et, seccion=et)


# ======================= Carrusel (portada impacto + 3 claves + pregunta) =======================
def _fondo_oscuro(foto, alfa=215):
    """Fondo de las láminas interiores: la misma foto, desenfocada y oscurecida con el azul de la marca."""
    im = _cubrir(foto, (W, H)).filter(ImageFilter.GaussianBlur(28))
    try:  # mismo color que la portada (sale de la foto), para que el carrusel se vea de una pieza
        import portadas
        tono = portadas.color_de(foto)
    except Exception:
        tono = NAVY
    capa = Image.new("RGBA", (W, H), tono + (alfa,))
    im.paste(capa, (0, 0), capa)
    return im


def _puntos(im, activo, total=3):
    d = ImageDraw.Draw(im)
    x = W / 2 - (total - 1) * 16
    for i in range(total):
        r = 7 if i == activo else 5
        d.ellipse([x - r, 1290 - r, x + r, 1290 + r], fill=NARANJA if i == activo else (120, 135, 165))
        x += 32


def _lineas_texto(d, texto, f, ancho):
    lineas, esp = _envolver(d, [(w, BLANCO) for w in texto.split()], f, ancho)
    return [" ".join(w for w, _, _ in l) for l in lineas]


def lamina_claves(foto, claves, etiqueta="NOTICIAS"):
    im = _fondo_oscuro(foto)
    d = ImageDraw.Draw(im)
    _logo_en(im, 56, 48, 120)
    _pildora(im, etiqueta, W - 56, 60)
    d.text((64, 200), "LO QUE TIENES", font=fuente(TITULAR, 64), fill=BLANCO, anchor="ls")
    d.text((64, 272), "QUE SABER", font=fuente(TITULAR, 64), fill=NARANJA, anchor="ls")
    claves = [c.strip() for c in claves if c.strip()][:3]
    for tam in range(44, 30, -2):  # el texto de las claves se ajusta para que quepan las tres
        f = fuente(INTER["m"], tam)
        bloques = [_lineas_texto(d, c, f, W - 64 - 236) for c in claves]
        alto = sum(len(b) * tam * 1.3 for b in bloques) + 70 * (len(bloques) - 1)
        if alto <= 860:
            break
    y = 360 + min(80, (880 - alto) / 3)
    for n, bloque in enumerate(bloques, 1):
        d.text((64, y - 6), f"0{n}", font=fuente(TITULAR, 88), fill=NARANJA, anchor="lt")
        yy = y
        for linea in bloque:
            d.text((236, yy + tam), linea, font=f, fill=BLANCO, anchor="ls")
            yy += tam * 1.3
        y = max(yy, y + 96) + 70
    _puntos(im, 1)
    return im


def lamina_pregunta(foto, pregunta):
    im = _fondo_oscuro(foto, 230)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=NARANJA)
    for tam in range(92, 50, -4):
        f = fuente(TITULAR, tam)
        lineas = _lineas_texto(d, pregunta.upper(), f, W - 160)
        if len(lineas) <= 5 and max(d.textlength(l, font=f) for l in lineas) <= W - 160:
            break
    alto = len(lineas) * tam * 1.08
    y = 560 - alto / 2
    d.text((W / 2, y - 70), "Y TÚ, ¿QUÉ OPINAS?", font=fuente(INTER["b"], 30), fill=NARANJA, anchor="ms")
    for linea in lineas:
        d.text((W / 2, y + tam * 0.82), linea, font=f, fill=BLANCO, anchor="ms")
        y += tam * 1.08
    d.text((W / 2, y + 90), "Te leemos en los comentarios", font=fuente(INTER["m"], 36), fill=(225, 231, 242), anchor="ms")
    ancho_logo = 190
    _logo_en(im, (W - ancho_logo) // 2, 1010, ancho_logo)
    d.text((W / 2, 1210), "Nota completa en npclatino.com · link en la bio", font=fuente(INTER["m"], 28),
           fill=(200, 210, 228), anchor="ms")
    _puntos(im, 2)
    return im


def pregunta_de(nota):
    """La pregunta del carrusel: la de la nota, o la del texto de Instagram, o una genérica."""
    if nota.get("pregunta"):
        return nota["pregunta"].strip()
    import re
    m = re.findall(r"¿[^?]{8,140}\?", nota.get("caption", ""))
    return m[-1] if m else "¿Qué te parece esta noticia?"


def carrusel(foto, nota, diseno=None):
    """Devuelve las 3 láminas (PNG) del carrusel. Requiere nota['claves'] con al menos 3 puntos."""
    et = nota.get("etiqueta", "NOTICIAS")
    # foco_x (0 = izquierda, 1 = derecha): dónde está la persona en la foto horizontal, para que no quede fuera del recorte vertical.
    # zoom (p. ej. 1.6) + zoom_x/zoom_y: acerca la portada a ese punto para que solo salga el protagonista
    if diseno in NUEVAS:  # portada nueva; la etiqueta invita a deslizar, como en el feed de IGN
        portada = portada_nueva(diseno, foto, nota, etiqueta="DESLIZA →")
    else:
        portada = pieza_impacto(foto, nota["titular_naranja"], nota["titular_blanco"], et, desliza=True,
                                **_encuadre_de(nota))
    _puntos(portada, 0)
    return [_png(portada), _png(lamina_claves(foto, nota["claves"], et)), _png(lamina_pregunta(foto, pregunta_de(nota)))]
