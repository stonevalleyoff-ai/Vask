"""Le plan de toute la Cité muette : un seul, pour toute la région. Chaque zone y prend ses maisons détaillées ; le reste de la ville se voit de loin, à sa vraie place.
x vers l'est, z vers le sud, y en haut, en mètres. La gare est au sud, les faubourgs bas derrière elle, puis le ravin et ses ponts, la ville haute qui monte, la place du Cadran, et le palais tout en haut.
Usage : python3 outils/ville_plan.py   (écrit /tmp/ville_plan.pkl et l'image /tmp/ville_plan.png)"""
import math,pickle,sys,numpy as np
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
from shapely import prepare
lis=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
XM,XP,ZM,ZP=-400.,430.,-400.,540.
# ------------------------------------------------------------------ le relief
def ravin(x):return 146.+26.*np.sin(np.asarray(x,float)/95.+.4)+.04*np.asarray(x,float)       # son milieu, en z
RL,RF_=15.,-46.                                                                                  # sa demi-largeur, son fond
def hauteur(x,z):
    """le sol de la ville : des quais en terrasses, reliés par des pentes douces"""
    x,z=np.asarray(x,float),np.asarray(z,float);u=ravin(x)-z                                      # u : au nord du ravin
    bas=1.6*lis(250,210,z)+1.4*lis(-40,-95,x)*lis(330,270,z)+2.2*lis(60,120,x)*lis(330,260,z)
    haut=9.+8.*lis(18,62,u)+13.*lis(70,118,u)+14.*lis(165,215,u)+18.*lis(232,285,u)+22.*lis(300,350,u)
    w=1-lis(25.,43.,np.hypot(x-122.,z-72.));haut=haut*(1-w)+22.*w                                     # le parvis du Conservatoire : une place à plat dans la pente
    return np.where(u>0,haut,bas)
# ------------------------------------------------------------------ les monuments : ce que la ville a de plus haut, et les zones à venir
MONUMENTS=dict(gare=(0.,392.,34.),marche=(-128.,78.,36.),conservatoire=(122.,72.,24.),memoire=(236.,18.,26.),cadran=(0.,-8.,40.),archives=(-168.,-40.,24.),grande_porte=(150.,-196.,30.),nuees=(-352.,30.,22.),palais=(0.,-262.,48.))
PLACES=[(0.,352.,17.),(-46.,300.,11.),(52.,286.,10.),(4.,236.,13.),(-96.,262.,11.),(92.,238.,11.),(-60.,206.,8.),(-70.,20.,12.),(70.,10.,12.),(180.,-90.,14.),(-90.,-120.,12.),(-240.,90.,13.)]
AVENUES=[([(0,352),(2,318),(-6,282),(4,236),(2,196),(0,172)],4.2),([(0,120),(3,80),(0,40)],6.),([(0,-52),(3,-120),(0,-200)],6.),([(-128,112),(-96,60),(-70,20),(-40,-8)],4.5),([(122,96),(96,48),(70,10),(40,-8)],4.5),([(150,-160),(90,-90),(40,-30)],4.5),([(236,44),(180,20),(70,10)],4.),([(-335,30),(-240,90),(-128,78)],4.),([(-168,-20),(-110,-20),(-40,-8)],4.),([(-46,300),(-96,262),(-110,214),(-96,182)],3.2),([(52,286),(92,238),(104,196)],3.2),([(-46,300),(0,318),(52,286)],3.),([(-60,206),(4,236),(92,238)],2.8)]
PONTS=[(0.,4.6),(-104.,3.4),(100.,3.4),(-250.,4.),(230.,4.),(330.,4.)]                             # x, demi-largeur. Celui des faubourgs (x = 0) est coupé.
# le canal qui ceinture les faubourgs : il part du ravin, en fait le tour, et y retombe. La ville continue de l'autre côté.
_q=lambda cx,cz,a0,a1:[(cx+38*math.cos(a),cz+38*math.sin(a)) for a in np.linspace(a0,a1,9)]
CANAL_X=130.;CANAL_L=6.2;CANAL_F=-4.3
CANAL=[(-CANAL_X,float(ravin(-CANAL_X))+8.),(-CANAL_X,250.)]+_q(-CANAL_X+38,444-38,math.pi,math.pi/2)+_q(CANAL_X-38,444-38,math.pi/2,0.)+[(CANAL_X,250.),(CANAL_X,float(ravin(CANAL_X))+8.)]
_f=[(x,float(ravin(x))+RL) for x in np.linspace(CANAL_X,-CANAL_X,40)]
FAUBOURGS=Polygon(CANAL[1:-1]+_f).buffer(0).difference(LineString(CANAL).buffer(CANAL_L))
CLAIRIERES=[box(-134.,3.,-109.,22.),LineString([(-112.,9.),(-74.,1.),(-34.,-16.)]).buffer(9.5)]                                                             # la terrasse du marché
JARDINS=box(80.,-46.,216.,58.)
def _lisser(c,k=6):
    P=np.array(c,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.arange(k)/k:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
def polys(g):return [] if g.is_empty else [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>4]
def couper(p,R,cible,ruelle):
    """un îlot en parcelles : on coupe toujours le grand côté, un peu de travers"""
    if p.area<cible*R.uniform(.8,1.5):return [p]
    r=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4];a,b=r[1]-r[0],r[2]-r[1];la,lb=np.hypot(*a),np.hypot(*b);l=max(la,lb)
    if min(la,lb)<5.5:return [p]
    d,o=(a,r[0]) if la>=lb else (b,r[1]);d=d/l;n=np.array([-d[1],d[0]]);t=R.uniform(.40,.60)*l;w=R.normal()*.10;d2=np.array([d[0]*math.cos(w)-d[1]*math.sin(w),d[0]*math.sin(w)+d[1]*math.cos(w)]);n2=np.array([-d2[1],d2[0]]);c=np.array(p.minimum_rotated_rectangle.centroid.coords[0])+d*(t-l/2)
    g=R.random()<ruelle and l>16;e=(1.0 if g else .0);q=300.;out=[]
    for s in(-1,1):h=Polygon([c+d2*s*e+n2*q,c+d2*s*e-n2*q,c+d2*s*q-n2*q,c+d2*s*q+n2*q]);out+=[x for k in polys(p.intersection(h)) for x in couper(k,R,cible,ruelle)]
    return out
def construire(graine=20):
    R=np.random.default_rng(graine);from scipy.spatial import Voronoi
    # les îlots : une trame qui a bougé
    S=[];pas=31.
    for i in range(int((XP-XM+160)/pas)+1):
        for j in range(int((ZP-ZM+160)/pas)+1):x=XM-80+(i+.5*(j%2))*pas+R.normal()*5.2;z=ZM-80+j*pas+R.normal()*5.2;S.append((x,z))
    S=np.array(S);V=Voronoi(S)
    r=np.linspace(XM-60,XP+60,120);fosse=Polygon(np.r_[np.c_[r,ravin(r)-RL],np.c_[r[::-1],ravin(r[::-1])+RL]]);falaise=Polygon([(XM-90,-60),(-366,-60),(-372,20),(-366,90),(-372,ravin(-372)-RL),(XM-90,ravin(-400)-RL)])
    vide=[fosse.buffer(3.4),LineString(CANAL).buffer(CANAL_L+3.2)]+[LineString(_lisser(c)).buffer(w) for c,w in AVENUES]+[Point(x,z).buffer(q) for x,z,q in PLACES]+[Point(*m[:2]).buffer(m[2]) for m in MONUMENTS.values()]+[falaise]
    vide+=[LineString([(x,ravin(x)-RL-26),(x,ravin(x)+RL+26)]).buffer(w+.4) for x,w in PONTS]
    vide=unary_union(vide);B=[];ilots=[]
    for k,reg in enumerate(V.point_region):
        q=V.regions[reg]
        if -1 in q or not q:continue
        c=Polygon(V.vertices[q]);x,z=S[k]
        if not(XM<x<XP and ZM<z<ZP):continue
        fb=FAUBOURGS.contains(Point(x,z));c=c.buffer(-(R.uniform(1.25,1.9) if fb else R.uniform(1.7,3.2)));c=c.difference(vide)
        for p in polys(c):
            p=p.buffer(-1.1,join_style=2).buffer(1.1,join_style=2)
            for p in polys(p):
                if p.area<26:continue
                fb=FAUBOURGS.contains(p.representative_point())
                ilots.append(p);cour=None
                if fb and p.area>420 or not fb and p.area>560:                                   # une cour au milieu, comme il se doit
                    cour=max(polys(p.buffer(-R.uniform(6.6,8.2),join_style=2)) or [None],key=lambda q:q.area if q else 0)
                    if cour is not None and cour.area<18:cour=None
                    if cour is not None:p=p.difference(cour)
                L=couper(p,R,88. if fb else 185.,.20 if fb else .10)
                # une entrée de cour : la plus petite parcelle s'efface
                if cour is not None and len(L)>4 and fb:k_=min(range(len(L)),key=lambda i:L[i].area);L.pop(k_)
                for b in L:
                    if b.area<14:continue
                    b=b.simplify(.25);r_=.55 if b.area<60 else .9;b2=polys(b.buffer(-r_,join_style=2).buffer(r_,quad_segs=2));b=max(b2,key=lambda q:q.area) if b2 else b
                    if b.area<14 or b.interiors:continue
                    B.append(dict(p=b,fb=fb,ilot=len(ilots)-1,cour=cour))
    # les étages : bas dans les faubourgs, plus hauts près du Cadran, avec des tours
    for i,b in enumerate(B):
        cx,cz=b['p'].centroid.coords[0];h=float(hauteur(cx,cz));b['c']=(cx,cz);dc=math.hypot(cx,cz+8);n=None
        if b['fb']:n=int(R.choice([1,2,2,2,3,3,4],p=[.16,.24,.2,.12,.16,.08,.04]));tour=n==4 and b['p'].area<70
        elif cz>ravin(cx):n=int(R.integers(2,5));tour=R.random()<.05
        else:n=int(np.clip(round(2.2+3.6*math.exp(-(dc/150)**2)+R.normal()*1.0),2,8));tour=R.random()<.07 and b['p'].area<200
        if b['fb']:                                                                              # des toits par marches d'un mètre et demi : tout le quartier se grimpe
            H=3.6+1.5*int(np.clip(round({1:.4,2:1.6,3:3.0,4:4.0}[n]+R.normal()*.7),0,5));nf=max(1,round(H/3.2))
            if tour:H+=1.5*int(R.integers(2,4));nf=max(1,round(H/3.2))
        else:
            if tour:n+=int(R.integers(2,5))
            nf=n;H=n*3.05+float(R.integers(0,3))*.5
        b.update(sol=h,n=nf,H=H,tour=bool(tour),toit=str(R.choice(['terrasse','dome','terrasse','gradins','lanterne','voute'],p=[.40,.13,.20,.13,.07,.07])),teinte=int(R.integers(0,7)),g=int(R.integers(1<<30)))
    B=[b for b in B if not any(b['p'].intersects(c) for c in CLAIRIERES)]                          # des trous faits après coup : le reste de la ville ne bouge pas
    R2=np.random.default_rng(77);K0={}                                                            # les jardins des toits : tout ce quartier-là monte à la même hauteur, par marches d'un mètre et demi
    for b in B:
        if JARDINS.contains(Point(*b['c'])):k0=K0.setdefault(b['ilot'],int(R2.integers(0,2)));b['H']=max(5.,45.+1.5*(k0+int(R2.random()<.45))-b['sol']);b['n']=max(2,round(b['H']/3.05));b['tour']=False;b['toit']='terrasse' if R2.random()<.86 else 'lanterne'
    return dict(B=B,ilots=ilots,fosse=fosse,falaise=falaise)
if __name__=='__main__':
    P=construire();pickle.dump(P,open('/tmp/ville_plan.pkl','wb'));B=P['B'];fb=[b for b in B if b['fb']];print(len(B),'maisons,',len(fb),'dans les faubourgs')
    from PIL import Image,ImageDraw
    k=2.;im=Image.new('RGB',(int((XP-XM)*k),int((ZP-ZM)*k)),'#1a2030');d=ImageDraw.Draw(im);f=lambda c:[((x-XM)*k,(z-ZM)*k) for x,z in c]
    d.polygon(f(P['fosse'].exterior.coords),fill='#0a0c14');d.polygon(f(P['falaise'].exterior.coords),fill='#0a0c14')
    for b in B:v=min(255,70+b['n']*22);d.polygon(f(b['p'].exterior.coords),fill=(v,int(v*.86),int(v*.62)) if b['fb'] else (int(v*.7),int(v*.8),v),outline='#0c0f18')
    for n,(x,z,q) in MONUMENTS.items():d.ellipse([(x-q-XM)*k,(z-q-ZM)*k,(x+q-XM)*k,(z+q-ZM)*k],outline='#ffc766',width=4);d.text(((x-XM)*k-20,(z-ZM)*k),n,fill='#ffffff')
    im.save('/tmp/ville_plan.png')
