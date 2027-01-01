"""Le Conservatoire des voix : un foyer, un couloir rond, quatre cabines où l'on apprend un mot, la grande salle et ses tuyaux, la chambre des voix.
Mêmes coordonnées que la ville. Usage : G=<godot> bash outils/ville.sh conservatoire"""
import sys,time,math,json,numpy as np;t0=time.time();sys.path.insert(0,'outils')
from ville_salle import *
import ville_plan as VP,ville_scene as VS,blocs as BL,habillage as ha
ZONE='conservatoire';YO=float(VP.hauteur(122.,72.))+.05;O_=(122.,YO,72.);T=Tas();co=[];g=np.random.default_rng(8);C=VZ.Cartes(O_[0]-27,O_[2]-33,O_[0]+27,O_[2]+31,lambda x,z:np.asarray(x)*0+YO,.16);S=Salles(T,co,C,O_);L=S.L
P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]));rad=math.radians
pol=lambda r,a,y=0.:L(r*math.cos(rad(a)),y,r*math.sin(rad(a)));dr=lambda a:V(math.cos(rad(a)),0,math.sin(rad(a)))
C1,C2,C3,C4='#5f6a8c','#a3a2b4','#475272','#363f5e';FEU='#ffb658';RG,BL_,VE,CL='#74343e','#3a5588','#3a7262','#d6c8a8'
AIR=[(22.5,-.8),(67.5,-.8),(157.5,-.8)];RH=14.;HC=3.9;HM=9.5;CAB=[30.,150.,210.,330.]
# ------------------------------------------------------------------ le rez-de-chaussée : foyer, couloir rond, cabines, chambre des voix
cab=[tourne(19.6,-2.4,24.4,2.4,a) for a in CAB];G=unary_union([anneau((0,0),15.2,18.6)]+cab+[tourne(18.4,-.9,19.7,.9,a) for a in CAB]+[tourne(13.95,-1.35,15.35,1.35,a) for a in(0,90,180)]+[box(-7,18,7,27.5),tourne(18.3,-1.3,20.2,1.3,270),box(-6.5,-30.,6.5,-20.1)]).buffer(.005,join_style=2)
S.piece(G,0.,HC,g,sauf=Point(0,0).buffer(14.06),sol='#3f4766',plein=.5)
SO_=Polygon([(-2.6,-12.6),(2.6,-12.6),(2.6,-8.),(.65,-8.),(-.65,-8.),(-2.6,-8.)]);CO_=box(-.65,-8.,.65,-6.3)           # la loge du souffleur, sous la tribune
S.piece(SO_,-3.2,2.7,g,sauf=box(-.64,-8.1,.64,-7.9),sol='#4a4058');S.piece(CO_,-3.2,1.15,g,sauf=unary_union([box(-.64,-8.1,.64,-7.9),box(-.64,-6.4,.64,-6.2)]),plein=0,pans=False);q=[L(-.65,-3.2+1.15,-8.),L(.65,-3.2+1.15,-8.),L(.65,-.5,-8.),L(-.65,-.5,-8.)];VB.quad(S.m(0,-8),*q,-Z1,PS,PIERRE);co.append(q)
EC=tourne(13.95,-.9,15.3,.9,150);ER=tourne(15.3,-2.1,20.,2.1,150);er=list(ER.exterior.coords)[:-1]                       # la chambre d'écho, au niveau du balcon
ec=unary_union([EC.buffer(.002),ER]).buffer(.003,join_style=2);S.piece(ec,5.,3.,g,sauf=Point(0,0).buffer(14.06),sol='#3f4766',cols=('#8f93ac','#7d84a0'))
# ------------------------------------------------------------------ la grande salle : les gradins, la tribune, les murs, la coupole
m=T('salle');R_=[14.,11.6,9.8,8.,6.2];HY=[0.,-.8,-1.6,-2.4,-3.2];NG=44;A0,A1=300.,600.                                   # les gradins vont de 300 à 600 degrés ; le reste est la tribune
def anneau_sol(r0,r1,y,a0,a1,col,n,m=m,haut=True,co_=co,k=PIERRE):
    a=np.linspace(a0,a1,n+1)
    for i in range(n):p=[pol(r0,a[i],y),pol(r1,a[i],y),pol(r1,a[i+1],y),pol(r0,a[i+1],y)];VB.quad(m,*p,UP if haut else -UP,col,k);co_ is not None and co_.append(p)
def paroi(r,y0,y1,a0,a1,col,n,s=-1,m=m,co_=co,k=PIERRE):
    a=np.linspace(a0,a1,n+1)
    for i in range(n):p=[pol(r,a[i],y0),pol(r,a[i+1],y0),pol(r,a[i+1],y1),pol(r,a[i],y1)];VB.quad(m,*p,dr((a[i]+a[i+1])/2)*s,col,k);co_ is not None and co_.append(p)
for i in range(4):
    anneau_sol(R_[i+1],R_[i],HY[i],A0,A1,['#4a5372','#434c6a'][i%2],NG);paroi(R_[i+1],HY[i+1],HY[i],A0,A1,'#56618a',NG);a=np.linspace(A0,A1,NG+1);FO.tube(m,[pol(R_[i+1]+.05,t,HY[i]+.03) for t in a],.06,OR,NU,5,False)
anneau_sol(0.,6.2,HY[4],0,360,'#5c463e',48);anneau_sol(6.2,6.62,HY[4],240,300,'#5c463e',8)
for k in range(24):a=k*15;FO.plaque(m,(pol(3.3,a,HY[4]+.004),dr(a),np.cross(UP,dr(a)),UP),0,0,2.7,.02,'#4d372f',MAT,.0)
for r0,r1,c,k in((2.2,2.34,OR,NU),(1.5,1.56,OR,NU),(5.7,5.85,OR,NU)):FO.tour(m,H(L(0,HY[4]+.01,0)),0,0,[(r1,0),(r0,.005)],c,k,40)
for k in range(8):FO.plaque(m,(pol(1.85,k*45,HY[4]+.012),dr(k*45),np.cross(UP,dr(k*45)),UP),0,0,.18,.07,['#58c8bc',OR][k%2],MAT,.0)
YT=1.2                                                                                                # la tribune du Maître
anneau_sol(6.6,14.,YT,240,300,'#4e3c38',10);a=np.linspace(240,300,13)
for i in range(12):
    w=(a[i]+a[i+1])/2;o=abs(w-270)<5.;h0=HY[4]+(1.15 if o else 0);p=[pol(6.6,a[i],h0),pol(6.6,a[i+1],h0),pol(6.6,a[i+1],YT),pol(6.6,a[i],YT)];VB.quad(m,*p,-dr(w),'#5c463e',PIERRE);co.append(p)
    if not o:FO.pave(m,(pol(6.58,w,-1.),np.cross(UP,-dr(w)),UP,-dr(w)),0,0,.48,1.7,.06,'#664e46',MAT,.05)
for s,t in((240,1),(300,-1)):
    for i in range(4):p=[pol(R_[i+1] if i<3 else 6.6,s,HY[i]-.0),pol(R_[i],s,HY[i]),pol(R_[i],s,YT),pol(R_[i+1] if i<3 else 6.6,s,YT)];VB.quad(m,*p,V(math.sin(rad(s)),0,-math.cos(rad(s)))*t,'#5c463e',PIERRE);co.append(p)
FO.tube(m,[pol(6.66,t,YT+.03) for t in a],.07,OR,NU,5,False)
R=(pol(6.58,270,HY[4]),X1,UP,Z1);[FO.pave(m,R,x,.58,.09,.62,.14,C2,PIERRE,.03) for x in(-.72,.72)];FO.pave(m,R,0,1.24,.85,.10,.18,C2,PIERRE,.03)   # le trou du souffleur
for s in(244.5,295.5):FO.bloc(m,pol(12.9,s,.3),(dr(s),UP,np.cross(UP,dr(s))),(.9,.3,.55),'#5c463e',MAT,.04);VM.cube(co,pol(12.9,s,.3),dr(s),np.cross(UP,dr(s)),(.9,.3,.55))
for a in(45,90,135,0,180):                                                                            # les allées : elles descendent vers la scène
    d=dr(a);x=np.cross(UP,d);n=16
    for k in range(n):r=11.6-(k+.5)*5.4/n;y=-3.2*(k+1)/n;FO.bloc(m,pol(r,a,y-.05+.1),(d,UP,x),(5.4/n/2+.01,.10,.85),['#7d86a4','#717a98'][k%2],PIERRE,.01)
    p=[pol(11.6,a)-x*.85,pol(11.6,a)+x*.85,pol(6.1,a,-3.2)+x*.85,pol(6.1,a,-3.2)-x*.85];co.append([q+UP*.06 for q in p])
    for s in(-1,1):FO.tube(m,[pol(11.6,a,.15)+x*s*.92,pol(6.2,a,-3.05)+x*s*.92],.07,C2,PIERRE,5)
for i in range(4):                                                                                    # les bancs et leurs coussins
    r=R_[i]-.62;n=int(r*2*PI*300/360/1.15)
    for k in range(n):
        a=A0+(k+.5)*300/n
        if min(abs((a-q+180)%360-180) for q in(0,45,90,135,180))<math.degrees(1.25/r)+(.0 if i else 6.) or abs((a-270+180)%360-180)<34 or i==1 and any(abs((a-q[0]+180)%360-180)<7.5 for q in AIR):continue
        d=dr(a);x=np.cross(UP,d);p=pol(r,a,HY[i]);FO.bloc(m,p+UP*.22,(x,UP,d),(.50,.22,.24),'#5c463e',MAT,.03);FO.bloc(m,p+UP*.50,(x,UP,d),(.44,.06,.22),[RG,BL_][(i+k//3)%2],MAT,.05);FO.bloc(m,p+d*.24+UP*.55,(x,UP,d),(.50,.34,.04),'#5a4034',MAT,.02);VM.cube(co,p+UP*.28,x,d,(.5,.28,.28))
        if (k*7+i*5)%11==0:FO.bloc(m,p+UP*.58-d*.02,(FO.unit(x+d*.3),UP,FO.unit(d-x*.3)),(.12,.03,.09),[CL,VE,'#c08a3a'][k%3],MAT,.0)     # un programme oublié
OUV=[(0.,5.6,0.,3.4),(90.,5.6,0.,3.4),(180.,5.6,0.,3.4),(150.,3.8,5.,7.4)];n=48
def mur_salle(y0,y1,col):
    for i in range(n):
        a,e=i*360/n,(i+1)*360/n;w=(a+e)/2;t=[o for o in OUV if abs((w-o[0]+180)%360-180)<o[1]];hs=[(y0,y1)]
        for o in t:hs=[q for h0,h1 in hs for q in((h0,min(h1,o[2])),(max(h0,o[3]),h1)) if q[1]-q[0]>.02]
        for h0,h1 in hs:p=[pol(RH,a,h0),pol(RH,e,h0),pol(RH,e,h1),pol(RH,a,h1)];VB.quad(m,*p,-dr(w),col,PIERRE);co.append(p)
mur_salle(0.,5.,C3);mur_salle(5.,HM,C1)
for i in range(24):                                                                                   # des pilastres, des arcs, des panneaux de bois qui arrêtent les échos
    a=(i+.5)*15
    if 236<a<304:continue
    d=dr(a);x=np.cross(UP,d);R=(pol(RH,a),-x,UP,-d);FO.pave(m,R,0,HM/2,.17,HM/2,.20,C2,PIERRE,.03);FO.tour(m,(FO.pt(R,0,HM-.5,.2),-x,UP,-d),0,0,[(.26,0),(.2,.1),(0,.14)],OR,NU,10)
for i in range(24):
    a=i*15
    if 236<a<304:continue
    R=(pol(RH,a),-np.cross(UP,dr(a)),UP,-dr(a));FO.anneau(m,R,0,7.5,1.02,1.20,.16,C2,PIERRE,20);lum=i%3==0;FO.disque(m,R,0,7.5,1.02,'#c98a3e' if lum else '#243058',LUEUR if lum else MAT,20,.03);FO.anneau(m,R,0,7.5,.42,.48,.05,OR,NU,16,.04);[FO.plaque(m,FO.dep(R,math.cos(t)*.72,7.5+math.sin(t)*.72,.04,t),0,0,.25,.025,OR,NU,.0) for t in np.arange(6)*PI/3]
    if min(abs((a-q+180)%360-180) for q in(0,90,180))>8:
        for j in range(3):FO.pave(m,R,0,1.0+j*1.35,1.35,.55,.10+.05*(j%2),['#664e46','#5c463e'][(i+j)%2],MAT,.08);FO.plaque(m,FO.dep(R,0,1.0+j*1.35,.17),0,0,1.0,.03,OR,NU,.0)
for y,e in((.25,.10),(HM-.15,.26)):FO.tube(m,[pol(RH-e*.6,t,y) for t in np.linspace(300,600,61)],e,C2,PIERRE,6,False)
pd=[(14.,HM),(13.5,12.4),(11.8,15.2),(9.,17.6),(5.6,19.2),(2.3,19.9)]
for i in range(24):
    a,e=i*15,(i+1)*15;w=(a+e)/2
    for j in range(5):
        (r0,y0),(r1,y1)=pd[j],pd[j+1];VB.quad(m,pol(r0,a,y0),pol(r0,e,y0),pol(r1,e,y1),pol(r1,a,y1),-dr(w)*(y1-y0)-UP*(r0-r1),['#2c3f6a','#27365c'][(i+j)%2],MAT)
        if (i*5+j*3)%7<2 and j<4:q=(pol(r0,w,y0)+pol(r1,w,y1))/2;nn=FO.unit(-dr(w)*(y1-y0)-UP*(r0-r1));x=FO.unit(np.cross(UP,nn));FO.plat(m,(q,x,np.cross(nn,x),nn),[(math.cos(t)*(.32 if k%2 else .12),math.sin(t)*(.32 if k%2 else .12)) for k,t in enumerate(np.arange(8)*PI/4)],'#e8c070',LUEUR,.06)
    if i%2==0:FO.tube(m,[pol(r-.08,a,y-.04) for r,y in pd],[.20,.18,.16,.13,.10,.08],OR if i%4==0 else C2,NU if i%4==0 else PIERRE,5,False)
FO.tour(m,H(L(0,19.75,0)),0,0,[(2.5,0),(2.5,.3),(2.1,.3),(2.1,0)],C2,PIERRE,24);co.append(np.array([pol(13.,t,13.) for t in range(0,360,20)]))
# ------------------------------------------------------------------ les grands tuyaux
TUY=[]
for k in range(19):
    a=228+k*84/18;e=abs(k-9)/9;h=7.+7.5*(1-e)**1.2+(.9 if k%2 else 0);r=.42+.20*(1-e);p=pol(13.1-.25*(k%2),a,YT if 240<a<300 else 0.);TUY.append((p,h,r));y=p+UP*.9
    FO.tour(m,H(p),0,0,[(r*.45,0),(r*.45,.1),(r*.95,.95),(r,1.1),(r,1.5),(r*.72,1.62),(r*.72,1.98),(r,2.1),(r,h-.5),(r*1.14,h-.35),(r*1.14,h),(r*.95,h),(r*.9,h-.8)],['#b98c48','#c9a05a','#a8803f'][k%3],NU,12);d=-dr(a);FO.disque(m,(p+UP*1.8+d*r*.72,np.cross(UP,d),UP,d),0,0,r*.5,'#1c1a2c',MAT,12,.02);[FO.anneau(m,H(p+UP*q),0,0,r,r+.06,.10,'#e0b868',NU,14) for q in(2.5,h*.6)];VM.cube(co,p+UP*h/2,X1,Z1,(r*.9,h/2,r*.9))
for s in(-1,1):FO.tube(m,[pol(13.6,270+s*q,YT+6.+3.*math.cos(rad(q*2.))) for q in range(0,46,5)],.14,OR,NU,6)
for a in(232,308):FO.tour(m,H(pol(12.6,a)),0,0,[(.7,0),(.7,.3),(.5,.5),(.45,3.8),(.75,4.2),(.75,4.6)],C2,PIERRE,12);VZ.lanterne(m,None,pol(12.6,a,5.2),None,1.2)
m2=T('console');p=pol(10.4,270,YT);FO.bloc(m2,p+UP*.5,(X1,UP,Z1),(1.5,.5,.5),'#5c463e',MAT,.05);VM.cube(co,p+UP*.5,X1,Z1,(1.5,.5,.5))      # la console : trois claviers
for j in range(3):
    q=p+UP*(1.02+.13*j)+Z1*(.38-.28*j);FO.bloc(m2,q,(X1,UP,Z1),(1.35,.05,.13),'#5a4034',MAT,.01)
    for i in range(22):FO.bloc(m2,q+X1*(-1.26+.12*i)+UP*.06+Z1*.01,(X1,UP,Z1),(.05,.02,.11),CL if i%7 not in(1,4) else '#2a2438',MAT,.0)
for s in(-1,1):FO.bloc(m2,p+X1*s*1.6+UP*.9,(X1,UP,Z1),(.12,.9,.55),'#664e46',MAT,.05);[FO.tour(m2,(p+X1*s*1.47+UP*(1.1+.16*i)+Z1*.3,Z1,UP,-X1*s),0,0,[(.03,0),(.03,.06),(.05,.07),(0,.10)],CL,MAT,8) for i in range(4)]
# ------------------------------------------------------------------ le balcon
m=T('balcon');YB=5.;BA0,BA1=-28.,208.;anneau_sol(11.7,14.,YB,BA0,BA1,'#4a5372',32,m);anneau_sol(11.7,14.,YB-.45,BA0,BA1,C4,32,m,False);paroi(11.7,YB-.45,YB,BA0,BA1,C2,32,-1,m)
for a in(BA0,BA1):p=[pol(11.7,a,YB-.45),pol(14,a,YB-.45),pol(14,a,YB),pol(11.7,a,YB)];VB.quad(m,*p,V(math.sin(rad(a)),0,-math.cos(rad(a)))*(1 if a<0 else -1),C2,PIERRE);co.append(p)
                                                                    # les trois grilles de la soufflerie, sous les trous du garde-corps
for k in range(44):
    a,e=BA0+(BA1-BA0)*k/44,BA0+(BA1-BA0)*(k+1)/44;w=(a+e)/2
    if any(abs(w-q[0])<7.5 for q in AIR):continue
    p,q=pol(11.82,a,YB),pol(11.82,e,YB);FO.tube(m,[p+UP*.9,q+UP*.9],.07,OR,NU,5,False);FO.tour(m,H(p),0,0,[(.08,0),(.11,.3),(.05,.65),(.09,.88)],C2,PIERRE,6);co.append([p,q,q+UP*.95,p+UP*.95])
for k in range(12):a=-20+k*220/11;d=dr(a);FO.tube(m,[pol(13.95,a,3.2),pol(13.1,a,3.7),pol(12.,a,YB-.45)],[.16,.13,.10],C2,PIERRE,6)
for a,y in AIR:
    p=pol(10.7,a,y);FO.anneau(m,H(p),0,0,.82,1.02,.06,OR,NU,24);FO.disque(m,H(p),0,0,.82,'#1a2038',MAT,24,.015);[FO.bloc(m,p+UP*.03+dr(a)*(-.7+.2*i),(np.cross(UP,dr(a)),UP,dr(a)),(math.sqrt(max(.01,.82**2-(-.7+.2*i)**2)),.02,.03),'#8a7348',NU,.0) for i in range(8)]
exec(open('outils/conservatoire_jeu.py').read())
