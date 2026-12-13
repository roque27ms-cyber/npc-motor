import numpy as np, sys, json, wave
import os
ESC=sys.argv[1] if len(sys.argv)>1 else 'pacman_fantasmas.py'; OUT=sys.argv[2] if len(sys.argv)>2 else 'musica.wav'
sys.argv=[sys.argv[0],'info']
import importlib.util
spec=importlib.util.spec_from_file_location('r',ESC); r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
SR=44100; T=r.TOTAL; n=int(SR*T); out=np.zeros(n)
bpm=112; beat=60/bpm; rng=np.random.default_rng(1)
def add(sig,t,g=1.0):
    i=int(t*SR); j=min(n,i+len(sig)); 
    if i<n: out[i:j]+=sig[:j-i]*g
def env(L,a=0.002,dcy=0.2):
    t=np.arange(int(L*SR))/SR; return np.minimum(1,t/a)*np.exp(-t/dcy)
def kick():
    t=np.arange(int(0.35*SR))/SR; f=45+110*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)
def hat():
    x=rng.standard_normal(int(0.05*SR)); x=np.diff(x,prepend=0); return x*env(0.05,0.001,0.012)
def clap():
    x=rng.standard_normal(int(0.2*SR)); x=np.diff(x,prepend=0)*0.6; return x*env(0.2,0.001,0.06)
def lp(x,a):
    y=np.zeros_like(x); s=0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def saw(f,L,dcy=0.18):
    t=np.arange(int(L*SR))/SR; x=2*((t*f)%1)-1; return x*env(L,0.003,dcy)
def sq(f,L,dcy=0.1):
    t=np.arange(int(L*SR))/SR; return np.sign(np.sin(2*np.pi*f*t))*env(L,0.002,dcy)
# progresión Am - F - C - G
roots=[55.0,43.65,65.41,49.0]; arp=[0,12,7,12,3,12,7,15]
start=0.4; t=start; k=0
while t<T-0.5:
    bar=int((t-start)/(beat*4))%4; pos=k%8
    if pos%2==0: add(kick(),t,0.9)
    if pos in (2,6): add(clap(),t,0.35)
    add(hat(),t+beat/4,0.18)
    f=roots[bar]*2**(arp[pos]/12)
    add(saw(f,beat/2*0.95),t,0.22)
    add(sq(f*4*2**([0,3,7,10][pos%4]/12),beat/2*0.6,0.06),t,0.045)
    t+=beat/2; k+=1
bass=lp(out.copy(),0.25); out=bass*0.55+out*0.45
# golpes de transición
def boom():
    tt=np.arange(int(0.9*SR))/SR; return np.sin(2*np.pi*(38+40*np.exp(-tt*6))*tt)*np.exp(-tt*4)
def whoosh(L=0.35):
    x=rng.standard_normal(int(L*SR)); e=np.linspace(0,1,len(x))**2; return lp(x,0.08)*e*3
def hit():
    x=rng.standard_normal(int(0.4*SR)); return x*env(0.4,0.001,0.08)*0.5
def tone(f0,f1,L,dcy,sq=True):
    tt=np.arange(int(L*SR))/SR; f=f0+(f1-f0)*tt/L; ph=2*np.pi*np.cumsum(f)/SR
    x=np.sign(np.sin(ph)) if sq else np.sin(ph); return x*np.exp(-tt/dcy)
SONIDOS={'boom':lambda:boom()*0.8,'hit':lambda:np.r_[hit()*0.8,np.zeros(int(0.5*SR))][:int(0.9*SR)]+boom()[:int(0.9*SR)]*0.4,'whoosh':lambda:whoosh()*0.5,
 'blip':lambda:tone(660,990,0.12,0.05)*0.25,'tick':lambda:tone(1200,1200,0.06,0.02)*0.22,
 'boing':lambda:tone(300,90,0.45,0.18,False)*0.7}
if getattr(r,'SFX',None):
    for tt,k in r.SFX:
        s=SONIDOS[k](); add(s, tt-0.33 if k=='whoosh' else tt)
else:
    for st in r.S[1:]:
        add(whoosh(),st-0.33,0.5); add(boom(),st,0.8); add(hit(),st,0.35)
    add(boom(),0.0,0.6)
out=np.tanh(out*1.4)/np.tanh(1.4)
fade=int(1.0*SR); out[-fade:]*=np.linspace(1,0,fade)
out=out/np.abs(out).max()*0.85
pcm=(np.repeat(out[:,None],2,1)*32767).astype(np.int16)
w=wave.open(OUT,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('ok',T)
