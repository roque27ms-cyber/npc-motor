"""Seguimiento de actualizar_smash64_blueprince.py (17 dic 2026): las dos frases con notas internas del redactor
no coincidieron por el HTML (<i>, enlace a Decomp.dev). Se corrigen aquí, solo si aparecen una vez."""
import json
from comun import req, guardar

POST = 21857
CAMBIOS = [
    ("para Nintendo 64; el porcentaje exacto de finalización debe confirmarse en Decomp.dev, hito que consolida",
     "para Nintendo 64, hito que consolida"),
    ('como descompilación de <i>Super Smash Bros.</i>, sin confirmar oficialmente que el trabajo esté totalmente '
     'terminado, y el código se encuentra listo para dar el salto',
     'como descompilación de <i>Super Smash Bros.</i>, y el código quedó listo para dar el salto'),
]
p = req("GET", f"/wp/v2/posts/{POST}", params={"context": "edit", "_fields": "content"}).json()
c = p["content"]["raw"]
hechos = []
for viejo, nuevo in CAMBIOS:
    if c.count(viejo) == 1:
        c = c.replace(viejo, nuevo)
        hechos.append(nuevo[:50])
w = req("POST", f"/wp/v2/posts/{POST}", json={"content": c}) if hechos else None
v = req("GET", f"/wp/v2/posts/{POST}", params={"context": "edit", "_fields": "content"}).json()["content"]["raw"]
informe = {"http": w.status_code if w is not None else None, "corregidas": hechos,
           "quedan": [k for k in ("debe confirmarse", "sin confirmar oficialmente") if k in v]}
guardar("smash64_frases.json", informe)
print(json.dumps(informe, ensure_ascii=False))
