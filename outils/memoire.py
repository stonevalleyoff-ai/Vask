"""Le temple de la Mémoire : une rotonde percée d'un puits, des salles enterrées dont il manque des morceaux, et tout en bas, la Doyenne.
Mêmes coordonnées que la ville. Usage : G=<godot> bash outils/ville.sh memoire"""
import sys,time,math,json,numpy as np;t0=time.time();sys.path.insert(0,'outils')
from ville_salle import *
import ville_plan as VP,ville_scene as VS,blocs as BL
ZONE='memoire';YO=30.05;O_=(236.,YO,18.);T=Tas();co=[];g=np.random.default_rng(21);C=VZ.Cartes(O_[0]-25,O_[2]-33,O_[0]+30,O_[2]+22,lambda x,z:np.asarray(x)*0+YO,.16);C2=VZ.Cartes(O_[0]-17,O_[2]-17,O_[0]+17,O_[2]+17,lambda x,z:np.asarray(x)*0+YO-20,.12);S=Salles(T,co,C,O_);S2=Salles(T,co,C2,O_);L=S.L
P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]));rad=math.radians
pol=lambda r,a,y=0.,c=(0,0):L(c[0]+r*math.cos(rad(a)),y,c[1]+r*math.sin(rad(a)));dr=lambda a:V(math.cos(rad(a)),0,math.sin(rad(a)))
C1,C2_,C3,C4='#5f6a8c','#a3a2b4','#475272','#363f5e';RG,BL_,VE,CL='#74343e','#3a5588','#3a7262','#d6c8a8';TUR='#63d6c8';FT='#7fe0d4'
COLS=('#6f8296','#5f7288','#8a97a6');MU='#4c6078';SO='#3b4c62';PL='#3a4a62';HB=-6.;HA=-20.
opts=dict(mur=MU,sol=SO,plafond=PL,cols=COLS)
# ------------------------------------------------------------------ en haut : le narthex et la rotonde
NA=box(-4,9.9,4,19.6);RO=anneau((0,0),4.6,10.5,48);CW=box(-18.,-1.7,-9.8,1.7);CE=box(9.8,-1.7,26.,1.7)
pN=(box(-2.2,9.,2.2,11.),0.,4.2);pW=(box(-11,-1.3,-9.5,1.3),0.,3.4);pE=(box(9.5,-1.3,11,1.3),0.,3.4)
S.piece(RO,0.,8.,g,sauf=Point(0,0).buffer(5.),portes=(pN,pW,pE),haut=False,plein=.5,**opts)
S.piece(NA.difference(Point(0,0).buffer(10.49)),0.,5.,g,sauf=box(-3.9,9.,3.9,10.6),portes=(),**opts)
S.piece(CW.difference(Point(0,0).buffer(10.49)),0.,4.,g,sauf=box(-11,-1.69,-9.4,1.69),portes=((box(-17.9,-2,-14.5,-1.6),0.,4.),(box(-18.1,-1.2,-17.9,1.2),0.,2.9)),plein=.5,**opts)
S.piece(CE.difference(Point(0,0).buffer(10.49)),0.,4.,g,sauf=box(9.4,-1.69,11,1.69),portes=((box(19.6,-2,25.9,-1.6),0.,4.),),plein=.5,**opts)
for a0,a1,h in((90-11.5,90+11.5,4.2),(180-7.6,180+7.6,3.4),(-7.6,7.6,3.4)):                              # les seuils, entre la rotonde et ses couloirs
    pass
# ------------------------------------------------------------------ à l'ouest : on descend, jusqu'à la salle où dort la Mémoire
ST=box(-18,-12.5,-14.4,-1.7);S.piece(ST,HB,10.,g,portes=((box(-17.95,-1.75,-14.45,-1.6),6.,10.),(box(-17.6,-12.6,-14.8,-12.4),0.,3.6)),**opts);volee(S,(-16.2,-1.7),(0,-1.),9.6,1.78,0.,HB,20,c=('#6f8296','#5f7288'))
CR=box(-17.6,-18.4,-14.8,-12.5);cR=(-16.2,-23.5);RR=6.2;R_=Polygon([(cR[0]+RR*math.cos(t),cR[1]+RR*math.sin(t)) for t in np.arange(32)*2*PI/32+PI/32])
S.piece(CR.difference(R_.buffer(-.01)),HB,3.6,g,sauf=unary_union([box(-17.55,-12.6,-14.85,-12.4),box(-17.55,-18.5,-14.85,-17.0)]),**opts)
S.piece(R_,HB,7.,g,portes=((box(-17.6,-18.6,-14.8,-16.8),0.,3.6),(box(-10.9,-24.8,-9.8,-22.2),0.,3.4)),**opts)
RE_=box(-10.6,-24.8,-7.5,-22.2).difference(R_.buffer(-.01));PB=box(-7.5,-30,9,-17.)
S.piece(RE_,HB,3.4,g,sauf=unary_union([box(-11,-24.7,-9.9,-22.3),box(-7.6,-24.7,-7.4,-22.3)]),pans=False,**opts)
# ------------------------------------------------------------------ le pont des heures : une fosse, et plus de pont
GF=box(-5.5,-30,6.5,-17.);HF=-13.
S.piece(PB,HF,15.,g,portes=((box(-1.9,-30.1,.1,-29.9),0.,2.5),(box(-7.6,-24.8,-7.4,-22.2),7.,10.4),(box(8.9,-24.8,9.1,-22.2),7.,10.4)),**opts)
def bloc_plein(u0,u1,y0,y1,v0,v1,col='#56688a',n='salle',k=PIERRE):c=L((u0+u1)/2,(y0+y1)/2,(v0+v1)/2);FO.bloc(S.m((u0+u1)/2,(v0+v1)/2,n),c,(X1,UP,Z1),((u1-u0)/2,(y1-y0)/2,(v1-v0)/2),col,k,.05);VM.cube(co,c,X1,Z1,((u1-u0)/2,(y1-y0)/2,(v1-v0)/2))
bloc_plein(-7.5,-5.5,HF,HB,-30,-17);bloc_plein(6.5,9,HF,HB,-30,-17)
for u in(-5.5,6.5):FO.bloc(S.m(u,-23),L(u,HB+.0,-23.5),(X1,UP,Z1),(.18,.10,6.5),OR,NU,.02)
for k in range(6):u=-4.9+.0*k;y=HF+(k+1)*1.02;bloc_plein(-5.5,-4.0,HF,y,-30+k*1.5,-28.5+k*1.5,['#5f7288','#56688a'][k%2])         # de quoi remonter : des blocs en escalier, contre le quai de l'ouest
# ------------------------------------------------------------------ la salle des absents : des dalles au-dessus du vide
SA=box(9,-30.,24.6,-17.);NCOL,NRAN,PAS=5,5,2.4;HV=-14.                                                   # le chemin va d'ouest en est : 5 rangées de 2,4 m à partir de u = 10,6
S.piece(SA,HV,15.5,g,portes=((box(8.9,-24.8,9.1,-22.2),8.,11.4),(box(21.6,-17.1,24.4,-16.9),8.,11.6)),**opts)
bloc_plein(9,10.6,HV,HB,-30,-17);bloc_plein(22.6,24.6,HV,HB,-30,-17);bloc_plein(10.6,22.6,HV,HB,-17.5,-17.);bloc_plein(10.6,22.6,HV,HB,-30.,-29.5)
# ------------------------------------------------------------------ la salle aux deux heures : des gravats d'aujourd'hui, un palier d'hier
SD=box(19.6,-16.4,26,-1.7);CD=box(21.6,-17.,24.4,-16.4);S.piece(CD,HB,3.6,g,sauf=unary_union([box(21.7,-17.1,24.3,-16.9),box(21.7,-16.5,24.3,-16.3)]),plein=0,pans=False,**opts)
S.piece(SD,HB,10.,g,portes=((box(21.6,-16.5,24.4,-16.3),0.,3.6),(box(19.65,-1.8,25.95,-1.6),6.,10.)),**opts)
bloc_plein(19.6,26,HB,-1.5,-11.4,-8.6,'#5f7288');FO.bloc(S.m(22,-10),L(22.8,-1.48,-8.64),(X1,UP,Z1),(3.2,.09,.10),OR,NU,.02)          # le palier : 4,5 m, trop haut sans les gravats
# ------------------------------------------------------------------ le puits, et l'arène de la Doyenne
AR=Polygon([(15*math.cos(t),15*math.sin(t)) for t in np.arange(48)*2*PI/48]);nA='arene'
S2.piece(AR,HA,12.5,g,haut=False,n=nA,plein=.45,frise=True,**opts);S2.dalle(AR.difference(Point(0,0).buffer(4.6,quad_segs=12)),HA+12.5,PL,False,nA)
def cyl(r,y0,y1,s,col,n,nb=48,co_=co,k=PIERRE):
    for i in range(nb):a,e=i*360/nb,(i+1)*360/nb;p=[pol(r,a,y0),pol(r,e,y0),pol(r,e,y1),pol(r,a,y1)];VB.quad(T(n),*p,dr((a+e)/2)*s,col,k);co_ is not None and co_.append(p)
cyl(4.6,HA+12.5,0.,-1,MU,'arene_puits');FO.tube(T('arene_puits'),[pol(4.62,a,HA+12.5) for a in range(0,361,8)],.24,C2_,PIERRE,6,False)
for y in(-1.2,-3.2,-5.2):FO.tube(T('arene_puits'),[pol(4.55,a,y) for a in range(0,361,8)],.09,OR,NU,5,False)
exec(open('outils/memoire_jeu.py').read())
