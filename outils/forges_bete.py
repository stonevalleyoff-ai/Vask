"""La Couveuse : la bête que le foret a réveillée sous les Forges. Un corps de taupe énorme, une gueule large et basse, et des orgues de basalte qui lui poussent sur le dos.
Endormie, elle passe pour un rocher du lac. Repère : l'avant vers +z, le niveau de la braise à y = 0. Écrit dans le dictionnaire de forges_scene.py."""
import math,numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
def faire(FO,prisme,MAT,PI=math.pi):
    V=lambda *a:np.array(a,float);h=.28;lo=V(-13,-3.5,-17);hi=V(13,10.5,19);ax=[np.arange(lo[i],hi[i],h) for i in range(3)];X,Y,Z=[a.astype('f4') for a in np.meshgrid(*ax,indexing='ij')];F=np.full(X.shape,-9.,'f4')
    def sm(a,b,k):t=np.clip(.5+.5*(a-b)/k,0,1);return b+(a-b)*t+k*t*(1-t)
    def boule(c,r,k=.9,lac=0.,tan=0.,p=2.):
        nonlocal F
        dx,dy,dz=X-c[0],Y-c[1],Z-c[2];ca,sa=math.cos(lac),math.sin(lac);x,z=dx*ca-dz*sa,dx*sa+dz*ca;ct,st=math.cos(tan),math.sin(tan);y,z=dy*ct-z*st,dy*st+z*ct;q=((np.abs(x)/r[0])**p+(np.abs(y)/r[1])**p+(np.abs(z)/r[2])**p)**(1/p);F=sm(F,(1-q)*min(r),k)
    def membre(P,R,k=.8):
        nonlocal F
        for a,b,ra,rb in zip(P[:-1],P[1:],R[:-1],R[1:]):
            a,b=V(*a),V(*b);u=b-a;t=np.clip(((X-a[0])*u[0]+(Y-a[1])*u[1]+(Z-a[2])*u[2])/u.dot(u),0,1);F=sm(F,ra+(rb-ra)*t-np.sqrt((X-a[0]-t*u[0])**2+(Y-a[1]-t*u[1])**2+(Z-a[2]-t*u[2])**2),k)
    boule((0,.4,-4.5),(7.4,6.4,9.8),1.,0,0,2.3);boule((.4,2.6,2.6),(6.6,5.1,5.2),1.4,.1);boule((-1.,1.8,-11),(5.,4.2,5.),1.2)      # la croupe, la bosse des épaules
    membre([(0,2.8,5.5),(.2,2.7,9.),(.1,2.3,11.)],[3.9,3.1,2.9],1.2)
    boule((0,2.35,12.6),(3.15,2.15,3.9),.7,0,.06,2.6);boule((0,1.9,15.9),(2.75,1.45,2.3),.7,0,.1,2.8)                               # le crâne large, le mufle
    boule((.15,.35,14.2),(2.75,1.0,3.7),.25,.03,-.05,2.8)                                                                           # la mâchoire, un peu de travers
    for s in(-1,1):
        boule((s*1.75,4.5,12.4),(1.35,.70,1.5),.35,s*-.35,.25);boule((s*1.15,3.0,17.2),(.62,.5,.7),.35)                             # l'arcade, les narines
        boule((s*3.1,1.9,10.6),(1.3,1.7,1.7),.6)                                                                                    # le muscle de la mâchoire
    boule((2.35,4.6,11.9),(.55,1.0,.8),.3,0,-.5);boule((-2.2,4.35,11.7),(.5,.55,.7),.3)                                            # une corne, l'autre cassée
    PAT=[[(5.2,3.,4.),(9.0,4.2,7.2),(8.3,1.6,12.),(7.7,.7,13.9)],[(-5.2,2.8,3.4),(-9.3,3.5,5.2),(-9.9,1.3,9.8),(-9.7,.5,11.8)]]
    GR=[]
    for P in PAT:
        membre(P,[2.9,2.3,1.75,1.5],1.1);m=V(*P[-1]);d=V(*P[-1])-V(*P[-2]);d[1]=0;d/=np.linalg.norm(d);s=np.cross(d,V(0,1,0));boule(m+d*.3,(2.1,1.,1.8),.6)
        for q,l in((-1.5,2.7),(-.5,3.4),(.55,3.2),(1.5,2.4)):o=m+s*q+d*1.1+V(0,.25,0);GR.append((o,d+s*q*.16,l))
    for s in(-1,1):membre([(s*5.,1.5,-9.),(s*8.6,2.2,-8.),(s*8.6,.2,-4.6)],[2.7,2.,1.5],1.)
    # les narines et l'orbite, en creux ; puis de gros plis
    for s in(-1,1):
        for c,r in(((s*1.15,3.1,17.75),.36),((s*2.35,3.9,13.7),1.0)):F=-sm(-F,r-np.sqrt((X-c[0])**2+(Y-c[1])**2+(Z-c[2])**2),.18)
    F=-sm(-F,.20-np.abs(Y-1.02-.03*(Z-14)+.10*np.sin(X*2.1)) -np.maximum(0,11.4-Z)*.6,.12)                                            # la fente de la gueule
    g=np.random.default_rng(12);B=g.random([int((hi[i]-lo[i])/2.1)+4 for i in range(3)]).astype('f4');F+=(map_coordinates(B,[(X-lo[0])/2.1+1,(Y-lo[1])/2.1+1,(Z-lo[2])/2.1+1],order=2)-.5)*1.05*np.clip((11.5-Z)/5+.25,.25,1)
    F+=.16*np.sin(Z*2.6+.5*X)*np.exp(-((Z-7.5)/2.4)**2);F=gaussian_filter(F,.6);v,f,_,_=marching_cubes(F,0.,spacing=(h,)*3);v=v+lo;f=f[:,::-1]
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_count=15000);n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(n,f[:,i],c)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);G=lambda P:map_coordinates(F,((P-lo)/h).T,order=1,mode='nearest')
    if (G(v-n*.3)-G(v+n*.3)).mean()<0:f=f[:,::-1];n=-n
    l=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
    bas=1-l(.2,3.6,v[:,1]);tete=l(8.5,11.,v[:,2]);mu=l(14.5,17,v[:,2]);ve=1-l(-.3,.5,n[:,1]);b=F-gaussian_filter(F,3.);cr=np.clip(G(v)*0+map_coordinates(gaussian_filter(F,3.),((v-lo)/h).T,order=1)*1.3,-1,1)
    C=V(.245,.205,.235)*(1-bas[:,None]*.25)+V(.05,.018,.0)*ve[:,None];C=C*(1-.30*np.clip(cr,0,1)[:,None]);C=C+(V(.33,.265,.265)-C)*(mu*.45)[:,None]
    gueule=np.exp(-((v[:,1]-1.02)/.55)**2)*l(11.,12.5,v[:,2]);feu=np.clip(.15+.75*bas*(1-.5*tete)+.45*ve*(1-tete)+.35*np.clip(cr,0,1)+.9*gueule,0,1)*(1-.5*mu*(1-gueule));feu*=1-.65*l(4.5,7.5,v[:,1])
    bouge=np.exp(-((v[:,2]+1.5)/7.5)**2)*l(.5,4.5,v[:,1])
    P=[v];N=[n];K=[np.c_[C,feu]];U=[np.zeros((len(v),2))];W=[np.c_[bouge,np.zeros(len(v))]];I=[f];k=len(v)
    # ce qui bouge avec quoi : la tête, la mâchoire, la patte droite, la gauche (shaders/couveuse.gdshader)
    def poids(p):
        x,y,z=p[:,0],p[:,1],p[:,2];a=np.abs(x);br=np.maximum(l(5.2,8.,a)*l(1.5,5.,z),l(8.,10.,z)*l(4.3,5.1,a));te_=l(6.,10.5,z)*(1-l(4.,5.,a));fente=1.02+.03*(z-14)-.10*np.sin(x*2.1);return np.c_[te_,l(10.4,12.2,z)*(y<fente)*(a<4.6),br*(x>0),br*(x<0)]
    Q_=[poids(v)]
    def coller(M,bg,feu=0.,oeil=0.,q=None):
        nonlocal k
        p,nn,cc,uu,ww,ff=M.fini();cc=cc.copy();cc[:,3]=feu;P.append(p);N.append(nn);K.append(cc);U.append(uu);W.append(np.c_[bg if np.ndim(bg) else np.full(len(p),bg),np.full(len(p),oeil)]);I.append(ff[:,::-1]+k);k+=len(p);w_=poids(p);w_[:,1]=0;Q_.append(w_ if q is None else np.tile(np.array(q,float),(len(p),1)))
    # les orgues du dos : couchées vers l'arrière, plus hautes sur l'échine
    M=FO.M();fx=lambda x,z:next((y for y in np.arange(10.,-1,-.15) if G(np.array([[x,y,z]]))[0]>0),None);BG=[]
    for i in range(150):
        x,z=g.normal()*3.1,g.uniform(-14.,6.2);y=fx(x,z)
        if y is None or y<2.2 or any((x-a)**2+(z-b)**2<(r+.42)**2 for a,b,r in BG):continue
        r=g.uniform(.45,1.0)*(1.15-.09*abs(x));e=(1-min(1,abs(x)/6.))*(.35+.65*math.exp(-((z+2.5)/6.)**2));H=.9+e*g.uniform(2.2,5.2);BG.append((x,z,r));d=V(x*.10+g.normal()*.06,1,-.42-.02*(z+4)+g.normal()*.06);prisme(M,(x,y-.9,z),d,r,H+.9,FO.ton(['#37313d','#4e4650','#29252f'][int(g.integers(3))],g.uniform(.72,.98)),MAT,int(g.integers(5,7)),g.uniform(0,6),3.,.13)
    p=np.concatenate(M.P);coller(M,np.exp(-((p[:,2]+1.5)/7.5)**2)*.95)
    # des écailles de pierre, en rangs cassés : sur la nuque, le front et les épaules
    M=FO.M()
    for i in range(210):
        z=g.uniform(4.,16.6);x=g.normal()*(2.9 if z<9 else 1.35);y=fx(x,z)
        if y is None or y<2.4 or (z>11.5 and abs(abs(x)-2.05)<1.0 and z<15.) or any((x-a)**2+(z-b)**2<(r*.8+.34)**2 for a,b,r in BG):continue
        r=g.uniform(.34,.80)*(1. if z<11 else .72);BG.append((x,z,r));e=.12;n_=V(G(np.array([[x-e,y,z]]))[0]-G(np.array([[x+e,y,z]]))[0],.35*abs(G(np.array([[x,y-e,z]]))[0]-G(np.array([[x,y+e,z]]))[0])+.05,G(np.array([[x,y,z-e]]))[0]-G(np.array([[x,y,z+e]]))[0]);n_[1]=abs(G(np.array([[x,y-e,z]]))[0]-G(np.array([[x,y+e,z]]))[0]);prisme(M,(x,y-.25,z),n_+V(0,.0,-.10),r,.25+r*g.uniform(.28,.62),FO.ton(['#4a3f4c','#3b3340','#5c4e57'][int(g.integers(3))],g.uniform(.85,1.1)),MAT,int(g.integers(5,8)),g.uniform(0,6),3.,.11,bas=1.25)
    p=np.concatenate(M.P);coller(M,np.exp(-((p[:,2]+1.5)/7.5)**2)*.9)
    # les griffes, en tisonnier : sombres au talon, rouges au bout
    for c in(0,1):
        M=FO.M()
        for o,d,L in GR[c*4:c*4+4]:d=d/np.linalg.norm(d);t=np.linspace(0,1,6);Q=[o+d*L*q+V(0,1,0)*(.55*math.sin(PI*q*.9)-.75*q*q) for q in t];FO.tube(M,Q,[.60,.62,.54,.42,.27,.04],'#55443f',MAT,7)
        coller(M,0.,.0,0.,(0,0,1-c,c))
    for dn in(-1,1):
        M=FO.M()
        for s in(-1,1):
            for q in range(7):
                if (-1 if q%2 else 1)!=dn:continue
                z=12.9+q*.62;x=s*(2.55-.07*q*q*.9);L=.62+.42*(q in(2,5));FO.tube(M,[V(x,1.02-dn*.1,z),V(x+s*.10,1.02+dn*L*.5,z+.03),V(x+s*.02,1.02+dn*L,z+.10)],[.20,.15,.02],'#a5917e',MAT,5)
        coller(M,0.,0.,0.,(1,1 if dn>0 else 0,0,0))
    # les yeux : une calotte, avec sa place en uv
    for s in(-1,1):
        o=V(s*2.05,3.72,13.5);d=V(s*.62,.60,.50);d/=np.linalg.norm(d);x=np.cross(V(0,1,0),d);x/=np.linalg.norm(x);y=np.cross(d,x);p=[];nn=[];uu=[];ff=[];n1,n2=10,16
        for i in range(n1+1):
            for j in range(n2):a=i/n1*1.35;b=j*2*PI/n2;q=d*math.cos(a)+(x*math.cos(b)+y*math.sin(b))*math.sin(a);p.append(o+q*.98);nn.append(q);uu.append((math.sin(a)*math.cos(b)*1.03,math.sin(a)*math.sin(b)*1.03))
        for i in range(n1):
            for j in range(n2):a0,a1,b0,b1=i*n2+j,i*n2+(j+1)%n2,(i+1)*n2+j,(i+1)*n2+(j+1)%n2;ff+=[(a0,b0,b1),(a0,b1,a1)]
        M=FO.M();M.add(p,nn,'#3b2f38',MAT,ff,uu);coller(M,0.,.0,1.,(1,0,0,0))
    # la gueule s'ouvre pour de vrai : la peau est fendue le long des lèvres, et tapissée de braise à l'intérieur
    f=I[0];q=Q_[0];bas_=q[:,1]>0;z=P[0][:,2];m=bas_[f].any(1)&~bas_[f].all(1)&(z[f].max(1)>10.9);ids=np.unique(f[m][bas_[f[m]]]);n0=len(P[0]);dup=np.full(n0,-1);dup[ids]=np.arange(len(ids))
    bords=[(t[i],t[(i+1)%3]) for t in f[m] for i in range(3) if bas_[t[i]] and bas_[t[(i+1)%3]]]
    pp,nn,cc,uu,ww=[x[0][ids] for x in(P,N,K,U,W)];qq=q[ids].copy();qq[:,1]=0
    ft=f[m].copy();ft=np.where(bas_[ft],k+dup[ft],ft);I[0]=f[~m];I.append(ft);P.append(pp);N.append(nn);K.append(cc);U.append(uu);W.append(ww);Q_.append(qq);k+=len(ids)
    axe=lambda p,d:V(0.,1.02+.03*(p[2]-14)+d,min(max(p[2]-.5*abs(p[0])*.3,10.8),16.4))
    for haut in(1,0):
        L=[];T=[]
        for i,j in bords:
            a,b=P[0][i],P[0][j];c,d=axe(b,.30 if haut else -.30),axe(a,.30 if haut else -.30);o=len(L);L+=[a,b,c,d];T+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+2,o+1),(o,o+3,o+2)]
        L=np.array(L);T=np.array(T);w_=poids(L);w_[:,1]=0 if haut else l(10.4,12.2,L[:,2]);w_[:,2:]=0;prof=np.tile([0,0,1,1],len(L)//4);P.append(L);N.append(np.tile(V(0,-1. if haut else 1.,0),(len(L),1)));K.append(np.c_[np.tile(V(.15,.045,.05),(len(L),1)),(.35+.55*prof) if haut else (.55+.55*prof)]);U.append(np.zeros((len(L),2)));W.append(np.zeros((len(L),2)));Q_.append(w_);I.append(T+k);k+=len(L)
    print('lèvres',len(bords),'bords')
    P,N,K,U,W,I=[np.concatenate(a) for a in(P,N,K,U,W,I)];global POIDS;POIDS=np.concatenate(Q_).astype('f4');print('bête',len(I),'triangles');return P.astype('f4'),N.astype('f4'),K.astype('f4'),U.astype('f4'),W.astype('f4'),I.astype('i4')
