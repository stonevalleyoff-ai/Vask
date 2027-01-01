"""La Grande Porte : l'avenue qui monte, la barricade qu'on passe par un toit, la rue aux marches, et la porte par où toute une ville est descendue dormir.
Usage : G=<godot> bash outils/ville.sh grande_porte  (après faubourgs)"""
import sys,time,math,json,numpy as np;t0=time.time();sys.path.insert(0,'outils')
from ville_rue import *
import ville_rue as VR,ville_scene as VS,blocs as BL,habillage as ha,recoins as RC,shapely
ZONE='grande_porte';P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
PO=np.array([150.,-196.]);DP=np.array([-.6,.8]);XP=np.array([.8,.6]);D3=V(DP[0],0,DP[1]);X3=V(XP[0],0,XP[1]);W=lambda x,y,z:V(PO[0]+XP[0]*x+DP[0]*z,yP+y,PO[1]+XP[1]*x+DP[1]*z);yP=sol1(*PO)
AV=np.array([(40,-30),(90,-90),(150,-160)],float);av=LineString(AV)
c_=lambda x,z:(PO[0]+XP[0]*x+DP[0]*z,PO[1]+XP[1]*x+DP[1]*z)
ANNEAU=[(54,-32),(78,-45),(97,-70),(114,-96),(129,-126),(156,-140),(170,-168),c_(33,10),c_(31,-3),c_(-31,-3),c_(-33,10),(113,-171),(121,-146),(98,-110),(60,-79),(40,-45)]
S=Quartier(ZONE,ANNEAU,lambda b:False,(18,-262,214,-18),14.,26.);T,A,C,co=S.T,S.A,S.C,S.co
C.ech=(36.,60.,30.,110.);DED={};prox=lambda b:av.distance(Point(*((b['P'][A.porte_de(b)]+b['ar'][0][A.porte_de(b)])/2)))
niveau=lambda b:abs(sol1(*((b['P'][A.porte_de(b)]+b['ar'][0][A.porte_de(b)])/2+b['ar'][3][A.porte_de(b)]*.9))-b['sol'])
def ouvrir(genre,x,z,et,es,filtre=lambda b:True):
    L=sorted([b for b in S.maisons if 'ouverte' not in b and VD.ouvrable(b,bool(es)) and A.porte_de(b)>=0 and b['p'].area<260 and niveau(b)<.32 and S.aire.contains(Point(*((b['P'][A.porte_de(b)]+b['ar'][0][A.porte_de(b)])/2+b['ar'][3][A.porte_de(b)]*1.5))) and filtre(b)],key=lambda b:d2(b['c'],(x,z)))
    for b in L[:10]:
        b['iporte']=A.porte_de(b)
        try:VD.preparer(b,et,bool(es));DED[genre]=b;return b
        except Exception:b.pop('ouverte',None)
    print('pas de maison pour',genre,len(L))
bT=ouvrir('horloger',108,-112,2,1,lambda b:prox(b)<16 and 126>av.project(Point(*b['c']))>96);ouvrir('tablee',72,-52,2,0);ouvrir('musicien',60,-66,2,0);ouvrir('bureau',150,-148,2,0)
print({k:P_(b['c']) for k,b in DED.items()})
Lv=[b for b in S.maisons if 'ouverte' not in b and b['p'].distance(bT['p'])<9. and b['p'].area>30];bG=min(Lv,key=lambda b:b['p'].distance(bT['p'])-.004*b['p'].area);eG=bG['p'].distance(bT['p']);bG['H']=bT['sol']+bT['H']+(4.5 if eG<1 else 2.4)-bG['sol'];print('écart',round(eG,1));bG['n']=max(2,round(bG['H']/3.05));bG['toit']='terrasse';bG['tour']=False;print('toit du veilleur',P_(bG['c']),round(bG['sol']+bG['H'],1))      # trop haut pour un seul saut
S.batir();S.passages(17,5,46,interdit=lambda p:d2(p,PO)<46 or av.distance(Point(*p))<7)
# ------------------------------------------------------------------ la grande porte : un anneau grand comme une colline. Elle ne s'est jamais ouverte : elle coince
VO.grande_porte(T('monument_grande_porte'),PO[0],PO[1],yP,(2.34,4.75));m=T('porte_grande');Rg=(W(0,17,0),X3,UP,D3);G=np.random.default_rng(4)
for r,w in((11.2,.22),(6.4,.22)):FO.anneau(m,Rg,0,0,r-w,r+w,.35,'#9a9cb0',PIERRE,48)
for k in range(60):
    t=(k+.5)*PI/30;u=X3*math.cos(t)+UP*math.sin(t)
    if abs(math.cos(t))*15.6>2.9 or math.sin(t)>0:FO.bloc(m,W(0,17,.17)+u*15.6,(u,-X3*math.sin(t)+UP*math.cos(t),D3),(.30,15.6*PI/60+.02,.18),'#9a9cb0',PIERRE,.0)
for k in range(12):
    t=k*PI/6+PI/12;u=X3*math.cos(t)+UP*math.sin(t);FO.tube(m,[W(0,17,.28)+u*6.6,W(0,17,.28)+u*15.4],.16,OR,NU,6);R=FO.dep(Rg,math.cos(t+PI/12)*13.4,math.sin(t+PI/12)*13.4,.1,0)
    if math.sin(t+PI/12)<-.99:continue                                                                  # là, c'est la petite porte
    FO.anneau(m,R,0,0,1.25,1.5,.25,'#7d86a4',PIERRE,18);FO.disque(m,R,0,0,1.25,'#2e3a5c',MAT,18,.05);VO_=(k+11)%12+1
    for j in range(min(6,VO_)):FO.plaque(m,FO.dep(R,(j-(min(6,VO_)-1)/2)*.28,0,.12,0),0,0,.05,.42,OR,NU,.0)
for k in range(24):t=k*PI/12;FO.bloc(m,W(0,17,.2)+(X3*math.cos(t)+UP*math.sin(t))*8.8,(X3*math.cos(t)+UP*math.sin(t),-X3*math.sin(t)+UP*math.cos(t),D3),(1.5,.5,.16),['#4c5878','#56688a'][k%2],PIERRE,.08)
FO.tour(m,Rg,0,0,[(5.8,.0),(5.8,.3),(4.9,.55),(2.2,.8),(0,.85)],'#56688a',PIERRE,30);FO.anneau(m,Rg,0,0,2.9,3.2,.95,OR,NU,30);FO.disque(m,Rg,0,0,2.2,'#22305a',MAT,26,.9);[FO.plaque(m,FO.dep(Rg,math.cos(t)*1.0,math.sin(t)*1.0,.98,t),0,0,.9,.09,'#ffd27a',LUEUR,.0) for t in(0,2*PI/3,4*PI/3)]
mur=[];a=np.linspace(0,2*PI,41)
for s in(0.,):[co.append([W(x0,y0,z),W(x1,y0,z),W(x1,y1,z),W(x0,y1,z)]) for x0,x1,y0,y1,z in((-31,-2.35,-3,40,.55),(2.35,31,-3,40,.55),(-2.35,2.35,4.7,40,.55))]
for s in(-1,1):q=W(s*25,0,0);co.append(('m',VO.rond(5.5,16,(q[0],q[2])),yP-2,42.,((1,0),(.9,1),(0,1))))
C.bati([(W(x,0,z)[0],W(x,0,z)[2]) for x,z in((-31,-3),(31,-3),(31,1),(-31,1))],yP+34)
# le portillon : la porte dont tout le monde se servait
for s in(-1,1):FO.bloc(m,W(s*3.5,2.6,.9),(X3,UP,D3),(1.1,2.9,1.0),'#6c7490',PIERRE,.10);FO.bloc(m,W(s*3.5,5.7,.9),(X3,UP,D3),(1.35,.28,1.25),'#9a9cb0',PIERRE,.05)
FO.bloc(m,W(0,5.5,.9),(X3,UP,D3),(3.0,.7,.95),'#6c7490',PIERRE,.08);VO.anneau(m,W(0,2.2,1.95),2.42,.26,'#9a9cb0',PIERRE,26,D3);VM.cube(co,W(0,5.6,.9),X3,D3,(4.6,.9,1.))
for s in(-1,1):VM.cube(co,W(s*3.5,3.,.9),X3,D3,(1.1,3.2,1.))
for s in(-1,1):FO.tour(m,H(W(s*6.2,0,2.2)),0,0,[(.7,0),(.7,.3),(.42,.5),(.36,2.2),(.6,2.5),(.72,2.9),(.5,2.95)],'#8b8ea2',PIERRE,14);FO.tour(m,H(W(s*6.2,2.9,2.2)),0,0,[(0,0),(.42,.15),(.50,.55),(.3,.95),(0,1.1)],'#ffb658',LUEUR,10);VM.cube(co,W(s*6.2,1.4,2.2),X3,D3,(.5,1.4,.5));C.lampe(*W(s*6.2,3.6,3.4),1.2,13.,True)
# derrière le portillon : l'escalier par où ils sont descendus
NT,LT,HT=18,15.,8.6;md=T('descente')
for k in range(NT):z=-.6-LT*(k+.5)/NT;y=-HT*(k+1)/NT;FO.bloc(md,W(0,y-.3,z),(X3,UP,D3),(2.3,.3,LT/NT/2+.02),['#6a5a60','#5c4e58'][k%2],PIERRE,.02);FO.plaque(md,(W(0,y+.006,z+LT/NT/2-.07),X3,-D3,UP),0,0,2.2,.03,OR,NU,.0)
co.append([W(-2.3,0,.6),W(2.3,0,.6),W(2.3,0,-.6),W(-2.3,0,-.6)]);co.append([W(-2.3,0,-.6),W(2.3,0,-.6),W(2.3,-HT,-.6-LT),W(-2.3,-HT,-.6-LT)]);FO.bloc(md,W(0,-.2,.2),(X3,UP,D3),(2.3,.2,.9),'#6a5a60',PIERRE,.02)
zf=-.6-LT-7.;co.append([W(-2.3,-HT,-.6-LT),W(2.3,-HT,-.6-LT),W(2.3,-HT,zf),W(-2.3,-HT,zf)]);VB.quad(md,W(-2.3,-HT,-.6-LT),W(2.3,-HT,-.6-LT),W(2.3,-HT,zf),W(-2.3,-HT,zf),UP,'#5c4e58',PIERRE)
for s in(-1,1):
    for z0,z1,ya,yb,ha_,hb in((.5,-.6,0,0,4.6,4.6),(-.6,-.6-LT,0,-HT,4.6,-HT+4.6),(-.6-LT,zf,-HT,-HT,-HT+4.6,-HT+4.6)):
        n_=6 if z1<-2 else 1
        for i in range(n_):
            f=lambda p,q,t:p+(q-p)*t;z_0,z_1=f(z0,z1,i/n_),f(z0,z1,(i+1)/n_);y0,y1=f(ya,yb,i/n_),f(ya,yb,(i+1)/n_);h0,h1=f(ha_,hb,i/n_),f(ha_,hb,(i+1)/n_);Q=[W(s*2.3,y0-.5,z_0),W(s*2.3,y1-.5,z_1),W(s*2.3,h1,z_1),W(s*2.3,h0,z_0)];VB.quad(md,*Q,-X3*s,'#6e5c62',PIERRE);co.append(Q);s>0 and VB.quad(md,W(-2.3,h0,z_0),W(2.3,h0,z_0),W(2.3,h1,z_1),W(-2.3,h1,z_1),-UP,'#4a3e48',PIERRE)
    for i in range(5):z=-2.5-i*3.;y=-HT*min(1,(-z-.6)/LT);R=(W(s*2.28,y+1.5,z),-D3*s,UP,-X3*s);FO.pave(md,R,0,0,.8,.62,.05,'#3c3040',MAT,.02);FO.anneau(md,R,0,.0,.30,.37,.07,OR,NU,16);FO.disque(md,R,0,0,.14,'#ffb45e',LUEUR,10,.08)
VB.quad(md,W(-2.3,-HT,zf),W(2.3,-HT,zf),W(2.3,-HT+4.6,zf),W(-2.3,-HT+4.6,zf),D3,'#5c4038',PIERRE);VO.anneau(md,W(0,-HT+2.1,zf+.2),2.0,.24,'#9a8498',PIERRE,24,D3);FO.disque(md,(W(0,-HT+2.1,zf+.06),X3,UP,D3),0,0,1.95,'#e0672a',LUEUR,24,.0);[FO.disque(md,(W(0,-HT+2.1,zf+.08+.02*i),X3,UP,D3),0,0,r_,c,LUEUR,20,.0) for i,(r_,c) in enumerate(((1.35,'#f29a45'),(.7,'#ffd08a')))];VM.cube(co,W(0,-HT+2.,zf-.3),X3,D3,(2.4,2.6,.3))
Ptun=shapely.Polygon([c_(x,z) for x,z in((-2.4,-.55),(2.4,-.55),(2.4,zf-.4),(-2.4,zf-.4))])
# ------------------------------------------------------------------ la place : un tapis de pierre, et le chantier de ceux qui n'ont pas trouvé la poignée
m=T('place')
for r0,r1,c,k in((9.8,10.1,OR,NU),(13.6,13.9,'#9a9cb0',PIERRE)):FO.tour(m,H(W(0,.012,14.)),0,0,[(r1,0),(r0,.006)],c,k,56)
for k in range(16):t=k*PI/8;u=X3*math.cos(t)+D3*math.sin(t);FO.plaque(m,(W(0,.016,14.)+u*11.8,u,np.cross(UP,u),UP),0,0,1.4,.10 if k%4 else .22,[OR,'#8f93ac'][k%2],NU if k%2==0 else PIERRE,.0)
for k in range(13):                                                                                    # le chemin usé jusqu'à la petite porte : des dalles plus claires, creusées par mille ans de pas
    FO.bloc(m,W(.25*math.sin(k*1.7),.02,3.2+k*1.55),(FO.unit(X3+D3*.06*math.sin(k)),UP,D3),(1.5-.1*(k%3),.03,.66),['#a7a9bc','#9a9cb0','#8f93ac'][k%3],PIERRE,.03)
gp=np.random.default_rng(9);BUT=['#2c3550','#c9bda0','#a8522c','#3a4560','#7a5a42'];m=T('present_chantier');co_rue,co=co,[]
def foreuse(x,z,l):
    p=W(x,0,z);ax,az=VM.axes(l);[FO.bloc(m,p+ax*s*.95+UP*.42,(ax,UP,az),(.26,.42,1.7),'#2c3038',MAT,.12) for s in(-1,1)];[FO.tour(m,(p+ax*s*1.22+az*q+UP*.42,az,UP,ax*s),0,0,[(.34,-.02),(.34,.06),(.12,.1),(0,.1)],'#5b6470',NU,12) for s in(-1,1) for q in(-1.2,0,1.2)]
    FO.bloc(m,p+UP*1.35,(ax,UP,az),(1.05,.55,1.45),'#a8522c',MAT,.10);FO.bloc(m,p+UP*2.25-az*.5,(ax,UP,az),(.8,.5,.7),'#2c3550',MAT,.08);FO.bloc(m,p+UP*2.3+az*.22,(ax,UP,az),(.6,.3,.04),'#ffd9a0',LUEUR,.02);FO.tour(m,(p+UP*1.5+az*1.4,ax,UP,az),0,0,[(.42,0),(.42,.5),(.30,.6),(.34,1.1),(.20,1.5),(.24,1.9),(.10,2.4),(0,2.7)],'#8d97a4',NU,10);FO.main_noire(m,(p+UP*1.35+ax*1.07,-az,UP,ax),0,0,.42,'#14141c');VM.cube(co,p+UP*1.2,ax,az,(1.3,1.2,1.7));VM.cube(co,p+UP*1.5+az*2.6,ax,az,(.35,.35,1.3))
    for k in range(7):q=p+az*(4.6+gp.uniform(-.5,.5))+ax*gp.uniform(-1,1);FO.bloc(m,q+UP*.1,(ax,UP,az),(.2,.12,.16),'#6c7490',PIERRE,.04)
foreuse(-9.5,7.2,math.atan2(-D3[0],-D3[2]));foreuse(11.5,11.,math.atan2(-D3[0],-D3[2])+.35)
FO.disque(m,FO.dep(Rg,-9.5,-15.2,.3,0),0,0,.55,'#14141c',MAT,12,.1);[FO.tube(m,[W(-9.5,1.5,.5),W(-9.5+math.cos(t)*1.6,1.6+math.sin(t)*1.3,.46)],.03,'#2a2e3a',MAT,4) for t in(.4,1.5,2.6,3.9,5.2)]                            # le trou : vingt centimètres, en trois semaines
for x,z,l in((-14.,13.,.4),(15.5,16.,2.1),(-17.,18.,1.)):q=W(x,0,z);VM.caisses(m,co,V(q[0],sol1(q[0],q[2]),q[2]),l,gp)
for x,z in((-6.,15.),(8.5,19.),(-13.,9.)):
    q=W(x,0,z);d=FO.unit(W(0,0,0)-q);[FO.tube(m,[q+VM.axes(a_)[0]*.45,q+UP*1.9],.03,'#5b6470',NU,5) for a_ in(0,2.1,4.2)];FO.bloc(m,q+UP*2.0,(np.cross(UP,d),UP,d),(.26,.18,.14),'#2c3550',MAT,.02);FO.disque(m,(q+UP*2.0+d*.15,np.cross(UP,d),UP,d),0,0,.13,'#fff0c8',LUEUR,12,.02);C.lampe(*(q+UP*2.1+d*1.2),1.0,11.,True)
for a_,b_ in(((-9.5,5.2),(-14.,13.)),((11.5,9.),(15.5,16.)),((-6.,15.),(-14.,13.))):FO.tube(m,[W(a_[0]+(b_[0]-a_[0])*t+.5*math.sin(t*7),.05,a_[1]+(b_[1]-a_[1])*t) for t in np.linspace(0,1,9)],.05,'#1c1e28',MAT,5)
Q=VB.triangles(co);T('present_chantier_solide').add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False);co=co_rue
# ------------------------------------------------------------------ la barricade, à côté de la maison au toit plat
sT=av.project(Point(*bT['c']));cand=[]
for ds in np.arange(-7,8,.5):
    s0=sT+ds;p=np.array(av.interpolate(s0).coords[0]);q=np.array(av.interpolate(s0+.5).coords[0]);d=(q-p)/np.hypot(*(q-p));x=np.array([-d[1],d[0]]);l=LineString([p-x*16,p+x*16]).difference(S.bloc);sg=min(getattr(l,'geoms',[l]),key=lambda g_:g_.distance(Point(*p)));e0,e1=np.array(sg.coords[0]),np.array(sg.coords[-1]);dt=min(bT['p'].distance(Point(*e0)),bT['p'].distance(Point(*e1)));cand.append((dt>.3,-ds if dt<.3 else 99,sg.length,s0,p,d,x,e0,e1))
_,_,lB,sB,pB,dB,xB,e0,e1=min(cand,key=lambda c:(c[0],c[1]));cB=(e0+e1)/2;yB=min(sol1(*e0),sol1(*e1),sol1(*cB));HBA=max(6.3,bT['sol']+bT['H']-yB+.2);HBA=min(HBA,8.2);print('barricade à',P_(cB),'large',round(lB,1),'sol',round(yB,1),'haut',round(HBA,1),'toit',round(bT['sol']+bT['H'],1));X_,D_=V(xB[0],0,xB[1]),V(dB[0],0,dB[1]);B=lambda x,y,z:V(cB[0],yB,cB[1])+X_*x+UP*y+D_*z;lB=lB/2+.35;m=T('barricade')
VM.cube(co,B(0,HBA/2-.7,0),X_,D_,(lB,HBA/2+.7,.95))
for k in range(210):
    x=gp.uniform(-lB+.3,lB-.3);y=gp.uniform(-.4,HBA-.3);s=gp.choice([-1,1]);e=gp.uniform(.35,1.05);c=B(x,y,s*gp.uniform(.5,1.15));t=gp.random();F=(FO.unit(X_+UP*gp.normal()*.25),FO.unit(UP+X_*gp.normal()*.2),D_)
    if t<.45:FO.bloc(m,c,F,(e*1.2,e*.45,.07),BUT[k%5],MAT,.02)
    elif t<.72:FO.bloc(m,c,F,(e*.6,e*.5,e*.5),BUT[(k*3)%5],MAT,.04)
    elif t<.9:FO.tube(m,[c-X_*e*1.4+UP*gp.normal()*.6,c+X_*e*1.4+UP*gp.normal()*.6],.06,'#5b6470',NU,6)
    else:FO.tour(m,(c,X_,UP,D_*s),0,0,[(.5*e,-.1),(.55*e,.0),(.5*e,.1),(.2*e,.05),(0,.08)],'#2c3038',MAT,14)
for s in(-1,1):P=[B(x,y,s*1.27) for x,y in((-1.7,4.9),(1.7,4.9),(1.6,2.2),(.4,2.0),(-1.5,2.3))];m.add(P,D_*s,'#a8522c',MAT,[(0,1,2),(0,2,3),(0,3,4)],None,None,False);FO.main_noire(m,(B(0,3.5,s*1.31),X_*-s,UP,D_*s),0,0,1.25,'#14141c')
S.C.bati([(B(x,0,z)[0],B(x,0,z)[2]) for x,z in((-lB,-.9),(lB,-.9),(lB,.9),(-lB,.9))],yB+HBA,True)
for s_,f_ in((3.5,1.),(9.,.8)):                                                                        # de l'autre côté, deux de leurs lampes
    q=np.array(av.interpolate(sB+s_).coords[0])+xB*(2.6 if s_<5 else -2.4);q=V(q[0],sol1(*q),q[1]);d_=D_;[FO.tube(m,[q+VM.axes(a_)[0]*.45,q+UP*1.9],.03,'#5b6470',NU,5) for a_ in(0,2.1,4.2)];FO.bloc(m,q+UP*2.0,(np.cross(UP,d_),UP,d_),(.26,.18,.14),'#2c3550',MAT,.02);FO.disque(m,(q+UP*2.0+d_*.15,np.cross(UP,d_),UP,d_),0,0,.13,'#fff0c8',LUEUR,12,.02);C.lampe(*(q+UP*2.1+d_*.8),f_,11.,True)
# ------------------------------------------------------------------ le toit du veilleur : il rangeait ses lanternes de rechange ici
yG=bG['sol']+bG['H'];m=T('veilleur');cV_=V(bG['c'][0],yG,bG['c'][1]);rv=np.random.default_rng(3);iG=Polygon(VB.ferme(bG['p'].buffer(-1.5)) if bG['p'].buffer(-1.5).area>4 else bG['P']);dans=lambda x,z:iG.contains(Point(cV_[0]+x,cV_[2]+z))
for f,x,z,l in((VM.lunette,-2.6,-2.2,.6),(VM.table,2.4,1.6,.3),(VM.banc,2.4,3.1,PI),(VM.jarres,-3.2,1.8,.2),(VM.coussins,-1.2,2.6,.8),(VM.caisses,3.6,-2.4,1.2)):dans(x,z) and f(m,co,cV_+V(x,0,z),l,rv)
for k in range(11):
    x,z=.2+.75*(k%4)-.6*(k//4),-1.9-.7*(k//4)
    if dans(x,z):VZ.lanterne(m,None,cV_+V(x,.55,z),None,.8+.1*(k%3))
C.lampe(*(cV_+V(.6,1.4,-2.2)),1.3,9.,True);C.lampe(*(cV_+V(1.5,1.6,2.)),.8,7.,True)
# ------------------------------------------------------------------ la rue aux marches
m=T('marches_rue');sM0,sM1=av.project(Point(122,-127)),av.length-1.
for k in range(int((sM1-sM0)/1.25)):
    s_=sM0+k*1.25;p=np.array(av.interpolate(s_).coords[0]);q=np.array(av.interpolate(min(av.length,s_+.4)).coords[0]);d=(q-p)/max(1e-6,np.hypot(*(q-p)));x=np.array([-d[1],d[0]]);l=LineString([p-x*9,p+x*9]).difference(S.bloc.buffer(.25));sg=min(getattr(l,'geoms',[l]),key=lambda g_:g_.distance(Point(*p)));e_0,e_1=np.array(sg.coords[0]),np.array(sg.coords[-1]);c=(e_0+e_1)/2;n_=max(1,int(sg.length/2.4))
    for i in range(n_):u=e_0+(e_1-e_0)*(i+.5)/n_;FO.bloc(m,V(u[0],sol1(*u)-.16,u[1]),(V(x[0],0,x[1]),UP,V(d[0],0,d[1])),(sg.length/n_/2-.02,.24,.34),['#9a9cb0','#8b8ea2','#a7a9bc'][(i+k)%3],PIERRE,.04)
# ------------------------------------------------------------------ les murs, les portes, le sol
QG=(47.,-38.5);BAR=S.fermer(5.4,[(QG[0],QG[1],13.),(PO[0],PO[1],12.)]);oG=[b for b in BAR if d2(b[0],QG)<13];print('portes :',[(P_(b[0]),round(b[3],1)) for b in oG])
region=S.aire.buffer(12.,join_style=2).difference(shapely.Polygon([c_(x,z) for x,z in((-60,-.55),(60,-.55),(60,-40),(-60,-40))]));S.paver(region,percees=unary_union([Polygon(b['I']) for b in DED.values()]))
Rb=lambda s:tuple(av.interpolate(s).coords[0]);OB=[(*W(-9.5,0,7.2)[[0,2]],4.),(*W(11.5,0,11)[[0,2]],4.)];iP=bT['iporte'];qT=bT['P'][iP]+(bT['ar'][0][iP]-bT['P'][iP])*.5+bT['ar'][3][iP]*1.3
R1=S.route([tuple(np.array(QG)+np.array([.64,-.77])*6),tuple(qT)]);R2=S.route([Rb(sB+5),tuple(W(0,0,20)[[0,2]]),tuple(W(0,0,5)[[0,2]])],obst=OB);S.libre=[(tuple(p),2.4) for r_ in(R1,R2) for p in r_[::2]]+[(tuple(cB),7.),(tuple(W(0,0,8)[[0,2]]),16.)];[S.ligne(r_) for r_ in(R1,R2)];print('routes',[round(LineString(r_).length) for r_ in(R1,R2)])
exec(open('outils/grande_porte_jeu.py').read())
