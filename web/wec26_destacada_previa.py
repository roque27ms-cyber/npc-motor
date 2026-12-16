"""WEC26: la previa RD vs Turquía (26600) deja de usar la misma imagen que el artículo actualizable (26607):
sube un cara a cara RD vs Turquía y lo pone de destacada."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comun import req, guardar
ruta = os.path.join(os.path.dirname(__file__), "..", "fotos", "wec26-previa-rd-turquia.jpg")
alt = "RD vs Turquía en el Mundial de Mobile Legends (WEC26): la selección dominicana frente a la bandera de Turquía"
r = req("POST", "/wp/v2/media", data=open(ruta, "rb").read(),
        headers={"Content-Disposition": 'attachment; filename="rd-vs-turquia-mundial-mobile-legends-wec26.jpg"',
                 "Content-Type": "image/jpeg"})
inf = {"media_http": r.status_code}
if r.status_code < 300:
    mid = r.json()["id"]
    req("POST", f"/wp/v2/media/{mid}", json={"alt_text": alt, "title": "RD vs Turquía WEC26"})
    w = req("POST", "/wp/v2/posts/26600", json={"featured_media": mid})
    inf.update({"media_id": mid, "post_http": w.status_code, "previa": w.json().get("featured_media"),
                "articulo": req("GET", "/wp/v2/posts/26607", params={"_fields": "featured_media"}).json().get("featured_media")})
print(inf); guardar("wec26_destacada_previa.json", inf)
