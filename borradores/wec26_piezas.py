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
