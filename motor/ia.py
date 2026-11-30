"""IA gratuita de Cloudflare Workers AI: embeddings (para agrupar temas en varios idiomas) y redacción."""
import json
import os
import re
import time

import requests

MODELO_EMB = "@cf/baai/bge-m3"  # multilingüe: español, inglés y japonés en el mismo espacio
MODELOS = [m for m in os.environ.get("NPC_MODELOS", "@cf/meta/llama-4-scout-17b-16e-instruct,"
                                     "@cf/mistralai/mistral-small-3.1-24b-instruct,"
                                     "@cf/openai/gpt-oss-20b").split(",") if m]


def disponible():
    return bool(os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN"))


def _run(modelo, cuerpo, timeout=90):
    cuenta, token = os.environ["CF_ACCOUNT_ID"], os.environ["CF_API_TOKEN"]
    r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{cuenta}/ai/run/{modelo}",
                      headers={"Authorization": f"Bearer {token}"}, json=cuerpo, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"{modelo}: HTTP {r.status_code} {r.text[:200]}")
    return r.json().get("result", {})


def embeddings(textos, lote=50):
    """Vectores normalizados de cada texto; None si la IA no está disponible."""
    if not disponible() or not textos:
        return None
    out = []
    for i in range(0, len(textos), lote):
        parte = [t[:500] for t in textos[i:i + lote]]
        for intento in range(3):
            try:
                res = _run(MODELO_EMB, {"text": parte})
                out.extend(res["data"])
                break
            except Exception:
                time.sleep(3 + intento * 4)
        else:
            return None
    norm = []
    for v in out:
        n = sum(x * x for x in v) ** 0.5 or 1.0
        norm.append([x / n for x in v])
    return norm


def json_de(texto):
    if isinstance(texto, dict):
        return texto
    if not isinstance(texto, str):
        return None
    t = re.sub(r"^```(?:json)?|```$", "", texto.strip(), flags=re.M).strip()
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < 0:
        return None
    try:
        return json.loads(t[i:j + 1])
    except json.JSONDecodeError:
        return None


def chat_json(sistema, mensaje, validar, max_tokens=4500, temperatura=0.4):
    """Pide JSON a los modelos en orden; devuelve (json, modelo) del primero que pase `validar`."""
    if not disponible():
        return None, "sin clave de Cloudflare"
    fallas = []
    cuerpo = {"messages": [{"role": "system", "content": sistema}, {"role": "user", "content": mensaje}],
              "max_tokens": max_tokens, "temperature": temperatura}
    for modelo in MODELOS:
        for intento in range(2):
            try:
                res = _run(modelo, cuerpo, timeout=150)
            except Exception as e:
                fallas.append(str(e)[:150])
                continue
            j = json_de(res.get("response"))
            problema = validar(j) if j else "respuesta sin JSON válido"
            if not problema:
                return j, modelo
            fallas.append(f"{modelo.split('/')[-1]}: {problema}")
    print("IA sin éxito:", " || ".join(fallas))
    return None, " || ".join(dict.fromkeys(fallas))
