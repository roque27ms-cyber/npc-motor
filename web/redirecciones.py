"""Redirecciones 301 (Yoast Premium) de las categorías fusionadas hacia Noticias, con su URL real."""
from urllib.parse import urlparse
import requests
from comun import req, guardar, SITIO
rr = req("GET", "/wp/v2/categories/181", params={"_fields": "link,slug"})
if rr.status_code != 200:
    raise SystemExit(f"La web no respondió bien ({rr.status_code}): {rr.text[:200]}")
noticias = rr.json()
destino = urlparse(noticias["link"]).path.strip("/")            # p. ej. «noticias» o «category/noticias»
base = destino[: -len(noticias["slug"])]                         # «» o «category/»
out = []
for viejo in ("la-industria", "entretenimiento"):
    origen = base + viejo
    r = \
        req("POST", "/yoast/v1/redirects", json={"origin": origen, "target": destino, "type": 301, "format": "plain"})
    prueba = requests.get(f"{SITIO}/{origen}/", allow_redirects=False, timeout=30, headers={"User-Agent": "NPC web"})
    out.append({"origen": "/" + origen + "/", "destino": "/" + destino + "/", "http": r.status_code, "respuesta": r.text[:200],
                "prueba": prueba.status_code, "location": prueba.headers.get("Location")})
print(out)
guardar("redirecciones.json", out)
