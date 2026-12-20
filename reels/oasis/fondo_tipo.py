import sys; sys.path.insert(0,'/home/claude/oasis')
from piezas import textura, F, BIG
from PIL import Image, ImageDraw, ImageFilter
import math
W,H=1080,1350
im=textura().convert('RGB').resize((W,H)) if True else None
# rayos neón
ray=Image.new('L',(W,H),0); d=ImageDraw.Draw(ray); cx,cy=W//2,560
for i in range(18):
    a=i*math.pi*2/18+0.12; d.polygon([(cx,cy),(cx+1600*math.cos(a-0.035),cy+1600*math.sin(a-0.035)),(cx+1600*math.cos(a+0.035),cy+1600*math.sin(a+0.035))],fill=55)
ray=ray.filter(ImageFilter.GaussianBlur(6))
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse([cx-380,cy-380,cx+380,cy+380],fill=170); glow=glow.filter(ImageFilter.GaussianBlur(140))
verde=Image.new('RGB',(W,H),(124,255,79))
im.paste(verde,(0,0),ray); im.paste(verde,(0,0),glow.point(lambda v:v//2))
# texto fantasma
t=Image.new('L',(W,H),0); dt=ImageDraw.Draw(t); f=F(BIG,330)
for k,y in enumerate([300,600]):
    dt.text((W//2,y),('MARVEL','TŌKON')[k],font=f,fill=0,anchor='mm',stroke_width=5,stroke_fill=150) if False else dt.text((W//2,y),('MARVEL','TOKON')[k],font=f,fill=0,anchor='mm',stroke_width=4,stroke_fill=90)
im.paste(Image.new('RGB',(W,H),(190,255,170)),(0,0),t.filter(ImageFilter.GaussianBlur(1)))
# corona/trofeo simple: estrella
cx2,cy2=W//2,450; pts=[]
for i in range(10):
    r=120 if i%2==0 else 50; a=-math.pi/2+i*math.pi/5; pts.append((cx2+r*math.cos(a),cy2+r*math.sin(a)))
s=Image.new('L',(W,H),0); ImageDraw.Draw(s).polygon(pts,fill=255); sg=s.filter(ImageFilter.GaussianBlur(25))
im.paste(verde,(0,0),sg); im.paste(Image.new('RGB',(W,H),(235,255,225)),(0,0),s)
im.save('/home/claude/oasis/campeon-mtk-fondo.png')
