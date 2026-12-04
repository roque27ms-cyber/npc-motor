"""Saca de «Escena latina» las notas que entraron por error (noticias internacionales sin vínculo latino)."""
import json, os
from comun import req, guardar, OUT
ESCENA = 1101
FUERA = ["Nintendo Switch Online recibe nuevos iconos", "Metroid Ravenous", "La pelea Pokémon se arma",
         "Vinícius Jr Fortnite", "Nintendo Switch 2 subirá de precio", "Policía cibernética; en Dinamarca",
         "Street Fighter 6 EWC 2025: Xiaohai", "Indiana Jones", "Sonic Fox se corona", "REJECT|FUUDO",
         "Partida de Street Fighter 6: Kusanagi", "yTecz es el nuevo campeón", "Xbox lanza control edición limitada",
         "MTV aterriza en Fortnite", "Aumentaran precios de donaciones en Twitch", "Red bull Kumite tiene campeón"]
cambios = json.load(open(os.path.join(OUT, "cambios_01_categorias.json"), encoding="utf-8"))
hechos = []
for x in cambios:
    if ESCENA in x["despues"] and ESCENA not in x["antes"] and any(x["titulo"].startswith(f) for f in FUERA):
        cats = [c for c in x["despues"] if c != ESCENA]
        r = req("POST", f"/wp/v2/posts/{x['id']}", json={"categories": cats})
        hechos.append({"id": x["id"], "titulo": x["titulo"], "http": r.status_code})
print("sacadas de Escena latina:", len(hechos))
guardar("arreglo_escena.json", hechos)
