"""Fabrique la région des Dunes en blocs simples : relief du désert et scène Godot.
Usage : python3 outils/region_dunes.py   (depuis la racine du projet)
Attention : relancer ce script remplace scenes/region/dunes_region.tscn."""
import math, numpy as np
R=np.random.default_rng(11)
# ---------------------------------------------------------------- relief
def boite(x,z,cx,cz,dx,dz,r=6.):
    a=np.abs(x-cx)-(dx-r);b=np.abs(z-cz)-(dz-r);return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def capsule(x,z,x0,z0,x1,z1,r):
    dx,dz=x1-x0,z1-z0;t=np.clip(((x-x0)*dx+(z-z0)*dz)/(dx*dx+dz*dz),0,1);return np.hypot(x-x0-t*dx,z-z0-t*dz)-r
def lisse(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
G=R.random((64,64))
def bruit(x,z):
    i=np.floor(x).astype(int);j=np.floor(z).astype(int);u=x-i;v=z-j;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:G[a%64,b%64]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def hauteur(x,z):
    plat=[boite(x,z,0,1,11,11),boite(x,z,20,4,10,9),boite(x,z,-5,35,8,21,3),boite(x,z,110,0,20,13),capsule(x,z,-92,-50,-116,-50,6.5),capsule(x,z,-50,-57,-36,-55,7)]
    dunes=[boite(x,z,-50,10,30,30,10),boite(x,z,-70,-60,25,20,8),boite(x,z,-70,65,22,16,8),boite(x,z,60,15,20,20,8),capsule(x,z,-8,2,-26,6,9),capsule(x,z,-6,-4,-56,-46,12),capsule(x,z,-58,-16,-62,-44,10),capsule(x,z,-65,36,-68,54,11),capsule(x,z,28,3,44,8,8),capsule(x,z,76,11,102,0,9),capsule(x,z,-82,-72,-111,-112,10),boite(x,z,65,62,10,24,5)]
    sp=np.minimum.reduce(plat);sd=np.minimum.reduce(dunes);s=np.minimum(sp,sd)
    ond=(np.sin(x*.105+z*.05+1)*.6+np.sin(z*.13-x*.06)*.5)*2.1+(bruit(x*.09,z*.09)-.5)*1.6
    k=lisse(0,9,-sd)*lisse(-1,8,sp)*lisse(-2,10,boite(x,z,65,60,10,28,5))
    sol=ond*k
    sol=sol+5.*(1-np.clip(boite(x,z,-70,66,21,15,8)/14,0,1))
    sol=sol-10.*(1-np.clip(boite(x,z,65,70,11,16,4)/20,0,1))
    sol=np.where(boite(x,z,-5,37,8,24,3)<0,-3.*np.clip((z-12)/8,0,1),sol)
    haut=17+(bruit(x*.05,z*.05)-.5)*9+(bruit(x*.2,z*.2)-.5)*2
    h=sol+(haut-sol)*lisse(0,7,s)
    b=boite(x,z,195,-26,67,74,10);return np.where(b<0,-14+(bruit(x*.12,z*.12)-.5)*2.4,0)*(1-lisse(-5,0,b))+h*lisse(-5,0,b)
def h1(x,z):return float(hauteur(np.array([float(x)]),np.array([float(z)]))[0])
def grille(xs,zs,f):
    X,Z=np.meshgrid(xs,zs);return X,Z,f(X,Z)
V=[];N=[];F=[]
def ajoute(xs,zs,f):
    X,Z,H=grille(xs,zs,f);e=.6;nx=-(f(X+e,Z)-f(X-e,Z))/(2*e);nz=-(f(X,Z+e)-f(X,Z-e))/(2*e);l=np.sqrt(nx**2+nz**2+1);o=len(V);n=len(xs)
    V.extend(zip(X.ravel(),H.ravel(),Z.ravel()));N.extend(zip((nx/l).ravel(),(1/l).ravel(),(nz/l).ravel()))
    for j in range(len(zs)-1):
        for i in range(n-1):
            a=o+j*n+i+1;F.append((a,a+n,a+1));F.append((a+1,a+n,a+n+1))
x0,x1,z0,z1=-150,275,-120,105
ajoute(np.arange(x0,x1+.1,2.5),np.arange(z0,z1+.1,2.5),hauteur)
loin=lambda x,z:15.5+(bruit(x*.02,z*.02)-.5)*16*lisse(0,60,np.maximum(np.maximum(x0-x,x-x1),np.maximum(z0-z,z-z1)))
for a in((np.linspace(-520,x0,16),np.linspace(-520,470,40)),(np.linspace(x1,640,16),np.linspace(-520,470,40)),(np.linspace(x0,x1,20),np.linspace(-520,z0,18)),(np.linspace(x0,x1,20),np.linspace(z1,470,16))):ajoute(*a,loin)
with open('scenes/region/terrain.obj','w') as f:
    f.write('o Desert\n'+''.join('v %.2f %.2f %.2f\n'%v for v in V)+''.join('vn %.3f %.3f %.3f\n'%n for n in N)+'s 1\n'+''.join('f %d//%d %d//%d %d//%d\n'%(a,a,b,b,c,c) for a,b,c in F))
print('relief',len(V),'points',len(F),'triangles')
# ---------------------------------------------------------------- scène
ROCHE,PALE,DORE,SOMBRE,COQUE,ROUILLE,VERRE,FERME=range(8)
O=[];vus={}
def tr(x,y,z,yaw=0,e=1,tan=0):
    c,s=math.cos(yaw),math.sin(yaw);ct,st=math.cos(tan),math.sin(tan)
    m=[c,s*st,s*ct,0,ct,-st,-s,c*st,c*ct];return 'Transform3D(%s, %.3f, %.3f, %.3f)'%(', '.join('%.4g'%(v*e) for v in m),x,y,z)
def nom(n,p):
    k=(p,n);vus[k]=vus.get(k,0)+1;return n if vus[k]==1 else f'{n}{vus[k]}'
def groupe(n):O.append(f'[node name="{n}" type="Node3D" parent="."]\n');return n
def B(p,n,x,y,z,m,yaw=0):
    O.append(f'[node name="{nom(n,p)}" type="StaticBody3D" parent="{p}"]\ntransform = {tr(sum(x)/2,sum(y)/2,sum(z)/2,yaw)}\nscript = ExtResource("bloc")\ntaille = Vector3({x[1]-x[0]:.4g}, {y[1]-y[0]:.4g}, {z[1]-z[0]:.4g})\nmatiere = {m}\n')
def P(p,n,x,z,haut,l,prof,m=ROCHE,ep=1.):B(p,n,(x-l/2,x+l/2),(haut-ep,haut),(z-prof/2,z+prof/2),m)
def aig(p,x,z,h,r,y=None):O.append(f'[node name="{nom("Aiguille",p)}" type="StaticBody3D" parent="{p}"]\ntransform = {tr(x,(h1(x,z) if y is None else y)-.6,z,R.random()*6)}\nscript = ExtResource("aiguille")\nhauteur = {h:.4g}\nrayon = {r:.4g}\n')
def inst(p,n,res,x,y,z,yaw=0,e=1,tan=0):O.append(f'[node name="{nom(n,p)}" parent="{p}" instance=ExtResource("{res}")]\ntransform = {tr(x,y,z,yaw,e,tan)}\n')
def panneau(p,x,y,z,t,r=5):O.append(f'[node name="{nom("Panneau",p)}" type="Marker3D" parent="{p}"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("panneau")\ntexte = "{t}"\nrayon = {r:.4g}\n')
def porte(p,x0,x1,y0,y1,z0,z1,m,ox=None,oz=None,oy=None):
    """mur percé d'une ouverture : ox ou oz = (début, fin), oy = (bas, haut)"""
    a,b=(ox or oz);k=(x0,x1) if ox else (z0,z1);oy=oy or (y0,y0+5)
    q=lambda u,v,h0,h1_:B(p,'Mur',(u,v) if ox else (x0,x1),(h0,h1_),(z0,z1) if ox else (u,v),m) if v-u>.05 and h1_-h0>.05 else None
    q(k[0],a,y0,y1);q(b,k[1],y0,y1);q(a,b,oy[1],y1);q(a,b,y0,oy[0])
# --- épave
g=groupe('E1_Cockpit');B(g,'Plancher',(1,8),(-.6,.12),(3,11),SOMBRE);B(g,'FlancG',(.6,1.2),(0,2.8),(3,11),ROUILLE);B(g,'FlancD',(7.8,8.4),(0,2.2),(4,11),ROUILLE);B(g,'Fond',(.6,8.4),(0,3),(10.6,11.4),SOMBRE);B(g,'Toit',(.6,8.4),(2.9,3.2),(6.5,11.4),ROUILLE)
inst(g,'Aile','aile',-7,1.2,6,.7,2.2,.25);inst(g,'Tole','tole',9.5,.2,-6,1.1,2);inst(g,'Reacteur','reacteur',-10,1.2,-2.2,2.2,2.2)
g=groupe('E2_Soute');B(g,'Plancher',(13,28),(-.6,.1),(-1,11),SOMBRE);B(g,'MurSud',(13,28),(0,5),(11,11.8),ROUILLE);B(g,'MurNord',(16,28),(0,3.4),(-1.8,-1),ROUILLE);porte(g,28,28.8,0,5,-1.8,11.8,ROUILLE,oz=(.5,6.5),oy=(0,4.2));B(g,'Toit',(20,28.8),(5,5.4),(4,11.8),ROUILLE)
for a in((21,23.4,1.4,6.6,8.4),(23.4,25,2.6,6.4,8.4),(17.6,19,1.2,-.6,.8),(25.6,27.4,1.6,-.8,.4)):B(g,'Caisse',a[:2],(0,a[2]),a[3:],COQUE)
B(g,'MonteCharge',(15,18),(.1,.35),(7,10),FERME);panneau(g,16.5,.5,8.5,'Un monte-charge oumé, bloqué. Il se répare depuis les grottes.',3.2);inst(g,'Caisse3D','caisse',14.6,.7,.6,.4,1.2)
g=groupe('E3_Sillon');B(g,'Fond',(-13,3),(-4,-2.95),(20.5,57),ROCHE);B(g,'BarreBasse',(-13.5,3.5),(-1.78,2.2),(27.5,29),DORE);B(g,'Rebord',(-13.5,3.5),(-3.5,.1),(36,42),ROCHE);B(g,'LisereDore',(-13.5,3.5),(.1,.16),(36,36.5),DORE);B(g,'Rebord2',(-13.5,3.5),(-3.5,1.3),(47.5,57),ROCHE);B(g,'LisereDore',(-13.5,3.5),(1.3,1.36),(47.5,48),DORE);inst(g,'Reacteur','reacteur',-5,2.6,53,.4,2.6)
# --- dunes
g=groupe('D1_DuneDuTemple')
for i,(y0,y1,a,b,c,d) in enumerate(((-2,25,-160,-120,-150,-100),(25,50,-157,-124,-147,-105),(50,74,-153,-128,-142,-111),(74,112,-146,-135,-132,-120))):B(g,'Temple',(a,b),(y0,y1),(c,d),PALE)
B(g,'GrandePorte',(-120.3,-119.4),(0,12),(-118,-106),DORE);B(g,'Jambage',(-120,-117.5),(-1,16),(-121,-118),PALE);B(g,'Jambage',(-120,-117.5),(-1,16),(-106,-103),PALE);B(g,'Linteau',(-120,-117.5),(12,16),(-118,-106),PALE);panneau(g,-117,1,-112,'La grande porte du temple. Elle ne s\'ouvre que de l\'intérieur.',7)
for x,z,l in((-90,-86,0),(-98,-79,0),(-101,-101,0),(-109,-94,0)):B(g,'Statue',(x-1,x+1),(-1,5.5),(z-1,z+1),PALE)
for a,b,c,d in((-39,-38,-58,-52),(-33,-32,-58,-52),(-39,-32,-59,-58),(-39,-32,-52,-51)):B(g,'Puits',(a,b),(-1,1.1),(c,d),PALE)
B(g,'Couvercle',(-38,-33),(.5,.9),(-58,-52),FERME);panneau(g,-35.5,1,-55,'Un puits sec, bouché. Il s\'ouvre d\'en dessous.',5)
aig(g,-53,-74,16,2.2);aig(g,-90,-62,11,1.8)
g=groupe('D2_MerDeVerre')
for a in((-74,-4,20,2.6),(-36,30,15,2),(-30,-10,12,1.8),(-60,31,9,1.4),(-74,24,24,3),(-47,6,7,1.2)):aig(g,*a)
g=groupe('D3_AiguillesHautes')
for n,x,z,h in(('Palier1',-58,56,8),('Palier2',-66,54,11),('Palier3',-74,54,14),('Palier4',-82,56,17),('Palier6',-73,76,20)):P(g,n,x,z,h,5,5,VERRE,h-3.5)
P(g,'Palier5',-82,75.5,17,5,9,VERRE,13.5)
P(g,'Belvedere',-64,74,23,7,7,VERRE,19);B(g,'MurDore',(-87,-84.1),(11,24.5),(53,77),DORE);panneau(g,-64,23.5,74,'Le nid des Ririrard est plus haut. Il faudra figer les débris qui tombent : outil Ancre.',4.5)
P(g,'Nid',-105,70,40,12,12,VERRE,2);aig(g,-105,70,36,6,4);aig(g,-54,70,19,2.4);aig(g,-90,66,26,3)
g=groupe('D5_DuneCreuse');aig(g,47,28,14,2);aig(g,74,0,18,2.4);aig(g,60,-1,8,1.3)
g=groupe('D6_AbriDePierre')
B(g,'Sol',(-122,-99),(-1,.06),(-57.5,-42.5),PALE);B(g,'Toit',(-122,-99),(2.9,4.4),(-57.5,-42.5),PALE);porte(g,-101,-99.4,0,2.9,-57.5,-42.5,PALE,oz=(-51.6,-48.4),oy=(0,1.25));B(g,'Fond',(-122.5,-121),(0,2.9),(-57.5,-42.5),PALE);B(g,'Cote',(-122,-99),(0,2.9),(-58,-55.5),PALE);B(g,'Cote',(-122,-99),(0,2.9),(-44.5,-42),PALE)
B(g,'PetiteTable',(-113,-111.4),(0,.5),(-49,-47.6),SOMBRE);B(g,'PetitBanc',(-113,-111.6),(0,.28),(-46.9,-46.3),SOMBRE);B(g,'Etagere',(-120.8,-120),(0,1.4),(-53,-48),SOMBRE);B(g,'Seuil',(-99.4,-99),(1.25,1.5),(-52,-48),DORE)
g=groupe('D8_CanyonDesReflets')
for x,z,a in((59.5,60,.5),(70.5,67,-.55),(60,77,.35)):B(g,'Miroir',(x-3.2,x+3.2),(-10.5,-1.5),(z-.4,z+.4),VERRE,a)
B(g,'MurMince',(74.6,75.8),(-10.5,-2),(69,78),FERME);panneau(g,73,-9,73.5,'Un mur de verre très mince. L\'énigme des reflets viendra plus tard.',4.5)
# --- cimetière
g=groupe('C1_EntreeDesCoques')
for x in(100,109,118):
    B(g,'Cote',(x,x+1.2),(-1,13),(-12.5,-11),COQUE);B(g,'Cote',(x,x+1.2),(-1,13),(11,12.5),COQUE);B(g,'Arc',(x,x+1.2),(12,13.4),(-12.5,12.5),COQUE)
B(g,'Quai',(120,143),(-14,.06),(-7,7),SOMBRE)
g=groupe('C2_GrandeCoque')
for z in(-15.5,14.5):
    B(g,'Flanc',(135,185),(-8,20),(z,z+1),COQUE)
    for x in range(138,184,9):B(g,'Nervure',(x,x+1),(-8,21),((z-1,z+2)),ROUILLE)
B(g,'Pont',(135,150),(20,21),(-15.5,15.5),COQUE);B(g,'Pont',(168,185),(20,21),(-15.5,15.5),COQUE)
B(g,'MurDore',(136,162),(-3.4,6.6),(2.2,4.2),DORE);B(g,'MurDore',(136,162),(-3.4,6.6),(-4.2,-2.2),DORE);B(g,'Quai',(165,185),(-1,.05),(-7,7),SOMBRE)
for x0_,x1_,h in((137,143,3),(146,151,6),(154,160,9),(163,171,10)):B(g,'Passerelle',(x0_,x1_),(h-.7,h),(8,14.4),SOMBRE)
B(g,'SocleReacteur',(150,160),(-8,1.5),(-14.4,-8),SOMBRE);inst(g,'Reacteur','reacteur',155,4,-11.4,1.57,3.4)
g=groupe('C3_SalleDesMoteurs');B(g,'Sol',(185,205),(-2,.05),(-10,10),SOMBRE)
porte(g,184.5,185.5,0,12,-10,10,COQUE,oz=(-4,4),oy=(0,5));porte(g,204.5,205.5,0,12,-10,10,COQUE,oz=(-8,-2),oy=(0,5));porte(g,185,205,0,12,-10.5,-9.5,COQUE,ox=(192,198),oy=(0,5));porte(g,185,205,0,12,9.5,10.5,COQUE,ox=(191.5,198.5),oy=(0,12))
B(g,'Moteur',(193,197.5),(0,3.6),(-2.4,2.4),ROUILLE);B(g,'Abri',(188.5,190.5),(0,1.2),(3.5,6.5),COQUE);B(g,'Abri',(188.5,191),(0,1.2),(-7,-5),COQUE);B(g,'Abri',(200.5,202.5),(0,1.2),(1,4),COQUE)
g=groupe('C4_Turbine');B(g,'Couloir',(190.5,199.5),(-1,.05),(10,18),SOMBRE);B(g,'Paroi',(190.4,191.5),(0,17),(10.5,18),COQUE);B(g,'Paroi',(198.5,199.6),(0,17),(10.5,18),COQUE);inst(g,'Presse','presse',195,2.55,14)
B(g,'Sol',(186,204),(-4,-2.95),(18,38),SOMBRE);B(g,'Mur',(185,186),(-3,8),(18,38),COQUE);B(g,'Mur',(204,205),(-3,8),(18,38),COQUE);B(g,'Mur',(185,205),(-3,8),(38,39),COQUE);B(g,'Mur',(185,191),(-3,8),(17.4,18.2),COQUE);B(g,'Mur',(199,205),(-3,8),(17.4,18.2),COQUE);inst(g,'Reacteur','reacteur',190,-1,34,.8,2.4);panneau(g,195,.6,9,'La turbine tourne trop vite pour passer. Le Frein la ralentirait.',4)
g=groupe('C5_PuitsDeLAscenseur');B(g,'Sol',(188,202),(-2,.05),(-35,-10),SOMBRE)
B(g,'Mur',(201,202),(0,52),(-35,-21),COQUE);porte(g,188,189,0,52,-35,-21,COQUE,oz=(-31,-25),oy=(43.4,48.4));porte(g,188,202,0,52,-22,-21,COQUE,ox=(192,198),oy=(0,5));porte(g,188,202,0,52,-35,-34,COQUE,ox=(192,198),oy=(40.3,46))
B(g,'CouloirMur',(190.6,192),(0,5.5),(-21,-10),COQUE);B(g,'CouloirMur',(198,199.4),(0,5.5),(-21,-10),COQUE)
co=[((196.5,201),(-26.5,-22)),((196.5,201),(-34,-29.5)),((189,193.5),(-34,-29.5)),((189,193.5),(-26.5,-22))]
for i in range(12):
    h=3.1*(i+1);x,z=co[i%4];B(g,'Palier',x,(h-.6 if i else 0,h),z,ROCHE);B(g,'Lisere',(x[0],x[1]),(h,h+.05),(z[0],z[0]+.3) if i%4 in(1,2) and False else (z[1]-.3,z[1]) if i%4 in(1,2) else (z[0],z[0]+.3),DORE)
B(g,'Sommet',(196.5,201),(39.7,40.3),(-34,-22),ROCHE);B(g,'Sommet',(192,196.5),(39.7,40.3),(-34,-30.5),ROCHE);B(g,'Rebord',(189,191.6),(42.8,43.4),(-31,-25),ROCHE);panneau(g,190.5,44,-28,'Les hautes épaves. Il faudra figer les débris pour traverser : outil Ancre.',3.5)
g=groupe('C6_Passerelle');P(g,'Depart',195,-38.7,40.3,8,9.4,COQUE,1.2);P(g,'Relais',196,-50.5,41.3,6,7,COQUE,1.2)
B(g,'MurDore',(198.2,200.2),(37.9,47.9),(-73,-50.5),DORE);B(g,'MurDore',(191.8,193.8),(37.9,47.9),(-73,-50.5),DORE)
for n,x,z,h,l,p in(('Detour1',203.4,-50.4,41.8,4.4,6.4),('Detour2',204,-60,42.4,4.4,5),('Detour3',204,-69.5,42.6,4.4,5)):P(g,n,x,z,h,l,p,SOMBRE,.8)
P(g,'Plateforme',201.5,-81,41.3,21,10,COQUE,1.4);P(g,'Arrivee',205,-94,41.3,16,7.5,COQUE,1.4)
for x,z in((195.5,-79),(203,-82.5),(209,-78.6)):B(g,'Abri',(x-1.1,x+1.1),(41.3,42.5),(z-.6,z+.6),ROUILLE)
for x,z in((195,-38),(201.5,-81),(205,-94),(196,-50.5)):B(g,'Pylone',(x-.8,x+.8),(-15,39.5),(z-.8,z+.8),SOMBRE)
porte(g,197,213,41.3,50,-98.4,-97.4,SOMBRE,ox=(201,209),oy=(41.3,47.5));B(g,'PorteCamp',(201,209),(41.3,47.5),(-98.2,-97.6),FERME);panneau(g,205,41.5,-96,'La tour de guet du camp. Cette zone est la prochaine à construire.',4)
g=groupe('C7_Cale');B(g,'Quai',(205,210.5),(-1,.05),(-9,-1),SOMBRE);B(g,'Quai',(214.5,222),(-1,.05),(-15,-6),SOMBRE);B(g,'Sol',(222,249),(-2,.05),(-41,-9),SOMBRE)
B(g,'Mur',(249,250),(0,9),(-41,-9),COQUE);B(g,'Mur',(222,249),(0,9),(-9,-8),COQUE);B(g,'Mur',(221,222),(0,9),(-41,-15.5),COQUE);porte(g,222,249,0,9,-42,-41,COQUE,ox=(231,239),oy=(0,5));B(g,'Grille',(231,239),(0,5),(-41.8,-41.2),FERME);panneau(g,235,.5,-39,'La grille du camp. Elle s\'ouvre de l\'autre côté.',5)
for x,z,l,p,n in((227,-14.7,6,2.5,1),(236,-13,6,2.5,1),(229,-23,2.5,6,1),(236,-21,6,2.5,2),(243.2,-27,2.5,6,1),(237,-32,6,2.5,2),(227,-34.7,6,2.5,1),(245.5,-18,2.5,6,2)):
    for k in range(n):B(g,'Conteneur',(x-l/2,x+l/2),(.05+k*2.6,.02+(k+1)*2.6),(z-p/2,z+p/2),[ROUILLE,COQUE,SOMBRE][int(x*7+k)%3])
B(g,'Cache',(241.4,242.6),(0,5.2),(-41,-33),ROUILLE);B(g,'Cache',(242.6,249),(0,5.2),(-34.2,-33),COQUE)
g=groupe('HautesEpaves')
B(g,'Coque',(143,167),(43.6,45),(-44,-24),COQUE);B(g,'Flanc',(143,167),(45,60),(-45,-44),COQUE);B(g,'Flanc',(143,160),(45,53),(-24,-23),COQUE);B(g,'Cabine',(124,137),(44,56),(-41,-28),ROUILLE);B(g,'Mat',(154,157),(45,86),(-45,-42),SOMBRE);B(g,'Vigie',(150,161),(64,65.2),(-64,-44),COQUE)
for x,z in((149,-40),(162,-28),(130,-34)):B(g,'Pylone',(x-1.2,x+1.2),(-15,44),(z-1.2,z+1.2),SOMBRE)
for x,z,a,e,t in((158,-62,.6,3.4,.12),(232,18,2.4,3,-.2),(176,-84,-1.1,2.6,.25),(246,-80,1.9,3.2,.1)):inst(g,'Vaisseau','raider',x,-12,z,a,e,t)
g=groupe('Lointain')
B(g,'Falaise',(248,340),(-5,68),(-290,-188),ROCHE);B(g,'Observatoire',(264,298),(68,95),(-262,-198),PALE);B(g,'Coupole',(266,294),(95,118),(-260,-232),PALE)
for a in(0,1):B(g,'Grue',(311+a*18,314+a*18),(0,62),(-137,-134),ROUILLE)
B(g,'Grue',(306,336),(62,66),(-138,-133),ROUILLE)
for i in range(46):
    a=R.random()*6.28;d=R.uniform(0,1);x,z=(R.uniform(-145,115),R.uniform(-118,103))
    if h1(x,z)>13:aig(g,x,z,R.uniform(8,26),R.uniform(1.4,3.6))
for i in range(26):
    a=R.random()*6.28;d=R.uniform(250,420);aig(g,60+math.cos(a)*d,math.sin(a)*d*.8,R.uniform(30,90),R.uniform(5,14),10)
# --- salles
O.append('[node name="Salles" type="Node3D" parent="."]\n')
S=[('e1','Cockpit',(-12,11),(-6,20),(-11,14),(0,-2),.84,'Fouille l\'épave, puis pars vers l\'est'),('e2','Soute éventrée',(11,31),(-6,20),(-8,18),(13.5,3),-1.57,''),('e3','Sillon du crash',(-15,5),(-8,20),(14,60),(-5,15.5),3.14,'Glisse sous la barre, puis agrippe les rebords'),
('d6','Abri de pierre',(-124,-99.5),(-2,8),(-58,-42),(-96,-50),1.57,'Trop petit pour Soren. Glisse pour entrer'),('d8','Canyon des reflets',(50,80),(-16,25),(40,90),(65,42),3.14,''),('d5','Dune creuse',(36,84),(-6,35),(-9,40),(41,8),-1.57,'Le cimetière d\'épaves est à l\'est'),
('d3','Aiguilles hautes',(-96,-46),(-4,50),(43,92),(-68,48),3.14,'Grimpe de pointe en pointe'),('d2','Mer de verre',(-84,-12),(-6,40),(-34,43),(-17,5),1.57,'Le temple est au nord-ouest, les aiguilles au sud'),('d1','Dune du temple',(-124,-27),(-6,40),(-120,-34),(-61,-37),.6,'La grande porte est fermée'),
('c1','Entrée des coques',(90,133),(-6,30),(-17,17),(99,1),-1.57,'Traverse le cimetière d\'épaves'),('c2','Grande coque',(133,184.4),(-6,30),(-16,16),(140,0),-1.57,'Par les murs dorés, ou par les passerelles de droite'),('c4','Turbine',(185,205),(-7,14),(11.2,39),(195,8),3.14,'Ralentis la turbine pour passer'),
('c3','Salle des moteurs',(184.4,205.6),(-1,14),(-11,11.2),(187,0),-1.57,'Trois sorties : le puits au nord, la cale à l\'est, la turbine au sud'),('c5','Puits de l\'ascenseur',(187,203),(-1,56),(-35,-11),(195,-13),0,'Monte jusqu\'en haut'),('c6','Passerelle',(186,215),(34,62),(-99,-35),(195,-37),0,'Avance vers le camp, sans tomber'),('c7','Cale des contrebandiers',(205.6,251),(-1,22),(-43,-1),(207.5,-5),-1.57,'Une cache, derrière les conteneurs')]
for c,n,x,y,z,d,l,t in S:
    dy=40.4 if c=='c6' else .12 if c[0]=='c' and c!='c1' else h1(*d)+.3
    O.append(f'[node name="{c.upper()}" type="Marker3D" parent="Salles"]\ntransform = {tr(sum(x)/2,sum(y)/2,sum(z)/2)}\nscript = ExtResource("salle")\ncode = "{c}"\nnom = "{n}"\ntaille = Vector3({x[1]-x[0]:.4g}, {y[1]-y[0]:.4g}, {z[1]-z[0]:.4g})\ndepart = Vector3({d[0]}, {dy:.3f}, {d[1]})\nlacet = {l}\nfond = {24. if c=="c6" else -10.5 if c[0]=="c" else -30.}\nconseil = "{t}"\n')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
for n,x,y,z,k,t in(('ReserveSoute',25.6,.1,9.6,0,'Réserve d\'énergie : 20 points de plus, pour toujours.'),('ReserveTurbine',195,-2.95,33,0,'Réserve d\'énergie : 20 points de plus, pour toujours.'),('MotOume',-118,.06,-50,4,'Un mot gravé, répété trois fois : le premier mot oumé.'),('ModuleCharge',246,.05,-37.5,2,'Module de charge : le tir chargé se prépare plus vite.'),('FreinEssai',205,41.3,-93.5,1,'Frein, posé ici pour l\'essai. Redescends : il ouvre la turbine, au sud de la salle des moteurs.')):
    O.append(f'[node name="{n}" parent="Objets" instance=ExtResource("objet")]\ntransform = {tr(x,y,z)}\ngenre = {k}\ntexte = "{t}"\n')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
for i,(s,x,y,z) in enumerate((('c3',201,.1,-5),('c3',200,.1,6),('c6',197,41.4,-83.5),('c6',208,41.4,-82),('c7',240,.1,-24))):O.append(f'[node name="Rodeur{i+1}" type="Marker3D" parent="Pirates"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("apparition")\nsalle = "{s}"\n')
sy=h1(0,-2)+.3
T='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/region.gd" id="region"]
[ext_resource type="Script" path="res://scripts/bloc.gd" id="bloc"]
[ext_resource type="Script" path="res://scripts/aiguille.gd" id="aiguille"]
[ext_resource type="Script" path="res://scripts/panneau.gd" id="panneau"]
[ext_resource type="Script" path="res://scripts/salle.gd" id="salle"]
[ext_resource type="Script" path="res://scripts/apparition.gd" id="apparition"]
[ext_resource type="Script" path="res://scripts/terrain.gd" id="terrain"]
[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="PackedScene" path="res://scenes/presse.tscn" id="presse"]
[ext_resource type="PackedScene" path="res://modeles/d_aile.glb" id="aile"]
[ext_resource type="PackedScene" path="res://modeles/d_reacteur.glb" id="reacteur"]
[ext_resource type="PackedScene" path="res://modeles/d_caisse.glb" id="caisse"]
[ext_resource type="PackedScene" path="res://modeles/d_tole.glb" id="tole"]
[ext_resource type="PackedScene" path="res://modeles/raider.glb" id="raider"]
[ext_resource type="ArrayMesh" path="res://scenes/region/terrain.obj" id="desert"]
[ext_resource type="Shader" path="res://shaders/ciel.gdshader" id="ciel"]
[ext_resource type="Shader" path="res://shaders/dune.gdshader" id="dune"]

[sub_resource type="ShaderMaterial" id="mciel"]
shader = ExtResource("ciel")

[sub_resource type="Sky" id="sky"]
sky_material = SubResource("mciel")
radiance_size = 2

[sub_resource type="Environment" id="env"]
background_mode = 2
sky = SubResource("sky")
ambient_light_source = 3
ambient_light_energy = 0.5
tonemap_mode = 3
tonemap_white = 6.0
fog_enabled = true
fog_light_color = Color(0.86, 0.6, 0.5, 1)
fog_density = 0.0016
fog_sky_affect = 0.0

[sub_resource type="ShaderMaterial" id="mdune"]
shader = ExtResource("dune")

[node name="RegionDunes" type="Node3D"]
script = ExtResource("region")

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Etoile" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.809017, 0.415627, -0.415627, 0, 0.707107, 0.707107, 0.587785, -0.572061, 0.572061, 0, 40, 0)
light_color = Color(1, 0.886, 0.69, 1)
light_energy = 0.8
shadow_enabled = true
shadow_bias = 0.06
directional_shadow_max_distance = 80.0

[node name="Contrejour" type="DirectionalLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 0.819152, 0.573576, 0, -0.573576, 0.819152, 0, 40, 0)
light_color = Color(0.62, 0.86, 0.9, 1)
light_energy = 0.22

[node name="Desert" type="StaticBody3D" parent="."]
script = ExtResource("terrain")

[node name="Dessin" type="MeshInstance3D" parent="Desert"]
mesh = ExtResource("desert")
material_override = SubResource("mdune")

'''
open('scenes/region/dunes_region.tscn','w').write(T+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(0,sy,-2)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''')
print('scène',sum(l.count('[node ') for l in O),'noeuds')
