"""Reel vertical de la cobertura del WEC26 con el formato de los reels de Patria (estilo El Mañanero):
fondo de marca, logos arriba (WEC26 a la izquierda, NPC a la derecha), píldora naranja con el contexto, titular gancho
(naranja + blanco), el video horizontal grande en una franja al centro y cierre naranja abajo.

Uso:
  python3 borradores/wec26_reel.py CLIP.mp4 "MUNDIAL IESF · RD VS TURQUÍA" "INSTNCT SE ROBA" "EL LORD Y CIERRA LA PARTIDA" salida.mp4
El clip debe venir ya recortado (15–40 s) desde el VOD oficial de la IESF (flujo «clip», modo recortar)."""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "motor"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imagen as I  # noqa: E402
import wec26_piezas as P  # noqa: E402

W, H = 1080, 1920
VY, VH = 600, 608  # franja del video (16:9 a 1080 de ancho)


def fondo(pildora, naranja, blanco):
    import numpy as np
    im = P._kv(W, H, foco_y=0.2).convert("RGBA")
    capa = Image.new("RGBA", (W, H), I.NAVY + (150,))
    im.alpha_composite(capa)
    im = im.convert("RGB")
    d = ImageDraw.Draw(im)
    lg = P._logo_wec(230)
    im.paste(lg, (48, 62), lg)
    I._logo_en(im, W - 48 - 132, 62, 132)
    f = I.fuente(I.INTER["b"], 30)
    tw = d.textlength(pildora.upper(), font=f)
    d.rounded_rectangle([(W - tw) / 2 - 32, 210, (W + tw) / 2 + 32, 264], 27, fill=I.NARANJA)
    d.text((W / 2, 237), pildora.upper(), font=f, fill="white", anchor="mm")
    y = 300
    for t, c in ((naranja, I.NARANJA), (blanco, (255, 255, 255))):
        if not t:
            continue
        tam = 64
        while d.textlength(t.upper(), font=I.fuente(I.TITULAR, tam)) > W - 100:
            tam -= 2
        d.text((W / 2, y + tam * 0.8), t.upper(), font=I.fuente(I.TITULAR, tam), fill=c, anchor="ms")
        y += tam + 10
    d.rectangle([0, VY - 8, W, VY], fill=I.NARANJA)
    d.rectangle([0, VY + VH, W, VY + VH + 8], fill=I.NARANJA)
    # cierre: franja con el rojo del evento y la web
    d.rectangle([0, H - 150, W, H], fill=P.ROJO_WEC)
    d.text((W / 2, H - 75), "NPCLATINO.COM", font=I.fuente(I.TITULAR, 44), fill="white", anchor="mm")
    return im


def hacer(clip, pildora, naranja, blanco, salida):
    png = salida + ".fondo.png"
    fondo(pildora, naranja, blanco).save(png)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", png, "-i", clip,
           "-filter_complex", f"[1:v]scale={W}:{VH}:force_original_aspect_ratio=increase,crop={W}:{VH},setsar=1[v];"
                              f"[0:v][v]overlay=0:{VY}:shortest=1,format=yuv420p[o]",
           "-map", "[o]", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", salida]
    subprocess.run(cmd, check=True)
    os.remove(png)
    return salida


if __name__ == "__main__":
    hacer(*sys.argv[1:6])
