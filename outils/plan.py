"""Fabrique la carte holographique : une forme par salle, taillée d'après les vrais sols du jeu, et les passages entre salles.
Usage, après avoir changé la forme d'une zone :
  godot --headless -s outils/plan.gd     puis  python3 outils/plan.py     puis  godot --headless -s outils/plan_range.gd
Il faut : pip install embreex scipy opencv-python triangle. Écrit /tmp/plan.json, rangé dans scenes/region/plan.res."""
import os,json,time,sys,numpy as np,cv2,triangle
from scipy.ndimage import gaussian_filter,label
from scipy.spatial import cKDTree
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
# les Chutes sont à l'ouest de l'arène : CH décale tout ce qui se compte depuis le centre de la cité. Les mêmes décalages sont dans scripts/carte_holo.gd (DECALAGES)
CH=(-583.,-32.,-118.);ch=lambda x,y,z:(x+CH[0],y+CH[1],z+CH[2])
VI=(-330.,95.,-640.);vi=lambda x,y,z:(x+VI[0],y+VI[1],z+VI[2])                       # la Cité muette, au nord des Chutes et bien au-dessus
FG=(-168.,28.,-905.);fg=lambda x,y,z:(x+FG[0],y+FG[1],z+FG[2])                       # les Forges du soir, sous la montagne de la ville
ZONES=[('dunes','dunes_region',(0,0,0)),('grottes','grottes',(0,0,0)),('aqueduc','aqueduc',(0,0,0)),('temple','temple',(0,0,0)),('arene','arene',(0,0,0)),('chutes','chutes',(-363,-9.5,-117)),('cite','cite',CH),
    ('chantier','chantier',ch(-7.2,9,91)),('nids','nids',ch(1.3,18,-99.9)),('vide','vide',ch(-85,4.75,-46)),('prise','prise',ch(118,-11,-32)),('trone','trone',ch(-141,66,-98)),
    ('observatoire','observatoire',(335.5,12.,-189.)),('profondeurs','profondeurs',(196.,-109.,-99.)),
    ('gare','gare',VI),('faubourgs','faubourgs',VI),('marche','marche',VI),('jardins','jardins',VI),('conservatoire','conservatoire',VI),('memoire','memoire',VI),('cadran','cadran',VI),('archives','archives',VI),('grande_porte','grande_porte',VI),('forges','forges',FG),('marteaux','marteaux',FG),('fleuve','fleuve',FG),('repaire','repaire',FG),('forage','forage',FG),('plafonds','plafonds',FG)]          # au-dessus du camp, dans sa falaise
# ce qui relie deux zones : salle, salle, haut, bas (coordonnées de la région) ; pour une porte coulissante, sa clé (scripts/porte.gd)
LIAISONS=[('k7','g1',(322.5,-1,-160),(322.5,-20,-160)),('e2','g10',(16.5,0,8.5),(16.5,-40,8.5)),('d1','q9',(-35.6,1.5,-55),(-35.6,-20,-55)),
    ('g10','q1',(-2.5,-63,5),(-2.5,-63,5),'aqueduc'),('q10','t5',(-117.2,-71,-104),(-117.2,-71,-104),'cellier'),('t1','d1',(-121,3,-112),(-121,3,-112),'grande'),('t1','t2',(-163,2,-112),(-163,2,-112),'terrasse'),
    ('ar1','ch1',(-332,-5,-112),(-337,-5,-112)),('ch1','ci0',(-511,-9,-118),(-516,-9,-118)),
    ('ci2','cb0',ch(-6.5,16.6,37),ch(-7.2,16.6,42)),('ci9','nd0',ch(3.1,31.2,-39.6),ch(3.3,31.2,-44.6)),
    ('nd3','nd4',ch(-6.3,47.6,-114.),ch(13.4,48.6,-119.)),('nd4','nd5',ch(21.7,48.6,-114.6),ch(32.4,53.,-88.)),('nd5','nd6',ch(30.,53.,-84.8),ch(13.,58.,-90.6)),        # ces trois-là : au bout du fil du Grappin
    ('ci4','gv0',ch(-23.9,5.2,-32.),ch(-26.3,5.2,-33.2)),('gv3','nd1',ch(-52.,28.8,-62.),ch(16.7,30.5,-53.8)),('ci11','pe0',ch(55.2,-10.5,-39.4),ch(57.,-10.5,-46.6)),('pe5','q3',ch(82.4,-35.,-11.7),(-116.,-49.,-12.6)),
    ('gv5','tr0',ch(-137.6,33.5,-23.4),ch(-137.6,40.,-23.)),
    ('k8','ob1',(322.5,1.,-186.),(319.6,12.,-186.4)),('k8','ob6',(327.,1.,-181.),(366.5,2.,-170.)),('g5','pr1',(196.,-78.,-60.),(196.,-84.,-60.)),
    ('ob5','ga1',(374.,49.,-223.),vi(0,3,420)),('ci12','ga1',ch(17.2,-34.,-7.8),vi(-14,3,416)),('ga1','fb1',vi(0,2,364),vi(0,2,359)),('fb5','mc1',vi(-104,4,143),vi(-104,10,106)),('fb5','jt1',vi(100,4,190),vi(100,10,156)),('jt2','cv1',vi(122,24,92),vi(122,24,98)),('jt4','tm1',vi(236,32,43),vi(236,32,34)),
    ('fb5','cd1',vi(0,11,168),vi(0,11,134)),('cd2','jt3',vi(44,31,-3),vi(58,31,2)),('cd3','mc5',vi(-126,31,1),vi(-126,31,9)),('cd3','ac1',vi(-168,32,-19),vi(-168,32,-26)),('cd2','gp1',vi(44,42,-34),vi(51,45,-43)),('gp3','fd1',vi(162.5,75.5,-212.7),fg(0,3.6,49)),('fd1','fm1',fg(-46,-21,8.4),fg(-50,-21,8.4)),('fm3','fl1',fg(-172,-13,8.4),fg(-176,-13,8.4)),('fl5','fd1',fg(-198,-34,-62),fg(-41,-21,20)),('fl5','fb0',fg(-214,-33,-94),fg(-214,-33,-100)),('fb1','fo0',fg(-251,-31,-203),fg(-251,-31,-211)),('fo5','k7',fg(-262.5,86,-216),(308.6,1,-161)),('fo4','pl0',fg(-231,41,-229),fg(-226.5,41,-229)),('fb4','pl5',fg(-209.6,-5,-207.6),fg(-202.5,46.6,-182.5))]
P=1.                                # pas des colonnes, en mètres
def lire(z):
    d=json.load(open(f'/tmp/plan_{z}.json'));return d,np.fromfile(f'/tmp/plan_{z}.bin','f4').reshape(-1,3,3).astype(float)
class Rayons:
    def __init__(s,T):s.s=rs.EmbreeScene();TriangleMesh(s.s,T.astype('f4'));N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);s.N=-N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
    def __call__(s,o,d):r=s.s.run(o.astype('f4'),np.broadcast_to(d,o.shape).astype('f4'),output=True);return r['primID'],r['tfar']
def sols(T,R,double=False):
    """tous les endroits où l'on tient debout : case x, case z, hauteur, place au-dessus"""
    lo=np.floor(T.min((0,1)));hi=np.ceil(T.max((0,1)));nx,nz=int(hi[0]-lo[0]),int(hi[2]-lo[2]);gx,gz=np.meshgrid(np.arange(nx),np.arange(nz),indexing='ij');c=np.stack([gx.ravel(),gz.ravel()],1)
    o=np.c_[lo[0]+c[:,0]+.5+.013,np.full(len(c),hi[1]+2),lo[2]+c[:,1]+.5+.007];L=[]
    for _ in range(40):
        i,t=R(o,np.array([0.,-1,0]));h=i>=0
        if not h.any():break
        o=o[h].copy();c=c[h];y=o[:,1]-t[h];n=R.N[i[h],1];o[:,1]=y-.02;f=n>.69
        if f.any():
            q=np.c_[o[f,0],y[f]+.06,o[f,2]];j,u=R(q,np.array([0.,1,0]));ok=(j<0)|((double|(R.N[np.maximum(j,0),1]<0))&(u>1.15));L.append(np.c_[c[f],y[f],np.where(j<0,60.,np.minimum(u,60))][ok])
    return lo,(nx,nz),np.vstack(L)
def zone(nom,fichier,dec):
    t0=time.time();d,T=lire(fichier);R=Rayons(T);lo,(nx,nz),S=sols(T,R,nom in('gare','faubourgs','marche','jardins','conservatoire','memoire','cadran','archives','grande_porte','forges','marteaux','fleuve','repaire','forage','plafonds'));ouvert=nom in('dunes','arene');X=lo[0]+S[:,0]+.5;Z=lo[2]+S[:,1]+.5;Y=S[:,2];H=S[:,3];Q=np.stack([X,Y,Z],1);SA=sorted(d['salles'],key=lambda s:not s['secret'])
    qui=np.full(len(S),-1)
    for k,s in enumerate(SA):i=np.all(np.abs(Q+(0,.5,0)-s['o'])<np.array(s['t'])/2,1)&(qui<0);qui[i]=k
    # ce que Soren peut atteindre : marcher, tomber, grimper, sauter
    tri=cKDTree(Q*(1,.0001,1));vu=np.zeros(len(S),bool);front=[]
    for s in SA:
        e=np.linalg.norm((Q-s['depart'])*(1,.7,1),axis=1);k=e.argmin()
        if e[k]<4:front.append(k)
        else:print('   départ loin du sol',s['code'],round(e[k],1))
    for q in d.get('reprises',[]):e=np.linalg.norm((Q-q)*(1,.7,1),axis=1);front.append(e.argmin())
    front=np.unique(front);vu[front]=True;A_,B_=[],[]
    portee=5.2
    while len(front):
        V=tri.query_ball_point(Q[front]*(1,.0001,1),portee);a=np.repeat(front,[len(v) for v in V]);b=np.concatenate([np.array(v,int) for v in V]) if len(V) else np.zeros(0,int);k=(a!=b);a,b=a[k],b[k]
        dy=Y[b]-Y[a];dist=np.hypot(X[b]-X[a],Z[b]-Z[a]);k=(dy<np.where(dist<1.7,4.3,2.4))&(dy>-30)&((dist<1.5)|~vu[b]);a,b,dy,dist=a[k],b[k],dy[k],dist[k]
        haut=np.maximum(Y[a],Y[b])+.95;k=(haut-Y[a]<H[a])&(haut-Y[b]<H[b]);a,b,haut=a[k],b[k],haut[k]
        o=np.c_[X[a]+.013,haut,Z[a]+.007];e=np.c_[X[b]+.013,haut,Z[b]+.007]-o;l=np.linalg.norm(e,axis=1)+1e-9;i,t=R(o,e/l[:,None]) if len(o) else (np.zeros(0,int),np.zeros(0));k=(i<0)|(t>l);a,b=a[k],b[k];A_.append(a);B_.append(b)
        n=np.unique(b[~vu[b]]);vu[n]=True;front=n
    A_,B_=np.concatenate(A_),np.concatenate(B_)
    # entre deux salles : à celle dont on vient, sans s'étaler dans le désert
    loin=np.where(qui>=0,0.,1e9);dist=np.hypot(X[B_]-X[A_],Z[B_]-Z[A_])+np.abs(Y[B_]-Y[A_])*.5
    for _ in range(60):
        k=(loin[A_]+dist<loin[B_]-1e-6)&(qui[B_]!=qui[A_])|(loin[A_]+dist<loin[B_]-1e-6);k&=(loin[B_]>0)&(loin[A_]+dist<(6. if ouvert else 60.))
        if not k.any():break
        o=np.argsort(-(loin[A_]+dist)[k]);loin[B_[k][o]]=(loin[A_]+dist)[k][o];qui[B_[k][o]]=qui[A_[k][o]]
    ok=vu&(qui>=0);print(nom,'triangles',len(T),'sols',len(S),'atteints',int(vu.sum()),'gardés',int(ok.sum()),round(time.time()-t0,1),'s')
    # passages : là où l'on passe d'une salle à l'autre
    a,b=A_[ok[A_]&ok[B_]],B_[ok[A_]&ok[B_]];k=qui[a]!=qui[b];a,b=a[k],b[k];PA=[]
    ka=np.minimum(qui[a],qui[b])*1000+np.maximum(qui[a],qui[b])
    for v in np.unique(ka):
        i=ka==v;m=(Q[a[i]]+Q[b[i]])/2;t=cKDTree(m);g=np.full(len(m),-1);n=0
        for j in range(len(m)):
            if g[j]<0:
                p=[j];g[j]=n
                while p:
                    for w in t.query_ball_point(m[p.pop()],7.):
                        if g[w]<0:g[w]=n;p.append(w)
                n+=1
        for j in sorted(range(n),key=lambda j:-(g==j).sum())[:2]:      # deux au plus par paire de salles, les plus larges
            q=m[g==j]
            if len(q)<.15*(g>=0).sum() and n>1:continue
            c=q[np.linalg.norm(q-q.mean(0),axis=1).argmin()];PA.append((SA[v//1000]['code'],SA[v%1000]['code'],(c+(0,1.2,0)+dec).round(2).tolist(),len(q)))
    return dict(nom=nom,SA=SA,Q=Q,H=H,qui=qui,ok=ok,S=S,lo=lo,n=(nx,nz),dec=np.array(dec),PA=PA)
def nappes(z,k):
    """les sols d'une salle, séparés là où la hauteur saute"""
    i=np.flatnonzero(z['ok']&(z['qui']==k));S=z['S'][i];c={}
    for j,(x,y,h) in enumerate(S[:,:3]):c.setdefault((int(x),int(y)),[]).append(j)
    p=np.arange(len(i))
    def r(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for (x,y),l in c.items():
        for v in((x+1,y),(x,y+1),(x+1,y+1),(x-1,y+1)):
            for a in l:
                for b in c.get(v,()):
                    if abs(S[a,2]-S[b,2])<1.25:p[r(a)]=r(b)
    g=np.array([r(a) for a in range(len(i))]);return [(S[g==u],z['H'][i][g==u]) for u in np.unique(g)] if len(i) else []
def forme(S,H,bati,petit):
    """une nappe -> sol triangulé, murs, contours. Rend None si c'est trop petit"""
    if len(S)<petit:return None
    m=3;x0,z0=int(S[:,0].min())-m,int(S[:,1].min())-m;w,h=int(S[:,0].max())-x0+m+1,int(S[:,1].max())-z0+m+1;M=np.zeros((w,h));Y=np.zeros((w,h));ix,iz=S[:,0].astype(int)-x0,S[:,1].astype(int)-z0;M[ix,iz]=1
    np.add.at(Y,(ix,iz),S[:,2]);n=np.zeros((w,h));np.add.at(n,(ix,iz),1);Y/=np.maximum(n,1)
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((3,3)));f=n>0;s=1.1;YS=gaussian_filter(np.where(f,Y,0),s)/np.maximum(gaussian_filter(f*1.,s),1e-4);YL=gaussian_filter(np.where(f,Y,0),4)/np.maximum(gaussian_filter(f*1.,4),1e-9);YS=np.where(gaussian_filter(f*1.,s)>.02,YS,YL)
    e=6;G=cv2.resize(M.astype('f4'),(h*e,w*e),interpolation=cv2.INTER_NEAREST);G=cv2.GaussianBlur(G,(0,0),e*(.55 if bati else 1.15));B=(G>(.60 if bati else .55)).astype('u1')      # les salles voisines ne se touchent pas : un jour les sépare
    C,hi=cv2.findContours(B.T.copy(),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if not C:return None
    P2=[];trous=[]
    for c,q in zip(C,hi[0]):
        ar=cv2.contourArea(c)/e/e
        if ar<(min(petit*.6,1.2 if petit<=5 else 99) if q[3]<0 else 14):continue
        a=cv2.approxPolyDP(c,e*(.32 if bati else .42),True)[:,0].astype(float)
        if len(a)<3:continue
        P2.append((a+.5)/e);trous.append(q[3]>=0)
    if not P2:return None
    pts=np.vstack(P2);seg=[];o=0;T_=[]
    for a,t in zip(P2,trous):
        n_=len(a);seg+=[(o+j,o+(j+1)%n_) for j in range(n_)];o+=n_
        if t:
            # un point sûr dans le trou
            K=np.zeros((w*e+2,h*e+2),'u1');cv2.fillPoly(K,[np.round(a[:,::-1]*e).astype(np.int32)],1);D=cv2.distanceTransform(K,cv2.DIST_L2,3);j=np.unravel_index(D.argmax(),D.shape);T_.append((j[0]/e,j[1]/e))
    d=dict(vertices=pts,segments=np.array(seg))
    if T_:d['holes']=np.array(T_)
    relief=(YS[f]-YS[f].mean()).std()>.35
    try:r=triangle.triangulate(d,'pq20a%d'%(10 if relief else 90))
    except Exception as x:print('triangle',x);return None
    v=r['vertices'];t=r['triangles']
    ech=lambda q:cv2.remap(YS.astype('f4'),(q[:,1:2]-.5).astype('f4'),(q[:,0:1]-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0]
    mur=float(np.clip(np.median(np.minimum(H,16))*.42,2.4,5.6));mur=3.2 if np.median(H)>50 else mur
    XY=lambda q:np.c_[q[:,0]+x0,ech(q),q[:,1]+z0];boucles=[]
    for a in P2:
        # le contour suit le relief : on le redécoupe
        b=[]
        for j in range(len(a)):
            u,w_=a[j],a[(j+1)%len(a)];k=max(1,int(np.ceil(np.linalg.norm(w_-u)/(3. if relief else 40.))));b+=[u+(w_-u)*q/k for q in range(k)]
        boucles.append(XY(np.array(b)))
    return dict(v=XY(v),t=t,boucles=boucles,mur=mur,aire=len(S))
if __name__=='__main__':
    SORTIE=dict(salles=[],passages=[],liaisons=LIAISONS);tv=tt=0
    for nom,fi,dec in ZONES:
        z=zone(nom,fi,dec)
        for k,s in enumerate(z['SA']):
            N=nappes(z,k);L=[]
            grand=max([len(a) for a,_ in N] or [0])
            for a,h in N:
                f=forme(a,h,nom!='grottes' and not(nom=='dunes' and s['code'][0] in 'eds'),min(5,grand) if s['secret'] else 420 if nom in('faubourgs','jardins','cadran','grande_porte') else 60 if nom in('gare','marche','conservatoire','memoire') else 30 if nom=='archives' else 5 if nom=='plafonds' else max(9,min(24,grand*.02)))
                if f:L.append(f)
            if not L:
                # un recoin minuscule : une dalle à six côtés, là où l'on se tient
                a=np.arange(6)*np.pi/3;d=np.array(s['depart']);q=d-[z['lo'][0],0,z['lo'][2]]+np.c_[np.cos(a)*1.7,a*0,np.sin(a)*1.7];L=[dict(v=np.vstack([q,q.mean(0)]),t=np.array([(i,(i+1)%6,6) for i in range(6)]),boucles=[q],mur=2.4)];print('   minuscule',s['code'])
            o=np.array([z['lo'][0],0,z['lo'][2]])+z['dec']
            for f in L:tv+=len(f['v']);tt+=len(f['t'])
            tout=np.vstack([f['v'] for f in L])+o;c=(tout.min(0)+tout.max(0))/2
            SORTIE['salles'].append(dict(code=s['code'],nom=s['nom'],zone=nom,secret=s['secret'],centre=c.round(2).tolist(),depart=(np.array(s['depart'])+z['dec']).round(2).tolist(),nappes=[dict(v=(f['v']+o).round(2).tolist(),t=f['t'].tolist(),b=[(q+o).round(2).tolist() for q in f['boucles']],mur=round(f['mur'],2)) for f in L]))
        SORTIE['passages']+=[(a,b,p) for a,b,p,n in z['PA']];print('   passages',[(a,b) for a,b,p,n in z['PA']])
    json.dump(SORTIE,open('/tmp/plan.json','w'));print('salles',len(SORTIE['salles']),'sommets',tv,'triangles',tt,os.path.getsize('/tmp/plan.json'))
