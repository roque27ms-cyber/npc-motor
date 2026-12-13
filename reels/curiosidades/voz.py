"""Genera la voz de un reel de curiosidades con edge-tts y los tiempos de cada palabra.
Uso: python voz.py guiones/<guion>.json  -> voz.wav + timings.json (en la carpeta actual)"""
import asyncio, json, sys, subprocess, re, unicodedata, wave
import numpy as np
import edge_tts

SR = 24000
INICIO, FINAL = 0.5, 0.8

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))

async def una_linea(texto, voz, rate):
    com = edge_tts.Communicate(texto, voz, rate=rate, boundary="WordBoundary")
    audio, marcas = b"", []
    async for ch in com.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            marcas.append({"t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7, "txt": ch["text"]})
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "-ar", str(SR), "pipe:1"],
                         input=audio, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16), marcas

def alinear(palabras, marcas, t0, li):
    """Asigna a cada palabra del guion su inicio y duración según las marcas de la voz."""
    out, k = [], 0
    for w in palabras:
        objetivo = norm(w); acum, ini, fin = "", None, None
        while k < len(marcas) and (len(acum) < len(objetivo) or not objetivo):
            m = marcas[k]; ini = m["t"] if ini is None else ini; fin = m["t"] + m["d"]
            acum += norm(m["txt"]); k += 1
            if not objetivo: break
        if ini is None:  # sin marca: pegar a la anterior
            ini = (out[-1]["t"] - t0 + out[-1]["d"]) if out else 0.0; fin = ini + 0.15
        out.append({"w": w, "t": round(t0 + ini, 3), "d": round(max(0.08, fin - ini), 3), "line": li})
    return out

async def main(ruta):
    g = json.load(open(ruta, encoding="utf-8"))
    voz, rate = g.get("voz", "es-MX-JorgeNeural"), g.get("velocidad", "+6%")
    partes, words, t = [np.zeros(int(INICIO * SR), np.int16)], [], INICIO
    for li, l in enumerate(g["lineas"]):
        pcm, marcas = await una_linea(l["texto"], voz, rate)
        words += alinear(l["texto"].split(), marcas, t, li)
        partes.append(pcm); t += len(pcm) / SR
        pausa = l.get("pausa", 0.3)
        partes.append(np.zeros(int(pausa * SR), np.int16)); t += pausa
    partes.append(np.zeros(int(FINAL * SR), np.int16)); t += FINAL
    with wave.open("voz.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(partes).tobytes())
    json.dump({"words": words, "total": round(t, 3)}, open("timings.json", "w"), ensure_ascii=False)
    print(f"voz lista: {t:.1f} s, {len(words)} palabras")

asyncio.run(main(sys.argv[1]))
