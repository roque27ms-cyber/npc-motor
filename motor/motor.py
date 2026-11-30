"""Motor de noticias de NPC Latino. Corre en GitHub Actions, gratis.

1. Capta las noticias de las fuentes (fuentes.json).
2. Las agrupa por tema y les da un puntaje viral (con bono NPC para lo dominicano, latino y de pelea/esports).
3. Manda las mejores a la bandeja (hoja de Google). Tú marcas «Sí» en las que van.
4. Con las aprobadas: redacta con la voz de NPC, genera la pieza de Instagram y deja el borrador en WordPress.
Todo queda registrado en la carpeta estado/.
"""
import hashlib
import json
import os
import re
import sys
import traceback
import unicodedata
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(__file__))
import bandeja  # noqa: E402
import captar  # noqa: E402
import imagen  # noqa: E402
import puntaje  # noqa: E402
import redactor  # noqa: E402
import wordpress  # noqa: E402

UTC = timezone.utc
RD = ZoneInfo("America/Santo_Domingo")
ESTADO = os.path.join(os.path.dirname(__file__), "..", "estado")
MAX_NUEVAS = int(os.environ.get("NPC_MAX_NUEVAS", "8"))     # candidatas nuevas por corrida
UMBRAL = float(os.environ.get("NPC_UMBRAL", "8"))           # puntaje mínimo para ir a la bandeja
MAX_PRODUCIR = int(os.environ.get("NPC_MAX_PRODUCIR", "4"))  # notas aprobadas que se redactan por corrida


def cargar(nombre, defecto):
    p = os.path.join(ESTADO, nombre)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else defecto


def guardar(nombre, datos):
    os.makedirs(os.path.dirname(os.path.join(ESTADO, nombre)), exist_ok=True)
    with open(os.path.join(ESTADO, nombre), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def _tokens(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]{4,}", t))


def _parecido(a, b):
    a, b = _tokens(a), _tokens(b)
    return len(a & b) / len(a | b) if a and b else 0


def ya_visto(c, previas, publicados):
    links = {f["link"] for f in c["fuentes"]}
    for p in previas.values():
        if links & set(p.get("links", [])) or _parecido(c["titular"], p["titular"]) >= 0.5:
            return True
    return any(_parecido(c["titular"], t) >= 0.5 for t in publicados)


def nuevas_candidatas(ahora, salud_log):
    noticias, salud = captar.captar()
    salud_log["fuentes_ok"] = sum(1 for s in salud if s["ok"])
    salud_log["fuentes_caidas"] = [s for s in salud if not s["ok"]]
    salud_log["noticias"] = len(noticias)
    grupos = puntaje.agrupar(noticias)
    cands = sorted((puntaje.puntuar(g, ahora) for g in grupos), key=lambda c: -c["puntaje"])
    salud_log["temas"] = len(cands)
    previas = cargar("candidatas.json", {})
    publicados = wordpress.titulos_recientes()
    nuevas = []
    for c in cands:
        if len(nuevas) >= MAX_NUEVAS or c["puntaje"] < UMBRAL:
            break
        if c["solo_japon"] or ya_visto(c, previas, publicados):
            continue
        c["id"] = hashlib.sha1(c["fuentes"][0]["link"].encode()).hexdigest()[:10]
        c["creada"] = ahora.isoformat(timespec="minutes")
        c["links"] = [f["link"] for f in c["fuentes"]]
        nuevas.append(c)
    # el top completo de esta corrida, para revisar cómo puntúa el motor
    guardar("ultimo_top.json", [{k: c[k] for k in ("puntaje", "titular", "motivo")} for c in cands[:40]])
    for c in nuevas:
        previas[c["id"]] = c
    limite = (ahora - timedelta(days=14)).isoformat()
    previas = {k: v for k, v in previas.items() if v["creada"] >= limite}
    guardar("candidatas.json", previas)
    return nuevas, salud


def fila(c):
    return [c["id"], datetime.fromisoformat(c["creada"]).astimezone(RD).strftime("%Y-%m-%d %H:%M"),
            c["puntaje"], c["titular"], c["motivo"], len(c["fuentes"]), c["fuentes"][0]["link"]]


def producir(c):
    """Redacta, genera la imagen y deja el borrador. Devuelve los campos para la bandeja."""
    nota, foto_url, modelo = redactor.redactar(c)
    if not nota:
        return {"Estado": f"No se redactó: {modelo}"[:300]}
    guardar(f"notas/{c['id']}.json", {**nota, "modelo": modelo, "foto": foto_url})
    png, media_id, img_url = None, None, ""
    if foto_url:
        try:
            png = imagen.pieza(imagen.bajar_foto(foto_url), nota["titular_naranja"], nota["titular_blanco"],
                               etiqueta=nota["etiqueta"], seccion=nota["etiqueta"])
            os.makedirs(os.path.join(ESTADO, "piezas"), exist_ok=True)
            open(os.path.join(ESTADO, "piezas", f"{c['id']}.png"), "wb").write(png)
            img_url = f"https://github.com/{os.environ.get('GITHUB_REPOSITORY', 'roque27ms-cyber/npc-motor')}" \
                      f"/blob/main/estado/piezas/{c['id']}.png"
        except Exception as e:
            img_url = f"Sin imagen ({e.__class__.__name__})"
    else:
        img_url = "Sin foto en las fuentes"
    texto_ig = nota["caption"].strip() + "\n\n" + " ".join(nota["hashtags"])
    campos = {"Imagen": img_url, "Texto para Instagram": texto_ig}
    if not wordpress.disponible():
        campos["Estado"] = "Redactada (falta clave de WordPress)"
        return campos
    try:
        if png:
            media_id, src = wordpress.subir_imagen(png, f"{nota.get('slug') or c['id']}.png",
                                                   nota.get("alt_imagen") or nota["titulo"])
            campos["Imagen"] = src or img_url
        _, link, editar = wordpress.crear_entrada(nota, media_id)
        campos["Artículo (WordPress)"] = editar
        campos["Estado"] = "Borrador listo: revisar y publicar" if wordpress.ESTADO == "draft" else "Publicada"
        if nota.get("avisos_yoast"):
            campos["Estado"] += " · Yoast (legibilidad): " + "; ".join(nota["avisos_yoast"])
    except Exception as e:
        campos["Estado"] = f"Error en WordPress: {str(e)[:200]}"
    return campos


def main():
    ahora = datetime.now(UTC)
    salud = {"corrida": ahora.astimezone(RD).strftime("%Y-%m-%d %H:%M"), "errores": []}
    nuevas, salud_fuentes = nuevas_candidatas(ahora, salud)
    salud["nuevas"] = len(nuevas)
    for c in nuevas:
        print(f"{c['puntaje']:>5}  {c['titular']}  [{c['motivo']}]")

    if not bandeja.disponible():
        print("Sin bandeja configurada: las candidatas quedan en estado/candidatas.json")
        guardar("salud.json", salud)
        return
    try:
        if nuevas:
            salud["agregadas"] = bandeja.agregar([fila(c) for c in reversed(nuevas)])
        caidas = [[s["fuente"], s["tipo"], s["error"], salud["corrida"]] for s in salud_fuentes if not s["ok"]]
        bandeja.salud(caidas)
        filas = bandeja.leer()
    except Exception as e:
        salud["errores"].append(f"bandeja: {e}")
        guardar("salud.json", salud)
        raise
    previas = cargar("candidatas.json", {})
    aprobadas = [f for f in filas if f["publicar"].lower().startswith("s") and not f["estado"]]
    producidas = 0
    for f in aprobadas[:MAX_PRODUCIR]:
        c = previas.get(f["id"])
        if not c:
            bandeja.actualizar(f["id"], {"Estado": "No encuentro sus fuentes (más de 14 días)"})
            continue
        bandeja.actualizar(f["id"], {"Estado": "Redactando…"})
        try:
            campos = producir(c)
        except Exception as e:
            traceback.print_exc()
            campos = {"Estado": f"Error: {str(e)[:200]}"}
            salud["errores"].append(f"{f['id']}: {e}")
        print(f"{f['id']}: {campos.get('Estado')}")
        bandeja.actualizar(f["id"], campos)
        producidas += 1
    salud["producidas"] = producidas
    guardar("salud.json", salud)


if __name__ == "__main__":
    main()
