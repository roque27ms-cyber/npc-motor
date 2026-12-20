"""Reel de Cinema Oasis: fondo verde (línea Doomsday), logos eFight+NPC arriba, chip, titular, video al centro, banner Primus abajo."""
import cv2, numpy as np, subprocess, sys
sys.path.insert(0, '/home/claude/oasis')
from piezas import textura, logos, primus, ajusta, F, NARANJA, TXT_ACENTO, BL, B, BIG
from PIL import Image, ImageDraw
W, H = 1080, 1920; VY, VH = 690, 700


def fondo(chip, n, b):
    bg = textura().convert('RGB'); d = ImageDraw.Draw(bg)
    logos(bg, 250)
    fe = F(B, 26); tw = d.textlength(chip, font=fe) + 56
    d.rounded_rectangle([(W - tw) / 2, 398, (W + tw) / 2, 448], 25, fill=NARANJA)
    d.text((W / 2, 423), chip, font=fe, fill=TXT_ACENTO, anchor='mm')
    for tam in range(76, 46, -4):
        ft = F(BIG, tam)
        if max(d.textlength(n, font=ft), d.textlength(b, font=ft)) <= W - 120: break
    d.text((W / 2, 520), n, font=ft, fill=NARANJA, anchor='mm')
    d.text((W / 2, 520 + tam * 1.08), b, font=ft, fill=BL, anchor='mm')
    d.rectangle([0, VY - 10, W, VY - 1], fill=NARANJA); d.rectangle([0, VY + VH, W, VY + VH + 9], fill=NARANJA)
    primus(bg, 1470, 640)
    return cv2.cvtColor(np.array(bg), cv2.COLOR_RGB2BGR)


def render(src, out, chip, n, b, a, z):
    base = fondo(chip, n, b); dur = z - a
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                           '-ss', str(a), '-t', str(dur), '-i', src, '-filter_complex',
                           f'[0:v]format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.2,afade=t=out:st={dur-0.5:.2f}:d=0.5[a]',
                           '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '160k',
                           '-movflags', '+faststart', '-t', f'{dur:.3f}', out], stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(src); cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000)
    for j in range(int(dur * 30)):
        ok, fr = cap.read()
        if not ok: break
        h0, w0 = fr.shape[:2]; cw = int(h0 * W / VH); xa = (w0 - cw) // 2
        o = base.copy(); o[VY:VY + VH] = cv2.resize(fr[:, xa:xa + cw], (W, VH), interpolation=cv2.INTER_AREA)
        ff.stdin.write(o.tobytes())
    ff.stdin.close(); ff.wait()
