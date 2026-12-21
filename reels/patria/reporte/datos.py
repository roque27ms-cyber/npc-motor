import json,glob
po=json.load(open(glob.glob('/tmp/claude-tool-results/*/toolu_017Wjs27w8cMFdiVCR8fzGEr*.txt')[0]))
re_=json.load(open(glob.glob('/tmp/claude-tool-results/*/toolu_019jDtnYTydUwG3MkQjirVqp*.txt')[0]))
lab={'Dg24-FGoK5C':('J1','Post','Arranca Patria al Mando (previa)'),'Dg3eOqjoT-Z':('J1','Post','Resultados de la jornada 1'),'Dg3vfsLlQAc':('J1','Carrusel','Los números de la jornada 1'),
'DhI0GYID3G8':('J2','Post','Previa de la jornada 2'),'DhJERa2G_Ll':('J2','Post','Serie 1: Perfect Dark 45-30 Mentality OG'),'DhJR1AlmE4F':('J2','Post','Serie 2: Cross Academy 45-15 Perfect Dark'),'DhJWYR2FGMl':('J2','Post','Serie 3: Mentality OG 60-0 Salary Men'),'DhJ1iKJja0y':('J2','Carrusel','Los números de la jornada 2'),'DhK9qGPGhsg':('J2','Carrusel','Así se vivió la jornada 2 (fotos)'),
'Dg3eSwbT2_E':('J1','Reel','El primer 60-0 (Crossover)'),'Dg3eY44PFb1':('J1','Reel','Lilo vs Crossover'),'Dg3g_duMIxX':('J1','Reel','Droker le da vuelta'),'Dg3hGcMvr6q':('J1','Reel','Neshhero cierra 3-1'),'Dg3kDUzOH-z':('J1','Reel','¿Lord Dimos ganó o no?'),'Dg3kJRiu-5A':('J1','Reel','Así arrancó Patria al Mando'),'Dg5EozgTlTl':('J1','Reel','Los primeros 15 puntos'),'Dg5ZKw_O7WN':('J1','Reel','SaneFox pone 15 a 15'),'Dg5t1kWCd9W':('J1','Reel','Lord Dimos 2-0'),'Dg6CdIdh7yt':('J1','Reel','La Grasa abre la cuenta'),
'DhJiHFChtWu':('J2','Reel','Luiman20 cierra el 60-0'),'DhJrMjapEvK':('J2','Reel','Droker remonta el desempate'),'DhJuq5HgBFW':('J2','Reel','Lilo resuelve el final round'),'DhJyDlwqS2s':('J2','Reel','Crossover RD, duelo de 30')}
out=[]
for r in po['rows']:
    sc=r[2].rstrip('/').split('/')[-1]
    if sc in lab: j,t,n=lab[sc]; out.append(dict(j=j,tipo=t,nombre=n,url=r[2],fecha=r[0],coment=int(r[4]),inter=int(r[5]),likes=int(r[6]),alcance=int(r[7]),guard=int(r[8]),comp=int(r[9]),vis=int(r[10])))
for r in re_['rows']:
    sc=r[2].rstrip('/').split('/')[-1]
    if sc in lab: j,t,n=lab[sc]; out.append(dict(j=j,tipo=t,nombre=n,url=r[2],fecha=r[0],coment=int(r[3]),inter=int(r[4]),likes=int(r[5]),alcance=int(r[6]),guard=int(r[7]),comp=int(r[8]),vis=int(r[9]),reten=float(r[10])))
H=[('J1','12 dic 13:56','Previa: arranca la liga',None,68,1,0),('J1','12 dic 19:15','Resultados de la jornada 1',133,177,2,1),('J1','12 dic 19:17','Resultados (2.ª historia)',None,74,1,0),('J2','19 dic 13:00','Previa de la jornada 2',None,67,0,0),('J2','19 dic 13:02','Previa de la jornada 2 (2.ª)',217,302,2,2)]
for j,h,n,a,v,i,c in H: out.append(dict(j=j,tipo='Historia',nombre=n,hora=h,alcance=a or 0,vis=v,inter=i,comp=c,likes=0,coment=0,guard=0))
assert len([o for o in out if o['tipo']!='Historia'])==23, len(out)
json.dump(out,open('datos.json','w'),ensure_ascii=False,indent=0)
k=['vis','inter','alcance','likes','comp','coment','guard']
for j in ['J1','J2',None]:
    L=[o for o in out if j is None or o['j']==j]; print(j or 'TOT',len(L),{x:sum(o[x] for o in L) for x in k})
R=[o for o in out if o['tipo']=='Reel']; print('reels',len(R),sum(o['vis'] for o in R), sum(o['reten'] for o in R)/len(R))
for o in sorted(out,key=lambda o:-o['vis'])[:6]: print(o['nombre'],o['vis'],o['inter'])
