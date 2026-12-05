"""Plan de las notas «rastreadas sin indexar» (aprobado por Roque, 5 dic 2026).

Lee web/plan_notas.json (hecho con Search Console del 5 dic):
- Quitar: nota genérica caducada → papelera (se puede restaurar 30 días) + redirección 301 (Yoast) a la nota parecida o a su categoría.
- Unir: las notas de un mismo tema → papelera + 301 a la nota base del grupo o a la nota ya indexada del tema. La base se queda.
- Reforzar / Esperar: no se tocan aquí (salvo los índices de guías, abajo).
Además:
- Los enlaces de «Sigue leyendo» que apunten a notas quitadas pasan a su destino (o se quitan si el destino es una categoría).
- 301 de las URLs viejas /uncategorized/AAAA/slug/ que ya no existen hacia la URL actual de la nota.
- Slug de la nota de Zelda con «focus-keyphrase» corregido + 301.
- Índices de guías (Indiana Jones, FF7 Rebirth): se añaden al final las guías del juego que el índice aún no enlaza.

Con "modo": "prueba" en plan_notas.json no escribe nada: solo informa lo que haría.
Antes de tocar nada guarda el contenido de cada nota afectada en informes/respaldo_plan_notas.json.gz.
"""
import gzip, html, json, os, re, time
from urllib.parse import urlparse
from comun import req, todos, guardar, OUT, SITIO, S

PLAN = json.load(open(os.path.join(os.path.dirname(__file__), "plan_notas.json"), encoding="utf-8"))
PRUEBA = PLAN.get("modo", "prueba") != "aplicar"
MARCA_A, MARCA_B = "<!-- npc-sigue-leyendo -->", "<!-- /npc-sigue-leyendo -->"
GUIAS_A, GUIAS_B = "<!-- npc-guias-relacionadas -->", "<!-- /npc-guias-relacionadas -->"
print("MODO:", "PRUEBA (no escribe)" if PRUEBA else "APLICAR")


def ruta(u):
    return urlparse(u).path


def norm(u):
    return re.sub(r"^https?://(www\.)?", "", u.split("#")[0].split("?")[0].rstrip("/"))


posts = todos("/wp/v2/posts", status="publish", context="edit",
              _fields="id,slug,link,title,content,categories")
print("notas publicadas:", len(posts))
if len(posts) < 900:
    raise SystemExit("La web devolvió pocas notas: no toco nada.")
por_id = {p["id"]: p for p in posts}
por_slug = {p["slug"]: p for p in posts}
cats = {c["slug"]: c["link"] for c in todos("/wp/v2/categories", _fields="slug,link")}

notas = PLAN["notas"]
quitar = [x for x in notas if x["accion"] in ("Quitar", "Unir") and not x.get("base")]
fuera = {x["id"] for x in quitar}

# Bases de cada grupo «Unir»
bases = {x["grupo"]: x["id"] for x in notas if x.get("base")}

problemas, acciones = [], []


def destino_de(x):
    d = x.get("destino", "")
    if d.startswith("cat:"):
        return cats.get(d[4:]) or cats.get("noticias"), "categoria"
    if d.startswith("slug:"):
        p = por_slug.get(d[5:])
        return (p["link"], "nota") if p and p["id"] not in fuera else (None, "nota")
    if d.startswith("prefijo:"):
        cand = [p for p in posts if p["slug"].startswith(d[8:]) and p["id"] not in fuera]
        return (cand[0]["link"], "nota") if cand else (None, "nota")
    if d == "base":
        b = por_id.get(bases.get(x["grupo"]))
        return (b["link"], "nota") if b else (None, "nota")
    return None, ""


plan_q = []
for x in quitar:
    p = por_id.get(x["id"])
    if not p:
        problemas.append({"id": x["id"], "slug": x["slug"], "problema": "no está publicada (ya quitada o cambió)"})
        continue
    dest, tipo = destino_de(x)
    if not dest and x["accion"] == "Quitar":
        dest, tipo = cats.get("noticias"), "categoria"
    if not dest:
        problemas.append({"id": x["id"], "slug": x["slug"], "problema": "sin destino para unir: se deja"})
        continue
    plan_q.append({"id": p["id"], "accion": x["accion"], "grupo": x["grupo"], "origen": p["link"], "destino": dest, "tipo": tipo,
                   "titulo": html.unescape(p["title"].get("raw") or "")})
print("a quitar con 301:", len(plan_q), "| problemas:", len(problemas))
mapa = {norm(q["origen"]): q for q in plan_q}

# Respaldo
respaldo = {q["id"]: {"link": q["origen"], "titulo": q["titulo"], "contenido": por_id[q["id"]]["content"].get("raw")} for q in plan_q}

# 1) «Sigue leyendo»: cambiar enlaces a notas quitadas
cambios_bloques = []
for p in posts:
    if p["id"] in fuera:
        continue
    crudo = p["content"].get("raw") or ""
    if MARCA_A not in crudo or MARCA_B not in crudo:
        continue
    ini, fin = crudo.index(MARCA_A), crudo.index(MARCA_B) + len(MARCA_B)
    bloque = crudo[ini:fin]
    nuevo = bloque
    n = 0
    for li in re.findall(r"<li>.*?</li>", bloque, re.S):
        hs = re.findall(r'href="([^"]+)"', li)
        q = next((mapa[norm(h)] for h in hs if norm(h) in mapa), None)
        if not q:
            continue
        n += 1
        if q["tipo"] == "nota" and norm(q["destino"]) != norm(p["link"]) and norm(q["destino"]) not in nuevo:
            t = html.escape(html.unescape(por_slug.get(urlparse(q["destino"]).path.strip("/").split("/")[-1], {}).get("title", {}).get("raw", "")) or "")
            li2 = re.sub(r'href="[^"]+"', f'href="{q["destino"]}"', li, count=1)
            if t:
                li2 = re.sub(r">[^<]+</a>", f">{t}</a>", li2, count=1)
            nuevo = nuevo.replace(li, li2)
        else:
            nuevo = nuevo.replace(li, "")
    if n:
        if not re.search(r"<li>", nuevo):
            nuevo = ""
        respaldo[f"bloque_{p['id']}"] = bloque
        cambios_bloques.append({"id": p["id"], "enlaces": n, "nuevo": crudo[:ini].rstrip() + ("\n\n" + nuevo if nuevo else "") + crudo[fin:]})
print("notas con «Sigue leyendo» a corregir:", len(cambios_bloques))

# 2) Índices de guías
indices = []
for hub_slug, patron in PLAN.get("indices", {}).items():
    hub = por_slug.get(hub_slug)
    if not hub:
        problemas.append({"slug": hub_slug, "problema": "no encontré el índice de guías"})
        continue
    crudo = hub["content"].get("raw") or ""
    ya = {norm(h) for h in re.findall(r'href="([^"]+)"', crudo)}
    faltan = [p for p in posts if re.search(patron, p["slug"]) and p["id"] != hub["id"] and p["id"] not in fuera and norm(p["link"]) not in ya]
    if not faltan:
        continue
    faltan.sort(key=lambda p: p["slug"])
    items = "".join(f'<li><a href="{p["link"]}">{html.escape(html.unescape(p["title"].get("raw") or ""))}</a></li>' for p in faltan)
    bloque = f'{GUIAS_A}\n<h2>Más guías de este juego</h2>\n<ul>{items}</ul>\n{GUIAS_B}'
    if GUIAS_A in crudo and GUIAS_B in crudo:
        nuevo = re.sub(re.escape(GUIAS_A) + ".*?" + re.escape(GUIAS_B), bloque, crudo, flags=re.S)
    elif MARCA_A in crudo:
        nuevo = crudo.replace(MARCA_A, bloque + "\n\n" + MARCA_A, 1)
    else:
        nuevo = crudo.rstrip() + "\n\n" + bloque
    respaldo[f"indice_{hub['id']}"] = crudo
    indices.append({"id": hub["id"], "indice": hub["link"], "anadidas": [p["link"] for p in faltan], "nuevo": nuevo})
print("índices de guías a completar:", [(i["indice"], len(i["anadidas"])) for i in indices])

# 3) /uncategorized/ viejas → URL actual
uncat = []
for viejo in PLAN.get("uncategorized_viejas", []):
    slug = viejo.strip("/").split("/")[-1]
    p = por_slug.get(slug)
    if not p or norm(p["link"]) == norm(SITIO + viejo):
        continue
    if p["id"] in fuera:
        continue  # la nota se quita: su propio 301 la cubre más abajo
    uncat.append({"origen": viejo, "destino": p["link"]})
print("301 de /uncategorized/ viejas:", len(uncat))

# 4) Zelda
z = PLAN.get("zelda", {})
zelda = None
pz = por_slug.get(z.get("viejo", ""))
if pz and z.get("nuevo") not in por_slug:
    zelda = {"id": pz["id"], "origen": pz["link"], "nuevo_slug": z["nuevo"]}
print("zelda:", zelda)

with gzip.open(os.path.join(OUT, "respaldo_plan_notas.json.gz"), "wt", encoding="utf-8") as f:
    json.dump(respaldo, f, ensure_ascii=False)


def redir(origen_url, destino_url):
    o, d = ruta(origen_url).strip("/"), ruta(destino_url).strip("/")
    if PRUEBA:
        return {"origen": o, "destino": d, "http": "prueba"}
    r = req("POST", "/yoast/v1/redirects", json={"origin": o, "target": d, "type": 301, "format": "plain"})
    return {"origen": o, "destino": d, "http": r.status_code, "resp": r.text[:120]}


res = {"bloques": [], "indices": [], "papelera": [], "redirecciones": [], "uncategorized": [], "zelda": None}
if not PRUEBA:
    for c in cambios_bloques:
        r = req("POST", f"/wp/v2/posts/{c['id']}", json={"content": c["nuevo"]})
        res["bloques"].append({"id": c["id"], "enlaces": c["enlaces"], "http": r.status_code})
        time.sleep(1.5)
    for i in indices:
        r = req("POST", f"/wp/v2/posts/{i['id']}", json={"content": i["nuevo"]})
        res["indices"].append({"indice": i["indice"], "anadidas": len(i["anadidas"]), "http": r.status_code})
    for q in plan_q:
        r = req("DELETE", f"/wp/v2/posts/{q['id']}")
        res["papelera"].append({"id": q["id"], "http": r.status_code})
        res["redirecciones"].append({**redir(q["origen"], q["destino"]), "accion": q["accion"]})
        time.sleep(1.5)
    for u in uncat:
        res["uncategorized"].append(redir(SITIO + u["origen"], u["destino"]))
        time.sleep(1)
    if zelda:
        r = req("POST", f"/wp/v2/posts/{zelda['id']}", json={"slug": zelda["nuevo_slug"]})
        nuevo_link = r.json().get("link") if r.status_code == 200 else None
        res["zelda"] = {"http": r.status_code, "nuevo": nuevo_link, "redir": redir(zelda["origen"], nuevo_link) if nuevo_link else None}

    # Comprobación: cada origen debe dar 301 al destino
    time.sleep(10)
    malos = []
    muestra = [r["origen"] for r in res["redirecciones"]] + [u["origen"].strip("/") for u in uncat]
    for o in muestra:
        try:
            g = S.get(f"{SITIO}/{o}/", allow_redirects=False, timeout=30)
            if g.status_code not in (301, 308):
                malos.append({"origen": o, "http": g.status_code})
        except Exception as e:
            malos.append({"origen": o, "error": str(e)[:80]})
    res["comprobacion"] = {"revisadas": len(muestra), "sin_301": malos}
    print("comprobación:", len(muestra), "revisadas,", len(malos), "sin 301")

resumen = {"modo": "prueba" if PRUEBA else "aplicar", "quitadas": len(plan_q),
           "por_accion": {a: sum(1 for q in plan_q if q["accion"] == a) for a in ("Quitar", "Unir")},
           "sigue_leyendo": len(cambios_bloques), "indices": [(i["indice"], len(i["anadidas"])) for i in indices],
           "uncategorized": len(uncat), "zelda": bool(zelda), "problemas": len(problemas)}
if not PRUEBA:
    resumen.update({"papelera_ok": sum(1 for x in res["papelera"] if x["http"] == 200),
                    "redirecciones_ok": sum(1 for x in res["redirecciones"] + res["uncategorized"] if x["http"] == 200),
                    "bloques_ok": sum(1 for x in res["bloques"] if x["http"] == 200)})
print(json.dumps(resumen, ensure_ascii=False))
guardar("plan_notas_informe.json", {"resumen": resumen, "problemas": problemas,
                            "plan": [{k: q[k] for k in ("id", "accion", "grupo", "origen", "destino", "titulo")} for q in plan_q],
                            "uncategorized": uncat, "indices": [{k: i[k] for k in ("indice", "anadidas")} for i in indices],
                            "zelda": zelda, "resultado": res})
