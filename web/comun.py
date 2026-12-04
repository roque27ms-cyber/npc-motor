"""Utilidades comunes para las tareas de la web (API de WordPress)."""
import base64, json, os, time, requests
SITIO = "https://npclatino.com"
API = SITIO + "/wp-json"
U, C = os.environ.get("NPC_WP_USUARIO", ""), os.environ.get("NPC_WP_CLAVE", "")
H = {"Authorization": "Basic " + base64.b64encode(f"{U}:{C}".encode()).decode(), "User-Agent": "NPC Latino web"}
OUT = os.path.join(os.path.dirname(__file__), "informes")
os.makedirs(OUT, exist_ok=True)


def req(metodo, ruta, **kw):
    for i in range(3):
        try:
            r = requests.request(metodo, API + ruta, headers=H, timeout=90, **kw)
            if r.status_code < 500:
                return r
        except requests.RequestException:
            pass
        time.sleep(5 * (i + 1))
    return r


def todos(ruta, **params):
    out, p = [], 1
    while True:
        r = req("GET", ruta, params={"per_page": 100, "page": p, **params})
        if r.status_code != 200:
            break
        out += r.json()
        if p >= int(r.headers.get("X-WP-TotalPages", 1)):
            break
        p += 1
    return out


def guardar(nombre, datos):
    json.dump(datos, open(os.path.join(OUT, nombre), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
