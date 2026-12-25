# ======== sculpture : champ de distance fondu, puis maillage. Tout se modélise côté gauche (x>0), le droit est son miroir.
import numpy as np
from skimage.measure import marching_cubes
from mathutils.bvhtree import BVHTree
class Champ:
    def __init__(s,lo,hi,pas):
        s.pas=pas;s.lo=np.array([-pas*2,lo[1],lo[2]],float);s.n=np.ceil((np.array(hi)-s.lo)/pas).astype(int)+1;s.d=np.full(s.n,.6,'f4')
    def boite(s,lo,hi):
        a=np.clip(np.floor((np.array(lo)-s.lo)/s.pas).astype(int),0,s.n-1);b=np.clip(np.ceil((np.array(hi)-s.lo)/s.pas).astype(int)+1,1,s.n)
        g=[s.lo[i]+s.pas*np.arange(a[i],b[i]) for i in range(3)];X,Y,Z=np.meshgrid(*g,indexing='ij');X=np.abs(X);return tuple(slice(a[i],b[i]) for i in range(3)),np.stack([X,Y,Z],-1).astype('f4')
    def fond(s,sl,d,k,op):
        o=s.d[sl]
        if op=='-':d=-d;h=np.clip(k-np.abs(o-d),0,None)/k;s.d[sl]=np.maximum(o,d)+h*h*k*.25
        else:h=np.clip(k-np.abs(o-d),0,None)/k;s.d[sl]=np.minimum(o,d)-h*h*k*.25
    def cap(s,a,b,ra,rb,k=.06,plat=None,op='+'):
        """capsule de a vers b ; plat=(axe,facteur) l'écrase le long de cet axe"""
        a,b=np.array(a,float),np.array(b,float);m=max(ra,rb)+k+s.pas*2;sl,P=s.boite(np.minimum(a,b)-m,np.maximum(a,b)+m)
        q=P-a;ab=b-a;t=np.clip((q@ab)/(ab@ab+1e-9),0,1);e=q-t[...,None]*ab;f=1
        if plat:
            u=np.array(plat[0],float);u/=np.linalg.norm(u);f=plat[1];c=e@u;e=e+(c/f-c)[...,None]*u
        s.fond(sl,(np.linalg.norm(e,axis=-1)-(ra+(rb-ra)*t))*min(1,f),k,op)
    def ell(s,c,r,k=.08,rot=None,op='+'):
        c,r=np.array(c,float),np.array(r,float);m=max(r)+k+s.pas*2;sl,P=s.boite(c-m,c+m);q=P-c
        if rot is not None:q=q@np.array(Euler([rad(a) for a in rot]).to_matrix())
        k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1)+1e-6;s.fond(sl,k0*(k0-1)/k1,k,op)
    def chaine(s,ps,rs,k=.05,plat=None):
        for i in range(len(ps)-1):s.cap(ps[i],ps[i+1],rs[i],rs[i+1],k,plat)
    def bruit(s,amp,ech,graine=0):
        """relief fin, pour casser le lisse"""
        r=np.random.default_rng(graine);n=(np.array(s.n)*s.pas/ech).astype(int)+4;g=r.normal(size=n)
        from scipy.ndimage import map_coordinates
        bande=np.abs(s.d)<.05;i=np.argwhere(bande);s.d[bande]+=map_coordinates(g,(i*s.pas/ech+1).T,order=3,mode='nearest').astype('f4')*amp
    def maille(s,nom,mt,couleur,lisse=2,tordu=0):
        v,f,_,_=marching_cubes(s.d,0,spacing=(s.pas,)*3);v=v+s.lo;
        # moitié gauche, puis miroir soudé
        me=bpy.data.meshes.new(nom);me.from_pydata(v.tolist(),[],f[:,::-1].tolist());import bmesh;bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(-1,0,0),clear_outer=True,dist=s.pas*.3)
        bmesh.ops.mirror(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],axis='X',merge_dist=s.pas*.4)
        for _ in range(lisse):bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.update()
        if tordu:
            # la symétrie parfaite trahit la machine : on bosselle chaque côté différemment
            n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.zeros(n*3);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3);P=P+N*((bru(P+7.3,.30)-.5)*tordu+(bru(P+3.1,.11)-.5)*tordu*.35)[:,None];me.vertices.foreach_set('co',P.ravel());me.update()
        o=add(me,nom,mt);peindre(o,couleur);s.bvh=BVHTree.FromPolygons([w.co for w in me.vertices],[p.vertices for p in me.polygons]);return o
def peindre(o,fn):
    me=o.data;n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);Nn=np.zeros(n*3);me.vertices.foreach_get('normal',Nn);Nn=Nn.reshape(-1,3)
    M4=np.array(o.matrix_world);P=P@M4[:3,:3].T+M4[:3,3];C=np.zeros((n,4),'f4');q=np.asarray(fn(P,Nn));C[:,:q.shape[1]]=np.clip(q,0,1)
    a=me.color_attributes.new('teinte','FLOAT_COLOR','POINT');a.data.foreach_set('color',C.ravel())
_G=np.random.default_rng(8).random((32,32,32))
def bru(P,e):
    from scipy.ndimage import map_coordinates
    return map_coordinates(_G,((P/e+100)%32).T,order=1,mode='wrap')
mel=lambda a,b,t:np.asarray(a)*(1-t[:,None])+np.asarray(b)*t[:,None]
pas_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def matiere_peinte(nom,rough=.7,coat=0,bump=.35,ech=60,dirt=.6,spec=.3,emis=0):
    """peau dont la couleur vient de l'attribut peint, avec grain et creux sombres"""
    m=bpy.data.materials.new(nom);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];a=N.new('ShaderNodeAttribute');a.attribute_name='teinte'
    tc=N.new('ShaderNodeTexCoord');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=ech;no.inputs['Detail'].default_value=5;L.new(tc.outputs['Object'],no.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange');L.new(no.outputs[0],mr.inputs[0]);mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.72;mr.inputs[4].default_value=1.18
    vm=N.new('ShaderNodeVectorMath');vm.operation='SCALE';L.new(a.outputs['Color'],vm.inputs[0]);L.new(mr.outputs[0],vm.inputs['Scale'])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.10;ao.samples=6;r2=N.new('ShaderNodeMapRange');L.new(ao.outputs['AO'],r2.inputs[0]);r2.inputs[1].default_value=.25;r2.inputs[2].default_value=.8;r2.inputs[3].default_value=dirt;r2.inputs[4].default_value=0
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(r2.outputs[0],mx.inputs[0]);L.new(vm.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.018,.014,.016,1);L.new(mx.outputs[2],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat;p.inputs['Specular IOR Level'].default_value=spec
    L.new(a.outputs['Color'],p.inputs['Emission Color'])
    if emis:p.inputs['Emission Strength'].default_value=emis
    else:ml=N.new('ShaderNodeMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=1.5;L.new(a.outputs['Alpha'],ml.inputs[0]);L.new(ml.outputs[0],p.inputs['Emission Strength'])
    if bump:b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.012;L.new(no.outputs[0],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal'])
    return m
M['peau']=matiere_peinte('peau');M['poil']=matiere_peinte('poil',rough=.85,bump=.2,ech=90,dirt=.5)
M['verre']=mat('verre',(.10,.40,.36),rough=.12,wear=1,wcol=(.74,1.,.93),wmetal=0,dirt=.15,coat=1)
M['verreclair']=mat('verreclair',(.34,.72,.64),rough=.1,wear=1,wcol=(.9,1.,.97),wmetal=0,dirt=.1,coat=1)
M['ambre']=mat('ambre',(1,.52,.06),emit=1.6);M['noir']=mat('noir',(.012,.011,.013),rough=.25,coat=.6,dirt=0);M['corne']=mat('corne',(.34,.27,.19),rough=.4,wear=.6,wcol=(.62,.52,.38),wmetal=0,dirt=.8,coat=.2)
def cristal(nom,rough=.07,emis=.05):
    m=matiere_peinte(nom,rough=rough,coat=1,bump=0,ech=9,dirt=.25,spec=.8,emis=emis);nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket
    b=N.new('ShaderNodeBevel');b.inputs[0].default_value=.010;b.samples=6;g=N.new('ShaderNodeNewGeometry');v=N.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';L.new(b.outputs[0],v.inputs[0]);L.new(g.outputs['Normal'],v.inputs[1])
    r=N.new('ShaderNodeMapRange');L.new(v.outputs['Value'],r.inputs[0]);r.inputs[1].default_value=.992;r.inputs[2].default_value=.93;x=N.new('ShaderNodeMix');x.data_type='RGBA';L.new(r.outputs[0],x.inputs[0]);L.new(src,x.inputs[6]);x.inputs[7].default_value=(.30,.66,.58,1);L.new(x.outputs[2],p.inputs['Base Color']);return m
M['cristal']=cristal('cristal')
V0,V1,V2=(.006,.050,.062),(.022,.185,.180),(.30,.74,.62)
def teinte_verre(o,t0,clair=0):
    """t0(P) : 0 à la racine, 1 à la pointe"""
    me=o.data;C=[]
    for p in me.polygons:
        for i in p.vertices:C.append(i)
    def fn(P,N):
        t=np.clip(t0(P)+clair,0,1);k=.82+.36*bru(P,.09)[:,None];return np.where(t[:,None]<.5,mel(np.tile(V0,(len(P),1)),V1,t*2),mel(np.tile(V1,(len(P),1)),V2,t*2-1))*k
    peindre(o,fn)
RG=random.Random(5)
def eclat(p,d,lon,larg,mt='verre',n=5,nom='eclat',enfonce=.18,plat=.72):
    """cristal à facettes, planté en p dans la direction d"""
    v=[];f=[];an=[2*pi*i/n+RG.uniform(-.25,.25) for i in range(n)];r=[larg*RG.uniform(.8,1.15) for _ in an]
    for z,e in((-enfonce,.75),(.42,1.),(.78,.55)):
        for a,q in zip(an,r):v.append((q*e*cos(a),q*e*sin(a)*plat,z*lon))
    v.append((larg*RG.uniform(-.25,.25),larg*RG.uniform(-.2,.2),lon));f.append(tuple(range(n))[::-1])
    for k in(0,1):
        for i in range(n):b=(i+1)%n;f.append((k*n+i,k*n+b,(k+1)*n+b,(k+1)*n+i))
    for i in range(n):f.append((2*n+i,2*n+(i+1)%n,3*n))
    v_=mt.startswith('verre');o=add(mesh(v,f),nom,'cristal' if v_ else mt,smooth=False);place(o,p,d,(0,0,RG.uniform(0,360)))
    if v_:z=V(d).normalized();q=V(p);teinte_verre(o,lambda P:((P-np.array(q))@np.array(z))/lon*.95+.06,.22 if mt=='verreclair' else 0)
    return o
PLAQUES=[]                      # (centre, normale, rayon) de chaque plaque, pour les ricochets
def plaque(p,nr,t,larg,mt='verre',ep=.03,n=6,nom='plaque',allonge=1.25):
    """écaille de verre irrégulière, posée sur la peau (normale nr, longueur le long de t)"""
    PLAQUES.append((tuple(V(p)),tuple(V(nr).normalized()),larg*(1+allonge)/2));z=V(nr).normalized();y=(V(t)-z*V(t).dot(z));y=y.normalized() if y.length>.01 else frame(z).col[1];x=y.cross(z);v=[];f=[]
    pts=[(larg*RG.uniform(.78,1.12)*cos(2*pi*i/n+.3),larg*allonge*RG.uniform(.78,1.12)*sin(2*pi*i/n+.3)) for i in range(n)]
    for h,e in((-ep*1.2,1.02),(ep*.55,1.),(ep*1.15,.72)):
        for a,b in pts:v.append(V(p)+(x*a+y*b)*e+z*h)
    c=V(p)+z*ep*1.45+x*larg*RG.uniform(-.2,.2)+y*larg*RG.uniform(-.2,.2);v.append(c)
    for k in(0,1):
        for i in range(n):b=(i+1)%n;f.append((k*n+i,k*n+b,(k+1)*n+b,(k+1)*n+i))
    for i in range(n):f.append((2*n+i,2*n+(i+1)%n,3*n))
    o=add(mesh(v,f),nom,'cristal',smooth=False);q=np.array(V(p));zz=np.array(z);yy=np.array(y);teinte_verre(o,lambda P:.30+((P-q)@zz)/ep*.10-((P-q)@yy)/larg*.18+RG.uniform(-.06,.06));return o
def ecailles(ch,centres,jeu=.085,rmax=.21,ep=.045,K=12):
    """carapace emboîtée : chaque plaque remplit sa case jusqu'à une fente de largeur jeu. centres = [(point, normale)], miroir compris"""
    C=np.array([c for c,_ in centres]);NN=np.array([n for _,n in centres])
    for i,(c,n) in enumerate(centres):
        c,n=V(c),V(n);m=frame(n);bord=[];voisins=(NN@np.array(n))>-.2;voisins[i]=False;O_=C[voisins]
        for k in range(K):
            a=2*pi*k/K+.2;d=m.col[0]*cos(a)+m.col[1]*sin(a);bon=c;r=.03
            while r<rmax:
                q,nq=touche(ch,c+d*r+n*.22,-n)
                if q is None or (q-c).length>r*1.9 or nq.dot(n)<.25:break
                if len(O_) and np.linalg.norm(O_-np.array(q),axis=1).min()<(q-c).length+jeu:break
                bon=q;r+=.010
            bord.append(bon)
        # une facette franche plutôt qu'un rond : on ne garde qu'un point sur deux, en gardant les coins
        rr=[(b-c).length for b in bord];garde=[k for k in range(K) if k%2==0 or rr[k]>max(rr[k-1],rr[(k+1)%K])*1.02];b=[bord[k] for k in garde];N_=len(b)
        if sum(rr)/K<.035:continue
        v=[p-n*.03 for p in b]+[p+n*ep*.55 for p in b]+[c.lerp(p,.74)+n*ep*1.15 for p in b]+[c+n*ep*1.4+m.col[0]*RG.uniform(-.02,.02)+m.col[1]*RG.uniform(-.02,.02)];f=[]
        for k in(0,1):
            for j in range(N_):q=(j+1)%N_;f.append((k*N_+j,k*N_+q,(k+1)*N_+q,(k+1)*N_+j))
        for j in range(N_):f.append((2*N_+j,2*N_+(j+1)%N_,3*N_))
        o=add(mesh(v,f),'plaque','cristal',smooth=False);t=RG.uniform(-.07,.07);cc=np.array(c);nn=np.array(n);yy=np.array(m.col[1]);R_=sum(rr)/K
        teinte_verre(o,lambda P:.34+t+((P-cc)@nn)/ep*.10+((P-cc)@yy)/R_*.13);PLAQUES.append((tuple(c),tuple(n),R_))
CROUTE=[]                       # plaques de la croûte : centre, normale, contour
def croute(ch,corps,densite,taille,graine=1,jeu=.05,plaies=.14):
    """croûte de verre brisé : cases de tailles très inégales, bords déchiquetés, dalles soulevées et de travers.
    densite(P,N) 0..1 : où elle pousse. taille(P) : rayon voulu. Rend (graines, rayons, ouvertes)."""
    q=np.random.default_rng(graine);me=corps.data;n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.zeros(n*3);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3)
    D=densite(P,N);R=taille(P)*q.uniform(.62,1.45,n);S=[];Q=[];NS=[]
    for i in q.permutation(n)[:26000]:
        if D[i]<.5:continue
        if S:
            d=np.linalg.norm(np.array(S)-P[i],axis=1)
            if (d<(np.array(Q)+R[i])*.72).any():continue
        S.append(P[i]);Q.append(R[i]);NS.append(N[i])
    S,Q,NS=np.array(S),np.array(Q),np.array(NS);ouv=q.random(len(S))<np.where(Q<np.median(Q),plaies*1.7,plaies*.5)
    for i in range(len(S)):
        if ouv[i]:continue
        c,n_=V(S[i]),V(NS[i]).normalized();m=frame(n_);K=int(q.integers(9,15));an=np.sort((np.arange(K)+q.uniform(-.32,.32,K))*2*pi/K);bord=[]
        for a in an:
            d=m.col[0]*cos(a)+m.col[1]*sin(a);bon=c;r=.02;lim=Q[i]*q.uniform(.92,1.35)
            while r<lim:
                p,np_=touche(ch,c+d*r+n_*.2,-n_)
                if p is None or (p-c).length>r*2 or np_.dot(n_)<.12:break
                dd=np.linalg.norm(S-np.array(p),axis=1)/Q;moi=dd[i];dd[i]=9
                if dd.min()<moi+jeu/Q[i]:break
                bon=p;r+=.011
            bord.append(bon)
        rr=np.array([(b-c).length for b in bord])
        if rr.mean()<.032:continue
        # dalle de travers : un bord se soulève, l'autre s'enfonce dans la peau
        t=q.uniform(0,2*pi);pente=q.uniform(.10,.55);ep=(.030+.16*rr.mean())*q.uniform(.7,1.5);tn=(m.col[0]*cos(t)+m.col[1]*sin(t));ht=[ep*(.55+pente*1.6*((b-c).dot(tn)/rr.max())+q.uniform(-.12,.12)) for b in bord]
        k2=q.uniform(.80,.93,K);v=[b-n_*.035 for b in bord]+[b+n_*max(.008,h) for b,h in zip(bord,ht)]+[c.lerp(b,float(k))+n_*float(max(.012,h)+ep*.30) for b,h,k in zip(bord,ht,k2)];f=[]
        for k in(0,1):
            for j in range(K):b=(j+1)%K;f.append((k*K+j,k*K+b,(k+1)*K+b,(k+1)*K+j))
        # cassure : une arête traverse la dalle, avec un pan plus haut que l'autre
        j0=int(q.integers(0,K));j1=(j0+int(q.integers(3,K-2)))%K;arc=lambda a,b_:[(a+t)%K for t in range((b_-a)%K+1)];saut=float(ep*q.uniform(.0,.7))
        for w,(a,b_) in enumerate(((j0,j1),(j1,j0))):
            ar=arc(a,b_)
            if w and saut>ep*.2:
                n0=len(v);v+=[v[2*K+t]+n_*saut for t in ar];f.append(tuple(n0+t for t in range(len(ar))))
                for t in range(len(ar)-1):f.append((2*K+ar[t],2*K+ar[t+1],n0+t+1,n0+t))
                f.append((2*K+ar[-1],2*K+ar[0],n0,n0+len(ar)-1))
            else:f.append(tuple(2*K+t for t in ar))
        o=add(mesh(v,f),'plaque','cristal',smooth=False);cc,nn,tt=np.array(c),np.array(n_),np.array(tn);t0=q.uniform(-.16,.20);R_=rr.mean()
        teinte_verre(o,lambda P:.10+t0+((P-cc)@nn)/ep*.13+((P-cc)@tt)/R_*.20+(bru(P,.05)-.5)*.30);CROUTE.append((c,n_,[b+n_*max(.0,h) for b,h in zip(bord,ht)]))
    return S,Q,ouv,NS
def meche(p,nr,sens,lon,larg,cr,mt='poil',nom='meche',leve=.35,racine=None):
    """touffe : lame effilée couchée dans le sens du poil"""
    z=V(nr).normalized();s_=V(sens);s_=(s_-z*s_.dot(z)).normalized();x=s_.cross(z);v=[];f=[];p=V(p)
    for t,w,h in((-.10,.55,-.05),(.30,1.,leve*.40),(.68,.66,leve*.75)):
        c=p+s_*lon*t+z*lon*h;v+=[c-x*larg*w,c+z*larg*.30*w,c+x*larg*w]
    v.append(p+s_*lon+z*lon*leve*.72)
    for k in(0,1):
        a=k*3
        for i in range(3):b=(i+1)%3;f.append((a+i,a+b,a+3+b,a+3+i))
    for i in range(3):f.append((6+i,6+(i+1)%3,9))
    f.append((2,1,0));o=add(mesh(v,f),nom,mt);cr=np.array(cr)*RG.uniform(.8,1.15);q=np.array(p);ax=np.array(s_);rc=np.asarray(racine(np.array([V(p)]),np.array([V(nr)])))[0][:3] if racine else cr*.55;peindre(o,lambda P,N:rc+(cr*1.25-rc)*(np.clip((P-q)@ax/lon,0,1)**1.3)[:,None]);return o
def touffe(p,nr,sens,lon,larg,cr,leve=.2,racine=None):
    z=V(nr).normalized();s_=V(sens);s_=(s_-z*s_.dot(z)).normalized();x=s_.cross(z);p=V(p);v=[];f=[];cx=RG.uniform(-.25,.25)
    for t,w,h in((-.06,.62,-.03),(.42,1.,leve*.62)):
        for i in range(4):u=(i-1.5)/1.5;v.append(p+s_*lon*t+x*larg*(w*u+cx*t)+z*(lon*h+larg*(.34-.40*u*u)))
    for i in range(3):u=(i-1)*.80;l=lon*RG.uniform(.72,1.12);v.append(p+s_*l+x*larg*(u*1.25+cx*1.6+RG.uniform(-.2,.2))+z*(lon*leve*RG.uniform(.55,1.15)))
    n=len(v);v+=[q-z*larg*.16 for q in v]
    for i in range(3):f+=[(i,i+1,i+5,i+4),(i+4,i+5,8+i)];f+=[(n+i+1,n+i,n+i+4,n+i+5),(n+i+5,n+i+4,n+8+i)]
    for a,b in((0,4),(4,8),(8,5),(5,9),(9,6),(6,10),(10,7),(7,3)):f.append((a,b,n+b,n+a))
    o=add(mesh(v,f),'meche','poil');cr=np.array(cr)*RG.uniform(.75,1.2);q=np.array(p);ax=np.array(s_);xx=np.array(x);rc=np.asarray(racine(np.array([p]),np.array([V(nr)])))[0][:3] if racine else cr*.5
    peindre(o,lambda P,N:(rc+(cr*1.3-rc)*(np.clip((P-q)@ax/lon,0,1)**1.5)[:,None])*(.80+.45*(np.sin(((P-q)@xx)/larg*9)*.5+.5))[:,None]);return o
def sym(fn,*a,**k):
    """pose à gauche et à droite"""
    global RG
    for s_ in(1,-1):
        e=RG.getstate();n0=len(ROOT);m0=len(PLAQUES);fn(*a,**k)
        if s_<0:
            for o in ROOT[n0:]:
                o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4);o.data.transform(Matrix.Diagonal((-1,1,1,1)));o.data.flip_normals()
            for i in range(m0,len(PLAQUES)):p,n,r=PLAQUES[i];PLAQUES[i]=((-p[0],p[1],p[2]),(-n[0],n[1],n[2]),r)
        else:RG.setstate(e)
def touche(ch,o,d):
    """premier point de la peau vu depuis o dans la direction d"""
    h=ch.bvh.ray_cast(V(o),V(d).normalized());return (h[0],h[1]) if h[0] is not None else (None,None)
