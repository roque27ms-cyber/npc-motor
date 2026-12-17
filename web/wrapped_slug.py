"""17 dic 2026: revertir. El sitio usa Permalink Manager, que guarda la URL aparte: cambiar el slug no movió la
dirección (sigue /fortnite-wrapped-2026-2/) y dejó slug y URL desalineados. Se vuelve a poner el slug con -2."""
import json
from comun import req, guardar
n = req("POST", "/wp/v2/posts/26746", json={"slug": "fortnite-wrapped-2026-2"})
d = req("GET", "/wp/v2/posts/26746", params={"_fields": "slug,link,status"}).json()
inf = {"http": n.status_code, "nuevo": d}
guardar("wrapped_slug.json", inf)
print(json.dumps(inf, ensure_ascii=False))
