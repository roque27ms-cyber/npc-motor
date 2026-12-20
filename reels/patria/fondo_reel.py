import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
P='/home/claude/npc-motor/plantilla/'
W,H=1080,1920
NAVY=(7,22,52); NARANJA=(255,106,19); BLANCO=(255,255,255)
BAND_Y=690; BAND_H=608
def f(n,s): return ImageFont.truetype(P+n,s)
import random
AZUL=(6,76,156); AZUL_CLARO=(52,112,196); AZUL_OSCURO=(8,52,110)
def textura():
    rnd=random.Random(7)
    im=Image.new('RGB',(W,H),AZUL)
    capa=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(capa)
    for _ in range(1300):
        x,y=rnd.randint(-100,W),rnd.randint(-100,H)
        largo,ancho=rnd.randint(40,220),rnd.randint(2,7)
        dx=largo*rnd.uniform(0.6,1.0); dy=largo*rnd.uniform(-0.5,0.5)
        color=AZUL_CLARO+(rnd.randint(40,120),) if rnd.random()<0.6 else AZUL_OSCURO+(rnd.randint(60,140),)
        d.line([(x,y),(x+dx,y+dy)],fill=color,width=ancho)
    capa=capa.filter(ImageFilter.GaussianBlur(0.8)); im.paste(capa,(0,0),capa)
    osc=Image.new('RGB',(W,H),NAVY); im=Image.blend(im,osc,0.35)
    d=ImageDraw.Draw(im)
    for i in range(0,300,24):
        d.line([(W-300+i,H-230),(W-300+i,H)],fill=(70,120,200),width=1)
        d.line([(W-300,H-230+i),(W,H-230+i)],fill=(70,120,200),width=1)
    d.polygon([(0,H-120),(360,H-95),(760,H-40),(W,H+10),(0,H+10)],fill=NARANJA)
    return im
def hacer(naranja, blanco, salida, etiqueta="PATRIA AL MANDO  ·  LIGA DOMINICANA DE SF6"):
    bg=textura()
    d=ImageDraw.Draw(bg)
    # etiqueta
    fe=f('Inter-Bold.otf',30); t=etiqueta
    tw=d.textlength(t,font=fe)+64; x0=(W-tw)/2; y0=250
    d.rounded_rectangle([x0,y0,x0+tw,y0+58],29,fill=NARANJA)
    d.text((W/2,y0+29),t,font=fe,fill=BLANCO,anchor='mm')
    # titular centrado, max 3 lineas, area y 340..650
    palabras=[(w,NARANJA) for w in naranja.upper().split()]+[(w,BLANCO) for w in blanco.upper().split()]
    for tam in range(112,50,-4):
        ft=f('BasementGrotesque-Black.otf',tam); esp=d.textlength(' ',font=ft)
        lineas=[[]]; ancho=0
        for w,c in palabras:
            lw=d.textlength(w,font=ft)
            if lineas[-1] and ancho+esp+lw>W-120: lineas.append([]); ancho=0
            lineas[-1].append((w,c,lw)); ancho+= (esp if ancho else 0)+lw
        alto=tam*1.05*len(lineas)
        if len(lineas)<=3 and alto<=300: break
    y=340+(300-alto)/2
    for li in lineas:
        tot=sum(l for _,_,l in li)+esp*(len(li)-1); x=(W-tot)/2
        for w,c,lw in li:
            d.text((x,y+tam*0.82),w,font=ft,fill=c,anchor='ls'); x+=lw+esp
        y+=tam*1.05
    # franja del video con filetes naranja
    d.rectangle([0,BAND_Y-12,W,BAND_Y-1],fill=NARANJA)
    d.rectangle([0,BAND_Y+BAND_H,W,BAND_Y+BAND_H+11],fill=NARANJA)
    d.rectangle([0,BAND_Y,W,BAND_Y+BAND_H-1],fill=(0,0,0))
    # logo y pie
    logo=Image.open(P+'logo.png').convert('RGBA'); lw=280
    logo=logo.resize((lw,round(logo.size[1]*lw/logo.size[0])),Image.LANCZOS)
    bg.paste(logo,((W-lw)//2,1420),logo)
    d.text((W/2,1420+logo.size[1]+48),'NPCLATINO.COM',font=f('Inter-Bold.otf',34),fill=NARANJA,anchor='mm')
    bg.save(salida)
if __name__=='__main__':
    hacer(sys.argv[1],sys.argv[2],sys.argv[3])
