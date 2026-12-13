"""NPC Latino · Curiosidades · Fantasmas de Pac-Man — versión cinemática.
Laberinto neón 3D original (no es el laberinto del juego), orbes de luz, cámara en vuelo,
textos con golpe, flashes, glitch. 1080x1920 30 fps. Tiempos de voz: timings.json si existe."""
import cairocffi as cairo, numpy as np, math, json, os, sys, subprocess, random

W, H, FPS = 1080, 1920, 30
NAVY = (0.043, 0.106, 0.227); BLUE = (0.008, 0.294, 0.608); ORANGE = (1, 0.33, 0)
WHITE = (1, 1, 1); GREY = (0.70, 0.76, 0.88)
RED = (1.0, 0.22, 0.25); PINK = (1.0, 0.50, 0.82); CYAN = (0.22, 0.88, 1.0); ORNG = (1.0, 0.62, 0.15)
YEL = (1.0, 0.88, 0.15); NEON = (0.25, 0.60, 1.0)
DISP, MONO = "Basement Grotesque", "Monaspace Krypton"

GUION = os.environ.get("GUION", os.path.join(os.path.dirname(os.path.abspath(__file__)), "guiones", "pacman-fantasmas.json"))
LINES = [(l["texto"], l["pausa"]) for l in json.load(open(GUION, encoding="utf-8"))["lineas"]]
TIMINGS = os.environ.get("TIMINGS", "timings.json")

def estimate():
    words, t = [], 0.5
    for li, (txt, pause) in enumerate(LINES):
        ws = txt.split()
        for k, w in enumerate(ws):
            d = 0.085 + 0.052 * len(w.strip(".,:¿?…"))
            if w[-1] in ",:": d += 0.16
            if w[-1] in ".?…" and k < len(ws) - 1: d += 0.28
            words.append({"w": w, "t": t, "d": d, "line": li}); t += d
        t += pause
    return words, t + 0.7

if os.path.exists(TIMINGS):
    _d = json.load(open(TIMINGS)); WORDS, TOTAL = _d["words"], _d["total"]
else:
    WORDS, TOTAL = estimate()
SPANS = [(min(w["t"] for w in WORDS if w["line"] == i), max(w["t"] + w["d"] for w in WORDS if w["line"] == i)) for i in range(len(LINES))]
S = [0.0] + [SPANS[i][0] - 0.2 for i in range(1, len(LINES))]
def dur(i): return (S[i+1] if i+1 < len(S) else TOTAL) - S[i]
def word_time(sub, line):
    for w in WORDS:
        if w["line"] == line and sub in w["w"].lower(): return w["t"]
    return SPANS[line][0]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u

# ---------------- mundo: ciudad-laberinto neón (corredores cada 4 casillas) ----------------
rng = random.Random(7)
BLOCKS = []
for bx in range(-3, 11):
    for by in range(-3, 11):
        x0, y0 = 4 * bx + 0.5, 4 * by + 0.5
        BLOCKS.append((x0, y0, x0 + 3, y0 + 3, rng.uniform(1.0, 2.6)))
BL = np.array(BLOCKS)
PELLETS = []
for k in range(-2, 11):
    for s in range(-8, 41):
        PELLETS.append((4 * k, s)); PELLETS.append((s, 4 * k))
PELLETS = np.array(sorted(set(PELLETS)), float)
EDGE = [NEON, NEON, NEON, (0.75, 0.30, 1.0), NEON, (0.15, 0.85, 0.95)]

class Cam:
    def __init__(s, tx, ty, d, pitch, yaw):
        s.tx, s.ty, s.d, s.p, s.yaw = tx, ty, d, math.radians(pitch), math.radians(yaw)
        cp, sp = math.cos(s.p), math.sin(s.p)
        bx, by = -math.sin(s.yaw), -math.cos(s.yaw)
        s.C = np.array([tx + bx * d * cp, ty + by * d * cp, d * sp])
        f = np.array([tx, ty, 0.0]) - s.C; s.f = f / np.linalg.norm(f)
        s.r = np.array([math.cos(s.yaw), -math.sin(s.yaw), 0.0])
        s.u = np.cross(s.r, s.f)
        s.F = 1050.0; s.cx, s.cy = W / 2, H * 0.53
    def proj(s, P):
        v = np.asarray(P, float) - s.C
        xc, yc, zc = v @ s.r, v @ s.u, v @ s.f
        zs = np.maximum(zc, 1e-3)
        return np.stack([s.cx + s.F * xc / zs, s.cy - s.F * yc / zs], -1), zc
def blend_cam(a, b, u):
    return Cam(lerp(a.tx, b.tx, u), lerp(a.ty, b.ty, u), lerp(a.d, b.d, u),
               lerp(math.degrees(a.p), math.degrees(b.p), u), lerp(math.degrees(a.yaw), math.degrees(b.yaw), u))

def along(wps, s):
    for (x1, y1), (x2, y2) in zip(wps, wps[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if s <= L: u = s / L if L else 0; return (x1 + (x2 - x1) * u, y1 + (y2 - y1) * u)
        s -= L
    return wps[-1]
def loop(wps, s):
    per = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(wps, wps[1:]))
    return along(wps, s % per)

# ---------------- dibujo ----------------
def font(ctx, fam, size): ctx.select_font_face(fam, 0, 1); ctx.set_font_size(size)
def tw(ctx, s): return ctx.text_extents(s)[4]
def text(ctx, s, x, y, fam, size, col, align="l", a=1.0, slant=0.0, scale=1.0, stroke=0):
    if a <= 0: return
    font(ctx, fam, size); w = tw(ctx, s)
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    ox = -w / 2 if align == "c" else (-w if align == "r" else 0)
    if slant: ctx.transform(cairo.Matrix(1, 0, -slant, 1, 0, 0))
    ctx.move_to(ox, 0); ctx.text_path(s)
    if stroke:
        ctx.set_source_rgba(0, 0, 0, 0.55 * a); ctx.set_line_width(stroke); ctx.set_line_join(1); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.fill(); ctx.restore()

def glow_dot(ctx, x, y, r, col, a=1.0, core=WHITE):
    g = cairo.RadialGradient(x, y, 0, x, y, r * 3.2)
    g.add_color_stop_rgba(0, *col, 0.55 * a); g.add_color_stop_rgba(0.35, *col, 0.18 * a); g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g); ctx.arc(x, y, r * 3.2, 0, 6.2832); ctx.fill()
    ctx.set_source_rgba(*col, a); ctx.arc(x, y, r, 0, 6.2832); ctx.fill()
    ctx.set_source_rgba(*core, 0.85 * a); ctx.arc(x - r * 0.25, y - r * 0.25, r * 0.45, 0, 6.2832); ctx.fill()

def seg_clip(cam, P, Q, near=0.6):
    (a, b), (za, zb) = cam.proj(np.array([P, Q]))[0], cam.proj(np.array([P, Q]))[1]
    if za < near and zb < near: return None
    if za < near or zb < near:
        u = (near - za) / (zb - za)
        M = np.array(P) + (np.array(Q) - np.array(P)) * u
        m = cam.proj(np.array([M]))[0][0]
        if za < near: a = m
        else: b = m
    return a, b

def draw_world(ctx, cam, t, fog=26.0):
    # cielo / fondo
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.01, 0.03, 0.10); g.add_color_stop_rgb(0.5, 0.02, 0.07, 0.18); g.add_color_stop_rgb(1, 0.01, 0.02, 0.06)
    ctx.set_source(g); ctx.paint()
    T = np.array([cam.tx, cam.ty])
    # suelo: cuadrícula tenue
    ctx.set_line_width(1.2)
    for k in range(-12, 45, 2):
        for (P, Q) in (((k, -12, 0), (k, 44, 0)), ((-12, k, 0), (44, k, 0))):
            r = seg_clip(cam, P, Q)
            if r: ctx.move_to(*r[0]); ctx.line_to(*r[1])
    ctx.set_source_rgba(*NEON, 0.07); ctx.stroke()
    # bloques cercanos
    cen = (BL[:, 0:2] + BL[:, 2:4]) / 2
    dist = np.hypot(*(cen - T).T)
    idx = np.where(dist < fog + 6)[0]
    cz = cam.proj(np.c_[cen[idx], np.zeros(len(idx))])[1]
    order = idx[np.argsort(-cz)]
    for i in order:
        x0, y0, x1, y1, h = BL[i]
        fa = clamp(1 - (dist[i] - fog * 0.55) / (fog * 0.45))
        if fa <= 0: continue
        bot = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
        top = [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)]
        pb, zb = cam.proj(np.array(bot)); pt, zt = cam.proj(np.array(top))
        if min(zt.min(), zb.min()) < 3.0 or np.abs(np.r_[pt, pb] - [W/2, H/2]).max() > 4000: continue
        # caras laterales (las 4, de atrás hacia delante)
        faces = sorted(range(4), key=lambda k: -(zb[k] + zb[(k + 1) % 4]))
        for k in faces:
            j = (k + 1) % 4
            ctx.move_to(*pb[k]); ctx.line_to(*pb[j]); ctx.line_to(*pt[j]); ctx.line_to(*pt[k]); ctx.close_path()
            ctx.set_source_rgba(0.012, 0.035, 0.10, 0.97 * fa); ctx.fill_preserve()
            ctx.set_source_rgba(*NEON, 0.30 * fa); ctx.set_line_width(1.5); ctx.stroke()
        ctx.move_to(*pt[0]); [ctx.line_to(*p) for p in pt[1:]]; ctx.close_path()
        ec = EDGE[i % len(EDGE)]
        ctx.set_source_rgba(0.02, 0.06, 0.17, 0.98 * fa); ctx.fill_preserve()
        ctx.set_source_rgba(*ec, 0.30 * fa); ctx.set_line_width(12); ctx.stroke_preserve()
        ctx.set_source_rgba(*[min(1, c + 0.35) for c in ec], fa); ctx.set_line_width(2.6); ctx.stroke()
    return dist

def draw_pellets(ctx, cam, t, eaten=None):
    T = np.array([cam.tx, cam.ty])
    d = np.hypot(*(PELLETS - T).T)
    sel = PELLETS[d < 20]
    if not len(sel): return
    p, z = cam.proj(np.c_[sel, np.full(len(sel), 0.25)])
    tw_ = 0.5 + 0.5 * np.sin(t * 4 + sel[:, 0] * 0.7 + sel[:, 1] * 0.3)
    for (x, y), zz, s in zip(p, z, tw_):
        if zz < 1: continue
        r = min(9, max(2, 90 / zz))
        ctx.set_source_rgba(1, 0.85, 0.65, 0.55 + 0.45 * s); ctx.arc(x, y, r, 0, 6.2832); ctx.fill()

def orb(ctx, cam, pos_fn, t, col, label=None, a=1.0, trail=0.6, size=0.6, pulse=0.0):
    if a <= 0: return None
    # estela
    pts = [pos_fn(t - k * trail / 14) for k in range(15)]
    P, Z = cam.proj(np.array([(x, y, size) for x, y in pts]))
    for k in range(14, 0, -1):
        if Z[k] < 0.8 or Z[k - 1] < 0.8: continue
        w = 1050 * size * 1.5 / Z[k - 1] * (1 - k / 15)
        ctx.set_source_rgba(*col, 0.35 * a * (1 - k / 15)); ctx.set_line_width(max(1, w)); ctx.set_line_cap(1)
        ctx.move_to(*P[k]); ctx.line_to(*P[k - 1]); ctx.stroke()
    if Z[0] < 0.8: return None
    r = 1050 * size / Z[0] * (1 + pulse * 0.25 * (0.5 + 0.5 * math.sin(t * 10)))
    glow_dot(ctx, P[0][0], P[0][1], r, col, a)
    if label: OV.append((text, (ctx, label, P[0][0], P[0][1] - r * 1.8, MONO, 26, col, "c", a), dict(stroke=7)))
    return P[0], r

def floor_tile(ctx, cam, cx, cy, col, a, h=0.02):
    q = [(cx - 0.45, cy - 0.45, h), (cx + 0.45, cy - 0.45, h), (cx + 0.45, cy + 0.45, h), (cx - 0.45, cy + 0.45, h)]
    p, z = cam.proj(np.array(q))
    if z.min() < 0.6: return None
    ctx.move_to(*p[0]); [ctx.line_to(*v) for v in p[1:]]; ctx.close_path()
    ctx.set_source_rgba(*col, 0.35 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    return p.mean(0)

def beam(ctx, cam, A, B, col, a, dash=True, w=6, h=0.42):
    r = seg_clip(cam, (A[0], A[1], h), (B[0], B[1], h))
    if not r or a <= 0: return
    ctx.set_line_cap(1)
    ctx.set_source_rgba(*col, 0.25 * a); ctx.set_line_width(w * 3); ctx.move_to(*r[0]); ctx.line_to(*r[1]); ctx.stroke()
    if dash: ctx.set_dash([18, 14], -t_global * 120)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.move_to(*r[0]); ctx.line_to(*r[1]); ctx.stroke(); ctx.set_dash([])

def ring(ctx, cam, c, rad, col, a, h=0.05, dash=False, width=4):
    pts = [(c[0] + rad * math.cos(k / 48 * 6.2832), c[1] + rad * math.sin(k / 48 * 6.2832), h) for k in range(49)]
    p, z = cam.proj(np.array(pts))
    if z.min() < 0.6: return
    ctx.move_to(*p[0]); [ctx.line_to(*v) for v in p[1:]]
    if dash: ctx.set_dash([14, 12], -t_global * 60)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(width); ctx.stroke(); ctx.set_dash([])

def reticle(ctx, cam, c, col, a, t):
    if a <= 0: return
    ring(ctx, cam, c, 0.75 + 0.08 * math.sin(t * 8), col, a, width=5)
    for ang in range(4):
        u = ang * 1.5708 + t * 1.5
        r = seg_clip(cam, (c[0] + 0.5 * math.cos(u), c[1] + 0.5 * math.sin(u), 0.05), (c[0] + 1.15 * math.cos(u), c[1] + 1.15 * math.sin(u), 0.05))
        if r: ctx.move_to(*r[0]); ctx.line_to(*r[1])
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()

def screen_of(cam, x, y, h=0.4):
    p, z = cam.proj(np.array([(x, y, h)])); return p[0], z[0]

# ---------------- texto en pantalla ----------------
def _slam(ctx, s, x, y, size, col, t, t0, slant=0.16, align="l", tout=None):
    p = t - t0
    if p < 0: return
    if tout is not None and t > tout:
        q = ease((t - tout) / 0.22)
        if q >= 1: return
        text(ctx, s, x - 0 * q, y - 70 * q, DISP, size, col, align, 1 - q, slant, 1 + 0.15 * q, stroke=14); return
    sc = 1 + 0.9 * (1 - ease(p / 0.16)) - 0.06 * math.sin(clamp(p / 0.35) * math.pi)
    a = clamp(p / 0.07)
    text(ctx, s, x, y, DISP, size, col, align, a, slant, sc, stroke=14)

def _chip(ctx, s, x, y, col, a, fg=(0.02, 0.05, 0.12), size=30, align="l", t=None, tout=None):
    if t is not None and tout is not None and t > tout: a = a * (1 - clamp((t - tout) / 0.2))
    if a <= 0: return
    font(ctx, MONO, size); w = tw(ctx, s) + 40
    if align == "c": x -= w / 2
    sc = 0.6 + 0.4 * ease(a)
    ctx.save(); ctx.translate(x + w / 2, y + 30); ctx.scale(sc, sc); ctx.rotate(-0.04)
    r = 12; x0, y0 = -w / 2, -30
    ctx.new_sub_path(); ctx.arc(x0 + w - r, y0 + r, r, -1.5708, 0); ctx.arc(x0 + w - r, y0 + 60 - r, r, 0, 1.5708)
    ctx.arc(x0 + r, y0 + 60 - r, r, 1.5708, 3.1416); ctx.arc(x0 + r, y0 + r, r, 3.1416, 4.7124); ctx.close_path()
    ctx.set_source_rgba(*col, a); ctx.fill()
    ctx.restore()
    text(ctx, s, x + w / 2, y + 41, MONO, size, fg, "c", a, scale=sc)

def headline(ctx, t, i, kicker, l1, l2, c2, t2=None):
    t0 = S[i] + 0.05; t2 = t2 if t2 is not None else t0 + 0.35
    tout = min(t2 + 2.2, (S[i+1] if i+1 < len(S) else TOTAL) - 0.3)
    if kicker and t < tout: OV.append((text, (ctx, kicker, 70, 360, MONO, 28, c2), dict(a=clamp((t - t0) / 0.2), stroke=6)))
    slam(ctx, l1, 70, 455, 104, WHITE, t, t0, tout=tout)
    slam(ctx, l2, 70, 560, 104, c2, t, t2, tout=tout + 0.06)
    return [t0, t2]

OV = []
def slam(*a, **k): OV.append((_slam, a, k))
def chip(*a, **k): OV.append((_chip, a, k))

# ---------------- subtítulos ----------------
def make_chunks():
    out = []
    for li in range(len(LINES)):
        cur = []
        for w in [w for w in WORDS if w["line"] == li]:
            cur.append(w)
            if len(cur) >= 3 or w["w"][-1] in ",.:?…": out.append(cur); cur = []
        if cur: out.append(cur)
    return out
CHUNKS = make_chunks()
def captions(ctx, t):
    cur = None
    for i, c in enumerate(CHUNKS):
        end = min(CHUNKS[i + 1][0]["t"] if i + 1 < len(CHUNKS) else 1e9, c[-1]["t"] + c[-1]["d"] + 0.45)
        if c[0]["t"] - 0.04 <= t < end: cur = c
    if not cur: return
    font(ctx, DISP, 66)
    sp = 20; ws = [tw(ctx, w["w"]) for w in cur]
    x = (W - (sum(ws) + sp * (len(cur) - 1))) / 2; y = 1225
    for w, wd in zip(cur, ws):
        act = w["t"] <= t < w["t"] + w["d"] + 0.04
        on = w["t"] <= t
        p = clamp((t - w["t"]) / 0.12)
        sc = 1 + (0.18 * (1 - p) if on and act else 0)
        col = YEL if act else WHITE
        text(ctx, w["w"], x + wd / 2, y, DISP, 66, col, "c", 1.0 if on else 0.45, scale=sc, stroke=12)
        x += wd + sp

# ---------------- capas fijas ----------------
def make_vignette():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.RadialGradient(W / 2, H * 0.5, H * 0.25, W / 2, H * 0.5, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75); c.set_source(g); c.paint()
    for y in range(0, H, 4):
        c.rectangle(0, y, W, 1)
    c.set_source_rgba(0, 0, 0, 0.10); c.fill()
    # oscurecer arriba para legibilidad
    g2 = cairo.LinearGradient(0, 250, 0, 700); g2.add_color_stop_rgba(0, 0.01, 0.03, 0.1, 0.75); g2.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g2); c.rectangle(0, 0, W, 700); c.fill()
    g3 = cairo.LinearGradient(0, 1050, 0, 1300); g3.add_color_stop_rgba(0, 0, 0, 0, 0); g3.add_color_stop_rgba(1, 0.01, 0.02, 0.06, 0.7)
    c.set_source(g3); c.rectangle(0, 1050, W, 870); c.fill()
    return s
VIG = make_vignette()
PART = [(random.random() * W, random.random() * H, random.uniform(0.5, 2.5), random.uniform(20, 70)) for _ in range(70)]

def ui(ctx, t):
    if t >= S[7] + 1.3:
        a = clamp((t - S[7] - 1.3) / 0.2)
        ctx.arc(W / 2, 1080, 60 * (0.6 + 0.4 * ease(a)), 0, 6.2832); ctx.set_source_rgba(*ORANGE, a); ctx.fill()
        text(ctx, "NPC", W / 2, 1096, DISP, 42, NAVY, "c", a)
    text(ctx, "ILUSTRATIVO · LABERINTO ORIGINAL DE NPC", 70, 1140, MONO, 19, GREY, a=0.8, stroke=5)

# ---------------- escenas ----------------
YOU_LABEL = "TÚ"
def scene_cam(i, t):
    u = clamp((t - S[i]) / dur(i))
    if i == 0:
        e = ease(u * 1.4)
        return Cam(16, 16 + 2 * e, lerp(75, 20, e), lerp(84, 44, e), lerp(-30, 12, e))
    if i == 1: return Cam(16, 16, 19, 46, 12 + 70 * eio(u))
    if i == 2:
        py = 4 + 3.2 * (t - S[2]); return Cam(16, py - 0.5, 11, 26, 0)
    if i == 3:
        px = 6 + 1.25 * (t - S[3]); return Cam(px + 3, 16, 14, 38, 90 - 15 * eio(u))
    if i == 4: return Cam(16, 19, 20, 55 + 8 * math.sin(u * 3), -20 + 40 * eio(u))
    if i == 5: return Cam(14, 21, 24, 58, 200 - 30 * eio(u))
    if i == 6:
        px = 6 + 3.0 * (t - S[6]); return Cam(px + 4, 15, 13, 32, 90)
    e = ease(u * 1.3)
    return Cam(16, 16, lerp(26, 52, e), lerp(50, 72, e), 40 + 120 * u)

def frame(ctx, t, glitch_out):
    global t_global; t_global = t
    i = max(k for k in range(len(S)) if t >= S[k])
    cam = scene_cam(i, t)
    pi_ = t - S[i]
    if i > 0 and pi_ < 0.12:  # golpe de zoom al cortar
        cam = Cam(cam.tx, cam.ty, cam.d * (0.88 + pi_), math.degrees(cam.p), math.degrees(cam.yaw))
    slams = []
    # sacudida
    ctx.save()
    draw_world(ctx, cam, t)
    draw_pellets(ctx, cam, t)
    G = {}
    if i == 0:
        G["r"] = lambda s: loop([(8, 8), (24, 8), (24, 24), (8, 24), (8, 8)], 7 * s)
        G["p"] = lambda s: loop([(24, 12), (12, 12), (12, 28), (24, 28), (24, 12)], 6.5 * s + 9)
        G["c"] = lambda s: loop([(4, 20), (20, 20), (20, 4), (4, 4), (4, 20)], 7.5 * s + 3)
        G["o"] = lambda s: loop([(28, 28), (16, 28), (16, 16), (28, 16), (28, 28)], 6 * s + 5)
        for k, col in (("r", RED), ("p", PINK), ("c", CYAN), ("o", ORNG)): orb(ctx, cam, G[k], t, col)
        orb(ctx, cam, lambda s: (16, 16 + 1.5 * math.sin(s * 1.3)), t, YEL, YOU_LABEL, trail=0.2, size=0.5)
        slams += headline(ctx, t, 0, "PAC-MAN · 1980", "¿AL AZAR?", "PARA NADA.", ORANGE, word_time("nada", 0))
    elif i == 1:
        spots = (((12, 12), RED, "ROJO"), ((20, 12), PINK, "ROSADO"), ((12, 20), CYAN, "AZUL"), ((20, 20), ORNG, "NARANJA"))
        for k, (pos, col, lb) in enumerate(spots):
            tk = S[1] + 0.25 + 0.28 * k
            a = clamp((t - tk) / 0.12)
            if t > tk: ring(ctx, cam, pos, 0.5 + 4 * ease((t - tk) / 0.6), col, 0.9 * (1 - ease((t - tk) / 0.6)), width=6)
            orb(ctx, cam, lambda s, pos=pos: (pos[0], pos[1]), t, col, lb, a, trail=0, pulse=1)
        orb(ctx, cam, lambda s: (16, 16), t, YEL, YOU_LABEL, trail=0, size=0.5)
        slams += headline(ctx, t, 1, "4 FANTASMAS · 4 CEREBROS", "CADA UNO", "TIENE SU REGLA.", ORANGE)
    elif i == 2:
        you_f = lambda s: (16, 4 + 3.2 * (s - S[2]) + 3.5)
        red_f = lambda s: (16, 4 + 3.5 * (s - S[2]) - 2.5)
        Y = you_f(t); R = red_f(t)
        beam(ctx, cam, R, Y, RED, clamp((t - S[2] - 0.3) / 0.2), w=7)
        reticle(ctx, cam, Y, RED, clamp((t - S[2] - 0.5) / 0.2), t)
        orb(ctx, cam, you_f, t, YEL, YOU_LABEL, trail=0.3, size=0.5)
        orb(ctx, cam, red_f, t, RED, "ROJO", trail=0.7)
        # líneas de velocidad
        for k in range(18):
            ang = k / 18 * 6.2832 + 0.3; ph = (t * 2.2 + k * 0.37) % 1
            r1, r2 = 420 + ph * 700, 520 + ph * 900
            ctx.move_to(W / 2 + r1 * math.cos(ang), H * 0.55 + r1 * math.sin(ang)); ctx.line_to(W / 2 + r2 * math.cos(ang), H * 0.55 + r2 * math.sin(ang))
        ctx.set_source_rgba(1, 1, 1, 0.12); ctx.set_line_width(3); ctx.stroke()
        slams += headline(ctx, t, 2, "OIKAKE · «EL PERSEGUIDOR»", "EL ROJO", "VA DIRECTO.", RED)
        chip(ctx, "OBJETIVO = TU POSICIÓN", W / 2, 640, RED, clamp((t - S[2] - 0.9) / 0.2), align="c", t=t, tout=S[2]+3.0)
    elif i == 3:
        you_f = lambda s: (6 + 1.25 * (s - S[3]), 16)
        Y = you_f(t)
        tgt = (Y[0] + 4, 16)
        for k in range(1, 5):
            tk = S[3] + 1.0 + 0.3 * k
            a = clamp((t - tk) / 0.15)
            if a > 0:
                c = floor_tile(ctx, cam, round(Y[0]) + k, 16, PINK, a)
                if c is not None: OV.append((text, (ctx, f"+{k}", c[0], c[1] + 14, DISP, 48, WHITE, "c", a), dict(scale=1 + 0.5 * (1 - a), stroke=10)))
        ra = clamp((t - S[3] - 2.4) / 0.2)
        reticle(ctx, cam, tgt, PINK, ra, t)
        pink_f = lambda s: (16, max(16.6, 28 - 4.2 * max(0, s - S[3] - 2.2)))
        orb(ctx, cam, you_f, t, YEL, YOU_LABEL, trail=0.3, size=0.5)
        orb(ctx, cam, pink_f, t, PINK, "ROSADO", trail=0.7)
        beam(ctx, cam, pink_f(t), tgt, PINK, ra * 0.9)
        slams += headline(ctx, t, 3, "MACHIBUSE · «LA EMBOSCADA»", "EL ROSADO", "TE EMBOSCA.", PINK)
        if ra > 0:
            sp, z = screen_of(cam, *tgt, 0.4)
            slam(ctx, "+4", sp[0], sp[1] - 90, 150, PINK, t, S[3] + 2.4, 0.1, "c")
    elif i == 4:
        you_f = lambda s: (16 + 0.9 * (s - S[4]), 20)
        Y = you_f(t); R = (8, 24)
        A = (Y[0] + 2, Y[1]); T2 = (A[0] + (A[0] - R[0]), A[1] + (A[1] - R[1]))
        orb(ctx, cam, lambda s: R, t, RED, "ROJO", trail=0, a=0.9)
        orb(ctx, cam, you_f, t, YEL, YOU_LABEL, trail=0.3, size=0.5)
        a1 = clamp((t - S[4] - 0.6) / 0.25); a2 = clamp((t - S[4] - 1.4) / 0.25)
        beam(ctx, cam, R, A, RED, a1, w=5)
        beam(ctx, cam, A, T2, CYAN, a2, w=5)
        reticle(ctx, cam, T2, CYAN, clamp((t - S[4] - 1.8) / 0.2), t)
        cyan_f = lambda s: (lerp(28, T2[0], ease((s - S[4] - 1.8) / 2.2)), lerp(28, T2[1] - 1, ease((s - S[4] - 1.8) / 2.2)))
        orb(ctx, cam, cyan_f, t, CYAN, "AZUL", trail=0.8, pulse=1)
        slams += headline(ctx, t, 4, "KIMAGURE · «EL CAPRICHOSO»", "EL AZUL", "ES EL CAOS.", CYAN)
        chip(ctx, "ROJO + TÚ = SU DESTINO", W / 2, 640, CYAN, clamp((t - S[4] - 2.0) / 0.2), align="c", t=t, tout=S[4]+3.8)
        if int(t * 30) % 17 in (0, 1, 2): glitch_out[0] = True
    elif i == 5:
        Y = (16, 16)
        d5 = dur(5); u = (t - S[5]) / d5
        turn = 0.52
        def org(s):
            v = (s - S[5]) / d5
            if v < turn: return (16, lerp(32, 24.2, ease(v / turn)))
            w = ease((v - turn) / 0.4)
            if w < 0.35: return (16, lerp(24.2, 28, w / 0.35))
            return (lerp(16, 0, (w - 0.35) / 0.65), 28)
        ring(ctx, cam, Y, 8, ORNG, 0.85 * clamp((t - S[5] - 0.3) / 0.3), dash=True, width=4)
        orb(ctx, cam, lambda s: Y, t, YEL, YOU_LABEL, trail=0, size=0.5)
        res = orb(ctx, cam, org, t, ORNG, "NARANJA", trail=0.8)
        slams += headline(ctx, t, 5, "OTOBOKE · «EL DESPISTADO»", "EL NARANJA", "SE ARREPIENTE.", ORNG, S[5] + d5 * turn)
        if u > turn and res:
            chip(ctx, "…MEJOR NO", res[0][0], res[0][1] - 150, ORNG, clamp((u - turn) * 6), align="c")
        chip(ctx, "8 CASILLAS = ZONA DE MIEDO", W / 2, 640, ORNG, clamp((t - S[5] - 0.6) / 0.2), align="c", t=t, tout=S[5]+3.0)
    elif i == 6:
        you_f = lambda s: (6 + 3.0 * (s - S[6]) + 2, 16)
        d6 = dur(6)
        def pk(s):
            v = (s - S[6]) / d6
            if v < 0.45: return (lerp(26, 20, ease(v / 0.45)), 16)
            return (20, lerp(16, 4, ease((v - 0.45) / 0.5)))
        orb(ctx, cam, you_f, t, YEL, YOU_LABEL, trail=0.4, size=0.5)
        orb(ctx, cam, pk, t, PINK, "ROSADO", trail=0.7)
        if (t - S[6]) / d6 > 0.45:
            sp, z = screen_of(cam, 20, 16)
            slam(ctx, "¡SE DESVÍA!", W / 2, 760, 84, PINK, t, S[6] + 0.45 * d6, 0.12, "c")
        slams += headline(ctx, t, 6, "CONTRA EL ROSADO", "TRUCO:", "VE DE FRENTE.", ORANGE)
    else:
        G = [lambda s: loop([(8, 8), (24, 8), (24, 24), (8, 24), (8, 8)], 8 * s),
             lambda s: loop([(24, 24), (8, 24), (8, 8), (24, 8), (24, 24)], 8 * s),
             lambda s: loop([(12, 4), (12, 28), (20, 28), (20, 4), (12, 4)], 9 * s),
             lambda s: loop([(4, 12), (28, 12), (28, 20), (4, 20), (4, 12)], 9 * s)]
        for g, col in zip(G, (RED, PINK, CYAN, ORNG)): orb(ctx, cam, g, t, col, trail=0.9)
        slam(ctx, "¿LO", 70, 640, 165, WHITE, t, S[7] + 0.05)
        slam(ctx, "SABÍAS?", 70, 810, 165, ORANGE, t, S[7] + 0.3)
        slams += [S[7] + 0.05, S[7] + 0.3]
        chip(ctx, "MÁNDASELO A TU PANA GAMER", 70, 900, YEL, clamp((t - S[7] - 1.0) / 0.2))
        chip(ctx, "NPCLATINO.COM", 70, 985, ORANGE, clamp((t - S[7] - 1.3) / 0.2), fg=WHITE)
    ctx.restore()
    # partículas
    for (x, y, r, sp) in PART:
        yy = (y - t * sp) % H
        ctx.new_sub_path(); ctx.arc(x, yy, r, 0, 6.2832)
    ctx.set_source_rgba(0.6, 0.8, 1, 0.35); ctx.fill()
    ctx.set_source_surface(VIG); ctx.paint()
    for fn, a, k in OV: fn(*a, **k)
    OV.clear()
    ui(ctx, t)
    captions(ctx, t)
    # flash de corte
    if i > 0 and pi_ < 0.2:
        col = ORANGE if i % 2 else WHITE
        ctx.set_source_rgba(*col, 0.6 * (1 - pi_ / 0.2)); ctx.paint()
    return slams

def shake_offset(t, slams):
    for s in slams:
        p = t - s
        if 0 <= p < 0.22:
            a = 16 * (1 - p / 0.22)
            return (a * math.sin(t * 97), a * math.cos(t * 71))
    return (0, 0)

t_global = 0
def render(out, stills=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    final = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    def one(t):
        ctx = cairo.Context(surf); g = [False]
        slams = frame(ctx, t, g)
        dx, dy = shake_offset(t, slams)
        fc = cairo.Context(final); fc.set_source_rgb(0, 0, 0); fc.paint()
        fc.scale(1.03, 1.03); fc.translate(-W * 0.015 + dx, -H * 0.015 + dy)
        fc.set_source_surface(surf); fc.paint(); final.flush()
        buf = np.frombuffer(final.get_data(), np.uint8).reshape(H, W, 4)
        if g[0]:
            buf = buf.copy(); buf[:, 14:, 2] = buf[:, :-14, 2]; buf[:, :-10, 0] = buf[:, 10:, 0]
            for _ in range(5):
                y0 = random.randint(300, 1500); hh = random.randint(20, 90); sh = random.randint(-60, 60)
                buf[y0:y0 + hh] = np.roll(buf[y0:y0 + hh], sh, axis=1)
        return buf
    if stills:
        from PIL import Image
        for s in stills:
            b = one(s); Image.fromarray(b[:, :, [2, 1, 0]]).save(f"st_{s:05.2f}.jpg", quality=90)
        return
    tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(one(k / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == "__main__":
    if sys.argv[1] == "stills": render(None, [float(x) for x in sys.argv[2:]])
    elif sys.argv[1] == "info": print(round(TOTAL, 2), [round(x, 2) for x in S])
    else: render(sys.argv[1])
