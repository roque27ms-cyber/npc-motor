"""NPC Latino · Reels de CIFRAS: el dato entra con números grandes, contadores y comparaciones.
No usa clips ni personajes: todo sale del guion. Cada línea del guion lleva un "visual":
  {"tipo":"contador","valor":300000,"prefijo":"+","sufijo":"","etiqueta":"..."}
  {"tipo":"texto","grande":"UNA CIUDAD ENTERA","chico":"CADA 24 HORAS"}
  {"tipo":"barras","items":[["MINECRAFT",425],["GTA V",235]],"unidad":"M","resalta":0}
  {"tipo":"cierre","grande":"¿TODAVÍA LO JUEGAS?","chico":"DÍMELO EN LOS COMENTARIOS ↓"}
Uso: python cifras.py salida.mp4 | stills t1 t2 ... | info   (GUION=guiones/<x>.json)"""
import cairocffi as cairo, numpy as np, math, json, os, sys, subprocess, random

W, H, FPS = 1080, 1920, 30
AQUI = os.path.dirname(os.path.abspath(__file__))
NAVY = (0.043, 0.106, 0.227); BLUE = (0.008, 0.294, 0.608); ORANGE = (1, 0.33, 0)
WHITE = (1, 1, 1); GREY = (0.66, 0.72, 0.84); YEL = (1.0, 0.88, 0.15); DIMB = (0.20, 0.32, 0.55)
DISP, MONO = "Basement Grotesque", "Monaspace Krypton"

GUION = os.environ.get("GUION", os.path.join(AQUI, "guiones", "cifras-minecraft.json"))
G = json.load(open(GUION, encoding="utf-8"))
L = G["lineas"]; NL = len(L)
LINES = [(l["texto"], l["pausa"]) for l in L]
TIMINGS = os.environ.get("TIMINGS", "timings.json")

def estimate():
    words, t = [], 0.3
    for li, (txt, pause) in enumerate(LINES):
        for w in txt.split():
            d = 0.075 + 0.048 * len(w.strip(".,:¿?…")) + (0.14 if w[-1] in ",:…" else 0)
            words.append({"w": w, "t": t, "d": d, "line": li}); t += d
        t += pause
    return words, t + 0.5
if os.path.exists(TIMINGS):
    _d = json.load(open(TIMINGS)); WORDS, TOTAL = _d["words"], _d["total"]
else:
    WORDS, TOTAL = estimate()
SPANS = [(min(w["t"] for w in WORDS if w["line"] == i), max(w["t"] + w["d"] for w in WORDS if w["line"] == i)) for i in range(NL)]
S = [0.0] + [SPANS[i][0] - 0.1 for i in range(1, NL)]
def dur(i): return (S[i + 1] if i + 1 < NL else TOTAL) - S[i]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def font(ctx, fam, size): ctx.select_font_face(fam, 0, 1); ctx.set_font_size(size)
def tw(ctx, s): return ctx.text_extents(s)[4]
def text(ctx, s, x, y, fam, size, col, align="l", a=1.0, scale=1.0, stroke=0, slant=0.0):
    if a <= 0: return
    font(ctx, fam, size); w = tw(ctx, s)
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    if slant: ctx.transform(cairo.Matrix(1, 0, -slant, 1, 0, 0))
    ctx.new_path(); ctx.move_to(-w / 2 if align == "c" else (-w if align == "r" else 0), 0); ctx.text_path(s)
    if stroke: ctx.set_source_rgba(0, 0, 0, 0.5 * a); ctx.set_line_width(stroke); ctx.set_line_join(1); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.fill(); ctx.restore()
def fit(ctx, s, size, maxw):
    font(ctx, DISP, size); w = tw(ctx, s)
    return size * min(1, maxw / w) if w else size

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -1.5708, 0); ctx.arc(x + w - r, y + h - r, r, 0, 1.5708)
    ctx.arc(x + r, y + h - r, r, 1.5708, 3.1416); ctx.arc(x + r, y + r, r, 3.1416, 4.7124); ctx.close_path()

# ---------- fondo: cubos isométricos que flotan ----------
rnd = random.Random(3)
CUBES = [(rnd.uniform(-100, W + 100), rnd.uniform(0, H), rnd.uniform(18, 70), rnd.uniform(8, 30), rnd.random()) for _ in range(26)]
def cube(ctx, x, y, s, a, c):
    top = [(x, y - s), (x + s * 0.87, y - s * 0.5), (x, y), (x - s * 0.87, y - s * 0.5)]
    left = [(x - s * 0.87, y - s * 0.5), (x, y), (x, y + s), (x - s * 0.87, y + s * 0.5)]
    right = [(x, y), (x + s * 0.87, y - s * 0.5), (x + s * 0.87, y + s * 0.5), (x, y + s)]
    base = BLUE if c < 0.8 else ORANGE
    for poly, k in ((top, 1.25), (left, 0.8), (right, 0.55)):
        ctx.new_path(); ctx.move_to(*poly[0]); [ctx.line_to(*p) for p in poly[1:]]; ctx.close_path()
        ctx.set_source_rgba(*[min(1, v * k) for v in base], a); ctx.fill()
def background(ctx, t, energy=1.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.05, 0.14); g.add_color_stop_rgb(0.5, *NAVY); g.add_color_stop_rgb(1, 0.01, 0.03, 0.09)
    ctx.set_source(g); ctx.paint()
    r = cairo.RadialGradient(W / 2, 820, 0, W / 2, 820, 800)
    r.add_color_stop_rgba(0, *BLUE, 0.45 * energy); r.add_color_stop_rgba(1, *BLUE, 0); ctx.set_source(r); ctx.paint()
    for (x, y, s, sp, c) in CUBES:
        yy = (y - t * sp) % (H + 200) - 100
        cube(ctx, x + 20 * math.sin(t * 0.6 + c * 6), yy, s, 0.10 + 0.10 * (s / 70), c)

# ---------- video de fondo (opcional: guion["fondo"]) ----------
FONDO = G.get("fondo")
if FONDO and not os.path.exists(os.path.join(AQUI, FONDO["archivo"])): FONDO = None
class Fondo:
    def __init__(s): s.p = None; s.key = None
    def get(s, beat, k):
        if s.p is None or s.key != (beat, k - 1):
            if s.p: s.p.kill()
            tr = FONDO["tramos"][beat % len(FONDO["tramos"])]
            if isinstance(tr, (int, float)): tr = {"t": tr, "lado": FONDO.get("lado", "der")}
            x = {"izq": "0", "der": "iw/2", "todo": "0"}[tr.get("lado", "der")]
            cw = "iw/2" if tr.get("lado", "der") != "todo" else "iw"
            pre = FONDO.get("recorte")
            pre = (pre + ",") if pre else ""
            if FONDO.get("modo") == "banda":
                bh = FONDO.get("banda_y", 120)
                vf = (f"{pre}eq=brightness=0.05:contrast=1.1:saturation=1.3,split[a][b];"
                      f"[a]scale=-2:{H},crop={W}:{H},boxblur=28:2,eq=brightness=-0.18:saturation=1.1[bg];"
                      f"[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2-{bh},fps={FPS}")
            else:
                vf = f"{pre}crop={cw}:ih:{x}:0,crop='min(iw,ih*9/16)':ih,scale={W}:{H},eq=brightness=0.04:contrast=1.08:saturation=1.25,fps={FPS}"
            s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{tr['t'] + k / FPS:.3f}", "-i", os.path.join(AQUI, FONDO["archivo"]),
                                    ("-filter_complex" if FONDO.get("modo") == "banda" else "-vf"), vf, "-f", "rawvideo", "-pix_fmt", "bgra", "-"], stdout=subprocess.PIPE)
        s.key = (beat, k)
        b = s.p.stdout.read(W * H * 4)
        return cairo.ImageSurface.create_for_data(bytearray(b), cairo.FORMAT_ARGB32, W, H) if len(b) == W * H * 4 else None
FON = Fondo()
def video_bg(ctx, t, i, pi_):
    sf = FON.get(i, int(pi_ * FPS))
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    if sf:
        ctx.save(); z = 1.04 + 0.04 * pi_ / max(0.5, dur(i)); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2)
        ctx.set_source_surface(sf, 0, 0); ctx.paint(); ctx.restore()
    a = FONDO.get("oscurecer", 0.12)
    if a: ctx.set_source_rgba(0.02, 0.05, 0.14, a); ctx.paint()
    # sombra solo donde va el texto (franja central), el resto del video se ve limpio
    g = cairo.LinearGradient(0, 560, 0, 1300)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.25, 0.01, 0.03, 0.09, 0.55)
    g.add_color_stop_rgba(0.75, 0.01, 0.03, 0.09, 0.55); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.rectangle(0, 560, W, 740); ctx.fill()

# ---------- visuales por tipo ----------
def fmt(n):
    return f"{int(round(n)):,}".replace(",", ".")

def v_contador(ctx, v, t, t0, d):
    p = eio((t - t0 - 0.05) / min(1.3, max(0.6, d * 0.4)))
    val = v["valor"] * (0.35 + 0.65 * p) if v["valor"] >= 1000 else v["valor"] * p
    s = v.get("prefijo", "") + fmt(val) + v.get("sufijo", "")
    final = v.get("prefijo", "") + fmt(v["valor"]) + v.get("sufijo", "")
    size = fit(ctx, final, 230, W - 120)
    land = t - (t0 + 0.05 + min(1.3, max(0.6, d * 0.4)))
    sc = 1 + (0.12 * math.exp(-land * 10) if land > 0 else 0)
    col = ORANGE if land > 0 else WHITE
    text(ctx, s, W / 2, 900, DISP, size, col, "c", clamp((t - t0) / 0.1), sc, stroke=18, slant=0.08)
    if v.get("etiqueta"):
        a = clamp((t - t0 - 0.25) / 0.2)
        text(ctx, v["etiqueta"], W / 2, 1010, MONO, 36, YEL, "c", a, stroke=8)
    return land

def v_texto(ctx, v, t, t0, d):
    words = v["grande"].split()
    font(ctx, DISP, 150); rows, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if cur and tw(ctx, test) > W - 140: rows.append(cur); cur = w
        else: cur = test
    rows.append(cur)
    y = 880 - (len(rows) - 1) * 80
    for k, row in enumerate(rows):
        tk = t0 + 0.08 * k; a = clamp((t - tk) / 0.08)
        size = fit(ctx, row, 150, W - 140)
        text(ctx, row, W / 2, y, DISP, size, ORANGE if k == len(rows) - 1 else WHITE, "c", a, back((t - tk) / 0.3) if t > tk else 0.01, stroke=16, slant=0.08)
        y += 160
    if v.get("chico"):
        a = clamp((t - t0 - 0.35) / 0.2)
        text(ctx, v["chico"], W / 2, y + 10, MONO, 38, YEL, "c", a, stroke=8)

def v_barras(ctx, v, t, t0, d):
    items = v["items"]; mx = max(x[1] for x in items); unidad = v.get("unidad", "")
    top = 640; bh = 150; gap = 90
    for k, (nm, val) in enumerate(items):
        tk = t0 + 0.15 + 0.35 * k
        p = eio((t - tk) / 0.8)
        y = top + k * (bh + gap)
        text(ctx, nm, 90, y - 18, MONO, 36, WHITE if k == v.get("resalta", 0) else GREY, a=clamp((t - tk) / 0.15), stroke=6)
        wmax = W - 180
        rrect(ctx, 90, y, wmax, bh, 22); ctx.set_source_rgba(1, 1, 1, 0.06); ctx.fill()
        if p > 0:
            col = ORANGE if k == v.get("resalta", 0) else DIMB
            rrect(ctx, 90, y, max(44, wmax * val / mx * p), bh, 22); ctx.set_source_rgba(*col, 1); ctx.fill()
            txt = fmt(val * p) + unidad
            text(ctx, txt, 120, y + bh * 0.68, DISP, 84, WHITE, a=clamp((t - tk) / 0.15), stroke=10)
    if v.get("nota"):
        a = clamp((t - t0 - 1.2) / 0.2)
        text(ctx, v["nota"], W / 2, top + len(items) * (bh + gap) + 40, DISP, 72, YEL, "c", a, back((t - t0 - 1.2) / 0.3), stroke=12, slant=0.08)

def v_cierre(ctx, v, t, t0, d):
    v_texto(ctx, {"grande": v["grande"], "chico": None}, t, t0, d)
    a = clamp((t - t0 - 0.6) / 0.2)
    text(ctx, v.get("chico", ""), W / 2, 1110, MONO, 34, YEL, "c", a, stroke=8)
    a2 = clamp((t - t0 - 0.9) / 0.2)
    ctx.new_path(); ctx.arc(W / 2, 1225, 52 * (0.6 + 0.4 * ease(a2)), 0, 6.2832); ctx.set_source_rgba(*ORANGE, a2); ctx.fill()
    text(ctx, "NPC", W / 2, 1238, DISP, 34, NAVY, "c", a2)

LIMPIO = G.get("estilo") == "limpio"
def titulo_corto(ctx, s, t, t0, col2=ORANGE, y0=345):
    words = s.split(); font(ctx, DISP, 100); rows, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if cur and tw(ctx, test) > W - 160: rows.append(cur); cur = w
        else: cur = test
    rows.append(cur); rows = rows[:2]
    g = cairo.LinearGradient(0, 250, 0, 620); g.add_color_stop_rgba(0, 0, 0, 0, 0.55); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.rectangle(0, 250, W, 370); ctx.fill()
    for k, row in enumerate(rows):
        tk = t0 + 0.06 * k; a = clamp((t - tk) / 0.08)
        size = fit(ctx, row, 100, W - 150)
        text(ctx, row, 70, y0 + k * 104, DISP, size, col2 if k == len(rows) - 1 else WHITE, "l", a, back((t - tk) / 0.25) if t > tk else 0.01, stroke=12, slant=0.08)
def subtitulos(ctx, t):
    cur = None
    for i, c in enumerate(CHUNKS):
        end = min(CHUNKS[i + 1][0]["t"] if i + 1 < len(CHUNKS) else 1e9, c[-1]["t"] + c[-1]["d"] + 0.35)
        if c[0]["t"] - 0.04 <= t < end: cur = c
    if not cur: return
    font(ctx, DISP, 60); sp = 24; ws = [tw(ctx, w["w"]) for w in cur]
    x = (W - (sum(ws) + sp * (len(cur) - 1))) / 2
    for w, wd in zip(cur, ws):
        act = w["t"] <= t < w["t"] + w["d"] + 0.04; on = w["t"] <= t
        text(ctx, w["w"], x + wd / 2, 1232, DISP, 60, YEL if act else WHITE, "c", 1.0 if on else 0.5, 1 + (0.05 if act else 0), stroke=12)
        x += wd + sp
def _chunks():
    out = []
    for li in range(NL):
        cur = []
        for w in [w for w in WORDS if w["line"] == li]:
            cur.append(w)
            if len(cur) >= 4 or w["w"][-1] in ",.:?…": out.append(cur); cur = []
        if cur: out.append(cur)
    return out
CHUNKS = _chunks()

VIS = {"contador": v_contador, "texto": v_texto, "barras": v_barras, "cierre": v_cierre}

def caption_small(ctx, t, i):
    # subtítulo discreto: solo la frase actual, pequeño, para quien ve sin sonido
    ws = [w for w in WORDS if w["line"] == i]
    s = " ".join(w["w"] for w in ws)
    if not ws or t > ws[-1]["t"] + ws[-1]["d"] + 0.3: return
    font(ctx, MONO, 30)
    words = s.split(); rows, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if cur and tw(ctx, test) > W - 200: rows.append(cur); cur = w
        else: cur = test
    rows.append(cur)
    y = 1180
    for row in rows:
        text(ctx, row, W / 2, y, MONO, 30, GREY, "c", 0.9, stroke=6); y += 42

def frame(ctx, t):
    i = max(k for k in range(NL) if t >= S[k]); pi_ = t - S[i]
    if FONDO: video_bg(ctx, t, i, pi_)
    else: background(ctx, t)
    ctx.save()
    if i > 0 and pi_ < 0.15:  # entrada con empuje
        k = 1 + 0.06 * (1 - pi_ / 0.15); ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-W / 2, -H / 2)
    v = L[i].get("visual", {"tipo": "texto", "grande": L[i]["texto"].upper()})
    if LIMPIO and v["tipo"] != "cierre":
        tit = L[i].get("titulo")
        if tit: titulo_corto(ctx, tit, t, S[i] + 0.05)
        ctx.restore(); subtitulos(ctx, t)
    else:
        VIS[v["tipo"]](ctx, v, t, S[i], dur(i))
        ctx.restore()
        if v["tipo"] not in ("cierre", "texto", "barras"): caption_small(ctx, t, i)
    if i > 0 and pi_ < 0.1:
        ctx.set_source_rgba(1, 1, 1, 0.3 * (1 - pi_ / 0.1)); ctx.paint()

def sfx_list():
    out = [(0.02, "boom")]
    for i, l in enumerate(L):
        v = l.get("visual", {}); t0 = S[i]; d = dur(i)
        if i > 0: out.append((t0 - 0.25, "whoosh"))
        if v.get("tipo") == "contador":
            T = min(1.3, max(0.6, d * 0.4))
            for k in range(int(T / 0.07)): out.append((t0 + 0.05 + k * 0.07, "tick"))
            out.append((t0 + 0.05 + T, "hit"))
        elif v.get("tipo") == "barras":
            for k in range(len(v["items"])): out.append((t0 + 0.15 + 0.35 * k, "blip"))
            if v.get("nota"): out.append((t0 + 1.2, "hit"))
        elif v.get("tipo") in ("texto", "cierre"):
            out.append((t0 + 0.02, "hit"))
    return out
SFX = sfx_list()

def render(out, stills=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if stills:
        from PIL import Image
        for s in stills:
            ctx = cairo.Context(surf); frame(ctx, s); surf.flush()
            b = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
            Image.fromarray(b[:, :, [2, 1, 0]]).save(f"st_{s:05.2f}.jpg", quality=90)
        return
    tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        ctx = cairo.Context(surf); frame(ctx, k / FPS); surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == "__main__":
    if sys.argv[1] == "stills": render(None, [float(x) for x in sys.argv[2:]])
    elif sys.argv[1] == "info": print(round(TOTAL, 2), [round(x, 2) for x in S])
    else: render(sys.argv[1])
