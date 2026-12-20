import sys, json, math; sys.path.insert(0,'/home/claude/oasis')
from piezas import logos, F, ajusta, NARANJA, TXT_ACENTO, BL, B, BIG, M
from PIL import Image, ImageDraw, ImageFilter
CFG=json.loads(sys.argv[1]); W=1080
pl=Image.open('/home/claude/logos/primus-blanco.png')
V=(124,255,79)
def fondo(H,cy):
    im=Image.new('RGB',(W,H),(4,18,10))
    base=Image.new('L',(W,H),0); ImageDraw.Draw(base).ellipse([W//2-900,cy-900,W//2+900,cy+900],fill=120); base=base.filter(ImageFilter.GaussianBlur(220))
    im.paste((16,70,36),(0,0),base)
    ray=Image.new('L',(W,H),0); d=ImageDraw.Draw(ray)
    for i in range(18):
        a=i*math.pi*2/18+0.12; d.polygon([(W//2,cy),(W//2+2200*math.cos(a-0.035),cy+2200*math.sin(a-0.035)),(W//2+2200*math.cos(a+0.035),cy+2200*math.sin(a+0.035))],fill=50)
    im.paste(V,(0,0),ray.filter(ImageFilter.GaussianBlur(6)))
    g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse([W//2-360,cy-360,W//2+360,cy+360],fill=90); im.paste(V,(0,0),g.filter(ImageFilter.GaussianBlur(140)))
    t=Image.new('L',(W,H),0); dt=ImageDraw.Draw(t); f=F(BIG,330)
    for k,y in enumerate([cy-150,cy+150]): dt.text((W//2,y),('MARVEL','TOKON')[k],font=f,fill=0,anchor='mm',stroke_width=4,stroke_fill=90)
    im.paste((190,255,170),(0,0),t)
    pts=[(W//2+(120 if i%2==0 else 50)*math.cos(-math.pi/2+i*math.pi/5),cy+(120 if i%2==0 else 50)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)]
    s=Image.new('L',(W,H),0); ImageDraw.Draw(s).polygon(pts,fill=255); im.paste(V,(0,0),s.filter(ImageFilter.GaussianBlur(25))); im.paste((235,255,225),(0,0),s)
    return im
def oscurece(im,y0,H):
    g=Image.new('L',(1,H))
    for yy in range(H): g.putpixel((0,yy),int(235*min(1,max(0,(yy-y0)/160))))
    im.paste((0,0,0),(0,0),g.resize((W,H)))
def chip(im,y):
    d=ImageDraw.Draw(im); fe=F(B,28); t='THE DOOMS DAY  ·  '+CFG['juego']; tw=d.textlength(t,font=fe)+60
    d.rounded_rectangle([(W-tw)/2,y,(W+tw)/2,y+52],26,fill=NARANJA); d.text((W/2,y+26),t,font=fe,fill=TXT_ACENTO,anchor='mm')
def texto(im,y,gr):
    d=ImageDraw.Draw(im)
    d.text((W/2,y),CFG.get('titulo','CAMPEÓN'),font=F(B,42 if gr else 36),fill=NARANJA,anchor='mm')
    ft,t=ajusta(d,CFG['nombre'],170 if gr else 140,W-70); y+=26+t*0.55
    d.text((W/2+5,y+6),CFG['nombre'],font=ft,fill=(20,90,40),anchor='mm'); d.text((W/2,y),CFG['nombre'],font=ft,fill=BL,anchor='mm')
    y+=t*0.55+(46 if gr else 36); d.text((W/2,y),CFG['linea'],font=F(B,38 if gr else 32),fill=BL,anchor='mm')
    y+=52 if gr else 42; d.text((W/2,y),CFG['podio'],font=F(M,30 if gr else 25),fill=(190,225,200),anchor='mm')
    y+=52 if gr else 42; d.text((W/2,y),'PATROCINADOR OFICIAL',font=F(B,22 if gr else 18),fill=(150,200,165),anchor='mm')
    lw=400 if gr else 300; lg=pl.resize((lw,int(pl.height*lw/pl.width)),Image.LANCZOS); im.paste(lg,((W-lw)//2,int(y+22)),lg)
f=fondo(1350,520); oscurece(f,760,1350); logos(f,24); chip(f,150); texto(f,900,False); f.save(f"/home/claude/oasis/oasis-campeon-{CFG['salida']}-feed.jpg",quality=94)
h=fondo(1920,820); oscurece(h,1180,1920); logos(h,140); chip(h,270); texto(h,1330,True); h.save(f"/home/claude/oasis/oasis-campeon-{CFG['salida']}-historia.jpg",quality=94)
