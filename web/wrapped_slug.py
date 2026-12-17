"""17 dic 2026: la guía Fortnite Wrapped 2026 (post 26746) salió como /fortnite-wrapped-2026-2/ porque el borrador
viejo (26326, en la papelera) conservaba el slug. Se le cambia el slug al viejo y la publicada queda con
/fortnite-wrapped-2026/. WordPress redirige solo la dirección con -2 a la nueva."""
import json
from comun import req, guardar

VIEJO, NUEVO, SLUG = 26326, 26746, "fortnite-wrapped-2026"
inf = {}
v = req("GET", f"/wp/v2/posts/{VIEJO}", params={"context": "edit", "_fields": "id,status,slug"})
inf["viejo_antes"] = v.json() if v.status_code == 200 else v.status_code
if v.status_code == 200 and v.json().get("status") in ("trash", "draft") and v.json().get("slug", "").startswith(SLUG):
    r = req("POST", f"/wp/v2/posts/{VIEJO}", json={"slug": SLUG + "-borrador-viejo"})
    inf["viejo_http"] = r.status_code
n = req("POST", f"/wp/v2/posts/{NUEVO}", json={"slug": SLUG})
inf["nuevo_http"] = n.status_code
d = req("GET", f"/wp/v2/posts/{NUEVO}", params={"_fields": "slug,link,status"}).json()
inf["nuevo"] = d
guardar("wrapped_slug.json", inf)
print(json.dumps(inf, ensure_ascii=False))
