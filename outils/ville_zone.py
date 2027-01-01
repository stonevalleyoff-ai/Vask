"""Ce que partagent les zones de la Cité muette : le sol, les canaux, les lanternes, les cartes de lumière et d'ombre de la lune, le rangement des maillages.
S'appuie sur ville_plan.py (où sont les choses) et ville_bati.py (à quoi elles ressemblent)."""
import math,json,os,pickle,subprocess,numpy as np,formes as FO,ville_plan as VP,ville_bati as VB
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import STRtree,prepare
from PIL import Image,ImageDraw
V=VB.V;UP=VB.UP;MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6)
LUNE=np.array([-.46,.60,.654]);LUNE/=np.linalg.norm(LUNE)
def plan():
    f='/tmp/ville_plan.pkl'
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime('outils/ville_plan.py'):subprocess.run(['python3','outils/ville_plan.py'],check=True)
    return pickle.load(open(f,'rb'))
class Tas(dict):
    """les maillages d'une zone, par nom"""
    def __call__(s,n):
        if n not in s:s[n]=FO.M()
        return s[n]
    def ecrire(s,source):
        b=bytearray();d={};t=0
        for n,m in s.items():
            if not m.P:continue
            P,N,C,U,W,F=m.fini();e={'n':len(P),'nf':len(F)};t+=len(F)
            for q,a in zip(('v','nr','c','u','w','f'),(P,N,C,U,W,F)):e[q]=len(b);b+=np.ascontiguousarray(a).tobytes()
            d[n]=e
        json.dump(d,open(f'/tmp/{source}.json','w'));open(f'/tmp/{source}.bin','wb').write(b);print(source,len(d),'maillages',t,'triangles',len(b)//1000000,'Mo');return d
def surface(m,region,sol,pas,col,k=PIERRE,trous=None,coll=None,teinter=None):
    """un sol qui suit le relief, découpé sur sa région"""
    if region.is_empty:return
    prepare(region);x0,z0,x1,z1=region.bounds;x0=math.floor(x0/pas)*pas;z0=math.floor(z0/pas)*pas
    for i in range(int((x1-x0)/pas)+1):
        for j in range(int((z1-z0)/pas)+1):
            c=box(x0+i*pas,z0+j*pas,x0+(i+1)*pas,z0+(j+1)*pas)
            if not region.intersects(c):continue
            if trous is not None and any(trous.geometries[q].contains(c) for q in trous.query(c)):continue
            for p in ([c] if region.contains(c) else [g for g in (lambda q:getattr(q,'geoms',[q]))(region.intersection(c)) if g.geom_type=='Polygon' and g.area>.004]):
                if p.interiors:continue
                q=VB.ferme(p);y=sol(q[:,0],q[:,1]);P=np.c_[q[:,0],y,q[:,1]];F=[(0,1,2),(0,2,3)] if len(q)==4 else FO._oreilles([tuple(a) for a in q]);cc=col if teinter is None else teinter(q.mean(0));m.add(P,UP,cc,k,F,None,None,False)
                if coll is not None:coll.append(P[np.array(F)].reshape(-1,3))
def muraille(m,ligne,haut,bas,col,k=PIERRE,vers=1,pas=4.,coll=None,cor=None):
    """un mur vertical le long d'une ligne ; vers : de quel côté il se voit ; haut et bas sont des fonctions ou des nombres"""
    L=LineString(ligne);n=max(2,int(L.length/pas));P=np.array([L.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n+1)]);h=haut if callable(haut) else lambda x,z:haut;b=bas if callable(bas) else lambda x,z:bas
    for i in range(n):
        a,c=P[i],P[i+1];d=(c-a)/np.linalg.norm(c-a);nn=V(d[1],0,-d[0])*vers;q=[V(a[0],b(*a),a[1]),V(c[0],b(*c),c[1]),V(c[0],h(*c),c[1]),V(a[0],h(*a),a[1])];VB.quad(m,*q,nn,col,k)
        if coll is not None:coll.append(np.array([q[0],q[1],q[2],q[0],q[2],q[3]]))
        if cor:
            e=nn*.16;t0,t1=q[3]+e,q[2]+e;VB.quad(m,t0-UP*.35,t1-UP*.35,t1+UP*.04,t0+UP*.04,nn,cor,k);VB.quad(m,t0+UP*.04,t1+UP*.04,q[2]-nn*.5+UP*.04,q[3]-nn*.5+UP*.04,UP,cor,k);VB.quad(m,t0-UP*.35,t1-UP*.35,q[2]-UP*.35,q[3]-UP*.35,-UP,FO.ton(cor,.6),k)
def lanterne(m,lo,p,n=None,e=1.,pied=None,col='#ff9c44'):
    """une lanterne oumée : un œuf de lumière entre deux coupelles ; à une potence (n), ou sur un pied (pied = hauteur)"""
    p=np.array(p,float);X,Z=V(1,0,0),V(0,0,-1);H=(p,X,Z,UP);met='#8a7348'
    FO.tour(m,H,0,0,[(.09*e,-.30*e),(.19*e,-.14*e),(.215*e,.04*e),(.15*e,.22*e),(.06*e,.30*e)],col,LUEUR,8);FO.tour(m,H,0,0,[(.0,.46*e),(.10*e,.36*e),(.26*e,.27*e),(.24*e,.21*e),(.05*e,.24*e)],met,NU,8);FO.tour(m,H,0,0,[(.17*e,-.20*e),(.20*e,-.26*e),(.05*e,-.40*e),(0,-.52*e)],met,NU,8)
    if n is not None:n=V(n[0],0,n[1]);w=p-n*.62+UP*.42;FO.tube(m,[w-UP*.5,w-UP*.1+n*.06,w+UP*.16+n*.28,p+UP*.55+n*.05,p+UP*.40],.028,met,NU,4);FO.tour(m,(w-UP*.2,FO.unit(np.cross(UP,n)),UP,n),0,0,[(.10,-.02),(.08,.05),(0,.07)],met,NU,7)
    if pied is not None:
        q=V(p[0],pied,p[2]);FO.tour(m,(q,X,Z,UP),0,0,[(.34,0),(.34,.12),(.20,.22),(.10,.50),(.065,1.2),(.055,p[1]-pied-1.),(.13,p[1]-pied-.8),(.05,p[1]-pied-.55)],'#4a567c',PIERRE,8)
        for s in(-1,1):FO.tube(m,[p+V(0,-.62,0),p+V(s*.26,-.45,0),p+V(s*.30,.05,0),p+V(0,.46,0)],.024,met,NU,4,False)
    if lo is not None:
        r=.24*e;Q=[p+V(r,0,0),p+V(0,0,r),p-V(r,0,0),p-V(0,0,r)]
        for i in range(4):
            for s in(-1,1):lo.add([Q[i],Q[(i+1)%4],p+UP*s*.34*e],(Q[i]+Q[(i+1)%4])/2-p+UP*s*.1,col,LUEUR,[(0,1,2)],None,None,False)
        if pied is not None:lo.add([V(p[0]-.06,pied,p[2]),V(p[0]+.06,pied,p[2]),V(p[0]+.06,p[1],p[2]),V(p[0]-.06,p[1],p[2])],V(0,0,1),'#4a567c',MAT,[(0,1,2),(0,2,3),(2,1,0),(3,2,0)],None,None,False)
class Cartes:
    """la lumière des lanternes et l'ombre de la lune, vues d'en haut"""
    def __init__(s,x0,z0,x1,z1,sol,e=.5):
        s.x0,s.z0,s.e=x0,z0,e;s.w,s.h=int((x1-x0)/e),int((z1-z0)/e);X,Z=np.meshgrid(x0+(np.arange(s.w)+.5)*e,z0+(np.arange(s.h)+.5)*e);s.X,s.Z=X,Z;s.sol=sol(X,Z).astype(float);s.H=s.sol.copy();s.I=np.zeros((s.h,s.w));s.dx=np.zeros_like(s.I);s.dz=np.zeros_like(s.I);s.y=np.zeros_like(s.I);s.mur=np.zeros((s.h,s.w),bool)
    def masque(s,p):
        im=Image.new('L',(s.w,s.h));d=ImageDraw.Draw(im);d.polygon([((x-s.x0)/s.e-.5,(z-s.z0)/s.e-.5) for x,z in p],fill=1);return np.asarray(im)>0
    def bati(s,P,h,mur=True):
        q=np.array(P);i0,i1=max(0,int((q[:,0].min()-s.x0)/s.e)-1),min(s.w,int((q[:,0].max()-s.x0)/s.e)+2);j0,j1=max(0,int((q[:,1].min()-s.z0)/s.e)-1),min(s.h,int((q[:,1].max()-s.z0)/s.e)+2)
        if i1<=i0 or j1<=j0:return
        im=Image.new('L',(i1-i0,j1-j0));ImageDraw.Draw(im).polygon([((x-s.x0)/s.e-.5-i0,(z-s.z0)/s.e-.5-j0) for x,z in q],fill=1);k=np.asarray(im)>0;v=s.H[j0:j1,i0:i1];v[k]=np.maximum(v[k],h)
        if mur:s.mur[j0:j1,i0:i1]|=k
    def lampe(s,x,y,z,force=1.,R=11.,libre=False):
        i0,i1=max(0,int((x-R-s.x0)/s.e)),min(s.w,int((x+R-s.x0)/s.e)+1);j0,j1=max(0,int((z-R-s.z0)/s.e)),min(s.h,int((z+R-s.z0)/s.e)+1)
        if i1<=i0 or j1<=j0:return
        X,Z=s.X[j0:j1,i0:i1],s.Z[j0:j1,i0:i1];dx,dz=x-X,z-Z;d=np.hypot(dx,dz)
        if libre:vu=np.ones_like(d)
        else:
            n=int(R*7);an=np.arange(n)*2*math.pi/n;t=np.arange(1,int(R/.4)+1)*.4;px=x+np.cos(an)[:,None]*t;pz=z+np.sin(an)[:,None]*t;ix=np.clip(((px-s.x0)/s.e).astype(int),0,s.w-1);iz=np.clip(((pz-s.z0)/s.e).astype(int),0,s.h-1);b=s.H[iz,ix]>y+.4;b[:,0]=False;f=np.where(b.any(1),b.argmax(1),len(t))*.4+.8
            k=np.arctan2(-dz,-dx)/(2*math.pi)*n%n;k0=k.astype(int)%n;fr=k-np.floor(k);vu=1-VP.lis(-.3,.5,d-(f[k0]*(1-fr)+f[(k0+1)%n]*fr))
        q=force*np.clip(1-(d/R)**2,0,1)**2*vu;s.I[j0:j1,i0:i1]+=q;s.dx[j0:j1,i0:i1]+=q*dx/np.maximum(d,.8);s.dz[j0:j1,i0:i1]+=q*dz/np.maximum(d,.8);s.y[j0:j1,i0:i1]+=q*y
    def finir(s,dossier):
        I=np.maximum(s.I,1e-6);y=np.where(s.I>.002,s.y/I,s.sol+3.);a=np.clip((y-s.ech[0])/s.ech[1],0,1);os.makedirs(dossier,exist_ok=True)
        L=np.stack([np.clip(s.I/2,0,1),np.clip(s.dx/I*.5+.5,0,1),np.clip(s.dz/I*.5+.5,0,1),a],-1);Image.fromarray((L*255+.5).astype('u1'),'RGBA').save('/tmp/lumiere.png')
        from scipy.ndimage import map_coordinates
        c=np.full_like(s.H,-99.);l=LUNE[[0,2]];tan=LUNE[1]/np.hypot(*l);u=l/np.hypot(*l);J,K=np.mgrid[0:s.h,0:s.w].astype(float)
        for t in np.arange(1.,70.,.5):c=np.maximum(c,map_coordinates(s.H,[J+u[1]*t/s.e,K+u[0]*t/s.e],order=1,mode='nearest')-tan*t)
        from scipy.ndimage import gaussian_filter;c=gaussian_filter(c,1.3)
        Image.fromarray((np.clip((c-s.ech[2])/s.ech[3],0,1)*255+.5).astype('u1'),'L').save('/tmp/ombre.png');s.ombre=c
    ech=(-8.,48.,-8.,64.)                                                       # le bas et l'étendue des hauteurs, dans les deux cartes : à changer pour un quartier haut perché
    def cadre(s):return f'Vector4({s.x0}, {s.z0}, {1/(s.w*s.e):.7f}, {1/(s.h*s.e):.7f})'+('' if s.ech==(-8.,48.,-8.,64.) else f'\nshader_parameter/echelle = Vector4({s.ech[0]}, {s.ech[1]}, {s.ech[2]}, {s.ech[3]})')
def loin(T,A,garder,nom='loin',pas=80.,pres=45.):
    """la ville au loin, par morceaux"""
    n=0
    for b in A.B:
        if not garder(b):continue
        x,z=b['c'];p=b['p'].simplify(1.1);p=p if p.geom_type=='Polygon' and p.is_valid and p.area>.8*b['p'].area else b['p'];b2={k:v for k,v in b.items() if k not in('cache','rue')};P=VB.ferme(p);b2.update(orig=b,p=p,P=P,ar=VB.aretes(P))
        if b.get('cour') is not None and b['p'].distance(VP.FAUBOURGS)>pres:b2['fond']=b['cour']
        A.maison(T(f'{nom}_{int((x+500)//pas)}_{int((z+500)//pas)}'),b2,2);n+=1
    return n
