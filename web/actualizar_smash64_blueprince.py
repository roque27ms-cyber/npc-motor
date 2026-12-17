"""Pedido de Roque (17 dic 2026, revisión de analíticas): actualizar las guías que traen búsquedas de Google.

1) Smash 64 (post 21857): la nota decía «vienen ports para Android», pero el port ya salió (BattleShip v1.6,
   12 ago 2026, verificado en github.com/JRickey/BattleShip). Nuevo título, título SEO, meta y extracto con la
   búsqueda real («super smash bros 64 android»), bloque de actualización arriba y dos frases con notas internas
   del redactor («debe confirmarse en Decomp.dev») corregidas. La URL no cambia.
2) Blue Prince (post 9854): no tenía meta descripción. Se le pone una. No se toca el contenido.

Guarda respaldo en informes/respaldo_smash64_blueprince.json antes de cambiar nada. Si ya está aplicado, no repite."""
import json, os
from comun import req, guardar, OUT

RESPALDO = os.path.join(OUT, "respaldo_smash64_blueprince.json")
informe = {}

# ---------- 1) Smash 64 ----------
SMASH = 21857
TITULO = "Super Smash Bros. 64 en Android: el port BattleShip ya está disponible"
SEO_T = "Super Smash Bros 64 en Android: port BattleShip disponible"
META = ("Super Smash Bros. 64 ya tiene port nativo para Android: BattleShip v1.6. Qué necesitas, qué trae "
        "y por qué funciona solo con tu propia copia del juego.")
EXTRACTO = ("Super Smash Bros. 64 ya tiene port nativo para Android, PC, Mac y Linux: BattleShip, hecho sobre la "
            "descompilación ssb-decomp-re. Va por la versión 1.6 y necesita tu propia copia del juego.")
MARCA = "<!-- npc-actualizacion-battleship -->"
BLOQUE = MARCA + """
<div style="border-left:4px solid #ff6b00;background:#fff4ec;padding:14px 18px;margin:0 0 24px;border-radius:6px">
<p style="margin:0"><strong>Actualización (17 de diciembre de 2026):</strong> el port ya salió. Se llama BattleShip, funciona en Android, Windows, macOS y Linux, y va por la versión 1.6.</p>
</div>
<h2>Super Smash Bros. 64 en Android: así está el port BattleShip</h2>
<p>BattleShip es un port nativo de Super Smash Bros. para Nintendo 64. Lo creó el desarrollador JRickey sobre la descompilación ssb-decomp-re de VetriTheRetri, la misma de la que habla esta nota. Corre de forma nativa en Android, Windows, macOS (Apple Silicon) y Linux, sin emulador.</p>
<p>La versión más reciente es la 1.6, publicada el 12 de agosto de 2026. Para Android hay dos instaladores: uno para teléfonos de 64 bits y otro de 32 bits para equipos más viejos.</p>
<h2>Qué necesitas para jugarlo</h2>
<p>El port no trae el juego. Necesitas tu propia copia de Super Smash Bros. para Nintendo 64, versión estadounidense o japonesa 1.0. La primera vez que lo abres, un asistente extrae de esa copia los gráficos, el sonido y los demás archivos. Según su creador, si no tienes una copia legal del juego, no puedes usarlo.</p>
<h2>Qué trae la versión 1.6</h2>
<p>La 1.6 agrega un compañero controlado por la CPU en el modo Clásico cooperativo, así que ya no hace falta un segundo control. También suma una opción para ver el juego a 120, 180 o 240 cuadros por segundo, mientras la lógica sigue a los 60 Hz originales. Además, el port admite paquetes de texturas en alta resolución, también en Android.</p>
<p>Ojo: BattleShip no es oficial. Su creador aclara que no está afiliado ni autorizado por Nintendo. El código y las descargas están en su <a href="https://github.com/JRickey/BattleShip" target="_blank" rel="noopener noreferrer">repositorio oficial en GitHub</a>.</p>
<h2>La nota original (agosto de 2026)</h2>
"""
CAMBIOS = [
    ("el repositorio ssb-decomp-re de VetriTheRetri contiene una descompilación de Super Smash Bros. para Nintendo 64; "
     "el porcentaje exacto de finalización debe confirmarse en Decomp.dev, hito",
     "el repositorio ssb-decomp-re de VetriTheRetri contiene una descompilación de Super Smash Bros. para Nintendo 64, hito"),
    ("figura en Decomp.dev como descompilación de Super Smash Bros., sin confirmar oficialmente que el trabajo esté "
     "totalmente terminado, y el código se encuentra listo",
     "es la base de esa descompilación, y el código quedó listo"),
]

g = req("GET", f"/wp/v2/posts/{SMASH}", params={"context": "edit", "_fields": "id,link,title,content,excerpt,meta"})
if g.status_code != 200:
    informe["smash64"] = {"error": f"no pude leer la nota ({g.status_code})"}
else:
    p = g.json()
    contenido = p["content"]["raw"]
    meta = p.get("meta") or {}
    respaldo = json.load(open(RESPALDO, encoding="utf-8")) if os.path.exists(RESPALDO) else {}
    if "smash64" not in respaldo:
        respaldo["smash64"] = {"titulo": p["title"]["raw"], "contenido": contenido, "extracto": p["excerpt"]["raw"],
                               "meta": {k: meta.get(k) for k in ("_yoast_wpseo_title", "_yoast_wpseo_metadesc",
                                                                 "_yoast_wpseo_focuskw")}}
        json.dump(respaldo, open(RESPALDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if MARCA in contenido:
        informe["smash64"] = {"link": p["link"], "resultado": "ya estaba actualizada; no se tocó"}
    else:
        aplicados = []
        for viejo, nuevo in CAMBIOS:
            if contenido.count(viejo) == 1:
                contenido = contenido.replace(viejo, nuevo)
                aplicados.append(nuevo[:40])
        datos = {"title": TITULO, "content": BLOQUE + contenido, "excerpt": EXTRACTO,
                 "meta": {"_yoast_wpseo_title": SEO_T, "_yoast_wpseo_metadesc": META,
                          "_yoast_wpseo_focuskw": "super smash bros 64 android"}}
        w = req("POST", f"/wp/v2/posts/{SMASH}", json=datos)
        v = req("GET", f"/wp/v2/posts/{SMASH}", params={"context": "edit", "_fields": "title,content,meta"}).json()
        vm = v.get("meta") or {}
        informe["smash64"] = {"link": p["link"], "http": w.status_code, "frases_corregidas": aplicados,
                              "titulo_ok": v["title"]["raw"] == TITULO, "bloque_ok": MARCA in v["content"]["raw"],
                              "seo_title": vm.get("_yoast_wpseo_title"), "metadesc": vm.get("_yoast_wpseo_metadesc"),
                              "quedan_notas_internas": "debe confirmarse" in v["content"]["raw"]}

# ---------- 2) Blue Prince ----------
BLUE = 9854
META_BP = ("Blue Prince: guía de los rompecabezas de pinturas, con las soluciones de cada par de cuadros, "
           "la letra que cambia y el mensaje final que forman.")
g = req("GET", f"/wp/v2/posts/{BLUE}", params={"context": "edit", "_fields": "id,link,meta"})
if g.status_code != 200:
    informe["blue_prince"] = {"error": f"no pude leer la nota ({g.status_code})"}
else:
    p = g.json()
    meta = p.get("meta") or {}
    respaldo = json.load(open(RESPALDO, encoding="utf-8")) if os.path.exists(RESPALDO) else {}
    if "blue_prince" not in respaldo:
        respaldo["blue_prince"] = {"meta": {k: meta.get(k) for k in ("_yoast_wpseo_metadesc", "_yoast_wpseo_title")}}
        json.dump(respaldo, open(RESPALDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if (meta.get("_yoast_wpseo_metadesc") or "").strip():
        informe["blue_prince"] = {"link": p["link"], "resultado": "ya tenía meta descripción; no se tocó",
                                  "metadesc": meta.get("_yoast_wpseo_metadesc")}
    else:
        w = req("POST", f"/wp/v2/posts/{BLUE}", json={"meta": {"_yoast_wpseo_metadesc": META_BP}})
        v = (req("GET", f"/wp/v2/posts/{BLUE}", params={"context": "edit", "_fields": "meta"}).json().get("meta") or {})
        informe["blue_prince"] = {"link": p["link"], "http": w.status_code, "metadesc": v.get("_yoast_wpseo_metadesc")}

guardar("actualizar_smash64_blueprince.json", informe)
print(json.dumps(informe, ensure_ascii=False, indent=1))
