"""WEC26: crédito de la FDDE en la foto del escenario (media 26661)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comun import req, guardar
w = req("POST", "/wp/v2/media/26661", json={"caption": "Foto: Federación Dominicana de Deporte Electrónico (FDDE)"})
inf = {"http": w.status_code, "caption": (w.json().get("caption") or {}).get("raw")}
print(inf); guardar("wec26_credito_foto.json", inf)
