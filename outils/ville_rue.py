"""Un quartier de la ville où l'on marche : ses maisons, ses rues, ses lanternes, ses murs de fermeture, et la ville autour. Sert aux zones d'extérieur au nord du ravin.
Les Faubourgs ont leur propre fichier, plus ancien ; les idées sont les mêmes."""
import re,math,numpy as np,formes as FO,ville_plan as VP,ville_bati as VB,ville_zone as VZ,ville_meubles as VM,ville_monuments as VO,ville_dedans as VD
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import STRtree
V=VB.V;UP=VB.UP;MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);PI=math.pi;X1,Z1=V(1,0,0),V(0,0,1);OR='#c89a48'
d2=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1]);H=lambda p:(np.array(p,float),X1,-Z1,UP);CS=['#454e6c','#4c5574','#414966']
sol=VP.hauteur;sol1=lambda x,z:float(sol(x,z))
teinte=lambda p:CS[int(abs(math.sin(math.floor(p[0]/9)*12.9+math.floor(p[1]/9)*78.2)*43758.5)%3)]
class Quartier:
    def __init__(s,zone,anneau,dedans,cadre,autour=16.,lisiere=26.,sans=lambda b:False):
        """anneau : les coins du quartier, au milieu des îlots ; dedans(b) : d'autres maisons solides ; autour : jusqu'où les maisons sont solides ; lisiere : jusqu'où elles sont dessinées de près"""
        s.zone=zone;s.T=VZ.Tas();s.plan=VZ.plan();s.A=VB.Ville(s.plan);[b.__setitem__('no',i) for i,b in enumerate(s.A.B)];s.otees=[b for b in s.A.B if sans(b)];s.A.B=[b for b in s.A.B if not sans(b)];s.aire=Polygon(anneau);s.coll=[];s.co=[];s.portee={};s.pris=[];s.lanternes=[];s.LAMPES=[]
        s.maisons=[b for b in s.A.B if b['p'].distance(s.aire)<autour and not b['fb'] or dedans(b)];k={id(b) for b in s.maisons};s.voisines=[b for b in s.A.B if id(b) not in k and not b['fb'] and b['p'].distance(s.aire)<lisiere];s.ids=k|{id(b) for b in s.voisines+s.otees};s.C=VZ.Cartes(*cadre,sol);s.BA=s.maisons+s.voisines;s.bat=STRtree([b['p'] for b in s.BA]);s.tous=STRtree([b['p'].buffer(-.4) for b in s.BA]);s.bloc=unary_union([b['p'] for b in s.BA]);s.lamp=[];s.kios=[];s.x0,s.z0=cadre[0],cadre[1]
        s.arcs=[]
    def coin(s,p,pas=42):return f'{int((p[0]-s.x0)//pas)}_{int((p[2]-s.z0)//pas)}'
    def de_pres(s,p,f=58):n='rue_'+s.coin(p);s.portee[n]=(0,f);return s.T(n)
    def batir(s,sauf=()):
        il={}
        for b in s.BA:il.setdefault((id(b) in {id(q) for q in s.voisines},b['ilot']),[]).append(b)
        for (loin,i),L in il.items():
            n=('v' if loin else '')+str(i);c=[]
            for b in L:
                ba=min(sol1(*p) for p in b['P']);s.A.maison(s.T('pres_'+n),b,0,None if loin else c,s.lamp,ba);s.A.maison(s.T('mi_'+n),b,1,None,None,ba);s.C.bati(b['P'],b['sol']+b['H']+.4)
                if b.get('esc'):VD.kiosque(b,s.T('pres_'+n),s.T('mi_'+n),s.kios,c)
            if c:s.coll.append(VB.triangles(c))
            P=np.concatenate([b['P'] for b in L]);r=np.hypot(*(P-(P.max(0)+P.min(0))/2).T).max();f=(24 if loin else 31)+r;s.portee['pres_'+n]=(0,f);s.portee['men_'+n]=(0,27+r);s.portee['mi_'+n]=(f,0)
    def en_face(s,b,i,D):
        a=(b['P'][i]+b['ar'][0][i])/2;n=b['ar'][3][i];l=LineString([a+n*.3,a+n*D]);h=[(s.BA[k]['p'].intersection(l).distance(Point(*a)),k) for k in s.bat.query(l) if s.BA[k] is not b and s.BA[k]['p'].intersects(l)];return (a,n,*min(h)) if h else None
    def passages(s,graine,nb=8,cordes=60,hauteur=2.8,interdit=lambda p:False):
        """d'un mur à l'autre : des passages couverts à mi-hauteur, des cordes à linge, des guirlandes"""
        rg=np.random.default_rng(graine);cotes=[(b,i) for b in s.maisons for i in range(len(b['P'])) if s.A.murs(b)[1][i] and b['ar'][2][i]>2.6 and s.A.murs(b)[0][i]<b['sol']+1.];rg.shuffle(cotes);fils=0
        for b,i in cotes:
            e=s.en_face(b,i,10.5)
            if e is None:continue
            a,n,D,k=e;o=s.BA[k];q=a+n*D;gy=max(sol1(*a),sol1(*q));mil=(a+q)/2
            if interdit(mil) or not s.aire.buffer(6.).contains(Point(*mil)):continue
            yt=min(b['sol']+b['H'],o['sol']+o['H']);et=rg.integers(1,4)*3.05+3.6
            if 2.6<D<9.6 and yt-gy>et+3. and all(d2(mil,x)>26 for x in s.arcs) and len(s.arcs)<nb:
                s.arcs.append(mil);u=V(n[0],0,n[1]);w=V(-n[1],0,n[0]);M=s.T('pres_'+str(b['ilot']));lo=s.T('mi_'+str(b['ilot']));h=2.7;W=1.35;c0=V(mil[0],gy+et+h/2,mil[1]);L=D/2+.35;mu,bo=VB.MURS[b['teinte']],VB.BORDS[b['teinte']%3]
                for mm in(M,lo):
                    for g in(-1,1):f=lambda x,y:c0+u*x+w*g*W+UP*y;VB.quad(mm,f(-L,-h/2),f(L,-h/2),f(L,h/2),f(-L,h/2),w*g,mu,PIERRE);nf=2 if D<5.5 else 4;[VB.quad(mm,*[f(x0+x,-1.0+y)+w*g*.05 for x,y in((-.6,-.1),(.6,-.1),(.6,1.75),(-.6,1.75))],w*g,bo,FEN,[(-.6,-.1),(.6,-.1),(.6,1.75),(-.6,1.75)],(.9 if (j+len(s.arcs))%2 else 0.,.3*j+.1)) for j,x0 in enumerate(np.linspace(-L+1.2,L-1.2,nf))]
                    VB.quad(mm,c0-u*L-w*W-UP*h/2,c0+u*L-w*W-UP*h/2,c0+u*L+w*W-UP*h/2,c0-u*L+w*W-UP*h/2,-UP,'#4a4468',MAT)
                FO.tube(M,[c0-u*L+UP*(h/2),c0+u*L+UP*(h/2)],W*1.02,VB.TOITS[b['g']%5],PIERRE,10,False)
                for g in(-1,1):p,q_=c0-u*L+w*g*W+UP*h/2,c0+u*L+w*g*W+UP*h/2;FO.bloc(M,(p+q_)/2,(u,UP,w),(L,.12,.16),bo,PIERRE,.03);FO.bloc(M,(p+q_)/2-UP*(h+.02),(u,UP,w),(L,.12,.14),bo,PIERRE,.03);[FO.tube(M,[c0+u*sg*(D/2)-UP*(h/2+1.3)+w*g*(W-.2),c0+u*sg*(D/2-.8)-UP*(h/2+.1)+w*g*(W-.2)],.12,'#6e4d3c',MAT,5) for sg in(-1,1)]
                VM.cube(s.co,c0+UP*.3,u,w,(L,h/2+.3,W))
            elif 2.4<D<8.5 and fils<cordes and yt-gy>4.:
                if b.get('porte') and np.hypot(b['porte'][0][0][0]-a[0],b['porte'][0][0][2]-a[1])<1.2:continue
                y=gy+rg.uniform(3.8,6.4);p,q_=V(a[0],y,a[1]),V(q[0],y+rg.normal()*.3,q[1]);M=s.T('men_'+str(b['ilot']));fils+=1
                if fils%4==1:VM.linge(M,p,q_,rg)
                else:z=VM.guirlande(M,p,q_,rg);s.C.lampe(*z,.45,8.)
        print(len(s.arcs),'passages,',fils,'cordes et guirlandes')
    def mobilier(s,graine,plein=.6):
        rg=np.random.default_rng(graine);nr=0
        for b in s.maisons:
            M=s.T('men_'+str(b['ilot']));ca_,ru=s.A.murs(b);Q,d,l,nn=b['ar']
            for i in range(len(l)):
                if not ru[i] or l[i]<2.4 or ca_[i]>b['sol']+.6 or rg.random()>plein:continue
                for t in([.5] if l[i]<4.5 else [.22,.78]):
                    q=b['P'][i]+d[i]*l[i]*t+nn[i]*.66;y=sol1(*q)
                    if not s.aire.buffer(-1.).contains(Point(*q)) or b.get('porte') and np.hypot(b['porte'][0][0][0]-q[0],b['porte'][0][0][2]-q[1])<1.9 or rg.random()<.2 or any(d2(q,p)<r for p,r in s.libre):continue
                    large=not any(s.BA[k]['p'].intersects(Point(*(q+nn[i]*1.9)).buffer(.6)) for k in s.bat.query(Point(*(q+nn[i]*1.9)).buffer(.6)));f=VM.RUE[int(rg.integers(9))] if large else [VM.jarres,VM.caisses,VM.banc,VM.paniers][int(rg.integers(4))]
                    if f in(VM.table,VM.charrette,VM.etal,VM.arbre):q=q+nn[i]*.35
                    f(M,s.co,V(q[0],y,q[1]),math.atan2(nn[i][0],nn[i][1]),rg);nr+=1
        print(nr,'meubles de rue')
    libre=()
    def essayer(s,p,e):
        if any(math.hypot(p[0]-q[0],p[2]-q[2])<e for q in s.pris):return False
        s.pris.append(p);return True
    def eclairer(s,graine,pas=9.5):
        rg=np.random.default_rng(graine);L=list(s.BA);rg.shuffle(L);da=s.aire.buffer(9.)
        for b in L:
            Q,d,l,nn=b['ar'];ca_,ru=s.A.murs(b);cand=[i for i in range(len(l)) if ru[i] and l[i]>2.4 and ca_[i]<b['sol']+3];pres=da.contains(Point(*b['c']))
            for i in sorted(cand,key=lambda i:-l[i])[:2]:
                for t in(.16,.84):
                    q=b['P'][i]+d[i]*l[i]*t;p=V(q[0]+nn[i][0]*.68,sol1(*q)+3.1,q[1]+nn[i][1]*.68)
                    if any(s.tous.geometries[k].contains(Point(p[0]+nn[i][0]*.4,p[2]+nn[i][1]*.4)) for k in s.tous.query(Point(p[0],p[2]).buffer(1.))):continue
                    if s.essayer(p,pas if pres else 15.):s.lanternes.append((p,nn[i],None,('' if id(b) in {id(q) for q in s.maisons} else 'v')+str(b['ilot'])));break
        for x,z,q in VP.PLACES:
            if s.aire.contains(Point(x,z)):
                for k in range(max(4,int(q*.55))):a=k*2*PI/max(4,int(q*.55))+.4;p=V(x+math.cos(a)*q*.80,0,z+math.sin(a)*q*.80);p[1]=sol1(p[0],p[2])+3.3;s.essayer(p,4.) and s.lanternes.append((p,None,p[1]-3.3,None))
    def poser_lanternes(s):
        for p,n,pied,il in s.lanternes:
            if il:VZ.lanterne(s.T('pres_'+il),None,p,n);VZ.lanterne(FO.M(),s.T('mi_'+il),p,n)
            else:c=s.coin(p);VZ.lanterne(s.T('presl_'+c),None,p,n,1.15,pied);VZ.lanterne(FO.M(),s.T('mil_'+c),p,n,1.15,pied);s.portee['presl_'+c]=(0,52);s.portee['mil_'+c]=(52,0)
            s.C.lampe(*p,1.1 if pied is None else 1.2,12. if pied is None else 13.)
        for l in s.lamp:s.C.lampe(l[0],l[1],l[2],l[3]*1.25,l[4]+1.5)
        for p in s.kios:s.C.lampe(*p,.8,8.5,True)
        print(len(s.lanternes),'lanternes')
    def fermer(s,h=5.2,portes=()):
        """le mur du quartier : il barre chaque rue qui en sort. portes : les endroits qui restent ouverts (x, z, rayon). Rend le milieu de chaque barrage"""
        R=list(s.aire.exterior.coords);out=[]
        for a,b in zip(R[:-1],R[1:]):
            l=LineString([a,b]).difference(s.bloc)
            for g in getattr(l,'geoms',[l]):
                if g.is_empty or g.length<.4:continue
                p,q=[np.array(c) for c in(g.coords[0],g.coords[-1])];mil=(p+q)/2
                if float(VP.ravin(mil[0]))+VP.RL+1>mil[1]>float(VP.ravin(mil[0]))-VP.RL-1 and g.length>30:continue
                d=(q-p)/g.length;p,q=p-d*.8,q+d*.8;n=np.array([-d[1],d[0]]);L=np.hypot(*(q-p));k=max(1,int(L/6))
                if any(d2(mil,o[:2])<o[2] for o in portes):out.append((mil,d,n,L));continue
                N3=V(n[0],0,n[1]);D3=V(d[0],0,d[1])
                for j in range(k):
                    u,v=p+(q-p)*j/k,p+(q-p)*(j+1)/k;c=(u+v)/2;y=min(sol1(*u),sol1(*v),sol1(*c));w=L/k/2;ou=s.coin((c[0],0,c[1]),84);m=s.T('mursq_'+ou);mo=s.T('mursd_'+ou);s.portee['mursd_'+ou]=(0,95);FO.bloc(m,V(c[0],y+h/2-.4,c[1]),(D3,UP,N3),(w,h/2+.4,.42),'#5b6888',PIERRE,.04);FO.bloc(m,V(c[0],y+h+.12,c[1]),(D3,UP,N3),(w+.04,.16,.60),'#9a9cb0',PIERRE,.05);VM.cube(s.co,V(c[0],y+h/2+1.,c[1]),D3,N3,(w,h/2+1.6,.42))
                    for e in(-1,1):
                        R_=(V(c[0],y+2.3,c[1])+N3*e*.42,D3*e,UP,N3*e);r=min(1.7,w-.25)
                        if r>.8:FO.anneau(mo,R_,0,0,r-.18,r,.12,'#9a9cb0',PIERRE,24);FO.disque(mo,R_,0,0,r-.18,'#2e3a5c',MAT,24,.03);FO.anneau(mo,R_,0,0,r*.5,r*.56,.05,OR,NU,20);[FO.plaque(mo,FO.dep(R_,math.cos(t)*r*.7,math.sin(t)*r*.7,.04,t),0,0,r*.13,.035,OR,NU,.0) for t in np.arange(8)*PI/4]
                    if j%2==0:p_=V(c[0],y+h+.9,c[1]);FO.tour(mo,H(p_-UP*.65),0,0,[(.24,0),(.16,.12),(.12,.3)],'#9a9cb0',PIERRE,8);VZ.lanterne(m,None,p_,None,.9);s.C.lampe(*p_,.8,10.,True)
                out.append((mil,d,n,L));P=[p-n*.42,q-n*.42,q+n*.42,p+n*.42];s.C.bati(P,sol1(*mil)+h)
        return out
    def paver(s,region,pas=3.5,tuile=56,percees=None):
        x0,z0,x1,z1=region.bounds;cs=[];region=region if percees is None else region.difference(percees)
        for i in range(int((x1-x0)/tuile)+1):
            for j in range(int((z1-z0)/tuile)+1):VZ.surface(s.T(f'solq_{i}_{j}'),region.intersection(box(x0+i*tuile,z0+j*tuile,x0+(i+1)*tuile,z0+(j+1)*tuile)),sol,pas,None,PIERRE,s.tous,cs,teinte)
        s.coll+=cs
    def garde(s,m,p,q,h=.95,pas=1.6):
        p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);n=max(1,int(L/pas));FO.tube(m,[p+UP*h,q+UP*h],.10,'#9a9cb0',PIERRE,6);[FO.tour(m,H(p+(q-p)*k/n),0,0,[(.12,0),(.15,h*.35),(.07,h*.7),(.12,h)],'#8b90a8',PIERRE,6) for k in range(n+1)];s.co.append([p-UP*.2,q-UP*.2,q+UP*(h+.1),p+UP*(h+.1)])
    def rosace(s,x,z,q):
        m=s.T('rosacesq');y=sol1(x,z)+.012
        for r0,r1,c_,k in((q*.70,q*.74,'#8f93ac',PIERRE),(q*.42,q*.45,OR,NU),(q*.20,q*.32,'#6c7490',PIERRE)):FO.tour(m,H((x,y,z)),0,0,[(r1,0),(r0,.006)],c_,k,40)
        for k in range(12):a=k*PI/6;FO.plaque(m,(V(x,y+.01,z),V(math.cos(a),0,math.sin(a)),V(-math.sin(a),0,math.cos(a)),UP),q*.57,0,q*.10,.09,'#8f93ac' if k%3 else OR,PIERRE if k%3 else NU,.0)
    def ligne(s,pts,l=.16,c=OR):
        """le fil d'or au sol : il mène quelque part"""
        m=s.T('rosacesq');L=LineString(pts);n=int(L.length/1.6);P=[L.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n+1)]
        for a,b in zip(P[:-1],P[1:]):
            d=np.array(b)-a;w=np.hypot(*d);d=d/w;n_=np.array([-d[1],d[0]])*l/2;q=[np.array(a)-n_,np.array(b)-n_,np.array(b)+n_,np.array(a)+n_];m.add([V(p[0],sol1(*p)+.022,p[1]) for p in q],UP,c,NU,[(0,1,2),(0,2,3)],None,None,False)
    def route(s,points,marge=1.15,pas=.8,obst=()):
        """le plus court par les rues, en gardant ses distances avec les murs et les obstacles (x, z, rayon)"""
        import heapq,shapely
        R=s.aire.buffer(1.);lib=R.difference(unary_union([b['p'].buffer(marge) for b in s.BA]+[Point(x,z).buffer(r) for x,z,r in obst]));shapely.prepare(lib);x0,z0,x1,z1=R.bounds;xs,zs=np.arange(x0,x1,pas),np.arange(z0,z1,pas);G=np.stack(np.meshgrid(xs,zs,indexing='ij'),-1);ok=shapely.contains(lib,shapely.points(G));out=[]
        b2=lib.boundary;cl=np.where(ok,np.minimum(shapely.distance(b2,shapely.points(G)),2.),0.)                # on préfère le milieu de la rue
        pres=lambda p:np.unravel_index(np.where(ok,np.hypot(G[...,0]-p[0],G[...,1]-p[1]),1e9).argmin(),ok.shape);N=[pres(p) for p in points]
        for a,b in zip(N[:-1],N[1:]):
            D={a:0.};pr={};q=[(0.,a)]
            while q:
                d,u=heapq.heappop(q)
                if u==b:break
                if d>D[u]:continue
                for i in(-1,0,1):
                    for j in(-1,0,1):
                        w=(u[0]+i,u[1]+j)
                        if (i or j) and 0<=w[0]<ok.shape[0] and 0<=w[1]<ok.shape[1] and ok[w]:
                            e=d+math.hypot(i,j)*(1.9-.45*cl[w])
                            if e<D.get(w,1e9):D[w]=e;pr[w]=u;heapq.heappush(q,(e,w))
            assert b in D,('route coupée',points[N.index(a)],points[N.index(b)]);c=[b]
            while c[-1]!=a:c.append(pr[c[-1]])
            out+=c[::-1][:-1]
        p=np.array([G[i] for i in out+[N[-1]]]);k=np.ones(7)/7;p=np.stack([np.convolve(np.r_[[p[0,i]]*3,p[:,i],[p[-1,i]]*3],k,'valid') for i in(0,1)],1);return p[::4].tolist()+[p[-1].tolist()]
    def autour(s,voir=('mi','loin','monument','plaine','sol','tour','rosaces','pont','quais','ravin'),sans=(),region=None,pres=70.):
        """le reste de la ville : ce que les Faubourgs ont déjà fabriqué, sauf les morceaux où se trouvent nos maisons, refaits sans elles"""
        import json
        t=open('scenes/region/faubourgs.tscn').read();D={};tuile=lambda b:f"loin_{int((b['c'][0]+500)//80)}_{int((b['c'][1]+500)//80)}";tu={tuile(b) for b in s.BA+s.otees};n=0;fb=set(json.load(open('outils/ville_fb.json')));IL={};refaire=[]
        for b in s.A.B+s.otees:
            if b['no'] in fb:IL.setdefault(b['ilot'],[]).append(b)
        # les maisons des Faubourgs : telles quelles si elles sont proches et qu'aucune n'est à nous ; sinon, en version lointaine
        entier={i for i,L in IL.items() if all(id(b) not in s.ids for b in L) and min(b['p'].distance(s.aire) for b in L)<pres};refaire+=[b for i,L in IL.items() if i not in entier for b in L if id(b) not in s.ids]
        for q in re.finditer(r'\[node name="([^"]+)" type="MeshInstance3D" parent="Ville"\]',t):
            k=q[1];f=k.split('_')[0]
            if f=='mi' and int(k[3:].strip('v')) not in entier:continue
            if f in voir and k not in tu and k not in sans and k not in s.T and not(k.startswith('plaine') and region is not None):D[k]=f'res://scenes/region/faubourgs/{k}.res'
        for b in s.A.B:
            if b['no'] not in fb and tuile(b) in tu and id(b) not in s.ids:s._loin(b,tuile(b));n+=1
        for b in refaire:s._loin(b,'f'+tuile(b));n+=1
        if region is not None:                                                    # la plaine : partout où il n'y a pas nos rues
            g_=box(-420,-420,440,560).difference(unary_union([region.buffer(-.3),s.plan['fosse'].buffer(.3),s.plan['falaise'],VP.FAUBOURGS.buffer(8.),LineString(VP.CANAL).buffer(VP.CANAL_L+1.)]))
            for i in range(4):
                for j in range(4):VZ.surface(s.T(f'plaine_{i}{j}'),g_.intersection(box(-420+215*i,-420+245*j,-205+215*i,-175+245*j)),sol,16.,'#454e6c',MAT)
        print('au loin :',n,'maisons refaites,',len(D),'morceaux empruntés');return D
    def _loin(s,b,k):
        p=b['p'].simplify(1.1);p=p if p.geom_type=='Polygon' and p.is_valid and p.area>.8*b['p'].area else b['p'];b2={a:v for a,v in b.items() if a not in('cache','rue')};P=VB.ferme(p);b2.update(orig=b,p=p,P=P,ar=VB.aretes(P))
        if b.get('cour') is not None:b2['fond']=b['cour']
        s.A.maison(s.T(k),b2,2)
    def solide(s):
        s.coll.append(VB.triangles(s.co));m=s.T('solide');Q=np.concatenate(s.coll);Q=Q[np.isfinite(Q).all(1)];m.add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
