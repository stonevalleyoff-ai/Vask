"""La Gare des Seuils : une rotonde de pierre et de verre, douze portes rondes. Deux marchent encore. Au nord, l'arche donne sur la place et sur toute la ville.
Mêmes coordonnées que la ville : on y voit dehors les vrais maillages des faubourgs (à fabriquer avant). Usage : G=<godot> bash outils/ville.sh gare"""
import sys,time,math,json,re,numpy as np;t0=time.time();sys.path.insert(0,'outils')
import formes as FO,ville_plan as VP,ville_bati as VB,ville_zone as VZ,ville_scene as VS,ville_meubles as VM,ville_monuments as VO,ville_dedans as VD,blocs as BL,recoins as RC
from shapely.geometry import Polygon,Point,box
V=VB.V;UP=VB.UP;MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);PI=math.pi;ZONE='gare';X1,Z1=V(1,0,0),V(0,0,1);OR='#c89a48';FEU='#ff9c44'
xg,zg,_=VP.MONUMENTS['gare'];Y0=float(VP.hauteur(xg,zg))+.06;O_=V(xg,Y0,zg);T=VZ.Tas();co=[];cd=[];LAMPES=[];g=np.random.default_rng(12);RI=28.2
H=lambda p:(np.array(p,float),X1,-Z1,UP);dir_=lambda a:V(math.cos(a),0,math.sin(a));P3=lambda a,r,y:O_+dir_(a)*r+UP*y;ang=lambda k:k*PI/6            # k = 3 : sud ; k = 9 : nord
C1,C2,C3,C4='#5f6a8c','#a3a2b4','#475272','#363f5e'
PORTES={3:('observatoire','ob5','seuil'),4:('cite','ci12','seuil')};MORTES=[k for k in range(12) if k not in PORTES and k!=9];MURE=7;FORGES=1
# ------------------------------------------------------------------ le sol : un cadran, douze rayons d'or
m=T('sol_gare');FO.tour(m,H(O_),0,0,[(29.6,0),(0,0)],'#3f4866',PIERRE,48)
for r0,r1,c,k in((27.2,27.8,OR,NU),(20.6,21.2,'#8b8ea6',PIERRE),(20.1,20.35,OR,NU),(11.4,12.6,'#2f5a72',MAT),(11.0,11.25,OR,NU),(12.75,13.0,OR,NU),(6.0,6.5,'#8b8ea6',PIERRE)):FO.tour(m,H(O_+UP*.012),0,0,[(r1,0),(r0,.004)],c,k,56)
for k in range(12):
    a=ang(k);d=dir_(a);R=(O_+UP*.014,d,np.cross(UP,d)*-1,UP);FO.plaque(m,R,16.6,0,3.4,.10,OR,NU,.0)
    for j in range(5):q=ang(k)+(j-2)*.085;FO.disque(m,H(P3(q,24.,.014)),0,0,.16 if j!=2 else .30,[OR,'#8b8ea6'][j%2],[NU,PIERRE][j%2],10,.004)
    for s in(-1,1):FO.feuille(m,(P3(a+s*.13,9.0,.016),d,np.cross(UP,d)*-1,UP),[(-1.9,0),(0,.42*s),(1.9,0),(0,-.42*s)],['#2f5a72','#6a4f7c'][k%2],MAT,.004)
co.append(np.array([P3(a,30.,0) for a in np.linspace(0,2*PI,40,False)]))
# ------------------------------------------------------------------ les murs : entre les portes, des pilastres et des panneaux de pierre
def pan(m,a0,a1,r,y0,y1,col,k=PIERRE,vers=-1,co_=None):
    p,q=[P3(a,r,0) for a in(a0,a1)];w=(a0+a1)/2;Q=[p+UP*y0,q+UP*y0,q+UP*y1,p+UP*y1];VB.quad(m,*Q,dir_(w)*vers,col,k);co_ is not None and co_.append(Q)
def arche_mur(m,k,r,y1,cy,ray,col):
    """le pan de mur d'une porte, avec son trou rond"""
    a=ang(k);d=-dir_(a);x=np.cross(UP,d);c=P3(a,r*math.cos(PI/12),0);L=r*math.sin(PI/12);n=22;T_=np.linspace(0,2*PI,n+1);bord=lambda t:(lambda u,v:(lambda s:(u*s,v*s))(min(L/max(abs(u),1e-6),(y1-cy if v>0 else cy)/max(abs(v),1e-6))))(math.cos(t),math.sin(t))
    for i in range(n):
        p,q=[(math.cos(t)*ray,math.sin(t)*ray) for t in(T_[i],T_[i+1])];u,v=bord(T_[i]),bord(T_[i+1]);W=lambda s:c+x*s[0]+UP*(cy+s[1]);VB.quad(m,W(p),W(q),W(v),W(u),d,col,PIERRE)
        if abs(u[0]-v[0])>.01 and abs(u[1]-v[1])>.01:e=(u[0] if abs(abs(u[0])-L)<.01 else v[0],u[1] if abs(abs(u[0])-L)>.01 else v[1]);m.add([W(u),W(v),W(e)],d,col,PIERRE,[(0,1,2)],None,None,False)
    return c,x,d
m=T('murs_gare');HM=9.6
for k in range(12):
    a=ang(k);nord=k==9;cy,ray=(3.2,3.1) if not nord else (3.6,3.9);c,x,d=arche_mur(m,k,RI,HM,cy,ray,'#5a6586')
    for i in range(20):                                                               # l'épaisseur du trou
        t0_,t1_=i*2*PI/20,(i+1)*2*PI/20;p,q=[c+x*math.cos(t)*ray+UP*(cy+math.sin(t)*ray) for t in(t0_,t1_)];VB.quad(m,p,q,q-d*1.6,p-d*1.6,(c+UP*cy)-(p+q)/2,'#454f70',PIERRE)
    VO.anneau(m,c+UP*cy+d*.12,ray+.22,.30,C2,PIERRE,26,d);VO.anneau(m,c+UP*cy+d*.30,ray+.62,.09,OR,NU,30,d)
    for j in range(9):t=.35+j*(PI-.7)/8;q=c+UP*cy+d*.16+(x*math.cos(t)+UP*math.sin(t))*(ray+.95);q[1]-Y0<HM-.6 and FO.disque(m,(q,x,UP,d),0,0,.13,'#8b8ea6',PIERRE,9,.03)
    if not nord:                                                                     # le numéro de la porte, en points d'or, et sa lampe
        R=(c+UP*(cy+ray+1.55),x,UP,d);FO.pave(m,R,0,0,1.25,.36,.10,'#3a4466',PIERRE,.03);n=(k-9)%12;[FO.disque(m,R,-.95+j*.17,0,.055,OR,NU,8,.105) for j in range(n)]
        on=k in PORTES;FO.tour(m,(c+UP*(cy+ray+2.2)+d*.14,x,UP,d),0,0,[(.20,0),(.22,.10),(.12,.22),(0,.24)],'#ffb84a' if on else '#7a2f2a',LUEUR if on else MAT,12)
        if k in MORTES:                                                             # des portes éteintes : l'iris est fermé pour de bon
            for j in range(12):t=j*PI/6;u=x*math.cos(t)+UP*math.sin(t);v=np.cross(d,u);z=-.55-.02*(j%3);m.add([c+UP*cy+d*z,c+UP*cy+d*z+u*ray,c+UP*cy+d*z+(u*math.cos(.56)+v*math.sin(.56))*ray],d,['#4a5478','#414a6a'][j%2],MAT,[(0,1,2)],None,None,False);FO.tube(m,[c+UP*cy+d*(z+.03),c+UP*cy+d*(z+.03)+u*ray],.03,'#6a7296',NU,3,False)
            FO.tour(m,(c+UP*cy-d*.55,x,UP,d),0,0,[(.42,0),(.36,.16),(0,.2)],OR,NU,14)
    for s in(-1,1):                                                                 # collision : le mur de part et d'autre, le linteau
        w0,w1=ray*.93,RI*math.sin(PI/12)+.05;co.append([c+x*s*w0,c+x*s*w1,c+x*s*w1+UP*HM,c+x*s*w0+UP*HM])
        q=c+x*s*w0;nord and co.append([q,q-d*3.,q-d*3.+UP*HM,q+UP*HM])
    co.append([c-x*3.4+UP*(cy+ray*.95),c+x*3.4+UP*(cy+ray*.95),c+x*3.4+UP*HM,c-x*3.4+UP*HM])
    k in MORTES and co.append([c-x*3.4-d*.5,c+x*3.4-d*.5,c+x*3.4-d*.5+UP*8,c-x*3.4-d*.5+UP*8])
    b=a+PI/12;p=P3(b,RI-.35,0);d2=-dir_(b);x2=np.cross(UP,d2)                          # les pilastres, et leur lanterne
    FO.bloc(m,p+UP*HM/2,(x2,UP,d2),(.62,HM/2,.42),'#6b7596',PIERRE,.10);FO.bloc(m,p+UP*.5,(x2,UP,d2),(.80,.5,.56),C3,PIERRE,.08);FO.bloc(m,p+UP*(HM-.25),(x2,UP,d2),(.95,.30,.70),C2,PIERRE,.08);VM.cube(co,p+UP*2.5,x2,d2,(.7,2.5,.5))
    for y in(1.6,3.2,4.0):FO.pave(m,(p+d2*.42,x2,UP,d2),0,y,.42,.10,.05,OR if y==3.2 else C2,NU if y==3.2 else PIERRE,.02)
    VZ.lanterne(m,None,p+d2*1.05+UP*3.75,d2[[0,2]],1.25)
# ------------------------------------------------------------------ la galerie du haut, ses deux escaliers, ses fenêtres rondes
m=T('galerie_gare');YG=6.9;R0,R1_=23.6,RI-.1
A1,A2=PI/2+.62,PI/2-.62                                                            # l'arrivée des deux escaliers, de part et d'autre de la porte sud
def arc(m,r0,r1,y,ep,a0,a1,n,col,k=PIERRE,co_=None,bord=True):
    for i in range(n):
        a,e=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n;w=(a+e)/2;q=[P3(a,r0,y),P3(a,r1,y),P3(e,r1,y),P3(e,r0,y)];VB.quad(m,*q,UP,col,k);VB.quad(m,*[p-UP*ep for p in q],-UP,FO.ton(col,.7),k);bord and VB.quad(m,P3(a,r0,y-ep),P3(e,r0,y-ep),P3(e,r0,y),P3(a,r0,y),-dir_(w),C2,k)
        if co_ is not None:co_+=[q,[p-UP*ep for p in q],[P3(a,r0,y-ep),P3(e,r0,y-ep),P3(e,r0,y),P3(a,r0,y)]]
arc(m,R0,R1_,YG,.5,0,2*PI,48,'#59648a',PIERRE,co)
rampe_ouverte=lambda a:any(abs((a-q+PI)%(2*PI)-PI)<.085 for q in(A1,A2))
for i in range(72):
    a,e=i*2*PI/72,(i+1)*2*PI/72;w=(a+e)/2
    if rampe_ouverte(w):continue
    FO.tube(m,[P3(a,R0+.12,YG+.95),P3(e,R0+.12,YG+.95)],.075,C2,PIERRE,5,False);FO.tour(m,H(P3(w,R0+.12,YG)),0,0,[(.09,0),(.13,.3),(.06,.62),(.10,.92)],C2,PIERRE,6);co.append([P3(a,R0+.12,YG),P3(e,R0+.12,YG),P3(e,R0+.12,YG+1.),P3(a,R0+.12,YG+1.)])
for k in range(24):a=ang(k/2)+PI/24;q=P3(a,R0+.9,YG-.5);FO.tube(m,[q-UP*1.3+dir_(a)*3.2,q-UP*.55+dir_(a)*1.6,q],[.16,.2,.26],C3,PIERRE,6)
for b_,s in((A1,1),(A2,-1)):                                                        # un escalier qui suit la courbe du mur, de la galerie jusqu'au sol
    n=28;L=.92;ra,rb=R0-1.9,R0+.02
    for j in range(n):
        a,e=b_-s*(-.075)+s*L*j/n,b_-s*(-.075)+s*L*(j+1)/n;y=YG*(1-(j+.0)/n);y1=YG*(1-(j+1)/n);w=(a+e)/2;q=[P3(a,ra,y),P3(a,rb,y),P3(e,rb,y),P3(e,ra,y)];VB.quad(m,*q,UP,['#7d86a4','#717a98'][j%2],PIERRE);VB.quad(m,P3(e,ra,y1),P3(e,rb,y1),P3(e,rb,y),P3(e,ra,y),V(-math.sin(e),0,math.cos(e))*s,C2,PIERRE)
        for r,v in((ra,-1),(rb,1)):VB.quad(m,P3(a,r,max(0,y-1.2)),P3(e,r,max(0,y-1.2)),P3(e,r,y),P3(a,r,y),dir_(w)*v,C1,PIERRE)
        VB.quad(m,*[p*(1,0,1)+UP*(Y0+max(0,y-1.2)) for p in q],-UP,C4,PIERRE);co.append([P3(a,ra,y),P3(a,rb,y),P3(e,rb,y1),P3(e,ra,y1)])
        co+=[[P3(a,r,max(0,y-1.2)),P3(e,r,max(0,y1-1.2)),P3(e,r,y1+(.95 if r==ra else 0)),P3(a,r,y+(.95 if r==ra else 0))] for r in(ra,rb)];co.append([P3(a,ra,max(0,y-1.2)),P3(a,rb,max(0,y-1.2)),P3(e,rb,max(0,y1-1.2)),P3(e,ra,max(0,y1-1.2))])
        FO.tube(m,[P3(a,ra+.06,y+.95),P3(e,ra+.06,y1+.95)],.06,OR,NU,5,False);j%2==0 and FO.tube(m,[P3(a,ra+.06,y),P3(a,ra+.06,y+.95)],.03,'#46507a',NU,4,False)
    q=[P3(b_-s*.075*0+t*s,r,YG) for r,t in((ra,-.075),(rb,-.075),(rb,.08),(ra,.08))];VB.quad(m,*q,UP,'#7d86a4',PIERRE);VB.quad(m,*[p-UP*.5 for p in q],-UP,C4,PIERRE);co.append(q);FO.tube(m,[P3(b_-s*.075,ra+.06,YG+.95),P3(b_+s*.08,ra+.06,YG+.95)],.06,OR,NU,5,False);e=b_-s*.075;FO.tube(m,[P3(e,ra+.06,YG+.95),P3(e,rb,YG+.95)],.06,OR,NU,5,False);co+=[[P3(e,ra,YG),P3(e,rb,YG),P3(e,rb,YG+1),P3(e,ra,YG+1)],[P3(b_-s*.075,ra,YG),P3(b_+s*.08,ra,YG),P3(b_+s*.08,ra,YG+1),P3(b_-s*.075,ra,YG+1)]]
# ------------------------------------------------------------------ la coupole : des côtes, des cerces, et le ciel entre les deux
m=T('coupole_gare');PR=[(RI+.2,HM),(26.6,13.4),(22.9,19.2),(16.8,23.8),(9.8,26.4),(5.4,27.)];rp=lambda t:(lambda i,f:(PR[i][0]*(1-f)+PR[i+1][0]*f,PR[i][1]*(1-f)+PR[i+1][1]*f))(min(int(t),4),min(t,4.9999)-min(int(t),4))
for k in range(12):
    b=ang(k)+PI/12;FO.tube(m,[P3(b,r-.3,y) for r,y in PR],[.62,.58,.52,.45,.40,.36],'#6b7596',PIERRE,7);FO.tube(m,[P3(b,r-.95,y-.1) for r,y in PR],.09,OR,NU,5)
    for u in(-.13,0,.13):FO.tube(m,[P3(ang(k)+u,r-.05,y) for r,y in PR],.10 if u else .16,'#4c5678',NU,4,False)
for t in(0.,.5,1.,1.5,2.,2.5,3.,3.5,4.,5.):r,y=rp(t);FO.tube(m,[P3(a,r-.08,y) for a in np.linspace(0,2*PI,49)],.34 if t in(0.,5.) else .20 if t==int(t) else .10,C2 if t in(0.,5.) else '#5a6586',PIERRE if t in(0.,5.) else NU,6 if t in(0.,5.) else 4,False)
VITR=['#2f5a72','#6a4f7c','#3a6a5e','#7a5a3a']                                      # quelques vitres de couleur sont restées
for k in range(12):
    for j in range(9):
        for i,(u0,u1) in enumerate(((-.255,-.13),(-.13,0),(0,.13),(.13,.255))):
            if g.random()<.20 or j==0:
                (r0,y0),(r1,y1)=rp(j*.5),rp(j*.5+.5);Q=[P3(ang(k)+u0,r0-.05,y0),P3(ang(k)+u1,r0-.05,y0),P3(ang(k)+u1,r1-.05,y1),P3(ang(k)+u0,r1-.05,y1)];c=VITR[int(g.integers(4))] if j else '#3a4466';VB.quad(m,*Q,-dir_(ang(k))-UP*.6,c,MAT)
co+=[[P3(a,PR[i][0],PR[i][1]),P3(e,PR[i][0],PR[i][1]),P3(e,PR[i+1][0],PR[i+1][1]),P3(a,PR[i+1][0],PR[i+1][1])] for i in range(5) for a,e in [(j*PI/9,(j+1)*PI/9) for j in range(18)]]
for k in range(8):                                                                  # la lanterne : huit piliers, un petit dôme peint, une veilleuse
    q=P3(k*PI/4+.2,5.1,27.17);FO.tour(m,H(q),0,0,[(.26,0),(.26,.2),(.15,.3),(.13,4.2),(.26,4.6)],C2,PIERRE,7);a,e=k*PI/4+.2,(k+1)*PI/4+.2;FO.tube(m,[P3(a,5.1,28.1),P3(e,5.1,28.1)],.05,OR,NU,5,False);co.append([P3(a,5.1,27.1),P3(e,5.1,27.1),P3(e,5.1,28.2),P3(a,5.1,28.2)])
FO.anneau(m,H(O_+UP*31.6),0,0,4.7,5.6,.5,C2,PIERRE,24)
for i in range(16):
    for (r0,y0),(r1,y1) in(((4.9,31.8),(4.4,34.)),((4.4,34.),(2.9,36.)),((2.9,36.),(0.05,37.))):a,e=i*PI/8,(i+1)*PI/8;VB.quad(m,P3(a,r0,y0),P3(e,r0,y0),P3(e,r1,y1),P3(a,r1,y1),-dir_((a+e)/2)-UP*.7,['#2f5a72','#3b4a78'][i%2],MAT)
VZ.lanterne(m,None,O_+UP*30.2+V(-2.6,0,-2.),None,1.4);FO.tube(m,[O_+UP*30.8+V(-2.6,0,-2.),O_+UP*36.+V(-2.,0,-1.6)],.03,'#46507a',NU,4,False);VM.banc(m,co,P3(2.5,4.2,27.17),0.,g)
# ------------------------------------------------------------------ au milieu : le planisphère, la grande horloge suspendue
m=T('milieu_gare');FO.tour(m,H(O_),0,0,[(4.6,0),(4.6,.30),(4.3,.36),(3.6,.36),(3.5,.72),(3.3,.78),(2.5,.80),(2.4,1.15),(0,1.2)],'#6b7596',PIERRE,32);[FO.tour(m,H(O_),0,0,[(r+.06,y),(r,y+.05)],OR,NU,32) for r,y in((4.3,.36),(3.3,.78),(2.35,1.17))]
co.append(('m',VO.rond(4.45,20,(xg,zg)),Y0,.36,((1,0),(1,.98),(0,1))));co.append(('m',VO.rond(3.45,18,(xg,zg)),Y0+.3,.5,((1,0),(1,.98),(0,1))));co.append(('m',VO.rond(2.45,14,(xg,zg)),Y0+.7,.5,((1,0),(1,.98),(0,1))))
c=O_+UP*3.6;FO.tour(m,H(c),0,0,[(0,-1.35),(.55,-1.2),(1.05,-.8),(1.32,-.25),(1.32,.25),(1.05,.8),(.55,1.2),(0,1.35)],'#3f7f8c',MAT,20)                       # Oumara, dans ses cercles
for a,e in((.4,.0),(1.3,.6),(2.2,-.5),(3.3,.3),(4.3,-.2),(5.3,.5)):
    n=FO.unit(dir_(a)*math.cos(e)+UP*math.sin(e));u=FO.unit(np.cross(n,UP));v=np.cross(u,n);R=(c+n*1.27,u,v,n);FO.tache(m,R,0,0,.52,['#b89a5a','#7a8f5a','#a8704a'][int(a*3)%3],g,MAT,9,.05)
for r,t,q in((1.75,.41,.05),(2.1,-.3,.045),(2.45,1.1,.04)):n=FO.unit(UP+X1*t);u=FO.unit(np.cross(n,Z1));v=np.cross(n,u);FO.tube(m,[c+(u*math.cos(a)+v*math.sin(a))*r for a in np.linspace(0,2*PI,37)],q,OR,NU,5,False);p=c+(u*math.cos(t*5)+v*math.sin(t*5))*r;FO.tour(m,H(p),0,0,[(0,-.16),(.13,-.08),(.16,0),(.13,.08),(0,.16)],'#cfd6e2',MAT,8)
FO.tube(m,[O_+UP*1.1,c-UP*1.3],[.26,.10],OR,NU,8);[FO.tube(m,[O_+UP*1.15+dir_(k*2.09)*1.5,O_+UP*2.0+dir_(k*2.09)*1.75,c+dir_(k*2.09)*1.75],.05,OR,NU,5) for k in range(3)]
c=O_+UP*14.2;FO.tube(m,[c+UP*2.,O_+UP*27.5],.12,'#46507a',NU,6);FO.bloc(m,c,(X1,UP,Z1),(1.75,1.75,1.75),'#4a5478',PIERRE,.35);FO.tour(m,H(c+UP*1.7),0,0,[(1.6,0),(1.1,.5),(.3,.9),(0,1.6)],OR,NU,8);FO.tour(m,H(c-UP*1.7),0,0,[(0,-1.2),(.3,-.7),(1.1,-.3),(1.6,0)],OR,NU,8)
for i in range(4):
    d=dir_(i*PI/2);x=np.cross(UP,d);R=(c+d*1.76,x,UP,d);FO.disque(m,R,0,0,1.42,'#ffce88',LUEUR,28,.03);FO.anneau(m,R,0,0,1.40,1.62,.12,OR,NU,28);[FO.plaque(m,FO.dep(R,math.cos(q*PI/6)*1.2,math.sin(q*PI/6)*1.2,.05,q*PI/6),0,0,.13,.04,'#2f2848',MAT,.0) for q in range(12)]
    for a,l,w in((1.99,.70,.08),(1.02,1.12,.05)):FO.plat(m,FO.dep(R,0,0,.07,a),[(-.2,-w),(l*.75,-w*1.4),(l,0),(l*.75,w*1.4),(-.2,w)],'#2f2848',MAT,.0)
for k in range(8):                                                                  # une couronne de lampes, plus bas que l'horloge
    a=k*PI/4+.2;p=P3(a,8.4,10.6);VZ.lanterne(m,None,p,None,1.7);FO.tube(m,[p+UP*.7,P3(a,8.4,11.5)],.03,'#46507a',NU,4,False);FO.tube(m,[P3(a,8.4,11.5),P3(a+PI/4,8.4,11.5)],.09,OR,NU,6,False);k%2 or FO.tube(m,[P3(a,8.4,11.5),c+UP*2.6],.03,'#46507a',NU,4,False)
# ------------------------------------------------------------------ tout ce qu'on a laissé : la montagne de bagages, et la file d'attente
def malle(m,p,l,e,c,k=0,co_=None):
    x,z=VM.axes(l);FO.bloc(m,p+UP*.30*e,(x,UP,z),(.52*e,.30*e,.34*e),c,MAT,.05);FO.bloc(m,p+UP*.44*e,(x,UP,z),(.54*e,.025,.36*e),FO.ton(c,.6),MAT,.0);[FO.bloc(m,p+UP*.30*e+x*s*.30*e,(x,UP,z),(.05*e,.315*e,.355*e),'#4d372f',MAT,.01) for s in(-1,1)];FO.bloc(m,p+UP*.42*e+z*.36*e,(x,UP,z),(.07*e,.06*e,.02),OR,NU,.0);co_ is not None and VM.cube(co_,p+UP*.30*e,x,z,(.52*e,.30*e,.34*e))
def sac(m,p,e,c):FO.tour(m,H(p),0,0,[(0,0),(.30*e,.02),(.38*e,.20*e),(.30*e,.44*e),(.12*e,.54*e),(.17*e,.64*e),(0,.60*e)],c,MAT,9);FO.anneau(m,H(p+UP*.50*e),0,0,.10*e,.16*e,.06*e,'#8a8478',MAT,8)
def chaise(m,p,l,e=1.):x,z=VM.axes(l);FO.bloc(m,p+UP*.44*e,(x,UP,z),(.22*e,.03,.22*e),'#8a6448',MAT,.01);FO.bloc(m,p+UP*.75*e-z*.20*e,(x,UP,z),(.22*e,.30*e,.025),'#8a6448',MAT,.01);[FO.tube(m,[p+x*a*.18*e+z*b*.18*e,p+x*a*.19*e+z*b*.19*e+UP*.44*e],.025,'#6e4d3c',MAT,4,False) for a in(-1,1) for b in(-1,1)]
m=T('bagages');TON=['#7a4a3a','#4a5a7a','#6a4a6a','#8a6a3a','#3f6a62','#8a4a4a'];BA=ang(MURE)                       # le tas, devant la septième porte
cB=P3(BA,20.6,0);ha_=[]
for i in range(74):
    r=2.9*math.sqrt(g.random());a=g.uniform(0,6.28);h=max(0.,2.55*(1-(r/3.0)**1.6));y=h*g.uniform(.55,1.);p=cB+dir_(a)*r+UP*(y if r<2.5 else 0);t=i%7
    if t<4:malle(m,p,g.uniform(0,6.28),g.uniform(.75,1.25),TON[int(g.integers(6))])
    elif t<6:sac(m,p,g.uniform(.8,1.3),TON[int(g.integers(6))])
    else:chaise(m,p+UP*.2,g.uniform(0,6.28))
co.append(('m',VO.rond(3.1,12,(cB[0],cB[2])),Y0,2.9,((1,0),(.86,.30),(.58,.66),(.30,.90),(0,.96))))
q=cB+UP*2.85;FO.tour(m,H(q),0,0,[(0,0),(.22,.02),(.26,.12),(.2,.24),(0,.28)],'#8a4a4a',MAT,9);[FO.tube(m,[q+UP*.2+V(s*.1,0,0),q+UP*.42+V(s*.17,0,.04),q+UP*.5+V(s*.13,0,.08)],[.05,.045,.03],'#8a4a4a',MAT,5) for s in(-1,1)];FO.tour(m,H(q+UP*.26),0,0,[(0,0),(.12,.03),(.15,.12),(.1,.22),(0,.25)],'#a05a55',MAT,9);[FO.tour(m,H(q+UP*.44+V(s*.10,0,0)),0,0,[(0,-.02),(.05,.02),(0,.08)],'#a05a55',MAT,6) for s in(-1,1)]           # tout en haut, une peluche
for i in range(26):                                                                 # et ceux qui attendaient encore, en file
    s=i/25;a=BA+.10*math.sin(s*9)+.05;r=17.0-s*9.5;p=P3(a,r,0);malle(m,p,g.uniform(0,6.28),g.uniform(.7,1.05),TON[i%6],0,co) if i%3 else sac(m,p,1.1,TON[i%6])
for s in(-1,1):
    P=[P3(BA+s*(.075+.045*(20-r)/12)+.10*math.sin((17-r)/9.5*9)*.0,r,0) for r in(17.4,15.,12.6,10.2)]
    for p in P:FO.tour(m,H(p),0,0,[(.20,0),(.18,.05),(.035,.10),(.03,.92),(.07,.96),(0,1.04)],OR,NU,8)
    for p,q in zip(P[:-1],P[1:]):FO.tube(m,FO.pend(p+UP*.92,q+UP*.92,.24,6),.028,'#8a3f4c',MAT,5,False)
m=T('meubles_gare')
for k in(0,2,5,6,10,11,8):                                                             # les bancs, ronds, autour des piliers et dans les travées
    a=ang(k);d=-dir_(a);x=np.cross(UP,d);l=math.atan2(d[0],d[2])
    for s in(-1,1):
        p=P3(a+s*.17,17.6,0);VM.banc(m,co,p,l,g);VM.banc(m,co,p+dir_(a)*.55,l+PI,g)
        g.random()<.7 and malle(m,p+x*1.35,g.uniform(0,6.28),g.uniform(.7,1.),TON[int(g.integers(6))],0,co)
    VM.arbre(m,co,P3(a,17.8,0),l,g)
def guichet(m,p,l):
    x,z=VM.axes(l);FO.bloc(m,p+UP*.55,(x,UP,z),(1.7,.55,.42),'#5a4034',MAT,.05);FO.bloc(m,p+UP*1.13+z*.08,(x,UP,z),(1.8,.05,.58),'#8a6448',MAT,.02);[FO.bloc(m,p+UP*1.9+x*s*1.6,(x,UP,z),(.08,.78,.36),'#5a4034',MAT,.02) for s in(-1,0,1)];FO.bloc(m,p+UP*2.75,(x,UP,z),(1.9,.16,.60),'#5a4034',MAT,.05);FO.tour(m,(p+UP*2.9,x,UP,z),0,0,[(.55,-.45),(.55,.45),(.42,.5),(0,.5)],'#46436c',MAT,18);FO.disque(m,(p+UP*2.95+z*.5,x,UP,z),0,.12,.32,'#ffce88',LUEUR,16,.02)
    for s in(-.8,.8):[FO.tube(m,[p+UP*1.2+x*(s+.12*j)+z*.02,p+UP*2.55+x*(s+.12*j)+z*.02],.014,OR,NU,4,False) for j in range(-4,5)];VM.jarre(m,p+UP*1.17+x*(s+.45)+z*.35,.35,'#4a6c84')
    for j in range(5):FO.bloc(m,p+UP*(1.20+.02*j)+x*(-.2+.02*j)+z*.3,(x,UP,z),(.14,.008,.10),'#c9bda8',MAT,.0)
    VM.cube(co,p+UP*1.45,x,z,(1.75,1.45,.45))
for k in(1.5,4.5):a=ang(k);d=-dir_(a);guichet(m,P3(a,19.4,0),math.atan2(d[0],d[2]))
for k in(10.5,):                                                                    # le tableau des départs : tout s'est arrêté sur la même ligne
    a=ang(k);d=-dir_(a);x=np.cross(UP,d);R=(P3(a,R0-.15,YG-1.55),x,UP,d);FO.pave(m,R,0,0,2.6,1.15,.22,'#2a2f4a',MAT,.05);[FO.pave(m,R,0,s*1.2,2.75,.10,.32,OR,NU,.03) for s in(-1,1)]
    for i in range(6):
        for j in range(11):FO.plaque(m,R,-2.25+j*.45,.82-i*.33,.19,.13,'#39426a',MAT,.0,.23);g.random()<.8 and (FO.anneau(m,R,-2.25+j*.45,.82-i*.33,.045,.07,.006,'#e6d6b2',MAT,8,.235) if (i*j)%3 else FO.plaque(m,R,-2.25+j*.45,.82-i*.33,.10,.016,'#e6d6b2',MAT,.0,.236))
        FO.disque(m,R,2.42,.82-i*.33,.06,'#ff9c44' if i==0 else '#7a2f2a',LUEUR if i==0 else MAT,8,.235)
    for s in(-1,1):FO.tube(m,[FO.pt(R,s*2.2,1.2,.1),FO.pt(R,s*2.2,1.7,.1)],.05,OR,NU,5)
def bagagiste(m,p,l):VM.charrette(m,co,p,l,g);[malle(m,p+UP*(.78+.0*j)+VM.axes(l)[0]*(-.5+.5*j),l+.2*j,.62,TON[j]) for j in range(3)]
for a,r in((ang(.55),14.8),(ang(8.3),15.4),(ang(5.4),13.6)):bagagiste(m,P3(a,r,0),a*1.7)
for k in range(12):                                                                 # en haut : des bancs, des plantes, des longues-vues, un bureau
    if k in(3,):continue
    a=ang(k)+.10;p=P3(a,26.9,YG);l=math.atan2(-math.cos(a),-math.sin(a));[VM.banc,VM.arbre,VM.table,VM.jarres][k%4](m,co,p,l,g);k%3==1 and VM.lunette(m,co,P3(a+.13,24.6,YG),l+PI,g)
# ------------------------------------------------------------------ le bureau du chef de gare : une cabine de bois sur la galerie, à l'ouest
aB=ang(6.5);dB=-dir_(aB);xB=np.cross(UP,dB);cab=P3(aB,26.0,YG);m=T('bureau')
FO.bloc(m,cab+UP*1.35-dB*1.55,(xB,UP,dB),(1.9,1.35,.06),'#5a4034',MAT,.02)
for s in(-1,1):FO.bloc(m,cab+UP*1.35+xB*s*1.9,(xB,UP,dB),(.06,1.35,1.6),'#5a4034',MAT,.02);VM.cube(co,cab+UP*1.35+xB*s*1.9,xB,dB,(.08,1.35,1.6));FO.bloc(m,cab+UP*1.35+xB*s*1.35+dB*1.55,(xB,UP,dB),(.55,1.35,.06),'#5a4034',MAT,.02);VM.cube(co,cab+UP*1.35+xB*s*1.35+dB*1.55,xB,dB,(.55,1.35,.08))
FO.bloc(m,cab+UP*2.75,(xB,UP,dB),(2.1,.08,1.8),'#46436c',MAT,.03);VM.cube(co,cab+UP*2.75,xB,dB,(2.1,.08,1.8));FO.bloc(m,cab+UP*2.5+dB*1.6,(xB,UP,dB),(.85,.18,.05),OR,NU,.02)
VM.table(m,co,cab-dB*.6-xB*.7,0,g);FO.tour(m,H(cab+UP*2.35),0,0,[(0,-.18),(.13,-.08),(.16,.02),(0,.2)],FEU,LUEUR,10)
for j in range(12):q=cab-dB*1.44+xB*(-1.5+.27*j)+UP*(1.3+.36*(j%3));FO.bloc(m,q,(xB,UP,dB),(.10,.14,.02),['#c9bda8','#e6d6b2'][j%2],MAT,.0)
# ------------------------------------------------------------------ un anneau d'or sous la coupole, et tout là-haut, la lanterne
FO.tour(T('coupole_gare'),H(O_+UP*27.15),0,0,[(5.2,0),(3.0,.02)],'#4c5678',PIERRE,20);disq=[];[co.append([P3(a,3.0,27.17),P3(a,5.6,27.17),P3(e,5.6,27.17),P3(e,3.0,27.17)]) for a,e in [(j*PI/8,(j+1)*PI/8) for j in range(16)]]
# ------------------------------------------------------------------ les cartes : les lampes, et la lune qui tombe par les verrières
C=VZ.Cartes(-33,zg-33,33,zg+33,lambda x,z:np.asarray(x)*0+Y0,.125)
for k in range(12):b=ang(k)+PI/12;p=P3(b,RI-1.45,3.75);C.lampe(*p,1.35,11.5,True);p=P3(b,RI-1.8,YG+2.6);C.lampe(*p,.25,6.,True)
for k in range(8):C.lampe(*P3(k*PI/4+.2,8.4,10.6),.6,14.,True)
C.lampe(*(O_+UP*13.),.35,12.,True);C.lampe(*(O_+UP*30.),.30,7.,True);C.lampe(*(cab+UP*2.2),.7,6.,True)
for k in PORTES:C.lampe(*P3(ang(k),RI-1.5,3.2),.5,7.,True)
r=np.hypot(C.X-xg,C.Z-zg);l=VZ.LUNE;pan_=np.full(C.X.shape,64.)
for t in np.arange(0.,48.,.12):                                                       # un rayon vers la lune : par quel endroit de la coupole sort-il ?
    x,y,z=C.X-xg+l[0]*t,l[1]*t,C.Z-zg+l[2]*t;q=np.hypot(x,z);yd=np.interp(q,[p[0] for p in PR[::-1]],[p[1] for p in PR[::-1]],left=99,right=-1);sort=(y>=yd)&(pan_==64.)
    if not sort.any():continue
    a=np.arctan2(z,x);u=(a+PI/12)%(PI/6)-PI/12;s_=np.interp(q,[p[0] for p in PR[::-1]],[5.,4.,3.,2.,1.,0.]);cer=np.abs(s_*2-np.round(s_*2))<.055;cote=np.minimum(np.minimum(np.abs(u),np.abs(np.abs(u)-.13)),np.abs(np.abs(u)-PI/12)*.55)*q<.13;ok=sort&(yd>HM+.2)&(q>5.6)&~cer&~cote;pan_[sort]=63.;pan_[ok]=-8.
C.finir(f'scenes/region/{ZONE}');from PIL import Image;from scipy.ndimage import gaussian_filter;Image.fromarray((np.clip((gaussian_filter(np.where(pan_<0,-8.,20.),1.0)+8)/64,0,1)*255+.5).astype('u1'),'L').save('/tmp/ombre.png');print('taches de lune :',round(float((pan_<0).mean()),3))
# ------------------------------------------------------------------ le jeu
coll=[VB.triangles(co)];m=T('solide');Q=np.concatenate(coll);Q=Q[np.isfinite(Q).all(1)];m.add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
O=BL.O;tr=BL.tr;P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
def noeud(gr,n,p,script,plus='',genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{gr}"]\ntransform = {tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def repere(n,p,l):O.append(f'[node name="{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p),l)}\nmetadata/lacet = {l:.3f}\n')
BL.groupe('Seuils')
for k,(z_,code,entree) in PORTES.items():
    a=ang(k);d=-dir_(a);p=P3(a,RI*math.cos(PI/12)+.35,3.2);noeud('Seuils','Seuil'+z_.capitalize(),p,'grand_seuil',f'vers = "{z_}"\ncode = "{code}"\nentree = "{entree}"','Node3D',math.atan2(d[0],d[2]));q=P3(a,22.4,.1);repere('Arrivee_'+z_,q,vers(q,O_ if k!=3 else V(0,0,0)))
noeud('Seuils','VersLaPlace',P3(ang(9),RI+1.4,2.4),'passage','taille = Vector3(7, 5.4, 1.6)\nvers = "faubourgs"\ncode = "fb1"\nentree = "gare"');q=P3(ang(9),23.4,.1);repere('Arrivee_faubourgs',q,PI)
DEPART=P_(P3(ang(3),22.4,.1));noeud('.','AnneauDor',O_+UP*22.6,'anneau','');noeud('.','AnneauDor2',O_+UP*12.4+V(6.2,0,4.4),'anneau','');noeud('.','AnneauDor3',O_+UP*32.6+V(.9,0,0),'anneau','')
BL.groupe('Indices');BL.panneau('Indices',*P_(P3(ang(9),24.,1.)),'Derrière l\'arche, une ville. Entière. Les lanternes brûlent, et il n\'y a aucun bruit.',4.5);BL.panneau('Indices',*P_(P3(BA,16.4,1.)),'Des malles, des sacs, des chaises. Ils ont fait la queue ici, puis ils ont tout laissé.',5.);BL.panneau('Indices',*P_(P3(ang(FORGES),23.,1.)),'Cette porte est froide, mais sa lampe a encore un filament. Quelqu\'un pourrait la réveiller, de l\'autre côté.',4.)
O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=-12.
BL.salle('gas1','Le bureau du chef de gare',(cab[0]-2.2,cab[0]+2.2),(cab[1]-.6,cab[1]+2.6),(cab[2]-2.2,cab[2]+2.2),P_(cab+UP*.1),0.,FD,secret=True);BL.salle('gas2','La lanterne de la coupole',(xg-5.4,xg+5.4),(Y0+26.4,Y0+32.),(zg-5.4,zg+5.4),P_(O_+V(4.,27.3,0)),0.,FD,secret=True)
BL.salle('ga1','La Gare des Seuils',(-34,34),(-4,40),(zg-34,zg+34),DEPART,0.,FD,'Sors par l\'arche du nord : la ville commence là')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n,p,q in(('Arrivee',P3(ang(3),22.,0),O_),('Arche',P3(ang(9),22.,0),V(0,0,300)),('Galerie',P3(ang(6),25.6,YG),O_),('Galerie2',P3(ang(0),25.6,YG),O_),('Lanterne',O_+V(4.1,27.17,0),O_)):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(p+UP*.1))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = 9.0\n')
O.append('[node name="Pirates" type="Node3D" parent="."]\n[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('CarnetChef',*P_(cab-dB*.2+xB*.6+UP*.05),7,'Le registre du chef de gare, dernière page : « Les portes s\'éteignent une par une. J\'ai fait annoncer un retard. Puis un autre. Ce soir, je dirai qu\'il n\'y a plus de départ, et que tout le monde descend par la Grande Porte. Un sac par personne. »')
BL.objet('EclatPeluche',*P_(cB+dir_(BA+PI)*3.6+UP*.05),6,'Éclat de mémoire oumé, tombé d\'une malle. Tout en haut du tas, une peluche regarde la porte.')
BL.objet('MotGare',*P_(O_+V(4.1,27.25,.6)),4,'Un mot oumé, écrit à la craie sous la lanterne : « retour ». Celui qui l\'a écrit avait le vertige : la main tremble.')
S_=''.join(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(*P_(p))}\nlight_color = Color(1, 0.76, 0.46, 1)\nlight_energy = {f}\nomni_range = {q}\nomni_attenuation = 1.1\nlight_cull_mask = 4294967293\n\n' for i,(p,f,q) in enumerate(((P3(ang(3),17.,4.5),.9,16.),(P3(ang(9),17.,4.5),.8,16.),(O_+UP*30.,.7,8.),(O_+UP*8.,.8,16.),(cab+UP*2.,.8,6.))))
D=T.ecrire(ZONE+'_ville')
# dehors : la vraie ville, prise aux faubourgs
s=open('scenes/region/faubourgs.tscn').read();DEH={};PO={}
for q in re.finditer(r'\[node name="([^"]+)" type="MeshInstance3D" parent="Ville"\]',s):
    n=q[1];p=n.split('_')[0]
    if p in('mi','mil','loin','monument','sol','tour','plaine','rosaces','rue','mat') and n!='monument_gare' or p in('pres','presl') and False:DEH[n]=f'res://scenes/region/faubourgs/{n}.res'
g0=re.search(r'shader_parameter/cadre = (Vector4\([^)]*\))',s)[1]
# on ne garde des faubourgs que ce qu'on voit par l'arche : devant, dans un cône
B=json.load(open('/tmp/faubourgs_ville.json'));b_=open('/tmp/faubourgs_ville.bin','rb').read()
def vu(n):
    e=B[n];v=np.frombuffer(b_[e['v']:e['v']+e['n']*12],'f4').reshape(-1,3);d=v-np.array([xg,2.,zg+20.]);k=(d[:,2]<-46)&(np.abs(d[:,0])<np.abs(d[:,2])*.42);return k.any()
HAUT={n for n in DEH if not vu(n) and n.split('_')[0] in('mi','loin','monument','sol','tour','plaine','rosaces')};DEH={n:q for n,q in DEH.items() if vu(n) or n in HAUT};print('dehors :',len(DEH),'maillages',sum(B[n]['nf'] for n in DEH),'triangles')
MAT_=f'''[sub_resource type="ShaderMaterial" id="mgare"]
shader = ExtResource("sville")
shader_parameter/grain = ExtResource("grain")
shader_parameter/lumiere = ExtResource("lumiere_g")
shader_parameter/ombre = ExtResource("ombre_g")
shader_parameter/cadre = {C.cadre()}
shader_parameter/interieur = 1.0
shader_parameter/lune = Vector3({l[0]:.4f}, {l[1]:.4f}, {l[2]:.4f})

'''
GX='[ext_resource type="Texture2D" path="res://scenes/region/gare/lumiere.res" id="lumiere_g"]\n[ext_resource type="Texture2D" path="res://scenes/region/gare/ombre.res" id="ombre_g"]\n'
noms=[n for n in D]+list(DEH)
VS.ecrire(ZONE,'Gare',DEPART,noms,g0,dict(grand_seuil='grand_seuil',anneau='anneau',solide='solide'),'\nvent = -40.0\nmines_attente = 9999.0\nniveau_eau = -90.0\nravin = false',S_,PO,solides=('solide',),mats={n:'mgare' for n in D},groupes={n:'vue_haute' for n in HAUT},ailleurs=DEH,globals_x=GX,matieres=MAT_,cartes='faubourgs',habits=False);print(round(time.time()-t0,1),'s')
json.dump(dict(O=P_(O_),CAB=P_(cab),PORTE=P_(cab+dB*2.05),ESC=[[P_(P3(b_+s*(.92),R0-.95,.1)),P_(P3(b_+s*.46,R0-.95,YG/2)),P_(P3(b_,R0-.95,YG)),P_(P3(b_,R0+1.5,YG))] for b_,s in((A1,1),(A2,-1))]),open('/tmp/gare_reperes.json','w'))
