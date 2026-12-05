"""Liquipedia: fuente de referencia para resultados, estadísticas, perfiles de jugadores y equipos, y eventos.

Reglas de uso de su API (https://liquipedia.net/api-terms-of-use), que este módulo cumple:
- User-Agent propio con contacto; respuestas gzip.
- Máximo 1 petición cada 2 segundos (no se usa action=parse ni se descargan páginas HTML).
- Todo se guarda en caché (estado/liquipedia.json) el mayor tiempo posible.
- El contenido es CC-BY-SA 3.0: siempre se atribuye y enlaza a Liquipedia como fuente de los datos.

Uso en una nota: "liquipedia": [{"wiki": "fighters", "pagina": "MenaRD"}, {"wiki": "valorant", "pagina": "Leviatán"}]
El motor comprueba que cada página exista y la agrega a las fuentes citadas como «Liquipedia».
"""
import json
import os
import time

import requests

RAIZ = os.path.join(os.path.dirname(__file__), "..")
CACHE = os.path.join(RAIZ, "estado", "liquipedia.json")
UA = "NPC Latino motor/1.0 (https://npclatino.com; medios@npclatino.com)"
PAUSA = 2.1          # segundos entre peticiones
VIGENCIA = 7 * 86400  # una semana de caché

# Wikis de Liquipedia más útiles para la escena latina.
WIKIS = {
    "fighters", "smash", "valorant", "leagueoflegends", "freefire", "callofduty", "counterstrike",
    "dota2", "rocketleague", "fortnite", "pokemon", "apexlegends", "rainbowsix", "overwatch",
    "mobilelegends", "pubgmobile", "ageofempires", "starcraft2", "brawlstars", "clashroyale",
    "hearthstone", "chess", "easportsfc", "marvelrivals", "deadlock", "wildrift", "tetris",
}

_web = requests.Session()
_web.headers.update({"User-Agent": UA, "Accept-Encoding": "gzip"})
_ultima = 0.0


def _cache():
    try:
        return json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        return {}


def _guardar(c):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(c, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _api(wiki, params):
    global _ultima
    espera = PAUSA - (time.time() - _ultima)
    if espera > 0:
        time.sleep(espera)
    _ultima = time.time()
    r = _web.get(f"https://liquipedia.net/{wiki}/api.php", params={**params, "format": "json"}, timeout=20)
    r.raise_for_status()
    return r.json()


def pagina(wiki, titulo):
    """Datos básicos de una página (existe, título y enlace). None si no existe o no se pudo consultar."""
    wiki = (wiki or "").strip().lower()
    titulo = (titulo or "").strip()
    if wiki not in WIKIS or not titulo:
        return None
    clave = f"{wiki}|{titulo}"
    c = _cache()
    if clave in c and time.time() - c[clave].get("t", 0) < VIGENCIA:
        return c[clave].get("p")
    try:
        d = _api(wiki, {"action": "query", "titles": titulo, "redirects": 1, "prop": "info", "inprop": "url"})
        paginas = list((d.get("query") or {}).get("pages", {}).values())
        p = paginas[0] if paginas else {}
        res = None if (not p or "missing" in p or "invalid" in p) else {
            "wiki": wiki, "titulo": p.get("title", titulo), "link": p.get("fullurl") or p.get("canonicalurl")}
    except Exception as e:
        print(f"Liquipedia: no se pudo consultar {wiki}/{titulo}: {e}")
        return None  # no se guarda en caché un fallo de red
    c[clave] = {"t": time.time(), "p": res}
    _guardar(c)
    return res


def buscar(wiki, texto, n=3):
    """Busca páginas por texto (útil para dar con el nombre exacto de un jugador, equipo o torneo)."""
    wiki = (wiki or "").strip().lower()
    if wiki not in WIKIS or not texto:
        return []
    try:
        d = _api(wiki, {"action": "query", "list": "search", "srsearch": texto, "srlimit": n})
        return [x["title"] for x in (d.get("query") or {}).get("search", [])]
    except Exception as e:
        print(f"Liquipedia: búsqueda fallida en {wiki} ({texto}): {e}")
        return []


def fuentes_de(nota):
    """Convierte el campo «liquipedia» de una nota en fuentes citables {fuente, link}."""
    out = []
    for ref in (nota.get("liquipedia") or [])[:4]:
        if not isinstance(ref, dict):
            continue
        p = pagina(ref.get("wiki"), ref.get("pagina"))
        if p and p.get("link"):
            out.append({"fuente": f"Liquipedia: {p['titulo']}", "link": p["link"]})
    return out


if __name__ == "__main__":
    import sys
    w, t = (sys.argv[1:3] + ["fighters", "MenaRD"])[:2]
    print(pagina(w, t))
