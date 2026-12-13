"""Community manager de NPC Latino (Instagram).

Reparto del trabajo:
- El motor (aquí, gratis): baja los comentarios nuevos de los últimos posts a estado/comunidad.json,
  oculta el spam evidente con reglas simples y publica las respuestas que Claude deja listas.
- Claude (tarea programada, 3 veces al día): lee los comentarios «nuevo», escribe las respuestas
  en comunidad/respuestas.json y marca lo que es para Roque (patrocinios, prensa, quejas).

comunidad/respuestas.json (lo escribe Claude, fuera de estado/ para no chocar con los commits del motor):
  {"respuestas": [{"id": "<id del comentario>", "accion": "responder" | "ocultar" | "ignorar",
                   "texto": "...", "aprobada": true}]}
Solo se ejecuta lo que tenga "aprobada": true.
"""
import json
import os
import re
from datetime import datetime, timedelta, timezone

import instagram

UTC = timezone.utc
RAIZ = os.path.join(os.path.dirname(__file__), "..")
ESTADO = os.path.join(RAIZ, "estado", "comunidad.json")
RESPUESTAS = os.path.join(RAIZ, "comunidad", "respuestas.json")
CADA_MIN = int(os.environ.get("NPC_CM_CADA_MIN", "55"))      # cada cuánto se bajan comentarios
POSTS = int(os.environ.get("NPC_CM_POSTS", "30"))            # últimos posts que se revisan
MAX_RESP_CORRIDA = 15                                        # respuestas publicadas por corrida
CUENTA = "npclatino"

SPAM = re.compile(
    r"(promo(te|tion)|send (a )?dm|dm (us|me)|check (my|our) (bio|page|profile)|collab(oration)? (with|on)|"
    r"brand ambassador|ambassador program|earn \$|\$\d+ (a|per) day|crypto|bitcoin invest|forex|onlyfans|"
    r"follow (me|back)|f4f|l4l|sub4sub|gana dinero|inversi[oó]n segura|escr[ií]beme al dm|"
    r"t\.me/|wa\.me/|bit\.ly/|linktr\.ee/)", re.I)


def _cargar(p, defecto):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return defecto


def _guardar(datos):
    os.makedirs(os.path.dirname(ESTADO), exist_ok=True)
    with open(ESTADO, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def es_spam(texto):
    return bool(SPAM.search(texto or ""))


def _media():
    j = instagram._req("get", f"{instagram.IG_ID}/media",
                       fields="id,caption,permalink,timestamp,comments_count", limit=POSTS)
    return j.get("data", [])


def _comentarios(media_id):
    out, ruta, params = [], f"{media_id}/comments", {
        "fields": "id,text,username,from{username},timestamp,like_count,hidden,replies{id,text,username,from{username},timestamp}", "limit": 50}
    for _ in range(4):
        j = instagram._req("get", ruta, **params)
        out += j.get("data", [])
        sig = (j.get("paging") or {}).get("cursors", {}).get("after")
        if not sig or not (j.get("paging") or {}).get("next"):
            break
        params["after"] = sig
    return out


def _viejo(ts, ahora, dias=3):
    """Comentarios de más de 3 días no se contestan (llegaría tarde y se ve raro)."""
    try:
        return ahora - datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z") > timedelta(days=dias)
    except Exception:
        return False


def captar(est, ahora):
    """Baja los comentarios nuevos. Devuelve cuántos entraron."""
    coms = est.setdefault("comentarios", {})
    propias = {v.get("respuesta_id") for v in coms.values() if v.get("respuesta_id")}  # la API no siempre trae el usuario
    nuevos = 0
    for m in _media():
        if not m.get("comments_count"):
            continue
        cap = (m.get("caption") or "").split("\n")[0][:140]
        for c in _comentarios(m["id"]):
            hilo = [c] + [dict(r, padre=c["id"]) for r in (c.get("replies") or {}).get("data", [])]
            for x in hilo:  # la API nueva trae el usuario en from{username}
                x["username"] = x.get("username") or (x.get("from") or {}).get("username", "")
            ya_respondio = any((r.get("username") or "").lower() == CUENTA for r in hilo[1:])
            for x in hilo:
                if (x.get("username") or "").lower() == CUENTA or x["id"] in propias:
                    continue
                if x["id"] in coms:
                    if not coms[x["id"]].get("usuario") and x.get("username"):
                        coms[x["id"]]["usuario"] = x["username"]
                    continue
                coms[x["id"]] = {
                    "post": m["id"], "post_link": m.get("permalink", ""), "post_texto": cap,
                    "usuario": x.get("username", ""), "texto": x.get("text", ""),
                    "fecha": x.get("timestamp", ""), "padre": x.get("padre", ""),
                    "estado": ("respondido_a_mano" if ya_respondio and not x.get("padre")
                               else "antiguo" if _viejo(x.get("timestamp", ""), ahora) else "nuevo"),
                }
                nuevos += 1
    est["ultima_captura"] = ahora.isoformat()
    return nuevos


def ocultar_spam(est):
    n = 0
    for cid, c in est.get("comentarios", {}).items():
        if c["estado"] == "nuevo" and es_spam(c["texto"]):
            try:
                instagram._req("post", cid, hide="true")
                c["estado"], n = "oculto_spam", n + 1
            except Exception as e:
                c["error"] = str(e)[:200]
    return n


def ejecutar_respuestas(est):
    """Publica lo que Claude dejó aprobado en comunidad/respuestas.json."""
    coms = est.get("comentarios", {})
    hechas = 0
    for r in _cargar(RESPUESTAS, {}).get("respuestas", []):
        c = coms.get(r.get("id"))
        extra = r.get("extra")  # complemento: segunda respuesta a un comentario ya respondido (una sola vez por clave)
        if not r.get("aprobada") or not c:
            continue
        if extra:
            if c["estado"] in ("oculto", "oculto_spam", "ignorado") or extra in c.get("extras", {}):
                continue
        elif c["estado"] in ("respondido", "oculto", "oculto_spam", "ignorado"):
            continue
        if hechas >= MAX_RESP_CORRIDA and r.get("accion") != "ignorar":
            continue
        try:
            acc = r.get("accion")
            if acc == "responder" and (r.get("texto") or "").strip():
                # Instagram solo admite un nivel de respuestas: a una respuesta se le contesta en el hilo del padre
                destino = c.get("padre") or r["id"]
                texto = r["texto"].strip()
                if c.get("padre") and not texto.startswith("@"):
                    texto = f"@{c['usuario']} {texto}"
                res = instagram._req("post", f"{destino}/replies", message=texto[:2200])
                if extra:
                    c.setdefault("extras", {})[extra] = {"texto": texto, "respuesta_id": res.get("id", ""),
                                                         "hecho": datetime.now(UTC).isoformat()}
                    c.pop("error", None)
                    hechas += 1
                    continue
                c.update(estado="respondido", respuesta=texto, respuesta_id=res.get("id", ""))
            elif acc == "ocultar":
                instagram._req("post", r["id"], hide="true")
                c["estado"] = "oculto"
            elif acc == "ignorar":
                c["estado"] = "ignorado"
                continue
            else:
                continue
            c["hecho"] = datetime.now(UTC).isoformat()
            c.pop("error", None)
            hechas += 1
        except Exception as e:
            c["error"] = str(e)[:200]
    return hechas


def podar(est, ahora, dias=45):
    lim = (ahora - timedelta(days=dias)).isoformat()
    est["comentarios"] = {k: v for k, v in est.get("comentarios", {}).items()
                          if v["estado"] == "nuevo" or (v.get("fecha") or "") >= lim[:19]}


def correr(ahora):
    """Una vuelta del community manager. Nunca rompe el motor de noticias."""
    if not instagram.disponible():
        return "sin token"
    est = _cargar(ESTADO, {})
    resumen = {}
    try:
        resumen["respondidas"] = ejecutar_respuestas(est)
    except Exception as e:
        resumen["error_respuestas"] = str(e)[:200]
    ult = est.get("ultima_captura")
    if not ult or ahora - datetime.fromisoformat(ult) >= timedelta(minutes=CADA_MIN):
        try:
            resumen["nuevos"] = captar(est, ahora)
            resumen["spam_oculto"] = ocultar_spam(est)
            est.pop("error_captura", None)
        except Exception as e:
            est["error_captura"] = resumen["error_captura"] = str(e)[:300]
            est["ultima_captura"] = ahora.isoformat()  # no reintentar cada 15 min si falta un permiso
    podar(est, ahora)
    resumen["pendientes"] = sum(1 for c in est.get("comentarios", {}).values() if c["estado"] == "nuevo")
    est["resumen"] = dict(resumen, t=ahora.isoformat())
    _guardar(est)
    return resumen
