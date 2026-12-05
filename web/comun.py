"""Utilidades comunes para las tareas de la web (API de WordPress)."""
import base64, json, os, re, time, requests
SITIO = "https://npclatino.com"
API = SITIO + "/wp-json"
U, C = os.environ.get("NPC_WP_USUARIO", ""), os.environ.get("NPC_WP_CLAVE", "")
H = {"Authorization": "Basic " + base64.b64encode(f"{U}:{C}".encode()).decode(), "User-Agent": "NPC Latino web"}
OUT = os.path.join(os.path.dirname(__file__), "informes")
os.makedirs(OUT, exist_ok=True)


S = requests.Session()
S.headers.update(H)
HUMANS = re.compile(r'document\.cookie\s*=\s*"([A-Za-z0-9_]+)=([^";]*)')


def req(metodo, ruta, **kw):
    """El hosting a veces responde 409 con un reto de JavaScript («humans_XXXX=1»): se pone esa cookie y se reintenta."""
    r = None
    for i in range(5):
        try:
            r = S.request(metodo, API + ruta, timeout=90, **kw)
            m = HUMANS.search(r.text[:500]) if r.status_code == 409 else None
            if m:
                S.cookies.set(m.group(1), m.group(2), domain="npclatino.com")
                time.sleep(3)
                continue
            if r.status_code < 500 and r.status_code != 429:
                return r
        except requests.RequestException:
            pass
        time.sleep(10 * (i + 1))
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
