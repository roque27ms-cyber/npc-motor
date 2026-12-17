"""Carrusel de datos del día del WEC26 (1080×1350), identidad WEC26 + NPC, en la línea del carrusel de Patria.
Solo datos verificados (IESF.GG y datos/wec26.json → partidas). Uso: python3 borradores/wec26_carrusel_dia.py
-> fotos/wec26-dia17-1.jpg ... (jueves 17: Turquía 2-0 RD, balance de RD en el Mundial)."""
import os
import sys

from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "motor"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imagen as I  # noqa: E402
import wec26_piezas as P  # noqa: E402

W, H = 1080, 1350
OUT = os.path.join(RAIZ, "fotos")
GRIS = (200, 210, 228)
CAJA = (16, 34, 72)
TOTAL = 4
ETIQ = "MUNDIAL IESF  ·  MOBILE LEGENDS  ·  GRUPO B"


def T(tam):
    return I.fuente(I.TITULAR, tam)


def F(peso, tam):
    return I.fuente(I.INTER[peso], tam)


def base():
    im = P._kv(W, H, foco_y=0.55).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (W, H), I.NAVY + (175,)))
    return im.convert("RGB")


def marco(im, n):
    d = ImageDraw.Draw(im)
    lg = P._logo_wec(190)
    im.paste(lg, (64, 56), lg)
    I._logo_en(im, W - 64 - 112, 52, 112)
    d.text((64, 56 + lg.height + 26), ETIQ, font=F("b", 24), fill=I.NARANJA)
    d.line([(64, H - 118), (W - 64, H - 118)], fill=(70, 90, 130), width=2)
    d.text((64, H - 92), "NPC LATINO  |  RD EN EL MUNDIAL  ·  FUENTE: IESF.GG", font=F("b", 21), fill=GRIS)
    d.text((W - 64, H - 92), f"{n}/{TOTAL}", font=F("b", 21), fill=GRIS, anchor="ra")
    return d


def titulo(d, y, naranja, blanco, tam=66):
    for t, c in ((naranja, I.NARANJA), (blanco, (255, 255, 255))):
        d.text((64, y), t, font=T(tam), fill=c)
        y += tam + 12
    return y


def bandera(cod, ancho):
    P.bajar_bandera(cod)
    return P._bandera_of(cod, ancho)


def fila_serie(im, d, y, fecha, rival_cod, rival, rd, riv, nota, banderas=True):
    d.rounded_rectangle([64, y, W - 64, y + 170], 22, fill=CAJA, outline=(60, 85, 135), width=2)
    d.text((96, y + 24), fecha, font=F("b", 24), fill=I.NARANJA)
    d.text((96, y + 118), nota, font=F("m", 24), fill=GRIS)
    yb, bh = y + 58, 49
    x1, xr = 96, W - 96
    if banderas:
        b1, b2 = bandera("DO", 74), bandera(rival_cod, 74)
        bh = b1.height
        im.paste(b1, (96, yb)); im.paste(b2, (W - 96 - 74, yb))
        x1, xr = 96 + 74 + 18, W - 96 - 74 - 18
    d.text((x1, yb + bh // 2), "RD", font=T(38), fill="white", anchor="lm")
    d.text((W // 2 + 40, yb + bh // 2), f"{rd} - {riv}", font=T(56), fill="white", anchor="mm")
    d.text((xr, yb + bh // 2), rival, font=T(38), fill="white", anchor="rm")


def lamina1():
    BASE = 760
    im = P.escena_wec(base=BASE)
    d = ImageDraw.Draw(im)
    import numpy as np
    top = Image.new("RGBA", (W, 230), I.NAVY + (0,))
    top.putalpha(Image.fromarray(np.repeat(np.linspace(210, 0, 230).astype(np.uint8)[:, None], W, axis=1)))
    im = im.convert("RGBA"); im.alpha_composite(top, (0, 0)); im = im.convert("RGB")
    d = ImageDraw.Draw(im)
    lg = P._logo_wec(230)
    im.paste(lg, (64, 52), lg)
    I._logo_en(im, W - 64 - 120, 50, 120)
    P.nombres(im, BASE, y=BASE - 60)
    d.rounded_rectangle([64, BASE + 40, 64 + 420, BASE + 92], 26, fill=I.NARANJA)
    d.text((64 + 210, BASE + 66), "JUEVES 17 · LOS NÚMEROS", font=F("b", 26), fill="white", anchor="mm")
    y = titulo(d, BASE + 122, "RD SE DESPIDE", "DEL MUNDIAL", 78)
    d.text((64, y + 14), "Turquía 2-0 RD en la llave de eliminación del Grupo B.", font=F("m", 30), fill=GRIS)
    d.text((64, y + 56), "Desliza para ver el balance →", font=F("b", 30), fill="white")
    d.line([(64, H - 118), (W - 64, H - 118)], fill=(70, 90, 130), width=2)
    d.text((64, H - 92), "NPC LATINO  |  RD EN EL MUNDIAL  ·  FUENTE: IESF.GG", font=F("b", 21), fill=GRIS)
    d.text((W - 64, H - 92), f"1/{TOTAL}", font=F("b", 21), fill=GRIS, anchor="ra")
    return im


def lamina2():
    im = base(); d = marco(im, 2)
    y = titulo(d, 250, "EL MARCADOR", "PARTIDA POR PARTIDA")
    fila_serie(im, d, y + 30, "JUEVES 17 · 5:00 AM (HORA RD) · AL MEJOR DE 3", "TR", "TUR", 0, 2,
               "Llave de perdedores: la que perdía, se iba")
    y2 = y + 250
    for n in (1, 2):
        d.rounded_rectangle([64, y2, W - 64, y2 + 120], 22, fill=CAJA)
        d.text((96, y2 + 60), f"PARTIDA {n}", font=T(40), fill="white", anchor="lm")
        b = bandera("TR", 64)
        d.text((W - 96 - 64 - 20, y2 + 60), "GANA TURQUÍA", font=F("b", 32), fill=I.NARANJA, anchor="rm")
        im.paste(b, (W - 96 - 64, y2 + 60 - b.height // 2))
        y2 += 140
    d.text((64, y2 + 20), "Turquía cerró la serie sin dar el juego del empate.", font=F("m", 30), fill=GRIS)
    return im


def lamina3():
    im = base(); d = marco(im, 3)
    y = titulo(d, 250, "EL CAMINO DE RD", "EN BANTEN")
    fila_serie(im, d, y + 30, "MARTES 15 · 7:00 AM · PARTIDO INICIAL", "MY", "MAS", 0, 2, "Ante Malasia, que llegó a defender el título", banderas=False)
    fila_serie(im, d, y + 220, "JUEVES 17 · 5:00 AM · ELIMINACIÓN", "TR", "TUR", 0, 2, "Ante Turquía, tercera del Mundial de 2025", banderas=False)
    yb = y + 430
    cajas = [("2", "SERIES"), ("0-4", "EN PARTIDAS"), ("2.º", "MUNDIAL SEGUIDO")]
    ancho = (W - 128 - 40) // 3
    for k, (num, txt) in enumerate(cajas):
        x = 64 + k * (ancho + 20)
        d.rounded_rectangle([x, yb, x + ancho, yb + 170], 22, fill=P.ROJO_WEC)
        d.text((x + ancho // 2, yb + 72), num, font=T(64), fill="white", anchor="mm")
        d.text((x + ancho // 2, yb + 134), txt, font=F("b", 22), fill="white", anchor="mm")
    d.text((64, yb + 210), "Myanmar y Malasia pasan del Grupo B a las", font=F("m", 30), fill=GRIS)
    d.text((64, yb + 250), "semifinales del sábado 19.", font=F("m", 30), fill=GRIS)
    return im


def lamina4():
    im = base(); d = marco(im, 4)
    d.text((64, 300), "AHORA TE TOCA", font=F("b", 30), fill=I.NARANJA)
    y = 360
    for linea in ("¿QUÉ LE HACE", "FALTA A LA", "SELECCIÓN PARA", "DAR EL SALTO EN", "EL PRÓXIMO", "MUNDIAL?"):
        d.text((64, y), linea, font=T(72), fill="white" if linea != "MUNDIAL?" else I.NARANJA)
        y += 86
    d.text((64, y + 40), "Te leemos en los comentarios", font=F("b", 32), fill="white")
    d.text((64, y + 90), "Todo el recorrido de RD en npclatino.com", font=F("m", 30), fill=GRIS)
    return im


if __name__ == "__main__":
    for n, f in enumerate((lamina1, lamina2, lamina3, lamina4), 1):
        ruta = os.path.join(OUT, f"wec26-dia17-{n}.jpg")
        f().save(ruta, quality=92)
        print(ruta)
