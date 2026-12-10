"""IA gratuita de Cloudflare Workers AI: embeddings (para agrupar temas en varios idiomas) y redacción."""
import json
import os
import re
import time

import requests

MODELO_EMB = "@cf/baai/bge-m3"  # multilingüe: español, inglés y japonés en el mismo espacio
MODELOS = [m for m in os.environ.get("NPC_MODELOS", "@cf/meta/llama-3.3-70b-instruct-fp8-fast,"
                                     "@cf/meta/llama-4-scout-17b-16e-instruct,"
                                     "@cf/mistralai/mistral-small-3.1-24b-instruct,"
                                     "@cf/openai/gpt-oss-20b").split(",") if m]


def _dia_cuota():
    """Las cuotas gratis de Gemini se reinician a medianoche del Pacífico (08:00 UTC)."""
    from datetime import datetime, timedelta, timezone
    return (datetime.now(timezone.utc) - timedelta(hours=8)).strftime("%Y-%m-%d")


_AGOTADO = os.path.join(os.path.dirname(__file__), "..", "estado", "gemini_agotado.json")


def _agotados():
    try:
        d = json.load(open(_AGOTADO))
        return set(d.get("modelos", [])) if d.get("dia") == _dia_cuota() else set()
    except Exception:
        return set()


def gemini_agotado(modelo=None):
    """Sin modelo: True si TODOS los modelos gratis de Gemini agotaron su cuota de hoy."""
    ag = _agotados()
    if modelo:
        return modelo in ag
    lista = _gemini_lista() if GEMINI_CLAVE else []
    return not lista or all(m in ag for m in lista)


def _marcar_agotado(modelo="?"):
    try:
        json.dump({"dia": _dia_cuota(), "modelos": sorted(_agotados() | {modelo})}, open(_AGOTADO, "w"))
    except Exception:
        pass


def disponible():
    return bool(os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN"))


def _run(modelo, cuerpo, timeout=90):
    cuenta, token = os.environ["CF_ACCOUNT_ID"], os.environ["CF_API_TOKEN"]
    r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{cuenta}/ai/run/{modelo}",
                      headers={"Authorization": f"Bearer {token}"}, json=cuerpo, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"{modelo}: HTTP {r.status_code} {r.text[:200]}")
    return r.json().get("result", {})


CACHE = os.path.join(os.path.dirname(__file__), "..", "estado", "vectores.json")


def embeddings(textos, lote=50):
    """Vectores normalizados de cada texto; None si la IA no está disponible.
    Guarda los vectores ya calculados (estado/vectores.json) para no gastar IA dos veces en la misma noticia."""
    if not disponible() or not textos:
        return None
    try:
        cache = json.load(open(CACHE, encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    claves = [t[:500] for t in textos]
    faltan = [t for t in dict.fromkeys(claves) if t not in cache]
    nuevos = _embeddings(faltan, lote) if faltan else []
    if nuevos is None:
        return None
    cache.update(zip(faltan, nuevos))
    vivos = set(claves)
    cache = {k: v for k, v in cache.items() if k in vivos}  # solo lo que sigue en la ventana de noticias
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), separators=(",", ":"))
    return [cache[k] for k in claves]


def _embeddings(textos, lote):
    out = []
    for i in range(0, len(textos), lote):
        parte = textos[i:i + lote]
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
        norm.append([round(x / n, 5) for x in v])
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


# ---------------- Gemini (Google AI Studio, nivel gratuito): el redactor principal ----------------
GEMINI_CLAVE = os.environ.get("NPC_GEMINI_CLAVE", "").strip()
GEMINI_PREFERIDOS = [m for m in os.environ.get("NPC_GEMINI_MODELOS", "").split(",") if m]
_gemini_modelos = None


def _gemini_lista():
    """Modelos «flash» disponibles para esta clave (los gratuitos), del más nuevo al más viejo."""
    global _gemini_modelos
    if _gemini_modelos is not None:
        return _gemini_modelos
    _gemini_modelos = list(GEMINI_PREFERIDOS)
    try:
        r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                         headers={"x-goog-api-key": GEMINI_CLAVE}, params={"pageSize": 200}, timeout=30)
        disponibles = [m["name"].split("/")[-1] for m in r.json().get("models", [])
                       if "generateContent" in m.get("supportedGenerationMethods", [])]
        flash = [m for m in disponibles if "flash" in m and not re.search(r"image|tts|audio|live|exp|thinking", m)]

        def version(m):
            v = re.search(r"(\d+(?:\.\d+)?)", m)
            return (float(v.group(1)) if v else 0, "lite" not in m, -len(m))
        _gemini_modelos += [m for m in sorted(flash, key=version, reverse=True) if m not in _gemini_modelos]
    except Exception as e:
        print("Gemini: no pude listar modelos:", e)
    _gemini_modelos = _gemini_modelos[:8]  # flash y flash-lite: cada uno tiene su propia cuota gratis
    print("Gemini modelos:", _gemini_modelos)
    return _gemini_modelos


def _gemini(modelo, sistema, mensajes, max_tokens, temperatura):
    contenidos = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                  for m in mensajes]
    cuerpo = {"systemInstruction": {"parts": [{"text": sistema}]}, "contents": contenidos,
              "generationConfig": {"temperature": temperatura, "maxOutputTokens": max_tokens,
                                   "responseMimeType": "application/json"}}
    for intento in range(3):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                          headers={"x-goog-api-key": GEMINI_CLAVE}, json=cuerpo, timeout=180)
        if r.status_code in (429, 503) and "quota" not in r.text.lower() and intento < 2:
            time.sleep(20 * (intento + 1))
            continue
        if r.status_code == 429 and "quota" in r.text.lower():
            _marcar_agotado(modelo)
            raise RuntimeError(f"{modelo}: HTTP 429 cuota de Gemini agotada")
        if r.status_code != 200:
            raise RuntimeError(f"{modelo}: HTTP {r.status_code} {r.text[:160]}")
        partes = r.json()["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in partes if not p.get("thought"))
    raise RuntimeError(f"{modelo}: sin respuesta")


def chat_json(sistema, mensaje, validar, max_tokens=4500, temperatura=0.4):
    """Pide JSON primero a Gemini (si hay clave) y si no a Cloudflare; devuelve (json, modelo) del primero que
    pase `validar`. Si falla, la IA ve su respuesta y lo que debe corregir (hasta 3 intentos por modelo)."""
    fallas = []
    if GEMINI_CLAVE and not gemini_agotado():
        for modelo in _gemini_lista():
            if gemini_agotado(modelo):
                continue
            msgs = [{"role": "user", "content": mensaje}]
            for intento in range(3):
                try:
                    resp = _gemini(modelo, sistema, msgs, max(max_tokens, 8000), temperatura)
                except Exception as e:
                    fallas.append(str(e)[:160])
                    break
                j = json_de(resp)
                problema = validar(j) if j else "respuesta sin JSON válido"
                if not problema:
                    return j, "gemini/" + modelo
                fallas.append(f"{modelo}: {problema}")
                msgs = msgs + [{"role": "assistant", "content": resp},
                               {"role": "user", "content": f"Corrige esto y responde de nuevo el JSON completo: {problema}"}]
    if not disponible():
        return None, " || ".join(fallas) or "sin clave de IA"
    cuerpo = {"messages": [{"role": "system", "content": sistema}, {"role": "user", "content": mensaje}],
              "max_tokens": max_tokens, "temperature": temperatura}
    for modelo in MODELOS:
        msgs = list(cuerpo["messages"])
        for intento in range(3):
            try:
                res = _run(modelo, {**cuerpo, "messages": msgs}, timeout=150)
            except Exception as e:
                fallas.append(str(e)[:150])
                break
            resp = res.get("response")
            j = json_de(resp)
            problema = validar(j) if j else "respuesta sin JSON válido"
            if not problema:
                return j, modelo
            fallas.append(f"{modelo.split('/')[-1]}: {problema}")
            # siguiente intento: la IA ve su respuesta y lo que debe corregir
            msgs = list(cuerpo["messages"]) + [
                {"role": "assistant", "content": resp if isinstance(resp, str) else json.dumps(resp, ensure_ascii=False)},
                {"role": "user", "content": f"Corrige esto y responde de nuevo el JSON completo: {problema}"}]
    print("IA sin éxito:", " || ".join(fallas))
    return None, " || ".join(dict.fromkeys(fallas))


VISION_CF = ["@cf/meta/llama-4-scout-17b-16e-instruct", "@cf/mistralai/mistral-small-3.1-24b-instruct"]


def ver_imagenes(sistema, texto, imagenes, validar, max_tokens=2000):
    """Gemini con visión: manda texto + imágenes (bytes PNG/JPEG) y devuelve (json, modelo) o (None, error).
    Se usa para la segunda revisión de las piezas de Instagram (portada y láminas)."""
    import base64
    partes = [{"text": texto}]
    import io
    from PIL import Image
    for b in imagenes:  # todo a JPEG (la web puede servir WebP o PNG pesados): lo que Gemini siempre acepta
        im = Image.open(io.BytesIO(b)).convert("RGB")
        im.thumbnail((1080, 1350))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        partes.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}})
    cuerpo = {"systemInstruction": {"parts": [{"text": sistema}]}, "contents": [{"role": "user", "parts": partes}],
              "generationConfig": {"temperature": 0.1, "maxOutputTokens": max(max_tokens, 4000),
                                   "responseMimeType": "application/json"}}
    fallas = []
    # Primero la visión de Cloudflare Workers AI (cuenta de NPC): así la cuota gratis de Gemini queda para redactar.
    if disponible():
        jpgs = [p["inline_data"]["data"] for p in partes if "inline_data" in p]
        contenido = [{"type": "text", "text": texto}] + [
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + d}} for d in jpgs]
        for modelo in VISION_CF:
            try:
                res = _run(modelo, {"messages": [{"role": "system", "content": sistema},
                                                 {"role": "user", "content": contenido}],
                                    "max_tokens": max_tokens, "temperature": 0.1}, timeout=180)
            except Exception as e:
                fallas.append(str(e)[:120])
                continue
            resp = res.get("response")
            j = resp if isinstance(resp, dict) else json_de(resp)
            problema = validar(j) if j else "respuesta sin JSON válido"
            if not problema:
                return j, modelo
            fallas.append(f"{modelo.split('/')[-1]}: {problema}")
    for modelo in (_gemini_lista() if GEMINI_CLAVE and not gemini_agotado() else []):
        if gemini_agotado(modelo):
            continue
        for intento in range(4):
            try:
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                                  headers={"x-goog-api-key": GEMINI_CLAVE}, json=cuerpo, timeout=180)
            except Exception as e:
                fallas.append(str(e)[:120])
                break
            if r.status_code == 429:  # cuota agotada (es por clave): no esperar
                if "quota" in r.text.lower():
                    _marcar_agotado(modelo)
                fallas.append(f"{modelo}: HTTP 429 (cuota de Gemini)")
                break
            if r.status_code in (500, 503) and intento < 3:
                time.sleep(10 * (intento + 1))
                continue
            if r.status_code != 200:
                fallas.append(f"{modelo}: HTTP {r.status_code} {r.text[:80]}")
                break
            try:
                partes_r = r.json()["candidates"][0]["content"]["parts"]
                j = json_de("".join(p.get("text", "") for p in partes_r if not p.get("thought")))
            except Exception:
                j = None
            problema = validar(j) if j else "respuesta sin JSON válido"
            if not problema:
                return j, "gemini/" + modelo
            fallas.append(f"{modelo}: {problema}")
            break
    return None, " || ".join(fallas) or "sin respuesta"
