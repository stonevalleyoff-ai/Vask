"""Les Archives : une salle de lecture en labyrinthe, un puits de tiroirs, des rayonnages qui roulent, et la chambre d'où la troisième clé a disparu.
Mêmes coordonnées que la ville. Usage : G=<godot> bash outils/ville.sh archives"""
import sys,time,math,json,numpy as np;t0=time.time();sys.path.insert(0,'outils')
from ville_salle import *
import ville_plan as VP,ville_scene as VS,blocs as BL
ZONE='archives';YO=30.;O_=(-168.,YO,-40.);T=Tas();co=[];g=np.random.default_rng(31);C=VZ.Cartes(O_[0]-36,O_[2]-41,O_[0]+17,O_[2]+18,lambda x,z:np.asarray(x)*0+YO,.18);S=Salles(T,co,C,O_);L=S.L
P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]));rad=math.radians
MU,SO,PL='#5a4560','#4a3a50','#3c3048';COLS=('#7a6078','#6a5268','#8a7086');BOIS,BOI2,BOI3='#7c4c34','#64392a','#96623e';TAPIS='#2f5a50'
opts=dict(mur=MU,sol=SO,plafond=PL,cols=COLS);HB=-8.;YG=7.6;HE=4.4
LIV=['#8c3a36','#a8522c','#c99a4a','#d8c8a4','#3f6a58','#2f4f7a','#5a3a5e','#7a8a5a','#b0684a','#3a5f74']
# ------------------------------------------------------------------ les salles
VE=box(-4,9.5,4,16.4);NE=box(-15,-14,15,9.5);CA=box(-27.5,-12,-15.6,0);RO=box(-27.5,-34,-8.5,-13);CR=box(-24.4,-13,-21.6,-12);cV=(1.5,-32.6);VA=Polygon([(cV[0]+6.5*math.cos(t),cV[1]+6.5*math.sin(t)) for t in np.arange(36)*2*PI/36+PI/36]);CW=box(-8.5,-33.9,-4.6,-31.3).difference(VA.buffer(-.01));CE=box(7.6,-33.9,13.,-31.3).difference(VA.buffer(-.01));ES=box(10.,-31.3,13.,-14.);PG_=box(-15.6,-6.3,-15.,-3.7);S1=box(-33.,-9.5,-27.5,-4.);S2_=box(-34.,-25.,-27.5,-22.)
ap=lambda u0,v0,u1,v1:box(min(u0,u1)-.1,min(v0,v1)-.1,max(u0,u1)+.1,max(v0,v1)+.1)
S.piece(VE,0.,5.,g,portes=((ap(-2.2,9.5,2.2,9.5),0.,4.2),(ap(-2.,16.4,2.,16.4),0.,4.2)),**opts)
S.piece(NE,0.,14.,g,portes=((ap(-2.2,9.5,2.2,9.5),0.,4.2),(ap(-15,-6.3,-15,-3.7),YG,YG+3.4),(ap(10.2,-14,12.8,-14),0.,3.2)),plein=.35,**opts)
S.piece(PG_,YG,3.4,g,sauf=unary_union([ap(-15.6,-6.2,-15.6,-3.8),ap(-15,-6.2,-15,-3.8)]),pans=False,plein=0,**opts)
S.piece(CA,HB,22.,g,portes=((ap(-15.6,-6.3,-15.6,-3.7),YG-HB,YG-HB+3.4),(ap(-24.4,-12,-21.6,-12),0.,3.2),(ap(-27.5,-8.,-27.5,-5.4),10.6-HB,10.6-HB+2.8)),plein=0,**opts)
S.piece(CR,HB,3.2,g,sauf=unary_union([ap(-24.3,-12,-21.7,-12),ap(-24.3,-13,-21.7,-13)]),pans=False,plein=0,**opts)
S.piece(RO,HB,5.,g,portes=((ap(-24.4,-13,-21.6,-13),0.,3.2),(ap(-8.5,-33.9,-8.5,-31.3),0.,3.2),(ap(-27.5,-24.8,-27.5,-22.2),0.,2.9)),plein=0,**opts)
S.piece(CW,HB,3.2,g,sauf=unary_union([ap(-8.5,-33.8,-8.5,-31.4),box(-5.3,-33.8,-4.4,-31.4)]),pans=False,**opts)
S.piece(VA,HB,7.5,g,portes=((box(-5.4,-33.95,-4.3,-31.25),0.,3.2),(box(7.4,-33.95,8.2,-31.25),0.,3.2)),plein=.4,**opts)
S.piece(CE,HB,3.2,g,sauf=unary_union([box(7.4,-33.8,8.0,-31.4),ap(10.1,-31.3,12.9,-31.3)]),pans=False,**opts)
S.piece(ES,HB,11.4,g,portes=((ap(10.,-31.3,13.,-31.3),0.,3.2),(ap(10.2,-14,12.8,-14),8.,11.2)),plein=.35,**opts);volee(S,(11.5,-30.4),(0,1),14.2,1.48,HB,0.,22,c=('#7a6078','#6a5268'))
def bloc_plein(u0,u1,y0,y1,v0,v1,col='#6a5268',n='salle',k=PIERRE,pl=True):c=L((u0+u1)/2,(y0+y1)/2,(v0+v1)/2);FO.bloc(S.m((u0+u1)/2,(v0+v1)/2,n),c,(X1,UP,Z1),((u1-u0)/2,(y1-y0)/2,(v1-v0)/2),col,k,.05);pl and VM.cube(co,c,X1,Z1,((u1-u0)/2,(y1-y0)/2,(v1-v0)/2))
bloc_plein(10.,13.,HB,0.,-16.2,-14.)
S.piece(S1,10.6,3.4,g,portes=((ap(-27.5,-8.,-27.5,-5.4),0.,2.8),),**opts);S.piece(S2_,HB,2.9,g,portes=((ap(-27.5,-24.8,-27.5,-22.2),0.,2.9),),**opts)
# ------------------------------------------------------------------ des livres
def livres(m,R,x0,x1,y,h,r,z=.0,plein=.9):
    """une rangée de livres debout, de x0 à x1 : le dos et le dessus de chacun"""
    p,u,_,n=R;x=x0
    while x<x1-.05:
        w=min(x1-x,r.uniform(.07,.17));e=1
        if r.random()>plein:x+=r.uniform(.15,.5);continue
        c=LIV[int(r.integers(10))];nb=int(r.integers(1,5)) if r.random()<.3 else 1;hh=h*r.uniform(.62,.93);zz=z-r.uniform(0,.05)
        for _ in range(nb):
            if x+w>x1:break
            hh_=hh if nb>1 else hh;A=p+u*(x+.005)+UP*y+n*zz;B=A+u*(w-.012);VB.quad(m,A,B,B+UP*hh_,A+UP*hh_,n,c,MAT);VB.quad(m,A+UP*hh_,B+UP*hh_,B+UP*hh_-n*.2,A+UP*hh_-n*.2,UP,'#d8c8a4',MAT)
            if w>.11 and r.random()<.5:q=y+hh_*r.choice([.25,.7]);FO.plaque(m,(p+u*(x+w/2)+UP*q+n*(zz+.006),u,UP,n),0,0,w*.40,.02,OR,NU,.0)
            x+=w
def biblio(m,R,l,y0,y1,r,prof=.34,plein=.88,pas=.58,cadre=True,c=BOIS):
    """un pan de bibliothèque : des planches, deux montants, une corniche, et des livres. R : le pied du mur, au milieu"""
    p,u,_,n=R;R=(p,u,UP,n);ny=max(1,int((y1-y0-.2)/pas));pas=(y1-y0-.2)/ny;VB.quad(m,*[p+u*x+UP*y+n*.02 for x,y in((-l,y0),(l,y0),(l,y1),(-l,y1))],n,BOI2,MAT)
    for k in range(ny+1):y=y0+.06+pas*k;FO.bloc(m,p+UP*y+n*prof/2,(u,UP,n),(l,.028,prof/2),c,MAT,.0);k<ny and livres(m,R,-l+.05,l-.05,y+.03,pas-.07,r,prof-.05,plein*(1. if r.random()<.86 else .35))
    if cadre:[FO.bloc(m,p+u*s*l+UP*(y0+y1)/2+n*prof/2,(u,UP,n),(.045,(y1-y0)/2,prof/2+.02),BOI3,MAT,.01) for s in(-1,1)];FO.bloc(m,p+UP*(y1-.02)+n*(prof/2+.03),(u,UP,n),(l+.06,.07,prof/2+.05),BOI3,MAT,.02)
def epars(m,p,n,r,e=1.2):
    """des livres par terre : ouverts, à plat, en tas"""
    for k in range(n):
        a=r.uniform(0,2*PI);q=p+V(r.normal()*e*.5,0,r.normal()*e*.5);d=V(math.cos(a),0,math.sin(a));t=V(-d[2],0,d[0]);c=LIV[int(r.integers(10))]
        if r.random()<.4:
            for s in(-1,1):VB.quad(m,q+UP*.03,q+d*s*.17+UP*.09,q+d*s*.17+t*.24+UP*.09,q+t*.24+UP*.03,UP,'#e0d4b8',MAT)
        else:FO.bloc(m,q+UP*(.035+.07*(k%3 if n>5 else 0)),(d,UP,t),(.11,.03,.15),c,MAT,.008)
def feuilles(m,p,n,r,e=2.):
    for k in range(n):a=r.uniform(0,2*PI);q=p+V(r.normal()*e*.5,.012+.004*(k%4),r.normal()*e*.5);d=V(math.cos(a),0,math.sin(a));t=V(-d[2],0,d[0]);VB.quad(m,q-d*.11-t*.15,q+d*.11-t*.15,q+d*.11+t*.15+UP*r.uniform(0,.05),q-d*.11+t*.15,UP,['#e0d4b8','#d0c2a0','#efe6d2'][k%3],MAT)
# ------------------------------------------------------------------ le labyrinthe de la salle de lecture : des rayons de 4,4 m, qu'on traverse ou qu'on enjambe
import random;rl=random.Random(14);NU_,NV=8,6;GU=lambda i:-12+3*i;GV=lambda j:-11.5+3*j;vu={(4,5)};pile=[(4,5)];libres=set()
mil={(3,2),(4,2),(3,3),(4,3)}                                                                             # le milieu est vide : le globe
def mur(a,b):return tuple(sorted((a,b)))
while pile:
    c=pile[-1];V_=[(c[0]+i,c[1]+j) for i,j in((1,0),(-1,0),(0,1),(0,-1))];V_=[q for q in V_ if 0<=q[0]<NU_ and 0<=q[1]<NV and q not in vu]
    if not V_:pile.pop();continue
    q=rl.choice(V_);libres.add(mur(c,q));vu.add(q);pile.append(q)
tous=[mur((i,j),(i+1,j)) for i in range(NU_-1) for j in range(NV)]+[mur((i,j),(i,j+1)) for i in range(NU_) for j in range(NV-1)];libres|={w for w in tous if w[0] in mil and w[1] in mil};res=[w for w in tous if w not in libres];rl.shuffle(res);libres|=set(res[:9])
SEG=[]                                                                                                    # (milieu, direction)
for (i,j),(k,l) in tous:
    if ((i,j),(k,l)) in libres:continue
    SEG.append(((GU(i+1),GV(j)+1.5),(0,1)) if k>i else ((GU(i)+1.5,GV(j+1)),(1,0)))
OUV={('v',0,4),('v',NU_,1),('h',2,0),('h',5,0),('h',3,NV),('h',4,NV),('h',0,NV),('v',0,1),('v',NU_,4)}
for j in range(NV):[SEG.append(((GU(i),GV(j)+1.5),(0,1))) for i in(0,NU_) if ('v',i,j) not in OUV]
for i in range(NU_):[SEG.append(((GU(i)+1.5,GV(j)),(1,0))) for j in(0,NV) if ('h',i,j) not in OUV]
NOE={};rb=np.random.default_rng(8)
for (u,v),(du,dv) in SEG:
    d=V(du,0,dv);n=V(-dv,0,du);p=L(u,0,v);m=S.m(u,v,'rayon');FO.bloc(m,p+UP*(HE-.05),(d,UP,n),(1.5,.06,.46),BOI3,MAT,.02);VM.cube(co,p+UP*HE/2,d,n,(1.5,HE/2,.42));FO.bloc(m,p+UP*.07,(d,UP,n),(1.5,.07,.44),BOI2,MAT,.01)
    for s in(-1,1):biblio(m,(p,d*s,UP,n*s),1.10,.14,HE-.1,rb,.40,.62 if rb.random()<.3 else .92,.60,False)
    for s in(-1,1):q=(round(u+du*1.5*s,1),round(v+dv*1.5*s,1));NOE[q]=NOE.get(q,0)+1
for k,((u,v),_) in enumerate(sorted(NOE.items())):                                                        # les montants, avec leur boule d'or
    p=L(u,0,v);m=S.m(u,v,'rayon');FO.bloc(m,p+UP*(HE+.10)/2,(X1,UP,Z1),(.48,(HE+.10)/2,.48),BOIS,MAT,.05);FO.bloc(m,p+UP*(HE+.06),(X1,UP,Z1),(.54,.08,.54),BOI3,MAT,.03);VM.cube(co,p+UP*(HE+.1)/2,X1,Z1,(.5,(HE+.14)/2,.5));[FO.pave(m,(p+V(s*a,0,s*(1-a))*.48,V(s*(1-a),0,-s*a),UP,V(s*a,0,s*(1-a))),0,2.2,.26,1.7,.02,BOI2,MAT,.02) for s in(-1,1) for a in(0,1)]
# ------------------------------------------------------------------ la galerie, à 7,6 m : trois côtés, et trois brèches par où se hisser
ENC=[box(-13.4,-6.6,-12.2,-3.4),box(12.2,-2.2,13.4,1.2),box(-1.7,-12.4,1.7,-11.2)];GA=NE.difference(unary_union([box(-12.2,-11.2,12.2,9.8),*ENC]));S.dalle(GA,YG,'#5e4250',True,'galerie',True);S.dalle(GA,YG-.4,BOI2,False,'galerie',True,MAT);BRE=[(-12.2,-6.6,-12.2,-3.4),(12.2,-2.2,12.2,1.2),(-1.7,-11.2,1.7,-11.2)]
def nez(a,b,nn,m=None):
    """le bord d'un plancher, sur deux mètres"""
    a,b=np.array(a,float),np.array(b,float);l=np.hypot(*(b-a));d=(b-a)/l;D=V(d[0],0,d[1]);N=V(nn[0],0,nn[1]);c=(a+b)/2;FO.bloc(S.m(*c,'galerie'),L(c[0],YG-.2,c[1])+N*.06,(D,UP,N),(l/2+.02,.24,.10),BOI3,MAT,.03);co.append([L(a[0],YG-.45,a[1]),L(b[0],YG-.45,b[1]),L(b[0],YG,b[1]),L(a[0],YG,a[1])])
def bord(a,b,nn):
    """le nez de la galerie, et sa rambarde, sauf aux brèches"""
    a,b=np.array(a,float),np.array(b,float);l=np.hypot(*(b-a));d=(b-a)/l;t=LineString([a,b]).difference(unary_union([e.buffer(.02) for e in ENC]))
    for sg in getattr(t,'geoms',[t]):
        p0,p1=np.array(sg.coords[0]),np.array(sg.coords[-1]);ls=np.hypot(*(p1-p0));k=max(1,int(ls));nez(p0,p1,nn)
        for i in range(k):p,q=p0+(p1-p0)*i/k,p0+(p1-p0)*(i+1)/k;m=S.m(*((p+q)/2),'galerie');FO.tube(m,[L(p[0],YG+.95,p[1]),L(q[0],YG+.95,q[1])],.055,BOI3,MAT,6,False);[FO.tube(m,[L(*(p+(q-p)*t_)[:1],YG,(p+(q-p)*t_)[1]),L(*(p+(q-p)*t_)[:1],YG+.93,(p+(q-p)*t_)[1])],.03,BOIS,MAT,5) for t_ in(.0,.25,.5,.75,1.)[:4 if i<k-1 else 5]];co.append([L(p[0],YG,p[1]),L(q[0],YG,q[1]),L(q[0],YG+1.,q[1]),L(p[0],YG+1.,p[1])])
nez((-13.4,-6.6),(-13.4,-3.4),(1,0));nez((-13.4,-6.6),(-12.2,-6.6),(0,1));nez((-13.4,-3.4),(-12.2,-3.4),(0,-1));nez((13.4,-2.2),(13.4,1.2),(-1,0));nez((13.4,-2.2),(12.2,-2.2),(0,1));nez((13.4,1.2),(12.2,1.2),(0,-1));nez((-1.7,-12.4),(1.7,-12.4),(0,1));nez((-1.7,-12.4),(-1.7,-11.2),(1,0));nez((1.7,-12.4),(1.7,-11.2),(-1,0))
bord((-12.2,9.5),(-12.2,-11.2),(1,0));bord((12.2,-11.2),(12.2,9.5),(-1,0));bord((-12.2,-11.2),(12.2,-11.2),(0,1))
for u0,v0,u1,v1 in BRE:                                                                                   # un tapis arraché pend dans chaque brèche : on le voit d'en bas
    c=np.array([(u0+u1)/2,(v0+v1)/2])+np.array([np.sign(u0)*1.2 if u0==u1 else 0,0 if u0==u1 else -1.2]);d=V(0,0,1) if u0==u1 else X1;n=V(-np.sign(c[0]),0,0) if u0==u1 else Z1;m=S.m(*c,'galerie');p=L(c[0],YG,c[1])
    for k in range(6):y=YG-.34*k;a,b=p+n*(.19+.05*math.sin(k*1.3))-UP*.34*k,p+n*(.19+.05*math.sin((k+1)*1.3))-UP*.34*(k+1);VB.quad(m,a-d*.8,a+d*.8,b+d*.8,b-d*.8,n,'#a8322e' if k%2 else '#8c2a2a',MAT);[VB.quad(m,a+d*s*.72+n*.012,a+d*s*.66+n*.012,b+d*s*.66+n*.012,b+d*s*.72+n*.012,n,OR,NU) for s in(-1,1)]
    VB.quad(m,p-d*.8+UP*.02,p+d*.8+UP*.02,p+d*.8+UP*.02-n*1.2,p-d*.8+UP*.02-n*1.2,UP,'#8c2a2a',MAT)
for u,v in[(s*12.,y_) for s in(-1,1) for y_ in(-8.5,-2.5,3.5,7.6)]+[(x,-11.3) for x in(-6.,0.,6.)]:                 # les poteaux qui la portent, dans les nœuds des rayons
    p=L(u,HE,v);m=S.m(u,v,'galerie');FO.tour(m,H(p),0,0,[(.20,0),(.14,.2),(.13,2.5),(.24,2.9)],BOI3,MAT,8)
exec(open('outils/archives_jeu.py').read())
