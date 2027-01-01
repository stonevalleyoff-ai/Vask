"""Des salles dans les monuments de la ville : un sol dessiné en plan, des murs de pierre taillée autour, un plafond ; la lumière est celle des lanternes, calculée d'avance (ville_zone.Cartes).
Tout est dans la matière de la ville (shaders/ville.gdshader, interieur = 1)."""
import math,numpy as np,shapely,formes as FO,ville_bati as VB,ville_zone as VZ,ville_meubles as VM,ville_dedans as VD,ville_monuments as VO,recoins as RC
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
V=VB.V;UP=VB.UP;MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);PI=math.pi;X1,Z1=V(1,0,0),V(0,0,1);OR='#c89a48';H=lambda p:(np.array(p,float),X1,-Z1,UP)
class Mv(FO.M):
    """un maillage de ville qui accepte les meubles des recoins : leur métal peint et leur verre deviennent mats"""
    def add(s,P,N,col,k,F,uv=None,demi=None,double=True):FO.M.add(s,P,N,col,MAT if k in(1,3) and uv is None else k,F,uv,demi,double)
class Tas(VZ.Tas):
    def __call__(s,n):
        if n not in s:s[n]=Mv()
        return s[n]
PC,PS,PO='#8f93a8','#5f6884','#4a5270'
class Salles:
    def __init__(s,T,co,C,O,pas=11.):s.T=T;s.co=co;s.C=C;s.O=np.array(O,float);s.pas=pas;s.pans=[];s.murs=[]
    def L(s,u,y,v):return s.O+V(u,y,v)
    def m(s,u,v,n='salle'):return s.T(f'{n}_{int((u+200)//s.pas)}_{int((v+200)//s.pas)}')
    def dalle(s,poly,y,col,haut=True,n='salle',co=True,k=PIERRE):
        x0,z0,x1,z1=poly.bounds;p0=s.pas
        for i in range(int(x0//p0),int(x1//p0)+1):
            for j in range(int(z0//p0),int(z1//p0)+1):
                q=poly.intersection(box(i*p0,j*p0,(i+1)*p0,(j+1)*p0))
                for p in getattr(q,'geoms',[q]):
                    if p.geom_type!='Polygon' or p.area<.004:continue
                    for t in shapely.constrained_delaunay_triangles(p).geoms:a=np.array(t.exterior.coords)[:3];P=np.array([s.L(x,y,z) for x,z in a]);s.m((i+.5)*p0,(j+.5)*p0,n).add(P,UP if haut else -UP,col,k,[(0,1,2)],None,None,False);co and s.co.append(np.concatenate([P,P[:1]]))
    def piece(s,poly,y,h,g,sauf=None,mur=PS,sol='#434c6a',plafond=PO,n='salle',plein=.55,frise=True,pans=True,haut=True,cols=('#7d84a0','#6c7490','#8f93ac'),portes=(),sol_=True):
        """une salle entière. sauf : là où il n'y a pas de mur (une ouverture vers une autre salle) ; portes : [(région, bas, haut)], des ouvertures dont on garde le mur au-dessus et au-dessous"""
        if portes:poly=avec_points(poly,[c for r,_,_ in portes for c in _coins(poly,r)])
        if sol_:s.dalle(poly,y,sol,True,n)
        if haut:s.dalle(poly,y+h,plafond,False,n)
        for ring in[poly.exterior,*poly.interiors]:
            q=np.array(shapely.segmentize(LineString(ring.coords),5.).coords)
            for a,b in zip(q[:-1],q[1:]):
                l=np.hypot(*(b-a));mi=(a+b)/2
                if l<.02 or sauf is not None and sauf.contains(Point(*mi)):continue
                d=(b-a)/l;nn=np.array([-d[1],d[0]]);nn=nn if poly.contains(Point(*(mi+nn*.04))) else -nn;pt_=next((q for q in portes if q[0].contains(Point(*mi))),None)
                if pt_ is not None:
                    for h0,h1 in((0,pt_[1]),(pt_[2],h)):
                        if h1-h0>.05:Q=[s.L(a[0],y+h0,a[1]),s.L(b[0],y+h0,b[1]),s.L(b[0],y+h1,b[1]),s.L(a[0],y+h1,a[1])];VB.quad(s.m(*mi,n),*Q,V(nn[0],0,nn[1]),mur,PIERRE);s.co.append(Q)
                    continue
                nn=nn if poly.contains(Point(*(mi+nn*.04))) else -nn;N=V(nn[0],0,nn[1]);m=s.m(*mi,n);Q=[s.L(a[0],y,a[1]),s.L(b[0],y,b[1]),s.L(b[0],y+h,b[1]),s.L(a[0],y+h,a[1])];VB.quad(m,*Q,N,mur,PIERRE);s.co.append(Q);u=np.cross(UP,N);R=(s.L(mi[0],y,mi[1]),u,UP,N);s.murs.append((a,b,nn))
                if l>.8 and plein>0:VD.parement(m,R,l/2-.02,h,g,cols=cols,frise=frise and l>2.2,plein=plein)
                if l>.5:FO.bloc(m,s.L(mi[0],y+.12,mi[1])+N*.05,(u,UP,N),(l/2,.12,.07),C_[0],PIERRE,.02);FO.bloc(m,s.L(mi[0],y+h-.14,mi[1])+N*.09,(u,UP,N),(l/2,.14,.11),C_[1],PIERRE,.03)
                if pans and l>1.2:k=max(1,int(l/1.7));s.pans+=[(s.L(*(a+d*l*(j+.5)/k)[:1],y,(a+d*l*(j+.5)/k)[1]),u,UP,N,l/k,n) for j in range(k)]
    def ombres(s,poly,y,bas=()):
        """les murs arrêtent la lumière des lanternes : tout ce qui n'est pas une salle est plein. bas : [(salle, hauteur de son sol)], pour celles qui sont plus bas"""
        C=s.C;u=C.X-s.O[0];v=C.Z-s.O[2];h=np.full_like(C.H,y+60.)
        for p,q in [(poly,y),*bas]:p=p.buffer(.05);shapely.prepare(p);h=np.where(shapely.contains_xy(p,u,v),q,h)
        C.H=s.O[1]+h;C.sol=np.where(h>y+30,s.O[1]+y,C.H)
    def lanterne(s,p,f=1.,R=9.,n=None,e=.9,libre=False,nom='lanternes',dessin=True,col='#ff9c44'):
        p=np.array(p,float)
        if dessin:VZ.lanterne(s.T(f'{nom}_{int((p[0]-s.O[0]+200)//22)}_{int((p[2]-s.O[2]+200)//22)}'),None,p,n,e,None,col)
        s.C.lampe(p[0],p[1],p[2],f,R,libre)
C_=('#56618a','#9a9cb0')
def avec_points(poly,pts):
    """le même contour, avec des sommets de plus : les bords des portes"""
    def anneau_(r):
        L=LineString(r.coords);D=sorted({round(L.project(Point(*p)),4) for p in list(r.coords)[:-1]}|{round(L.project(Point(*p)),4) for p in pts if L.distance(Point(*p))<.02});return [L.interpolate(d).coords[0] for d in D]
    return Polygon(anneau_(poly.exterior),[anneau_(q) for q in poly.interiors])
def _coins(poly,region):
    q=poly.boundary.intersection(region);return [c for g in getattr(q,'geoms',[q]) if g.geom_type=='LineString' for c in(g.coords[0],g.coords[-1])]
def volee(S,p,d,l,w,y0,y1,n,nom='salle',c=('#7d86a4','#717a98'),plein=True):
    """un escalier droit, de p vers d (en plan), et sa rampe solide"""
    d=np.array(d,float);x=np.array([-d[1],d[0]]);D=V(d[0],0,d[1]);X=V(x[0],0,x[1]);p=np.array(p,float)
    for k in range(n):q=p+d*l*(k+.5)/n;y=y0+(y1-y0)*(k+(1 if y1>y0 else 0))/n;FO.bloc(S.m(q[0],q[1],nom),S.L(q[0],y-.35,q[1]),(X,UP,D),(w,.35,l/n/2+.02),c[k%2],PIERRE,.02);FO.plaque(S.m(q[0],q[1],nom),(S.L(q[0],y+.006,q[1])-D*(l/n/2-.06)*(1 if y1>y0 else -1),X,D,UP),0,0,w*.96,.03,OR,NU,.0)
    a,b=p,p+d*l;S.co.append([S.L(*(a-x*w)[:1],y0,(a-x*w)[1]),S.L((a+x*w)[0],y0,(a+x*w)[1]),S.L((b+x*w)[0],y1,(b+x*w)[1]),S.L((b-x*w)[0],y1,(b-x*w)[1])])
def perso(m,R,x,y,geste,e=1.,c='#c9bda8'):
    """un petit Oumé peint, qui fait un geste (saute, baisse, immobile, frappe, porte)"""
    b=.0 if geste!='baisse' else -.22*e;h=.62*e+b;FO.plat(m,R,[(x-.24*e,y),(x+.24*e,y),(x+.13*e,y+h),(x-.13*e,y+h)],c,MAT,.06);FO.disque(m,R,x,y+h+.20*e,.17*e,c,MAT,14,.06);FO.anneau(m,R,x,y+h+.24*e,.24*e,.29*e,.02,OR,NU,18,.05)
    for s in(-1,1):
        q={'saute':(s*.34,.42),'baisse':(s*.36,-.10),'immobile':(s*.46,.02),'frappe':(.50,.10+.14*s),'porte':(.34,-.06+.12*s)}[geste];FO.tube(m,[FO.pt(R,x+s*.10*e,y+h-.06*e,.07),FO.pt(R,x+q[0]*e,y+h+q[1]*e-.06*e,.07)],.045*e,c,MAT,5);FO.disque(m,R,x+s*.07*e,y+h+.21*e,.025*e,'#3a3050',MAT,8,.075)
    if geste=='saute':[FO.plaque(m,R,x+q_,y-.12*e-.05*abs(q_),.10*e,.018,OR,NU,.0,.06) for q_ in(-.22*e,0,.22*e)]
    if geste=='frappe':FO.disque(m,R,x+.78*e,y+h+.05*e,.20*e,'#b88a44',NU,16,.06);FO.anneau(m,R,x+.78*e,y+h+.05*e,.10*e,.13*e,.02,'#e0b868',NU,14,.075)
    if geste=='porte':FO.plat(m,R,[(x+.34*e,y+h-.22*e),(x+.58*e,y+h-.22*e),(x+.62*e,y+h+.06*e),(x+.52*e,y+h+.16*e),(x+.40*e,y+h+.16*e),(x+.30*e,y+h+.06*e)],'#63d6c8',LUEUR,.065)
def jarre_memoire(m,p,e=1.,c='#63d6c8',plein=True):
    """un bocal où dort un souvenir : du verre, une lueur, un couvercle d'or"""
    FO.tour(m,H(p),0,0,[(.10*e,0),(.17*e,.05*e)],'#2c4a5c',MAT,9);FO.tour(m,H(p),0,0,[(.17*e,.05*e),(.20*e,.18*e),(.175*e,.31*e)],FO.ton(c,.62) if plein else '#223c4c',LUEUR if plein else MAT,9);FO.tour(m,H(p),0,0,[(.175*e,.31*e),(.10*e,.40*e)],'#35566a',MAT,9);FO.tour(m,H(np.array(p,float)+UP*.39*e),0,0,[(.12*e,0),(.13*e,.04*e),(.05*e,.07*e),(.04*e,.11*e),(0,.12*e)],OR,NU,8)
def secteur(c,r0,r1,a0,a1,n=None):
    """un morceau d'anneau, en plan (degrés)"""
    a=np.radians(np.linspace(a0,a1,n or max(3,int(abs(a1-a0)/7)+1)));return Polygon([(c[0]+r0*math.cos(t),c[1]+r0*math.sin(t)) for t in a]+[(c[0]+r1*math.cos(t),c[1]+r1*math.sin(t)) for t in a[::-1]])
def anneau(c,r0,r1,n=48):
    a=np.arange(n)*2*PI/n;return Polygon([(c[0]+r1*math.cos(t),c[1]+r1*math.sin(t)) for t in a],[[(c[0]+r0*math.cos(t),c[1]+r0*math.sin(t)) for t in a]] if r0>0 else None)
def tourne(x0,z0,x1,z1,a):
    """un rectangle posé dans l'axe d'un rayon : x le long du rayon, z en travers (degrés)"""
    return shapely.affinity.rotate(box(x0,z0,x1,z1),a,origin=(0,0))
MATIERE='''[sub_resource type="ShaderMaterial" id="mdedans"]
shader = ExtResource("sville")
shader_parameter/grain = ExtResource("grain")
shader_parameter/lumiere = ExtResource("lumiere")
shader_parameter/ombre = ExtResource("ombre")
shader_parameter/cadre = %s
shader_parameter/interieur = 1.0
shader_parameter/lune = Vector3(%.4f, %.4f, %.4f)

'''
def matiere(C,nom='mdedans',cartes='',feu=None):
    l=VZ.LUNE;t=MATIERE%(C.cadre(),l[0],l[1],l[2]);t=t.replace('mdedans',nom).replace('ExtResource("lumiere")',f'ExtResource("lumiere{cartes}")').replace('ExtResource("ombre")',f'ExtResource("ombre{cartes}")')
    return t if feu is None else t.replace('shader_parameter/interieur = 1.0',f'shader_parameter/interieur = 1.0\nshader_parameter/feu_lampe = Vector3({feu[0]}, {feu[1]}, {feu[2]})')
