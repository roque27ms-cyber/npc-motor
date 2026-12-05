"""Aplica revisiones de notas ya publicadas (tandas en web/revisiones/tanda_XX.json, propuestas por Claude).

Solo aplica las que tienen "aprobada": true y que no estén ya en informes/revisiones_aplicadas.json.
Roque aprueba en la pestaña «Revisiones» de la hoja del plan; Claude marca "aprobada" en el JSON y sube el cambio.

Tipos:
- reescribir: cambia el cuerpo (todo lo que va antes del bloque «Sigue leyendo», que se conserva). Las marcas
  <!--FIG:n--> se cambian por la imagen n de la nota original y {{LINK:prefijo-del-slug}} por la URL real.
- editar / limpiar: cambios puntuales (ops): reemplazar [viejo, nuevo], quitar_parrafo_con "texto", agregar_al_inicio "html".
  Si un cambio no encaja con el texto actual, esa nota no se toca y queda en el informe.
También puede cambiar título, título SEO, meta descripción y frase clave de Yoast.
Antes de tocar cada nota guarda su versión anterior en informes/respaldo_revisiones.json.gz (WordPress además guarda revisiones).
"""
import glob, gzip, json, os, re, time
from comun import req, todos, guardar, OUT

AQUI = os.path.dirname(__file__)
MARCA = "<!-- npc-sigue-leyendo -->"
hechas_f = os.path.join(OUT, "revisiones_aplicadas.json")
hechas = json.load(open(hechas_f, encoding="utf-8")) if os.path.exists(hechas_f) else {}
respaldo_f = os.path.join(OUT, "respaldo_revisiones.json.gz")
respaldo = json.load(gzip.open(respaldo_f, "rt", encoding="utf-8")) if os.path.exists(respaldo_f) else {}

pendientes = []
for f in sorted(glob.glob(os.path.join(AQUI, "revisiones", "tanda_*.json"))):
    tanda = os.path.basename(f)[:-5]
    for r in json.load(open(f, encoding="utf-8")):
        clave = f"{tanda}:{r['id']}"
        if r.get("aprobada") and clave not in hechas:
            pendientes.append((clave, r))
print("revisiones aprobadas pendientes:", len(pendientes))
if not pendientes:
    raise SystemExit(0)

posts = todos("/wp/v2/posts", status="publish", _fields="id,slug,link")
pages = todos("/wp/v2/pages", status="publish", _fields="id,slug,link")


def enlace(pref):
    for lista in (posts, pages):
        c = [p for p in lista if p["slug"] == pref] or [p for p in lista if p["slug"].startswith(pref)]
        if c:
            return c[0]["link"]
    return None


def quitar_parrafo(crudo, texto):
    for m in re.finditer(r"(<!-- wp:paragraph[^>]*-->\s*)?<p[^>]*>.*?</p>(\s*<!-- /wp:paragraph -->)?", crudo, re.S):
        if texto in m.group(0):
            return crudo[:m.start()].rstrip() + "\n\n" + crudo[m.end():].lstrip()
    return None


resultado = []
for clave, r in pendientes:
    g = req("GET", f"/wp/v2/posts/{r['id']}", params={"context": "edit", "_fields": "id,link,title,content,meta"})
    if g.status_code != 200:
        resultado.append({"clave": clave, "error": f"no pude leer la nota ({g.status_code})"})
        continue
    p = g.json()
    crudo = p["content"]["raw"]
    error, nuevo = None, crudo

    if r["tipo"] == "reescribir":
        cuerpo, sigue = (crudo.split(MARCA, 1) + [""])[:2]
        figs = re.findall(r"<!-- wp:image.*?<!-- /wp:image -->", cuerpo, re.S) or re.findall(r"<figure.*?</figure>", cuerpo, re.S)
        texto = r["cuerpo"]
        for n in sorted({int(x) for x in re.findall(r"<!--FIG:(\d+)-->", texto)}):
            texto = texto.replace(f"<!--FIG:{n}-->", figs[n - 1] if n <= len(figs) else "")
        nuevo = texto
        if sigue:
            nuevo += "\n\n" + MARCA + sigue
    else:
        for op in r.get("ops", []):
            if "reemplazar" in op:
                viejo, nv = op["reemplazar"]
                if viejo not in nuevo:
                    error = f"no encontré: {viejo[:60]}"
                    break
                nuevo = nuevo.replace(viejo, nv, 1)
            elif "quitar_parrafo_con" in op:
                x = quitar_parrafo(nuevo, op["quitar_parrafo_con"])
                if x is None:
                    error = f"no encontré el párrafo: {op['quitar_parrafo_con'][:60]}"
                    break
                nuevo = x
            elif "agregar_al_inicio" in op:
                nuevo = op["agregar_al_inicio"] + "\n\n" + nuevo
    faltan = []
    for pref in set(re.findall(r"\{\{LINK:([^}]+)\}\}", nuevo)):
        u = enlace(pref)
        if not u:
            faltan.append(pref)
        nuevo = nuevo.replace("{{LINK:" + pref + "}}", u or "")
    nuevo = re.sub(r'<a href="">(.*?)</a>', r"\1", nuevo)
    if error:
        resultado.append({"clave": clave, "error": error})
        continue

    cuerpo_post = {"content": nuevo}
    if r.get("titulo"):
        cuerpo_post["title"] = r["titulo"]
    meta = {k: r[c] for c, k in (("seo_titulo", "_yoast_wpseo_title"), ("seo_meta", "_yoast_wpseo_metadesc"),
                                  ("seo_frase", "_yoast_wpseo_focuskw")) if r.get(c)}
    if meta:
        cuerpo_post["meta"] = meta
    respaldo[clave] = {"titulo": p["title"]["raw"], "contenido": crudo, "meta": {k: (p.get("meta") or {}).get(k) for k in meta}}
    w = req("POST", f"/wp/v2/posts/{r['id']}", json=cuerpo_post)
    ok = w.status_code == 200
    meta_ok = None
    if ok and meta:
        v = req("GET", f"/wp/v2/posts/{r['id']}", params={"context": "edit", "_fields": "meta"}).json().get("meta") or {}
        meta_ok = all(v.get(k) == val for k, val in meta.items())
    resultado.append({"clave": clave, "http": w.status_code, "link": p["link"], "meta_ok": meta_ok, "enlaces_sin_resolver": faltan})
    if ok:
        hechas[clave] = time.strftime("%Y-%m-%d %H:%M")
    time.sleep(2)

with gzip.open(respaldo_f, "wt", encoding="utf-8") as f:
    json.dump(respaldo, f, ensure_ascii=False)
guardar("revisiones_aplicadas.json", hechas)
guardar("revisiones_resultado.json", resultado)
print(json.dumps(resultado, ensure_ascii=False, indent=1))
