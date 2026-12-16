"""Cobertura de la selección dominicana de Mobile Legends en el Mundial de la IESF (WEC26).

Fuentes:
- Resultados, calendario y plantilla: API pública oficial de IESF.GG (evento 288), sin clave.
- Historial de los jugadores, detalle partida a partida (héroes, MVP, duración) y la lectura de NPC: datos/wec26.json,
  que completan los agentes de cobertura después de cada partido (marcador verificado en la transmisión).

En cada corrida del motor rehace, solo si algo cambió, el artículo actualizable del desempeño de RD y los perfiles de
la selección (5 jugadores + entrenador). La primera vez los crea como borrador (Roque los aprueba); después solo
actualiza el contenido y no les cambia el estado."""
import hashlib
import html
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta, timezone

import requests

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "datos", "wec26.json")
API = "https://iesf.gg/api/public/event/sub/match/event/optimized/{}"
RD_TZ = timezone(timedelta(hours=-4))
VERSION = 1  # subir si cambia la plantilla, para que se rehagan las páginas
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
CAT_ESCENA_LATINA = 1101


def cargar():
    return json.load(open(DATOS, encoding="utf-8"))


def _e(t):
    return html.escape(str(t or ""), quote=True)


def _slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def _hora(iso):
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(RD_TZ)
    h = dt.strftime("%I:%M").lstrip("0") + (" a. m." if dt.hour < 12 else " p. m.")
    return f"{DIAS[dt.weekday()]} {dt.day} de {MESES[dt.month - 1]}", h, dt


def partidos(d):
    """Partidos del grupo de RD y de las fases finales, desde la API oficial de IESF.GG."""
    r = requests.get(API.format(d["evento"]["iesf_gg_evento"]), timeout=40,
                     headers={"User-Agent": "NPC Latino motor/1.0 (https://npclatino.com)"})
    r.raise_for_status()
    es = d["nombres_es"]
    out = []
    for m in r.json():
        mm = m.get("meta") or {}
        eq = []
        for t in sorted(m.get("teams") or [], key=lambda x: (x.get("meta") or {}).get("teamIndex", 0)):
            tm = t.get("meta") or {}
            eq.append({"pais": t["team"].get("country"), "nombre": es.get(t["team"]["name"], t["team"]["name"]),
                       "puntos": tm.get("teamScore", 0), "resultado": tm.get("teamResult")})
        out.append({"id": m["id"], "inicio": mm.get("startTime"), "fase": mm.get("matchStage"), "llave": mm.get("matchBracket"),
                    "ronda": m.get("round"), "grupo": m.get("group"), "estado": mm.get("matchResult"), "equipos": eq,
                    "formato": mm.get("matchFormat"), "marcador_de_lugar": mm.get("placeholderName", "")})
    out.sort(key=lambda x: x["inicio"] or "")
    return out


def _es_rd(p):
    return any(e["pais"] == "DO" for e in p["equipos"])


def _grupo_rd(ps):
    g = next((p["grupo"] for p in ps if _es_rd(p) and p["fase"] == "GROUP"), None)
    return [p for p in ps if p["fase"] == "GROUP" and p["grupo"] == g]


def _nombre_partido(p):
    if p["fase"] == "PLACEHOLDER":
        return p["marcador_de_lugar"]
    if p["llave"] == "WINNER" and p["ronda"] == 0:
        return "Apertura"
    if p["llave"] == "WINNER" and p["ronda"] == 1:
        return "Partido de ganadores"
    if p["llave"] == "LOSER" and p["ronda"] == 0:
        return "Partido de eliminación"
    if p["llave"] == "LOSER" and p["ronda"] == 1:
        return "Partido decisivo"
    return "Partido"


def estado_rd(ps):
    """Resumen de cómo va RD: récord, vivo/eliminado y próximo partido."""
    rd = [p for p in ps if _es_rd(p)]
    jugados = [p for p in rd if p["estado"] == "PLAYED"]
    g = sum(1 for p in jugados for e in p["equipos"] if e["pais"] == "DO" and e["resultado"] == "WINNER")
    pe = len(jugados) - g
    proximo = next((p for p in rd if p["estado"] != "PLAYED"), None)
    eliminado = pe >= 2 and not proximo
    return {"ganados": g, "perdidos": pe, "proximo": proximo, "eliminado": eliminado, "jugados": jugados}


def _marcador(p):
    a, b = p["equipos"][0], p["equipos"][1]
    if p["estado"] != "PLAYED":
        return f"{_e(a['nombre'])} vs {_e(b['nombre'])}"
    return f"{_e(a['nombre'])} <strong>{a['puntos']}-{b['puntos']}</strong> {_e(b['nombre'])}"


def _fila(p):
    dia, h, _ = _hora(p["inicio"])
    if len(p["equipos"]) < 2:
        return f"<tr><td>{_e(dia)}, {_e(h)}</td><td>{_e(_nombre_partido(p))}</td><td>Por definir</td></tr>"
    return f"<tr><td>{_e(dia)}, {_e(h)}</td><td>{_e(_nombre_partido(p))}</td><td>{_marcador(p)}</td></tr>"


def _url_perfil(j):
    return f"https://npclatino.com/{perfil_slug(j)}/"


def perfil_slug(j):
    return _slug(f"{j['nick']} seleccion dominicana mobile legends")


def articulo(d, ps):
    ev, est = d["evento"], estado_rd(ps)
    a = []
    rec = f"{est['ganados']}-{est['perdidos']}"
    if est["eliminado"]:
        situacion = f"República Dominicana cerró su participación en el {ev['corto']} con récord de {rec} en series."
    elif est["proximo"]:
        dia, h, _ = _hora(est["proximo"]["inicio"])
        rival = next((e["nombre"] for e in est["proximo"]["equipos"] if e["pais"] != "DO"), "por definir")
        situacion = (f"RD va {rec} en series. Su próximo partido es el {_e(dia)} a las {_e(h)} (hora dominicana): "
                     f"{_e(_nombre_partido(est['proximo']).lower())} contra {_e(rival)}.")
    else:
        situacion = f"RD va {rec} en series."
    a.append(f"<p>La <strong>selección dominicana de Mobile Legends</strong> juega el <strong>{_e(ev['nombre'])}</strong>, "
             f"en {_e(ev['sede'])}, {_e(ev['fechas'])}. Aquí seguimos su desempeño partido a partido, con los resultados "
             f"oficiales de <a href=\"{_e(ev['iesf_gg_url'])}\">IESF.GG</a>. {situacion}</p>")
    a.append(f"<p><strong>Formato:</strong> {_e(ev['formato'])} Grupo {ev['grupo']}: {_e(', '.join(ev['grupo_equipos']))}.</p>")
    a.append("<h2>Calendario y resultados de la selección dominicana</h2>")
    a.append("<table><thead><tr><th>Fecha (hora RD)</th><th>Partido</th><th>Resultado</th></tr></thead><tbody>")
    a += [_fila(p) for p in ps if _es_rd(p)]
    a.append("</tbody></table>")
    a.append(f"<h2>Grupo {ev['grupo']}, partido a partido</h2>")
    a.append("<table><thead><tr><th>Fecha (hora RD)</th><th>Partido</th><th>Resultado</th></tr></thead><tbody>")
    a += [_fila(p) for p in _grupo_rd(ps)]
    a.append("</tbody></table>")
    det = [(p, d["partidas"].get(str(p["id"]))) for p in ps if _es_rd(p) and d["partidas"].get(str(p["id"]))]
    if det:
        a.append("<h2>Las partidas de RD</h2>")
        for p, x in det:
            dia, h, _ = _hora(p["inicio"])
            a.append(f"<h3>{_marcador(p)} ({_e(_nombre_partido(p).lower())}, {_e(dia)})</h3>")
            if x.get("resumen"):
                a.append(f"<p>{_e(x['resumen'])}</p>")
            juegos = x.get("juegos") or []
            if juegos:
                a.append("<ul>")
                for jg in juegos:
                    partes = [f"Partida {jg.get('n')}: gana {_e(jg.get('gana'))}"]
                    if jg.get("duracion"):
                        partes.append(f"duración {_e(jg['duracion'])}")
                    if jg.get("heroes_rd"):
                        partes.append("RD con " + _e(", ".join(jg["heroes_rd"])))
                    if jg.get("mvp"):
                        partes.append(f"MVP: {_e(jg['mvp'])}")
                    a.append(f"<li>{'; '.join(partes)}.</li>")
                a.append("</ul>")
            if x.get("video"):
                a.append(f"<p>Partido completo: <a href=\"{_e(x['video'])}\">transmisión oficial de la IESF</a>.</p>")
    a.append("<h2>La selección dominicana</h2><ul>")
    for j in d["plantilla"]:
        cap = ", capitán" if j.get("capitan") else ""
        a.append(f"<li><a href=\"{_url_perfil(j)}\"><strong>{_e(j['nick'])}</strong></a> ({_e(j['nombre'])}): {_e(j['rol'].lower())}{cap}.</li>")
    a.append(f"</ul><p>Plantilla según la <a href=\"{_e(ev['ficha_oficial'])}\">ficha oficial de RD en el WEC26</a>.</p>")
    if d.get("lectura"):
        a.append(f"<h2>Lectura de NPC</h2><p>{_e(d['lectura'])}</p>")
    a.append("<h2>Dónde ver a RD</h2><ul>")
    a += [f"<li><a href=\"{_e(x['url'])}\">{_e(x['nombre'])}</a></li>" for x in ev["donde_ver"]]
    a.append("</ul>")
    a.append(f"<p><em>Fuentes: resultados y calendario de <a href=\"{_e(ev['iesf_gg_url'])}\">IESF.GG</a> y del "
             f"<a href=\"{_e(ev['programa'])}\">programa oficial del WEC26</a>; contexto de torneos anteriores de "
             f"<a href=\"{_e(ev['liquipedia'])}\">Liquipedia</a> (CC-BY-SA). Se actualiza después de cada partido.</em></p>")
    ar = d["articulo"]
    return {"titulo": ar["titulo"], "slug": ar["slug"], "html": "\n".join(a), "focus": ar["focus"], "seo": ar["seo"],
            "metadesc": ar["metadesc"], "extracto": ar["metadesc"], "foto": ar.get("foto"),
            "alt": "Selección dominicana de Mobile Legends en el WEC26: Junn, Desz, INSTNCT, PANINI. y Ricky"}


def perfil(d, j, ps):
    ev, est = d["evento"], estado_rd(ps)
    art = f"https://npclatino.com/{d['articulo']['slug']}/"
    entrenador = j["rol"].lower() == "entrenador"
    cap = " y capitán" if j.get("capitan") else ""
    papel = "entrenador" if entrenador else f"{j['rol'].lower()}{cap}"
    h = [f"<p><strong>{_e(j['nick'])}</strong> ({_e(j['nombre'])}) {_e(j.get('frase') or 'es ' + papel)} de la <strong>selección dominicana de "
         f"Mobile Legends</strong> en el {_e(ev['nombre'])}, que se juega {_e(ev['fechas'])} en Indonesia.</p>"]
    if j.get("nota"):
        h.append(f"<p>{_e(j['nota'])}</p>")
    h.append("<h2>En el Mundial de la IESF 2026</h2>")
    if est["jugados"]:
        h.append("<ul>")
        for p in est["jugados"]:
            dia, _, _ = _hora(p["inicio"])
            linea = f"{_marcador(p)} ({_e(_nombre_partido(p).lower())}, {_e(dia)})"
            x = d["partidas"].get(str(p["id"])) or {}
            heroes = [hr for jg in x.get("juegos") or [] for hr in (jg.get("heroes_por_jugador") or {}).get(j["clave"], [])]
            if heroes:
                linea += f". Héroes: {_e(', '.join(heroes))}"
            mvps = sum(1 for jg in x.get("juegos") or [] if (jg.get("mvp") or "").lower() == j["nick"].lower())
            if mvps:
                linea += f". MVP en {mvps} partida(s)"
            h.append(f"<li>{linea}.</li>")
        h.append("</ul>")
    else:
        h.append("<p>Todavía no ha jugado.</p>")
    h.append(f"<p>Todos los resultados de RD, al día: <a href=\"{art}\">la selección dominicana en el WEC26</a>.</p>")
    if j.get("historial"):
        h.append("<h2>Historial con la selección y en torneos internacionales</h2><ul>")
        for x in j["historial"]:
            h.append(f"<li><strong>{_e(x['torneo'])}</strong>: {_e(x['detalle'])} (<a href=\"{_e(x['fuente'])}\">fuente</a>).</li>")
        h.append("</ul>")
    else:
        h.append("<p>Es su primer torneo internacional registrado con la selección en las fuentes oficiales que consultamos.</p>")
    otros = [o for o in d["plantilla"] if o["clave"] != j["clave"]]
    h.append("<h2>El resto de la selección</h2><ul>")
    h += [f"<li><a href=\"{_url_perfil(o)}\">{_e(o['nick'])}</a>: {_e(o['rol'].lower())}</li>" for o in otros]
    h.append("</ul>")
    h.append(f"<p><em>Fuentes: <a href=\"{_e(ev['ficha_oficial'])}\">ficha oficial del WEC26</a>, "
             f"<a href=\"{_e(ev['iesf_gg_url'])}\">IESF.GG</a> y Liquipedia (CC-BY-SA) para el historial.</em></p>")
    titulo = (f"{j['nick']}, entrenador de la selección dominicana de Mobile Legends: perfil e historial" if entrenador else
              f"{j['nick']}, {j['rol'].lower()}{' y capitán' if j.get('capitan') else ''} de la selección dominicana de Mobile Legends: perfil e historial")
    meta = (f"{j['nick']} ({j['nombre']}), {papel} de la selección dominicana de Mobile Legends en el Mundial de la IESF "
            f"(WEC26): desempeño en el torneo e historial.")[:155]
    return {"titulo": titulo, "slug": perfil_slug(j), "html": "\n".join(h), "focus": f"{j['nick']} Mobile Legends",
            "metadesc": meta, "extracto": meta, "foto": j.get("foto_perfil") or f"fotos/wec26/perfil-{j['clave']}.jpg",
            "alt": f"{j['nick']}, {papel} de la selección dominicana de Mobile Legends en el WEC26"}


def _resumen_api(ps):
    return [(p["id"], p["estado"], [(e["nombre"], e["puntos"], e["resultado"]) for e in p["equipos"]]) for p in ps]


def huella(d, ps):
    return hashlib.sha1((json.dumps(d, sort_keys=True) + json.dumps(_resumen_api(ps)) + str(VERSION)).encode()).hexdigest()


def _buscar(wp, tipo, slug):
    r = wp._web.get(f"{wp.SITIO}/wp-json/wp/v2/{tipo}", params={"slug": slug, "status": "publish,draft,private",
                    "context": "edit", "_fields": "id"}, headers=wp._auth(), timeout=60)
    return r.json()[0]["id"] if r.ok and r.json() else None


def _guardar_post(wp, reg, clave, p, cats):
    pid = reg["posts"].get(clave) or _buscar(wp, "posts", p["slug"])
    datos = {"title": p["titulo"], "content": wp.enlaces_externos_nueva_pestana(p["html"]), "excerpt": p["extracto"],
             "meta": {"_yoast_wpseo_metadesc": p["metadesc"]}}
    if p.get("seo"):
        datos["meta"]["_yoast_wpseo_title"] = p["seo"] + " - NPC Latino"
    if not pid:
        datos.update({"slug": p["slug"], "status": "draft", "categories": cats, "author": wp.AUTOR_ID,
                      "ppma_author": [wp.AUTOR_TERMINO]})
        datos["meta"]["_yoast_wpseo_focuskw"] = p["focus"]
        ruta = os.path.join(RAIZ, p["foto"]) if p.get("foto") else None
        if ruta and os.path.exists(ruta):
            mid, _ = wp.subir_imagen(open(ruta, "rb").read(), os.path.basename(ruta), p.get("alt", p["titulo"]), "image/jpeg")
            datos["featured_media"] = mid
        r = wp._web.post(f"{wp.SITIO}/wp-json/wp/v2/posts", json=datos, headers=wp._auth(), timeout=90)
    else:
        r = wp._web.post(f"{wp.SITIO}/wp-json/wp/v2/posts/{pid}", json=datos, headers=wp._auth(), timeout=90)
    r.raise_for_status()
    reg["posts"][clave] = r.json()["id"]


def sincronizar(estado_cargar, estado_guardar, wp):
    """Llamado por el motor en cada corrida. Solo escribe en WordPress si cambiaron los datos o los resultados."""
    if not wp.disponible():
        return None
    d = cargar()
    ps = partidos(d)
    reg = estado_cargar("wec26.json", {"hash": None, "posts": {}})
    h = huella(d, ps)
    if reg.get("hash") == h:
        return None
    cats = [wp.CATEGORIAS["noticias"], wp.CATEGORIAS["esports"], CAT_ESCENA_LATINA]
    hechos = []
    _guardar_post(wp, reg, "articulo", articulo(d, ps), cats)
    hechos.append("articulo")
    for j in d["plantilla"]:
        _guardar_post(wp, reg, j["clave"], perfil(d, j, ps), cats)
        hechos.append(j["clave"])
    reg["hash"] = h
    reg["rd"] = {k: v for k, v in estado_rd(ps).items() if k in ("ganados", "perdidos", "eliminado")}
    estado_guardar("wec26.json", reg)
    return hechos


if __name__ == "__main__":  # vista previa local: python motor/wec26.py
    d = cargar()
    ps = partidos(d)
    os.makedirs("/tmp/wec26", exist_ok=True)
    a = articulo(d, ps)
    open("/tmp/wec26/articulo.html", "w").write(f"<h1>{a['titulo']}</h1>\n{a['html']}")
    for j in d["plantilla"]:
        p = perfil(d, j, ps)
        open(f"/tmp/wec26/{j['clave']}.html", "w").write(f"<h1>{p['titulo']}</h1>\n{p['html']}")
    print(json.dumps(estado_rd(ps), default=str, ensure_ascii=False)[:600])
