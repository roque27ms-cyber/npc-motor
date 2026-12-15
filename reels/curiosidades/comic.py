"""NPC Latino · Reels ilustrados estilo cómic (referencia: reel de DoGame / dominican.game).
Cada línea del guion lleva una ilustración vertical ("imagen") y opcionalmente un sticker ("sticker":
texto corto en etiqueta amarilla) y un estilo de entrada. Movimiento: zoom/paneo suave, golpe de
entrada, rebote del sticker, estallidos, sacudida en la palabra clave. Subtítulos en mayúsculas
condensadas, con la palabra clave en una caja de color.
Uso: python comic.py salida.mp4 | stills t ... | info   (GUION=guiones/<x>.json)"""
import cairocffi as cairo, numpy as np, math, json, os, sys, subprocess, random

W, H, FPS = 1080, 1920, 30
AQUI = os.path.dirname(os.path.abspath(__file__))
NAVY = (0.043, 0.106, 0.227); ORANGE = (1, 0.33, 0); WHITE = (1, 1, 1); YEL = (1.0, 0.84, 0.10); BLACK = (0.05, 0.05, 0.07)
DISP, MONO = "Basement Grotesque", "Monaspace Krypton"

GUION = os.environ.get("GUION", os.path.join(AQUI, "guiones", "comic-gtasa.json"))
G = json.load(open(GUION, encoding="utf-8"))
L = G["lineas"]; NL = len(L)
LINES = [(l["texto"], l["pausa"]) for l in L]
TIMINGS = os.environ.get("TIMINGS", "timings.json")

def estimate():
    words, t = [], 0.2
    for li, (txt, pause) in enumerate(LINES):
        for w in txt.split():
            d = 0.07 + 0.045 * len(w.strip(".,:¿?…¡!")) + (0.12 if w[-1] in ",:…" else 0)
            words.append({"w": w, "t": t, "d": d, "line": li}); t += d
        t += pause
    return words, t + 0.4
if os.path.exists(TIMINGS):
    _d = json.load(open(TIMINGS)); WORDS, TOTAL = _d["words"], _d["total"]
else:
    WORDS, TOTAL = estimate()
SPANS = [(min(w["t"] for w in WORDS if w["line"] == i), max(w["t"] + w["d"] for w in WORDS if w["line"] == i)) for i in range(NL)]
S = [0.0] + [SPANS[i][0] - 0.08 for i in range(1, NL)]
def dur(i): return (S[i + 1] if i + 1 < NL else TOTAL) - S[i]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def font(ctx, fam, size): ctx.select_font_face(fam, 0, 1); ctx.set_font_size(size)
def tw(ctx, s): return ctx.text_extents(s)[4]
def text(ctx, s, x, y, fam, size, col, align="l", a=1.0, scale=1.0, stroke=0, rot=0.0, scol=BLACK):
    if a <= 0: return
    font(ctx, fam, size); w = tw(ctx, s)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale)
    ctx.new_path(); ctx.move_to(-w / 2 if align == "c" else 0, 0); ctx.text_path(s)
    if stroke: ctx.set_source_rgba(*scol, a); ctx.set_line_width(stroke); ctx.set_line_join(1); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.fill(); ctx.restore()

IMGS = {}
def img(path):
    if path not in IMGS: IMGS[path] = cairo.ImageSurface.create_from_png(os.path.join(AQUI, path))
    return IMGS[path]

def draw_image(ctx, path, t, t0, d, mov, punch):
    sf = img(path); iw, ih = sf.get_width(), sf.get_height()
    base = max(W / iw, H / ih)
    u = clamp((t - t0) / max(0.5, d))
    z = 1.06 + 0.10 * eio(u)
    dx = dy = 0
    if mov == "izq": dx = 40 - 80 * eio(u)
    elif mov == "der": dx = -40 + 80 * eio(u)
    elif mov == "sube": dy = 50 - 100 * eio(u)
    p = t - t0
    if p < 0.25: z *= 1 + 0.18 * (1 - ease(p / 0.25))          # golpe de entrada
    if punch is not None and 0 <= t - punch < 0.3:              # sacudida en la palabra clave
        k = 1 - (t - punch) / 0.3; dx += 18 * k * math.sin(t * 90); dy += 12 * k * math.cos(t * 70); z *= 1 + 0.05 * k
    ctx.save(); ctx.translate(W / 2 + dx, H / 2 + dy); ctx.scale(base * z, base * z); ctx.translate(-iw / 2, -ih / 2)
    ctx.set_source_surface(sf, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()

def sticker(ctx, s, t, t0, y=330, sub=None):
    p = t - t0
    if p < 0: return
    sc = back(p / 0.35); rot = -0.035
    font(ctx, DISP, 64); w = tw(ctx, s) + 70; h = 100
    ctx.save(); ctx.translate(W / 2, y); ctx.rotate(rot); ctx.scale(sc, sc)
    ctx.rectangle(-w / 2 + 10, -h / 2 + 12, w, h); ctx.set_source_rgba(0, 0, 0, 0.85); ctx.fill()       # sombra dura
    ctx.rectangle(-w / 2, -h / 2, w, h); ctx.set_source_rgb(*YEL); ctx.fill_preserve()
    ctx.set_source_rgb(*BLACK); ctx.set_line_width(7); ctx.stroke()
    ctx.restore()
    text(ctx, s, W / 2, y + 22, DISP, 64, BLACK, "c", 1, sc, rot=rot)
    if sub:
        q = t - t0 - 0.2
        if q > 0:
            sc2 = back(q / 0.35); font(ctx, DISP, 40); w2 = tw(ctx, sub) + 50
            ctx.save(); ctx.translate(W / 2 + 30, y + 95); ctx.rotate(0.03); ctx.scale(sc2, sc2)
            ctx.rectangle(-w2 / 2, -36, w2, 72); ctx.set_source_rgb(*WHITE); ctx.fill_preserve()
            ctx.set_source_rgb(*BLACK); ctx.set_line_width(5); ctx.stroke(); ctx.restore()
            text(ctx, sub, W / 2 + 30, y + 109, DISP, 40, BLACK, "c", 1, sc2, rot=0.03)

def burst(ctx, x, y, r, col, t, t0):
    p = t - t0
    if p < 0 or p > 0.5: return
    a = 1 - p / 0.5; rr = r * (0.6 + 0.8 * ease(p / 0.5))
    ctx.new_path()
    for k in range(24):
        ang = k / 24 * 6.2832; rad = rr if k % 2 == 0 else rr * 0.6
        (ctx.move_to if k == 0 else ctx.line_to)(x + rad * math.cos(ang), y + rad * math.sin(ang))
    ctx.close_path(); ctx.set_source_rgba(*col, 0.85 * a); ctx.fill()

# subtítulos: mayúsculas, 2-3 palabras, palabra activa en caja naranja
def make_chunks():
    out = []
    for li in range(NL):
        cur = []
        for w in [w for w in WORDS if w["line"] == li]:
            cur.append(w)
            if len(cur) >= 3 or w["w"][-1] in ",.:?…!": out.append(cur); cur = []
        if cur: out.append(cur)
    return out
CHUNKS = make_chunks()
def captions(ctx, t):
    cur = None
    for i, c in enumerate(CHUNKS):
        end = min(CHUNKS[i + 1][0]["t"] if i + 1 < len(CHUNKS) else 1e9, c[-1]["t"] + c[-1]["d"] + 0.3)
        if c[0]["t"] - 0.03 <= t < end: cur = c
    if not cur: return
    size = 74; font(ctx, DISP, size); sp = 22
    ws = [w["w"].upper() for w in cur]; wd = [tw(ctx, s) for s in ws]
    x = (W - (sum(wd) + sp * (len(ws) - 1))) / 2; y = 1205
    pop = clamp((t - cur[0]["t"]) / 0.12)
    for w, s, d in zip(cur, ws, wd):
        act = w["t"] <= t < w["t"] + w["d"] + 0.04
        if act:
            ctx.save(); ctx.translate(x + d / 2, y - 26); ctx.rotate(-0.02)
            ctx.rectangle(-d / 2 - 14, -size * 0.62, d + 28, size * 1.12); ctx.set_source_rgb(*ORANGE); ctx.fill(); ctx.restore()
        text(ctx, s, x + d / 2, y, DISP, size, WHITE if act else WHITE, "c", 1.0, 0.85 + 0.15 * pop, stroke=0 if act else 14)
        x += d + sp

def frame(ctx, t):
    i = max(k for k in range(NL) if t >= S[k]); l = L[i]
    punch = None
    if l.get("golpe"):
        for w in WORDS:
            if w["line"] == i and l["golpe"].lower() in w["w"].lower(): punch = w["t"]; break
    ctx.set_source_rgb(*NAVY); ctx.paint()
    draw_image(ctx, l["imagen"], t, S[i], dur(i), l.get("mov", "zoom"), punch)
    # leve viñeta abajo para que el subtítulo se lea
    g = cairo.LinearGradient(0, 1000, 0, 1400); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.set_source(g); ctx.rectangle(0, 1000, W, 920); ctx.fill()
    if punch is not None: burst(ctx, W * 0.8, 560, 170, YEL, t, punch)
    if l.get("sticker"): sticker(ctx, l["sticker"], t, S[i] + 0.12, sub=l.get("sticker2"))
    captions(ctx, t)
    if i > 0 and t - S[i] < 0.08: ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - (t - S[i]) / 0.08)); ctx.paint()

def sfx_list():
    out = [(0.02, "hit")]
    for i, l in enumerate(L):
        if i > 0: out.append((S[i] - 0.25, "whoosh"))
        if l.get("sticker"): out.append((S[i] + 0.12, "blip"))
        if l.get("golpe"):
            for w in WORDS:
                if w["line"] == i and l["golpe"].lower() in w["w"].lower(): out.append((w["t"], "hit")); break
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
