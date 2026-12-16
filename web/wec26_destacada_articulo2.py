"""WEC26: el artículo actualizable (26607) usa la foto real de la selección en el escenario del WEC26."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comun import req, guardar
ruta = os.path.join(os.path.dirname(__file__), "..", "fotos", "wec26-seleccion-escenario.jpg")
alt = "La selección dominicana de Mobile Legends en el escenario del Mundial de la IESF (WEC26) en Banten, Indonesia"
r = req("POST", "/wp/v2/media", data=open(ruta, "rb").read(),
        headers={"Content-Disposition": 'attachment; filename="seleccion-dominicana-mobile-legends-escenario-wec26.jpg"',
                 "Content-Type": "image/jpeg"})
inf = {"media_http": r.status_code}
if r.status_code < 300:
    mid = r.json()["id"]
    req("POST", f"/wp/v2/media/{mid}", json={"alt_text": alt, "title": "Selección dominicana de Mobile Legends en el WEC26"})
    w = req("POST", "/wp/v2/posts/26607", json={"featured_media": mid})
    inf.update({"media_id": mid, "articulo": w.json().get("featured_media"),
                "previa": req("GET", "/wp/v2/posts/26600", params={"_fields": "featured_media"}).json().get("featured_media")})
print(inf); guardar("wec26_destacada_articulo2.json", inf)
