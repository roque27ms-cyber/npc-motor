"""Reels de la jornada 2 de Patria al Mando (mismo estilo que J1 v2b + logo de eFight Club RD)."""
import cv2, numpy as np, subprocess, sys, json
sys.path.insert(0, '/home/claude/rec')
from fondo_reel import textura, NARANJA
import estilo
from PIL import Image, ImageDraw, ImageFont
P = '/home/claude/npc-motor/plantilla/'
W, H = 1080, 1920
CLIPS = json.load(open('/home/claude/rec/j2clips.json'))
f = lambda n, s: ImageFont.truetype(P + n, s)
VY, VH = 690, 700


def fondo(c):
    bg = textura().convert('RGB'); d = ImageDraw.Draw(bg)
    # logos centrados, debajo de la franja que tapa Instagram (0-230)
    from PIL import Image as I
    lg = I.open(P + 'logo.png').convert('RGBA'); lg.thumbnail((84, 84))
    E = I.open('/home/claude/logos/efc-raw.png').convert('RGB'); ew, eh = 170, 92
    E = E.resize((ew, int(E.height * ew / E.width)), I.LANCZOS)
    caja = I.new('RGB', (ew, eh), (20, 8, 10)); caja.paste(E, (0, (eh - E.height) // 2))
    m = I.new('L', (ew, eh)); ImageDraw.Draw(m).rounded_rectangle((0, 0, ew - 1, eh - 1), 16, fill=255)
    tot = ew + 24 + 96; x = (W - tot) // 2; y = 250
    bg.paste(caja, (x, y), m); d.rounded_rectangle((x, y, x + ew - 1, y + eh - 1), 16, outline=NARANJA, width=3)
    bx = x + ew + 24; d.ellipse((bx, y - 2, bx + 96, y + 94), fill=(7, 22, 52), outline=NARANJA, width=3)
    bg.paste(lg, (bx + 48 - lg.width // 2, y + 46 - lg.height // 2), lg)
    fe = f('Inter-Bold.otf', 26); t = c['chip']; tw = d.textlength(t, font=fe) + 56
    d.rounded_rectangle([(W - tw) / 2, 398, (W + tw) / 2, 448], 25, fill=NARANJA)
    d.text((W / 2, 423), t, font=fe, fill=(255, 255, 255), anchor='mm')
    for tam in range(76, 46, -4):
        ft = f('BasementGrotesque-Black.otf', tam)
        if max(d.textlength(c['n'], font=ft), d.textlength(c['b'], font=ft)) <= W - 120: break
    d.text((W / 2, 530), c['n'], font=ft, fill=NARANJA, anchor='mm')
    d.text((W / 2, 530 + tam * 1.08), c['b'], font=ft, fill=(255, 255, 255), anchor='mm')
    d.rectangle([0, VY - 10, W, VY - 1], fill=NARANJA); d.rectangle([0, VY + VH, W, VY + VH + 9], fill=NARANJA)
    # PRIMUS: banner del patrocinador, abajo
    from PIL import ImageFilter
    bn = I.open('/home/claude/rec/primus.jpg').convert('RGB'); bw = 820; bh = round(bn.height * bw / bn.width)
    bn = bn.resize((bw, bh), I.LANCZOS)
    mk = I.new('L', (bw, bh)); ImageDraw.Draw(mk).rounded_rectangle((0, 0, bw - 1, bh - 1), 22, fill=255)
    bx, by = (W - bw) // 2, 1560
    bg.paste(bn, (bx, by), mk); d.rounded_rectangle((bx, by, bx + bw - 1, by + bh - 1), 22, outline=NARANJA, width=3)
    return cv2.cvtColor(np.array(bg), cv2.COLOR_RGB2BGR)


def caption(img, text):
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); dd = ImageDraw.Draw(im)
    fs = f('BasementGrotesque-Black.otf', 58); w = dd.textlength(text, font=fs)
    if w > W - 120: fs = f('BasementGrotesque-Black.otf', int(58 * (W - 120) / w)); w = dd.textlength(text, font=fs)
    y = VY + VH + 80
    dd.rectangle([(W - w) / 2 - 26, y - 44, (W + w) / 2 + 26, y + 40], fill=(255, 106, 19))
    dd.text((W / 2, y), text, font=fs, fill=(255, 255, 255), anchor='mm')
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


for k in sys.argv[1:]:
    c = CLIPS[k]; base = fondo(c); src = f'/home/claude/rec/j2/{k}.mp4'
    cap = cv2.VideoCapture(src)
    segs = c['segs']; dur = sum(b - a for a, b in segs)
    af = ';'.join(f"[1:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={b-a-0.05:.3f}:d=0.05[a{i}]" for i, (a, b) in enumerate(segs))
    af += ';' + ''.join(f'[a{i}]' for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={dur-0.35:.2f}:d=0.35[a]"
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', src,
                           '-filter_complex', f'[0:v]format=yuv420p[v];{af}', '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast',
                           '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-t', f'{dur:.3f}', f'/home/claude/rec/out/j2_{k}.mp4'], stdin=subprocess.PIPE)
    cache = {}
    for si, (a, b) in enumerate(segs):
        cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000); fr = None
        for j in range(int(round((b - a) * 30))):
            t = a + j / 30
            while fr is None or cap.get(cv2.CAP_PROP_POS_MSEC) / 1000 < t - 0.001:
                ok, nf = cap.read()
                if not ok: break
                fr = nf
            h0, w0 = fr.shape[:2]
            cw = int(h0 * W / VH); xa = (w0 - cw) // 2
            crop = cv2.resize(fr[:, xa:xa + cw], (W, VH), interpolation=cv2.INTER_AREA)
            out = base.copy(); out[VY:VY + VH] = crop
            if si > 0:
                txt = next((tx for s_, e_, tx in c['caps'] if s_ <= t < e_), None)
                if txt: out = caption(out, txt)
            ff.stdin.write(out.tobytes())
    ff.stdin.close(); ff.wait(); print('ok', k, round(dur, 1), flush=True)
