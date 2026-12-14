"""NPC Latino · Curiosidades · «Este fantasma de Pac-Man es un cobarde» (v4, formato viral).
Un protagonista por plano, fondo sobrio, cámara casi quieta con acercamientos puntuales,
títulos gigantes solo en gancho y cierre, subtítulos el resto. Clip real opcional (guion["clip"]).
Uso: python pacman_cobarde.py salida.mp4 | stills t1 t2 ... | info"""
import cairocffi as cairo, numpy as np, math, json, os, sys, subprocess

W, H, FPS = 1080, 1920, 30
AQUI = os.path.dirname(os.path.abspath(__file__))
NAVY = (0.043, 0.106, 0.227); ORANGE = (1, 0.33, 0); WHITE = (1, 1, 1); GREY = (0.62, 0.68, 0.80)
RED = (1.0, 0.22, 0.25); PINK = (1.0, 0.50, 0.82); CYAN = (0.22, 0.88, 1.0); ORNG = (1.0, 0.62, 0.15); YEL = (1.0, 0.88, 0.15)
WALL = (0.16, 0.42, 0.95)
DISP, MONO = "Basement Grotesque", "Monaspace Krypton"

GUION = os.environ.get("GUION", os.path.join(AQUI, "guiones", "pacman-cobarde.json"))
G = json.load(open(GUION, encoding="utf-8"))
LINES = [(l["texto"], l["pausa"]) for l in G["lineas"]]
TIMINGS = os.environ.get("TIMINGS", "timings.json")

def estimate():
    words, t = [], 0.3
    for li, (txt, pause) in enumerate(LINES):
        ws = txt.split()
        for k, w in enumerate(ws):
            d = 0.075 + 0.048 * len(w.strip(".,:¿?…"))
            if w[-1] in ",:…": d += 0.14
            words.append({"w": w, "t": t, "d": d, "line": li}); t += d
        t += pause
    return words, t + 0.5
if os.path.exists(TIMINGS):
    _d = json.load(open(TIMINGS)); WORDS, TOTAL = _d["words"], _d["total"]
else:
    WORDS, TOTAL = estimate()
NL = len(LINES)
SPANS = [(min(w["t"] for w in WORDS if w["line"] == i), max(w["t"] + w["d"] for w in WORDS if w["line"] == i)) for i in range(NL)]
S = [0.0] + [SPANS[i][0] - 0.12 for i in range(1, NL)]
def dur(i): return (S[i + 1] if i + 1 < NL else TOTAL) - S[i]
def wt(sub, line):
    for w in WORDS:
        if w["line"] == line and sub in w["w"].lower(): return w["t"]
    return SPANS[line][0]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u

# ---------- video real (grabación de la partida oficial) ----------
REAL = os.path.join(AQUI, "clips", "pacman-arcade.mp4")
RW, RH = 470, 564
GANCHO_T0, READY_T0 = 46.6, 38.4
class Real:
    def __init__(s): s.p = None; s.key = None
    def get(s, t0, k):
        if s.p is None or s.key != (t0, k - 1):
            if s.p: s.p.kill()
            s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{t0 + k / FPS:.3f}", "-i", REAL, "-vf", f"fps={FPS}",
                                    "-f", "rawvideo", "-pix_fmt", "bgra", "-"], stdout=subprocess.PIPE)
        s.key = (t0, k)
        b = s.p.stdout.read(RW * RH * 4)
        if len(b) != RW * RH * 4: return None
        return cairo.ImageSurface.create_for_data(bytearray(b), cairo.FORMAT_ARGB32, RW, RH)
REALR = Real()
def track_clyde():
    import numpy as _np
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{GANCHO_T0}", "-t", "4", "-i", REAL, "-vf", f"fps={FPS}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = _np.frombuffer(p, _np.uint8).reshape(-1, RH, RW, 3).astype(int)
    pts, last = [], (271, 315)
    for a in fr:
        m = _np.abs(a - (255, 184, 82)).sum(2) < 70
        ys, xs = _np.nonzero(m)
        if len(xs) > 60:
            cx, cy = _np.median(xs), _np.median(ys)
            if abs(cx - last[0]) + abs(cy - last[1]) < 60: last = (cx, cy)
        pts.append(last)
    # suavizado
    out = []
    for i in range(len(pts)):
        w = pts[max(0, i - 4): i + 5]
        out.append((sum(p[0] for p in w) / len(w), sum(p[1] for p in w) / len(w)))
    return out
TRACK = None
def real_view(ctx, t0, k, cx, cy, zoom, dim=0.0):
    sf = REALR.get(t0, k)
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    if sf is None: return None
    ctx.save(); ctx.translate(W / 2, H * 0.5); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy)
    ctx.set_source_surface(sf, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
    if dim: ctx.set_source_rgba(0, 0, 0, dim); ctx.paint()
    return lambda x, y: (W / 2 + (x - cx) * zoom, H * 0.5 + (y - cy) * zoom)

# ---------- clip real (opcional) ----------
CLIP = G.get("clip")
if CLIP and not os.path.exists(os.path.join(AQUI, CLIP["archivo"])): CLIP = None
CW, CH = 760, 980
class ClipReader:
    def __init__(s): s.p = None; s.k = -10
    def get(s, k):
        if s.p is None or k != s.k + 1:
            if s.p: s.p.kill()
            ss = CLIP.get("inicio", 0) + k / FPS
            vf = f"crop='min(iw,ih*{CW/CH:.4f})':ih,scale={CW}:{CH},fps={FPS}"
            s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{ss:.3f}", "-i", os.path.join(AQUI, CLIP["archivo"]),
                                    "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgra", "-"], stdout=subprocess.PIPE)
        s.k = k
        b = s.p.stdout.read(CW * CH * 4)
        return b if len(b) == CW * CH * 4 else None
CR = ClipReader()

# ---------- cámara 2D ----------
class Cam:
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
    def p(s, wx, wy): return (W / 2 + (wx - s.x) * s.z, H * 0.50 + (wy - s.y) * s.z)

def font(ctx, fam, size): ctx.select_font_face(fam, 0, 1); ctx.set_font_size(size)
def tw(ctx, s): return ctx.text_extents(s)[4]
def text(ctx, s, x, y, fam, size, col, align="l", a=1.0, scale=1.0, stroke=0, slant=0.0):
    if a <= 0: return
    font(ctx, fam, size); w = tw(ctx, s)
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    if slant: ctx.transform(cairo.Matrix(1, 0, -slant, 1, 0, 0))
    ctx.new_path(); ctx.move_to(-w / 2 if align == "c" else 0, 0); ctx.text_path(s)
    if stroke: ctx.set_source_rgba(0, 0, 0, 0.6 * a); ctx.set_line_width(stroke); ctx.set_line_join(1); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.fill(); ctx.restore()

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -1.5708, 0); ctx.arc(x + w - r, y + h - r, r, 0, 1.5708)
    ctx.arc(x + r, y + h - r, r, 1.5708, 3.1416); ctx.arc(x + r, y + r, r, 3.1416, 4.7124); ctx.close_path()

def world(ctx, cam, t, dim=1.0):
    ctx.set_source_rgb(0.012, 0.025, 0.07); ctx.paint()
    g = cairo.RadialGradient(W / 2, H * 0.5, 100, W / 2, H * 0.5, 1100)
    g.add_color_stop_rgba(0, 0.03, 0.08, 0.22, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0); ctx.set_source(g); ctx.paint()
    # bloques del laberinto (corredores cada 4 casillas), solo contorno
    x0 = int((cam.x - W / 2 / cam.z) // 4) - 1; x1 = int((cam.x + W / 2 / cam.z) // 4) + 1
    y0 = int((cam.y - H / 2 / cam.z) // 4) - 1; y1 = int((cam.y + H / 2 / cam.z) // 4) + 1
    r = 0.6 * cam.z
    for bx in range(x0, x1 + 1):
        for by in range(y0, y1 + 1):
            px, py = cam.p(4 * bx + 0.75, 4 * by + 0.75)
            rrect(ctx, px, py, 2.5 * cam.z, 2.5 * cam.z, r)
    ctx.set_source_rgba(*WALL, 0.05 * dim); ctx.set_line_width(max(6, cam.z * 0.30)); ctx.stroke_preserve()
    ctx.set_source_rgba(*WALL, 0.30 * dim); ctx.set_line_width(max(2, cam.z * 0.045)); ctx.stroke()
    # puntitos discretos en los corredores
    for k in range(x0 * 4, x1 * 4 + 4):
        for c in range(y0, y1 + 1):
            px, py = cam.p(k, 4 * c); ctx.new_sub_path(); ctx.arc(px, py, max(1.5, cam.z * 0.06), 0, 6.2832)
    for k in range(y0 * 4, y1 * 4 + 4):
        for c in range(x0, x1 + 1):
            px, py = cam.p(4 * c, k); ctx.new_sub_path(); ctx.arc(px, py, max(1.5, cam.z * 0.06), 0, 6.2832)
    ctx.set_source_rgba(1, 0.85, 0.65, 0.18 * dim); ctx.fill()

SPR = {}
def sprite(name):
    if name not in SPR:
        SPR[name] = cairo.ImageSurface.create_from_png(os.path.join(AQUI, "clips", "sprites", name + ".png"))
    return SPR[name]
NAME = {RED: "rojo", PINK: "rosado", CYAN: "azul", ORNG: "naranja", YEL: "pacman"}

def draw_sprite(ctx, name, px, py, w, a=1.0, sx=1.0, sy=1.0, flip=False):
    sp = sprite(name); k = w / sp.get_width()
    ctx.save(); ctx.translate(px, py); ctx.scale(k * sx * (-1 if flip else 1), k * sy)
    ctx.set_source_surface(sp, -sp.get_width() / 2, -sp.get_height() / 2)
    ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.paint_with_alpha(a); ctx.restore()

def orb(ctx, cam, x, y, col, a=1.0, size=1.0, trail=None, squash=0.0, flip=False):
    if a <= 0: return
    name = NAME.get(col)
    px, py = cam.p(x, y); w = 1.25 * cam.z * size
    if trail:
        for k, (tx, ty) in enumerate(trail[::2]):
            qx, qy = cam.p(tx, ty); draw_sprite(ctx, name, qx, qy, w, 0.16 * (1 - k / len(trail[::2])) * a)
    g = cairo.RadialGradient(px, py, 0, px, py, w * 1.3)
    g.add_color_stop_rgba(0, *col, 0.30 * a); g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g); ctx.new_path(); ctx.arc(px, py, w * 1.3, 0, 6.2832); ctx.fill()
    draw_sprite(ctx, name, px, py, w, a, 1 + squash, 1 - squash, flip)

def _orb_old(ctx, cam, x, y, col, a=1.0, size=1.0, trail=None, squash=0.0):
    if a <= 0: return
    px, py = cam.p(x, y); r = 0.42 * cam.z * size
    if trail:
        for k, (tx, ty) in enumerate(trail):
            qx, qy = cam.p(tx, ty); f = 1 - k / len(trail)
            ctx.new_path(); ctx.arc(qx, qy, r * (0.4 + 0.6 * f), 0, 6.2832); ctx.set_source_rgba(*col, 0.10 * f * a); ctx.fill()
    g = cairo.RadialGradient(px, py, 0, px, py, r * 3.4)
    g.add_color_stop_rgba(0, *col, 0.55 * a); g.add_color_stop_rgba(0.4, *col, 0.14 * a); g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g); ctx.new_path(); ctx.arc(px, py, r * 3.4, 0, 6.2832); ctx.fill()
    ctx.save(); ctx.translate(px, py); ctx.scale(1 + squash, 1 - squash)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 6.2832); ctx.set_source_rgba(*col, a); ctx.fill()
    ctx.new_path(); ctx.arc(-r * 0.28, -r * 0.3, r * 0.38, 0, 6.2832); ctx.set_source_rgba(1, 1, 1, 0.75 * a); ctx.fill()
    ctx.restore()

def you(ctx, cam, x, y, a=1.0):
    orb(ctx, cam, x, y, YEL, a, 0.95)
    px, py = cam.p(x, y); text(ctx, "TÚ", px, py - 0.95 * cam.z, MONO, 30, YEL, "c", a, stroke=7)

def beam(ctx, cam, A, B, col, a, t, w=6):
    if a <= 0: return
    p1, p2 = cam.p(*A), cam.p(*B)
    ctx.new_path(); ctx.set_line_cap(1)
    ctx.set_source_rgba(*col, 0.25 * a); ctx.set_line_width(w * 3); ctx.move_to(*p1); ctx.line_to(*p2); ctx.stroke()
    ctx.set_dash([20, 14], -t * 140); ctx.set_source_rgba(*col, a); ctx.set_line_width(w)
    ctx.move_to(*p1); ctx.line_to(*p2); ctx.stroke(); ctx.set_dash([])

def reticle(ctx, cam, x, y, col, a, t):
    if a <= 0: return
    px, py = cam.p(x, y); r = 0.75 * cam.z * (1 + 0.06 * math.sin(t * 9))
    ctx.new_path(); ctx.arc(px, py, r, 0, 6.2832); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    for k in range(4):
        u = k * 1.5708 + t * 1.2
        ctx.move_to(px + r * 0.6 * math.cos(u), py + r * 0.6 * math.sin(u)); ctx.line_to(px + r * 1.45 * math.cos(u), py + r * 1.45 * math.sin(u))
    ctx.stroke()

def tile(ctx, cam, x, y, col, a, n=None):
    if a <= 0: return
    px, py = cam.p(x - 0.45, y - 0.45)
    rrect(ctx, px, py, 0.9 * cam.z, 0.9 * cam.z, 10)
    ctx.set_source_rgba(*col, 0.30 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    if n: c = cam.p(x, y); text(ctx, n, c[0], c[1] + 0.17 * cam.z, DISP, 0.5 * cam.z, WHITE, "c", a, 1 + 0.4 * (1 - a), stroke=10)

def ring(ctx, cam, x, y, rad, col, a, t):
    if a <= 0: return
    px, py = cam.p(x, y)
    ctx.new_path(); ctx.arc(px, py, rad * cam.z, 0, 6.2832); ctx.set_source_rgba(*col, 0.06 * a); ctx.fill_preserve()
    ctx.set_dash([16, 14], -t * 50); ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(4); ctx.stroke(); ctx.set_dash([])

# ---------- títulos gigantes (gancho y cierre) y subtítulos ----------
def big_words(ctx, t, line, hot, y0=420, size=128):
    ws = [w for w in WORDS if w["line"] == line]
    font(ctx, DISP, size); rows, cur, cw = [], [], 0
    for w in ws:
        wd = tw(ctx, w["w"].upper())
        if cur and cw + 28 + wd > W - 140: rows.append(cur); cur, cw = [], 0
        cur.append((w, wd)); cw += wd + (28 if len(cur) > 1 else 0)
    rows.append(cur)
    y = y0
    for row in rows:
        x = 70
        for w, wd in row:
            p = t - w["t"]
            if p >= -0.02:
                sc = 1 + 0.5 * (1 - ease(p / 0.14))
                col = ORANGE if any(h in w["w"].lower() for h in hot) else WHITE
                text(ctx, w["w"].upper(), x + wd / 2, y, DISP, size, col, "c", clamp(p / 0.06 + 0.3), sc, stroke=16, slant=0.12)
            x += wd + 28
        y += size * 1.02

def make_chunks():
    out = []
    for li in range(NL):
        cur = []
        for w in [w for w in WORDS if w["line"] == li]:
            cur.append(w)
            if len(cur) >= 3 or w["w"][-1] in ",.:?…": out.append(cur); cur = []
        if cur: out.append(cur)
    return out
CHUNKS = make_chunks()
def captions(ctx, t, skip):
    cur = None
    for i, c in enumerate(CHUNKS):
        if c[0]["line"] in skip: continue
        end = min(CHUNKS[i + 1][0]["t"] if i + 1 < len(CHUNKS) else 1e9, c[-1]["t"] + c[-1]["d"] + 0.4)
        if c[0]["t"] - 0.04 <= t < end: cur = c
    if not cur: return
    font(ctx, DISP, 76); sp = 22; ws = [tw(ctx, w["w"]) for w in cur]
    x = (W - (sum(ws) + sp * (len(cur) - 1))) / 2
    for w, wd in zip(cur, ws):
        act = w["t"] <= t < w["t"] + w["d"] + 0.04; on = w["t"] <= t
        sc = 1 + (0.15 * (1 - clamp((t - w["t"]) / 0.12)) if act else 0)
        text(ctx, w["w"], x + wd / 2, 1205, DISP, 76, YEL if act else WHITE, "c", 1.0 if on else 0.4, sc, stroke=14)
        x += wd + sp

# ---------- efectos de sonido sincronizados (los usa musica.py) ----------
SFX = []

# ---------- escenas ----------
def cam_for(i, t):
    u = clamp((t - S[i]) / dur(i))
    if i == 0: return Cam(16, 17.2, lerp(150, 138, eio(u)))
    if i == 1: return Cam(16, 18.8, lerp(108, 100, eio(u)))
    if i == 2: return Cam(16, 16, lerp(80, 64, eio(u)))
    if i == 3: return Cam(16, lerp(16.8, 15.5, eio(u)), lerp(125, 135, eio(u)))
    if i == 4: return Cam(lerp(14, 15.5, eio(u)), 16.6, 118)
    if i == 5: return Cam(16, 17, lerp(98, 106, eio(u)))
    return Cam(16, 16, 60)

def frame(ctx, t):
    i = max(k for k in range(NL) if t >= S[k]); pi_ = t - S[i]
    cam = cam_for(i, t)
    if i > 0 and pi_ < 0.12: cam.z *= 1.06 - 0.5 * pi_
    global TRACK
    if i not in (0, 2): world(ctx, cam, t, dim=0.55 if i == 6 else 1.0)
    if i == 0:
        if TRACK is None: TRACK = track_clyde()
        k = int(pi_ * FPS); cx, cy = TRACK[min(k, len(TRACK) - 1)]
        zoom = lerp(4.2, 5.2, eio(pi_ / dur(0)))
        P = real_view(ctx, GANCHO_T0, k, cx, cy + 22, zoom)
        if P:
            px, py = P(cx, cy); r = 34 * zoom * (1 + 0.05 * math.sin(t * 10))
            ctx.new_path(); ctx.arc(px, py, r, 0, 6.2832); ctx.set_source_rgba(*ORNG, 0.95); ctx.set_line_width(8); ctx.stroke()
        g = cairo.LinearGradient(0, 200, 0, 900); g.add_color_stop_rgba(0, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.set_source(g); ctx.rectangle(0, 0, W, 900); ctx.fill()
        tag(ctx, "CLIP REAL · PAC-MAN (1980)", 70, 1120)
        big_words(ctx, t, 0, ["cobarde"], y0=400, size=118)
    elif i == 1:
        d1 = dur(1); u = pi_ / d1; tv = (wt("vuelta", 1) - S[1]) / d1
        Y = (16, 16)
        ring(ctx, cam, *Y, 3.2, ORNG, clamp(pi_ / 0.3), t)
        if u < tv:
            oy = lerp(23, 19.3, ease(u / tv)); trail = [(16, oy + 0.35 * k) for k in range(1, 8)]
        else:
            q = ease((u - tv) / 0.35); oy = lerp(19.3, 26, q); trail = [(16, oy - 0.35 * k) for k in range(1, 8)]
        you(ctx, cam, *Y)
        orb(ctx, cam, 16, oy, ORNG, 1, 1.1, trail, squash=0.25 * math.exp(-max(0, (u - tv)) * 12) if u >= tv else 0)
        if u >= tv:
            px, py = cam.p(16, oy); a = clamp((u - tv) * 8)
            text(ctx, "¡NOPE!", px + 150, py - 90, DISP, 70, ORNG, "c", a, 1 + 0.4 * (1 - a), stroke=12, slant=0.12)
    elif i == 2 and os.path.exists(REAL):
        k = int(pi_ * FPS)
        zoom = lerp(4.6, 5.0, eio(pi_ / dur(2)))
        P = real_view(ctx, READY_T0, k, 238, 318, zoom)
        if P:
            for j, (x, y, col, nm) in enumerate(((238, 258, RED, "ROJO"), (204, 311, CYAN, "AZUL"), (238, 311, PINK, "ROSADO"), (272, 311, ORNG, "NARANJA"))):
                a = clamp((pi_ - 0.1 - 0.2 * j) / 0.12)
                if a <= 0: continue
                px, py = P(x, y)
                dy = -95 if nm == "ROJO" else 115
                text(ctx, nm, px, py + dy, MONO, 34, col, "c", a, 1 + 0.4 * (1 - a), stroke=9)
        tag(ctx, "CLIP REAL · PAC-MAN (1980)", 70, 1120)
    elif i == 2:
        if CLIP is not None:
            ctx.set_source_rgb(0.01, 0.02, 0.06); ctx.paint()
            k = int(pi_ * FPS); b = CR.get(k)
            x0, y0 = (W - CW) // 2, 262
            if b:
                surf = cairo.ImageSurface.create_for_data(bytearray(b), cairo.FORMAT_ARGB32, CW, CH)
                ctx.set_source_surface(surf, x0, y0); ctx.paint()
            rrect(ctx, x0 - 6, y0 - 6, CW + 12, CH + 12, 18); ctx.set_source_rgba(*ORANGE, 1); ctx.set_line_width(6); ctx.stroke()
            rrect(ctx, x0 + 20, y0 + 20, 380, 46, 8); ctx.set_source_rgba(0, 0, 0, 0.7); ctx.fill()
            text(ctx, "CLIP REAL · PAC-MAN (1980)", x0 + 38, y0 + 52, MONO, 22, WHITE)
        else:
            spots = ((12, 12, RED), (20, 12, PINK), (12, 20, CYAN), (20, 20, ORNG))
            for k, (x, y, col) in enumerate(spots):
                tk = S[2] + 0.15 + k * 0.22; a = clamp((t - tk) / 0.1)
                if a > 0 and k >= len([s for s in SFX if False]): pass
                orb(ctx, cam, x, y, col, a, 1.0 + 0.4 * (1 - a))
            you(ctx, cam, 16, 16)
    elif i == 3:
        u = pi_ / dur(3)
        Y = (16, lerp(14.5, 13.5, u)); R = (16, lerp(19.5, 16.2, ease(u)))
        others_dim = 0.18
        orb(ctx, cam, 20, 12, PINK, others_dim); orb(ctx, cam, 12, 20, CYAN, others_dim); orb(ctx, cam, 20, 20, ORNG, others_dim)
        beam(ctx, cam, R, Y, RED, clamp((pi_ - 0.2) / 0.2), t)
        you(ctx, cam, *Y)
        orb(ctx, cam, *R, RED, 1, 1.15, [(R[0], R[1] + 0.3 * k) for k in range(1, 7)])
    elif i == 4:
        Y = (12, 16)
        you(ctx, cam, *Y)
        px, py = cam.p(Y[0] + 0.7, Y[1]); ctx.new_path(); ctx.move_to(px, py - 14); ctx.line_to(px + 26, py); ctx.line_to(px, py + 14); ctx.close_path()
        ctx.set_source_rgba(*YEL, 0.9); ctx.fill()
        tc = wt("cuatro", 4)
        for k in range(1, 5):
            tile(ctx, cam, Y[0] + k, 16, PINK, clamp((t - (tc - 0.1 + 0.16 * k)) / 0.1), f"+{k}")
        ra = clamp((t - (tc + 0.75)) / 0.15)
        reticle(ctx, cam, Y[0] + 4, 16, PINK, ra, t)
        q = ease((t - (tc + 0.4)) / 0.9)
        P = (lerp(16, 16, q), lerp(9.5, 15.0, q))
        orb(ctx, cam, *P, PINK, 1, 1.15, [(P[0], P[1] - 0.3 * k) for k in range(1, 7)])
    elif i == 5:
        u = pi_ / dur(5)
        Y = (16, 17); R = (16 - lerp(7, 2.0, ease(u)), 17)
        A = (Y[0] + 2, Y[1]); T = (A[0] + (A[0] - R[0]) * 0.6, A[1])
        a1 = clamp((u - 0.15) / 0.12)
        beam(ctx, cam, R, Y, RED, a1 * 0.8, t, 5)
        B = (lerp(27, Y[0] + 2.2, ease((u - 0.25) / 0.6)), 17)
        beam(ctx, cam, B, Y, CYAN, clamp((u - 0.3) / 0.12) * 0.8, t, 5)
        you(ctx, cam, *Y)
        orb(ctx, cam, *R, RED, 1, 1.05, [(R[0] - 0.3 * k, R[1]) for k in range(1, 7)])
        orb(ctx, cam, *B, CYAN, 1, 1.05, [(B[0] + 0.3 * k, B[1]) for k in range(1, 7)])
        if u > 0.8:
            a = clamp((u - 0.8) * 8); px, py = cam.p(*Y)
            text(ctx, "ENCERRADO", px, py + 150, DISP, 64, CYAN, "c", a, 1 + 0.4 * (1 - a), stroke=12, slant=0.12)
    else:
        u = pi_ / dur(6)
        big_words(ctx, t, 6, ["mataba"], y0=470, size=132)
        names = ((RED, "ROJO"), (PINK, "ROSADO"), (CYAN, "AZUL"), (ORNG, "NARANJA"))
        for k, (col, nm) in enumerate(names):
            a = clamp((pi_ - 0.6 - 0.12 * k) / 0.12)
            x = 150 + k * 260; y = 900
            g = cairo.RadialGradient(x, y, 0, x, y, 120); g.add_color_stop_rgba(0, *col, 0.35 * a); g.add_color_stop_rgba(1, *col, 0)
            ctx.set_source(g); ctx.new_path(); ctx.arc(x, y, 120, 0, 6.2832); ctx.fill()
            if a > 0: draw_sprite(ctx, NAME[col], x, y, 120 * (1 + 0.3 * (1 - a)), a)
            text(ctx, nm, x, y + 105, MONO, 26, col, "c", a, stroke=6)
        a = clamp((pi_ - 1.3) / 0.2)
        text(ctx, "DÍMELO EN LOS COMENTARIOS ↓", W / 2, 1080, MONO, 30, YEL, "c", a, stroke=6)
        # loop: al final vuelve el naranja como al inicio
        if u > 0.88:
            ctx.set_source_rgba(0.012, 0.025, 0.07, ease((u - 0.88) / 0.12)); ctx.paint()
    # sello NPC pequeño, solo en el cierre
    if i == 6:
        a = clamp((pi_ - 1.0) / 0.2)
        ctx.new_path(); ctx.arc(W - 110, 1110, 44, 0, 6.2832); ctx.set_source_rgba(*ORANGE, a); ctx.fill()
        text(ctx, "NPC", W - 110, 1122, DISP, 30, NAVY, "c", a)
    captions(ctx, t, skip={0, 2, 6})
    if i > 0 and pi_ < 0.12:
        ctx.set_source_rgba(1, 1, 1, 0.35 * (1 - pi_ / 0.12)); ctx.paint()

def tag(ctx, s, x, y):
    font(ctx, MONO, 22); w = tw(ctx, s) + 30
    rrect(ctx, x, y - 30, w, 42, 8); ctx.set_source_rgba(0, 0, 0, 0.7); ctx.fill()
    text(ctx, s, x + 15, y, MONO, 22, WHITE)

def sfx_list():
    out = [(0.05, "boom")]
    out.append((wt("cobarde", 0), "hit"))
    out.append((wt("vuelta", 1), "boing"))
    for k in range(4): out.append((S[2] + 0.1 + k * 0.2, "blip"))
    out.append((S[3] + 0.1, "blip"))
    tc = wt("cuatro", 4)
    for k in range(1, 5): out.append((tc - 0.1 + 0.16 * k, "tick"))
    out.append((tc + 0.75, "hit"))
    out.append((S[5] + dur(5) * 0.8, "hit"))
    out.append((S[6], "boom")); out.append((wt("mataba", 6), "hit"))
    for st in S[1:6]: out.append((st - 0.25, "whoosh"))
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
    elif sys.argv[1] == "info": print(round(TOTAL, 2), [round(x, 2) for x in S], "clip:", bool(CLIP))
    else: render(sys.argv[1])
