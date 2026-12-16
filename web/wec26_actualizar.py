"""WEC26: pasa al borrador de la previa RD vs Turquía (ya creado) los datos verificados en la web oficial
(canales de transmisión, horario del partido decisivo y de los playoffs, nombres de la ficha oficial)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comun import req, guardar

SLUG = "rd-vs-turquia-mobile-legends-mundial-iesf"
man = json.load(open(os.path.join(os.path.dirname(__file__), "..", "estado", "manual", "wec26rdtur.json")))
inf = {}
r = req("GET", "/wp/v2/posts", params={"slug": SLUG, "status": "draft,publish,pending,future", "context": "edit"})
posts = r.json() if r.status_code == 200 else []
inf["encontrados"] = [(p["id"], p["status"]) for p in posts]
for p in posts:
    viejo = p["content"]["raw"]
    nuevo = viejo
    pares = [
        ("y se transmite por Twitch.</p>", None),
        ("Quien gane el jueves todavía tiene que jugar el partido decisivo contra el perdedor de Malasia–Myanmar por el segundo boleto.</p>", None),
        ("<li><strong>INSTNCT</strong>, carril de experiencia</li>", "<li><strong>INSTNCT</strong> (Elio Olivero), carril de experiencia</li>"),
        ("<li><strong>Junn</strong>, carril medio y capitán</li>", "<li><strong>Junn</strong> (José Ortiz), carril medio y capitán</li>"),
        ("<li><strong>Ricky</strong>, roamer</li>", "<li><strong>Ricky</strong> (Ricky Consuegra), roamer</li>"),
        ("<li><strong>LOYAL</strong>, entrenador</li>", "<li><strong>LOYAL</strong> (Ribel Cruz), entrenador</li>"),
    ]
    c = man["cuerpo_html"]
    # los dos primeros se toman del texto nuevo del editor: el párrafo completo que reemplaza al viejo
    i1 = c.index("y se transmite en el canal oficial"); f1 = c.index("</p>", i1) + 4
    i2 = c.index("Quien gane el jueves juega"); f2 = c.index("</p>", i2) + 4
    pares[0] = (pares[0][0], c[i1:f1]); pares[1] = (pares[1][0], c[i2:f2])
    hechos = []
    for a, b in pares:
        if a in nuevo:
            nuevo = nuevo.replace(a, b); hechos.append(a[:40])
    viejo_lq = 'La plantilla y los resultados están en la '
    if viejo_lq in nuevo:
        i = nuevo.index(viejo_lq); f = nuevo.index("</p>", i)
        j = c.index("La plantilla está en la "); g = c.index("</p>", j)
        nuevo = nuevo[:i] + c[j:g] + nuevo[f:]; hechos.append("plantilla")
    datos = {"content": nuevo}
    meta = man["meta_descripcion"]
    datos["meta"] = {"_yoast_wpseo_metadesc": meta}
    w = req("POST", f"/wp/v2/posts/{p['id']}", json=datos)
    inf[str(p["id"])] = {"cambios": hechos, "http": w.status_code}
    if w.status_code >= 300:  # por si la meta de Yoast no está expuesta en la API: solo el contenido
        w = req("POST", f"/wp/v2/posts/{p['id']}", json={"content": nuevo})
        inf[str(p["id"])]["http_solo_contenido"] = w.status_code
print(inf)
guardar("wec26_actualizar.json", inf)
