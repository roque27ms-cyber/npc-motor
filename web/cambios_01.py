"""Cambios 01 aprobados por Roque (4 dic 2026): seguridad, categorías, menú principal y limpieza.
Todo queda anotado en web/informes/cambios_01.json (qué se hizo y cómo deshacerlo)."""
import html, re
from comun import req, todos, guardar

log = []


def anota(**k):
    log.append(k)
    print(k)


# ---------- 1. Seguridad: desactivar Duplicator y WPGraphQL ----------
for p in req("GET", "/wp/v2/plugins").json():
    if (p["name"].startswith("Duplicator") or p["name"] == "WPGraphQL") and p["status"] == "active":
        r = req("POST", "/wp/v2/plugins/" + p["plugin"], json={"status": "inactive"})
        anota(paso="seguridad", accion="desactivar plugin", plugin=p["plugin"], http=r.status_code,
              deshacer="activar de nuevo en Plugins")

# ---------- 3. Categorías ----------
cats = {c["slug"]: c for c in todos("/wp/v2/categories", _fields="id,name,slug,count")}
NOTICIAS, ESPORTS, GUIAS, EVENTOS = 181, 149, 878, 159
# 3a. Crear «Escena latina»
if "escena-latina" in cats:
    ESCENA = cats["escena-latina"]["id"]
else:
    r = req("POST", "/wp/v2/categories", json={"name": "Escena latina", "slug": "escena-latina",
            "description": "Jugadores, equipos y torneos de República Dominicana y Latinoamérica."})
    ESCENA = r.json().get("id")
    anota(paso="categorías", accion="crear categoría", nombre="Escena latina", id=ESCENA, http=r.status_code)

LATINO = re.compile(r"Rep[úu]blica Dominicana|dominican|\bRD\b|MenaRD|Noah|latin|Latinoam|LATAM|M[ée]xic|Puerto Ric|"
                    r"Colombia|Argentin|\bChile|\bPer[úu]\b|Venezuel|Brasil|Brazil|Blink Respawn|eFight|Santo Domingo|"
                    r"Caribe|Leviat[áa]n|\bKR[ÜU]\b|Isurus|Furious Gaming|\b9z\b|Centroam|Costa Rica|Guatemala|Panam[áa]|"
                    r"Ecuador|Uruguay|Paraguay|Bolivia|Honduras|Salvador|Nicaragua|Cuba", re.I)
ESP = re.compile(r"esports|e-sports|torneo|campeonat|\bliga\b|mundial|\bmajor\b|\bEvo\b|Capcom Cup|Tekken World|"
                 r"\bLoL\b|League of Legends|Valorant|\bCS2\b|Counter-Strike|Free Fire|\bVCT\b|\bLEC\b|\bLCK\b|"
                 r"clasificator|final(es)?\b|bracket|top 8|gana\b|campe[óo]n", re.I)
GUIA = re.compile(r"gu[íi]a|c[óo]mo |trucos|todos los|paso a paso|requisitos|d[óo]nde encontrar", re.I)
EVENTO = re.compile(r"evento|concierto|feria|convenci[óo]n|showcase|\bdirect\b|game awards|gamescom|state of play|"
                    r"festival|expo", re.I)

posts = todos("/wp/v2/posts", status="publish", _fields="id,title,excerpt,categories")
movidas = {"escena": 0, "industria": 0, "entretenimiento": 0, "sin_categoria": 0}
cambios_cat = []
for p in posts:
    t = html.unescape(re.sub(r"<[^>]+>", " ", p["title"]["rendered"] + " " + p["excerpt"]["rendered"]))
    titulo = html.unescape(p["title"]["rendered"])
    t = re.sub(r"NPC ?Latino|npclatino", " ", t, flags=re.I)  # el nombre del medio no cuenta como escena latina
    antes = list(p["categories"])
    nuevas = set(antes)
    # 3b. «La industria» y «Entretenimiento» se fusionan en Noticias
    for slug, clave in (("la-industria", "industria"), ("entretenimiento", "entretenimiento")):
        c = cats.get(slug)
        if c and c["id"] in nuevas:
            nuevas.discard(c["id"]); nuevas.add(NOTICIAS); movidas[clave] += 1
    # 3c. Las que solo están en «Uncategorized»
    if nuevas <= {1}:
        nuevas.discard(1)
        if ESP.search(titulo): nuevas.add(ESPORTS)
        elif GUIA.search(titulo): nuevas.add(GUIAS)
        elif EVENTO.search(titulo): nuevas.add(EVENTOS)
        else: nuevas.add(NOTICIAS)
        movidas["sin_categoria"] += 1
    nuevas.discard(1)
    # 3d. Escena latina (además de su categoría)
    if ESCENA and LATINO.search(t) and ESCENA not in nuevas:
        nuevas.add(ESCENA); movidas["escena"] += 1
    if set(antes) != nuevas:
        r = req("POST", f"/wp/v2/posts/{p['id']}", json={"categories": sorted(nuevas)})
        cambios_cat.append({"id": p["id"], "titulo": titulo[:90], "antes": antes, "despues": sorted(nuevas),
                            "http": r.status_code})
anota(paso="categorías", accion="reasignar notas", resumen=movidas, notas_cambiadas=len(cambios_cat),
      errores=sum(1 for c in cambios_cat if c["http"] != 200))
guardar("cambios_01_categorias.json", cambios_cat)

# 3e. Borrar las categorías fusionadas (ya vacías) y redirigir su dirección a Noticias
for slug in ("la-industria", "entretenimiento"):
    c = cats.get(slug)
    if not c:
        continue
    quedan = int(req("GET", "/wp/v2/posts", params={"categories": c["id"], "per_page": 1}).headers.get("X-WP-Total", 0))
    if quedan:
        anota(paso="categorías", accion="NO se borra (aún tiene notas)", categoria=slug, quedan=quedan)
        continue
    r = req("DELETE", f"/wp/v2/categories/{c['id']}", params={"force": "true"})
    anota(paso="categorías", accion="borrar categoría fusionada", categoria=slug, id=c["id"], http=r.status_code)
    rr = req("POST", "/yoast/v1/redirects", json={"origin": f"category/{slug}", "target": "category/noticias",
                                                    "type": 301, "format": "plain"})
    anota(paso="categorías", accion="redirección 301 en Yoast", origen=f"/category/{slug}", http=rr.status_code,
          detalle=rr.text[:150])

# ---------- 4. Menú principal: «Escena latina» y «Entrevistas» ----------
menus = todos("/wp/v2/menus", _fields="id,name,locations")
header = next((m for m in menus if "primary_menu" in (m.get("locations") or [])), None)
if header:
    items = sorted(todos("/wp/v2/menu-items", menus=header["id"], _fields="id,title,parent,menu_order,object_id,object"),
                   key=lambda i: i["menu_order"])
    ya = {(i["object"], i["object_id"]) for i in items}
    nuevos = [("Escena latina", ESCENA), ("Entrevistas", 172)]
    # van justo después de «Esports»
    tops = [i for i in items if i["parent"] == 0]
    pos = next((k for k, i in enumerate(tops) if re.sub(r"<[^>]+>", "", i["title"]["rendered"]).strip() == "Esports"), len(tops) - 1)
    orden = [i["id"] for i in tops]
    insertar = []
    for nombre, cid in nuevos:
        if cid and ("category", cid) not in ya:
            r = req("POST", "/wp/v2/menu-items", json={"title": nombre, "type": "taxonomy", "object": "category",
                                                       "object_id": cid, "menus": header["id"], "status": "publish",
                                                       "menu_order": 999})
            nid = r.json().get("id")
            anota(paso="menú", accion="agregar al menú principal", item=nombre, id=nid, http=r.status_code)
            if nid: insertar.append(nid)
    if insertar:
        orden = orden[:pos + 1] + insertar + orden[pos + 1:]
        # reordena los de primer nivel; los submenús conservan su orden relativo
        n = 1
        por_padre = {}
        for i in items:
            if i["parent"]:
                por_padre.setdefault(i["parent"], []).append(i["id"])
        for top in orden:
            req("POST", f"/wp/v2/menu-items/{top}", json={"menu_order": n}); n += 1
            for hijo in por_padre.get(top, []):
                req("POST", f"/wp/v2/menu-items/{hijo}", json={"menu_order": n}); n += 1
        anota(paso="menú", accion="reordenar", orden_primer_nivel=orden)

# ---------- 5. Limpieza: página «test», páginas y menú de la demo ----------
ajustes = req("GET", "/wp/v2/settings").json()
portada = ajustes.get("page_on_front")
en_menus = {i["object_id"] for m in menus for i in todos("/wp/v2/menu-items", menus=m["id"], _fields="object_id,object")
            if i.get("object") == "page"} if menus else set()
for pg in todos("/wp/v2/pages", _fields="id,title,slug,link,status"):
    t = html.unescape(pg["title"]["rendered"]).strip()
    if pg["id"] == portada:
        continue
    if t.lower() == "test" or t == "Games Home" or (t == "Home" and pg["id"] not in en_menus):
        r = req("DELETE", f"/wp/v2/pages/{pg['id']}")
        anota(paso="limpieza", accion="página a la papelera", titulo=t, id=pg["id"], link=pg["link"], http=r.status_code,
              deshacer="Páginas → Papelera → Restaurar")
demo = next((m for m in menus if m["name"] == "Menu 1" and not m.get("locations")), None)
if demo:
    r = req("DELETE", f"/wp/v2/menus/{demo['id']}", params={"force": "true"})
    anota(paso="limpieza", accion="borrar menú demo del tema", menu="Menu 1", http=r.status_code)
anota(paso="info", portada_id=portada, muestra_en_portada=ajustes.get("show_on_front"))
guardar("cambios_01.json", log)
