# suite de marche.py : les caves, la lumière, les pillards, les recoins, la scène.
P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
m=T('arcades')
for s in(-1,1):co.append([L(s*AR-.6,hs+1.3,-26),L(s*AR+.6,hs+1.3,-26),L(s*AR+.6,hs+1.3,26),L(s*AR-.6,hs+1.3,26)]);[co.append([L(s*AR+e*.6,hs+.78,-26),L(s*AR+e*.6,hs+.78,26),L(s*AR+e*.6,hs+1.3,26),L(s*AR+e*.6,hs+1.3,-26)]) for e in(-1,1)]
# ------------------------------------------------------------------ les caves : des boîtes réunies, donc des murs sans trou
YC,HC=-5.6,3.4;CB=[(-24.6,-19.8,-22,22),(19.6,24.6,-22,20),(-24,22.5,14,17),(-22,22,-6,-3),(-24,10,-21,-18),(-16.5,-8,3,12),(-3.5,6,5.5,12.5),(8,17,-17,-7.5),(-14,-4,-16.5,-8.5),(-13.6,-10.6,11,15),(-1,2,11,15),(11,14,-8.5,-5),(-10,-7,-9,-5),(4.5,7.5,-19,-12),(4.5,9,-14,-11)]
cave=unary_union([box(a,c,b,d) for a,b,c,d in CB]).buffer(.01,join_style=2);SEC=box(27.2,-1.8,32.6,3.6);COU=box(24.5,.2,27.3,1.9);PORTE_C=(25.6,1.05)
tout=unary_union([cave,SEC,COU]);MCV=lambda u,v:ha.MAILLES.setdefault(f'maison_cave_{int((u+30)//11)}_{int((v+30)//11)}',FO.M());PC,PS,PO='#8f93a8','#5f6884','#4a5270';gc=np.random.default_rng(44)
import shapely
def dalle_c(poly,y,col,haut,co_):
    for i in range(6):
        for j in range(6):
            for p in (lambda q:getattr(q,'geoms',[q]))(poly.intersection(box(-30+i*11,-30+j*11,-19+i*11,-19+j*11))):
                if p.geom_type!='Polygon' or p.area<.01:continue
                for t in shapely.constrained_delaunay_triangles(p).geoms:q=np.array(t.exterior.coords)[:3];P=np.array([L(a,y,b) for a,b in q]);MCV(-29.9+i*11,-29.9+j*11).add(P,UP if haut else -UP,col,FO.MAT,[(0,1,2)],None,None,False);co_.append(np.concatenate([P,P[:1]]))
dalle_c(tout,YC,'#4a4f66',True,cc)
for p in getattr(tout.difference(trappe),'geoms',[tout.difference(trappe)]):dalle_c(p,YC+HC,PO,False,cc)
PANS=[]
for ring in [tout.exterior,*tout.interiors]:
    q=np.array(shapely.segmentize(shapely.LineString(ring.coords),7.).coords)
    for a,b_ in zip(q[:-1],q[1:]):
        l=np.hypot(*(b_-a))
        if l<.05:continue
        mc=MCV(*((a+b_)/2))
        d=(b_-a)/l;n=np.array([-d[1],d[0]]);n=n if tout.contains(Point(*((a+b_)/2+n*.1))) else -n;Q=[L(a[0],YC,a[1]),L(b_[0],YC,b_[1]),L(b_[0],YC+HC,b_[1]),L(a[0],YC+HC,a[1])];N=V(n[0],0,n[1]);VB.quad(mc,*Q,N,PC,FO.MAT);cc.append(Q);u=np.cross(UP,N);R=(L((a[0]+b_[0])/2,YC,(a[1]+b_[1])/2),u,UP,N)
        if l>.8:VD.parement(mc,R,l/2-.02,HC,gc,frise=l>6,plein=.55)
        k=max(1,int(l/1.7));[PANS.append((L(*(a+d*l*(j+.5)/k)[:1],YC,(a+d*l*(j+.5)/k)[1]),u,UP,N,l/k)) for j in range(k) if l>1.3]
for E,s in((E1,-1),(E2,1)):                                                                       # les deux escaliers, dans leur trappe
    u0,u1,v0,v1=E;um=(u0+u1)/2;mc=MCV(um,(v0+v1)/2)
    for (a,b_,n) in(((u0,v0),(u0,v1),(1,0)),((u1,v0),(u1,v1),(-1,0)),((u0,v0),(u1,v0),(0,1)),((u0,v1),(u1,v1),(0,-1))):Q=[L(a[0],YC+HC,a[1]),L(b_[0],YC+HC,b_[1]),L(b_[0],0,b_[1]),L(a[0],0,a[1])];VB.quad(mc,*Q,V(n[0],0,n[1]),PC,FO.MAT);cc.append(Q)
    va,vb=(v1,v0) if s<0 else (v0,v1);nb=17;lg=vb-va
    for k in range(nb):y=YC*(k+1)/nb;FO.bloc(mc,L(um,y-.18+.0,va+lg*(k+.5)/nb),(X1,UP,Z1),((u1-u0)/2-.15,.18,abs(lg)/nb/2+.02),['#7d7a90','#6f6c84'][k%2],FO.PIERRE,.02)
    w=(u1-u0)/2-.05;cc.append([L(um-w,0,va),L(um+w,0,va),L(um+w,YC,vb),L(um-w,YC,vb)])
    m=T('objets_marche');ho=-np.sign(lg)                                                                # le garde-corps de la trappe : trois côtés, on entre par le quatrième
    for a,b_ in(((u0,vb),(u1,vb)),((u0,va),(u0,vb)),((u1,va),(u1,vb))):
        P,Q=L(a[0],0,a[1]),L(b_[0],0,b_[1]);FO.tube(m,[P+UP*.95,Q+UP*.95],.06,OR,NU,5);n=max(1,int(np.linalg.norm(Q-P)/1.4));[FO.tour(m,H(P+(Q-P)*k/n),0,0,[(.08,0),(.11,.3),(.05,.65),(.09,.92)],C2,PIERRE,6) for k in range(n+1)];co.append([P,Q,Q+UP*1.,P+UP*1.])
    LAMPES.append((L(um,YC+2.6,vb),1.7,8.,(1.,.76,.46)))
for u,v in((-23,16),(-23,-4.5),(-23,-19.5),(22,15.5),(22,-4.5),(22,-19),(-12.2,7.5),(1.2,9.),(12.5,-12.),(-9.,-12.5),(0.,15.5),(-4.,-19.5),(6.,-4.5),(29.8,.9)):LAMPES.append((L(u,YC+2.55,v),1.5,8.5,(1.,.76,.46)))
# ------------------------------------------------------------------ les timbres, leurs cachettes, et celui des caves
cachette(T('caves_t'),L(23.85,YC+1.7,15.2),V(-.28,0,1.),1.1,.60);tC=TIMBRES.pop();bronze(T('caves_t'),L(22.2,YC+1.7,19.9),V(0.,0,-1.),1.5,1.0)
# ------------------------------------------------------------------ la lumière
C=VZ.Cartes(XM-34,ZM-77,XM+36,ZM+36,lambda x,z:np.asarray(x)*0+Y0,.16)
for p,f,r in LUM:C.lampe(p[0],p[1],p[2],f,r,True)
X_,Z_=C.X-XM,C.Z-ZM;l=VZ.LUNE;mk=np.full(X_.shape,64.);ded=(np.abs(X_)<29.5)&(np.abs(Z_)<26)|(np.abs(X_)<12.5)&(np.abs(Z_)<34)
for t in np.arange(0.,46.,.12):
    u,y,v=X_+l[0]*t,l[1]*t,Z_+l[2]*t;roof=np.full(u.shape,-1.);ok=np.zeros(u.shape,bool)
    for c,r,lz,h in NEFS:
        q=np.abs(u-c)<r;e=np.where(q&(np.abs(v)<lz),h+np.sqrt(np.maximum(r*r-(u-c)**2,0)),-1.);a=np.arccos(np.clip((u-c)/r,-1,1));pas=2*lz/((11 if c==0 else 9)-1);fe=np.abs(((v+lz)/pas+.5)%1-.5)*pas<.17;ce=np.abs((a/(PI/10)+.5)%1-.5)*PI/10*r<.11;b1=(a>PI/10)&(a<PI*.9);m_=e>roof;roof=np.where(m_,e,roof);ok=np.where(m_,~fe&~ce&b1,ok)
    s_=ded&(mk==64.)&((y>=roof)|(roof<0));mk[s_&ok&(roof>0)]=-8.;mk[s_&~(ok&(roof>0))]=63.
mk[(X_>TU[0]-.5)&(Z_<TV[1]+.3)]=-8.;C.finir(f'scenes/region/{ZONE}')
from PIL import Image;from scipy.ndimage import gaussian_filter;Image.fromarray((np.clip((gaussian_filter(np.where(mk<0,-8.,Y0+12.),1.0)+8)/64,0,1)*255+.5).astype('u1'),'L').save('/tmp/ombre.png');print('lune au sol :',round(float((mk[ded]<0).mean()),2),len(ETALS),'étals')
# ------------------------------------------------------------------ le solide
coll=[VB.triangles(co),VB.triangles(cc)];m=T('solide');Q=np.concatenate(coll);Q=Q[np.isfinite(Q).all(1)];m.add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
# ------------------------------------------------------------------ les nœuds
O=BL.O;tr=BL.tr
def noeud(gr,n,p,script,plus='',genre='Node3D',lacet=0.,T_=None):O.append(f'[node name="{n}" type="{genre}" parent="{gr}"]\ntransform = {T_ or tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def repere(n,p,l):O.append(f'[node name="{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p),l)}\nmetadata/lacet = {l:.3f}\n')
def face(p,n):z=FO.unit(n);x=FO.unit(np.cross(UP,z));return VS.tr3((x,np.cross(z,x),z),P_(p))
BL.groupe('Jeu')
for k,(p,n) in enumerate(TIMBRES):noeud('Jeu',f'Timbre{k+1}',p,'timbre',f'note = {[1.,1.19,1.5][k]}\nrebonds = {[1,1,2][k]}','StaticBody3D',0.,face(p,n))
noeud('Jeu','PorteNord',L(su,2.1,-46.05),'porte_timbres','timbres = [NodePath("../Timbre1"), NodePath("../Timbre2"), NodePath("../Timbre3")]\ntaille = Vector3(3.3, 4.3, 0.5)\nfait = "jeu_ricochet"\ncourse = 4.1\nrefus = "Trois petites lampes, éteintes. Trois timbres de bronze dans la salle, et aucun qu\'on puisse viser en face."','AnimatableBody3D')
noeud('Jeu','TimbreCave',tC[0],'timbre','note = 0.8','StaticBody3D',0.,face(*tC));noeud('Jeu','PorteCave',L(PORTE_C[0],YC+1.7,PORTE_C[1]),'porte_timbres','timbres = [NodePath("../TimbreCave")]\ntaille = Vector3(1.75, 3.4, 0.5)\nfait = "cave_ricochet"\ncourse = 3.3\nrefus = "Une dalle, une seule lampe. Le timbre n\'est pas loin : il y a un miroir de bronze au bout de la galerie."','AnimatableBody3D',-PI/2)
BL.groupe('Portes');noeud('Portes','VersLesFaubourgs',L(ES,2.3,30.4),'passage','taille = Vector3(4.6, 4.6, 1.4)\nvers = "faubourgs"\ncode = "fb1"\nentree = "marche"');repere('Arrivee_faubourgs',L(ES,.1,27.6),0.)
noeud('Portes','PorteCadran',PF,'porte_pont','besoin = 1\nattend = "verrou_marche"\nrefus = "Elle mène à la place du Cadran. Elle est verrouillée, et ce verrou-là est récent : quelqu\'un l\'a posé cette semaine."');noeud('Portes','VersLeCadran',np.array(PF,float)+UP*2.2-Z1*1.5,'passage','taille = Vector3(4, 4.4, 2.0)\nvers = "cadran"\ncode = "cd3"\nentree = "marche"');repere('Arrivee_cadran',np.array(PF,float)+UP*.1+Z1*4.,PI)
DEPART=P_(L(ES,.1,27.6));BL.groupe('Indices')
BL.panneau('Indices',*P_(L(ES,1.,24.)),'Des voix. La Main Noire. Ils vident les étals, et ils font un bruit terrible.',5);BL.panneau('Indices',*P_(L((E2[0]+E2[1])/2,1.,E2[2]-1.5)),'Un escalier. Les caves passent sous toute la halle.',3.4)
BL.panneau('Indices',*P_(L(-20,1.,-33.)),'Des murs couverts de bronze, et des joueurs peints. C\'était une salle de jeu.',4.);BL.panneau('Indices',*P_(L((TU[0]+TU[1])/2,YT+1.,(TV[0]+TV[1])/2)),'La ville haute. L\'horloge du Cadran est juste là, arrêtée à la même heure que toutes les autres.',5.)
O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=-20.;WY=lambda a,b:(Y0+a,Y0+b);WU=lambda a,b:(XM+a,XM+b);WV=lambda a,b:(ZM+a,ZM+b)
BL.salle('mcs1','La réserve aux lampes',WU(27.2,32.6),WY(YC-.6,YC+3.6),WV(-1.8,3.6),P_(L(29,YC+.1,1)),0.,FD,secret=True)
BL.salle('mcs2','Le perchoir',WU(-12.,-10.),WY(7.3,11.),WV(-26.,-20.5),P_(L(-11,hs+1.4,-22)),0.,FD,secret=True)
BL.salle('mc6','Les caves du marché',WU(-26,34),WY(YC-1.,-1.6),WV(-24,24),P_(L(-23,YC+.1,0)),0.,FD,'Les caves passent sous toute la halle : on peut ressortir derrière eux')
BL.salle('mc4','La salle du jeu',WU(*JU),WY(-1,JH+1),WV(JV[0],JV[1]+3.8),P_(L(-20,.1,-31.5)),0.,FD,'Personne ne peut viser les timbres en face. Regarde où va la lumière verte, après le bronze. Le dernier en veut deux')
BL.salle('mc5','La terrasse du marché',WU(su-3,TU[1]+2),WY(-1,YT+14),WV(TV[0]-2,JV[0]),P_(L(TU[0]+2,YT+.1,-66)),-PI/2,FD,'La suite de la ville est de l\'autre côté de cette porte')
BL.salle('mc3','La nef des tisserands',WU(-29.6,-12.5),WY(-1.6,18),WV(-26.2,26.2),P_(L(-14.5,.1,24)),0.,FD,'Une ouverture, au nord de cette nef. Quelque chose y brille')
BL.salle('mc1','La grande nef',WU(-12.5,29.6),WY(-1.6,24),WV(3.,34.2),DEPART,0.,FD,'Ils sont occupés. Passe entre les étals, par les galeries, ou par les caves');BL.salle('mc2','Le fond de la halle',WU(-12.5,29.6),WY(-1.6,24),WV(-34.2,3.),P_(L(27,.1,1.5)),0.,FD,'Ils sont occupés. Passe entre les étals, par les galeries, ou par les caves')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n,p,q,r in(('Entree',L(ES,0,26.6),L(ES,0,0),5.),('Trappe',L(23,0,-15.),L(0,0,-15),4.),('Jeu',L(-20,0,-31.6),L(-20,0,-46),4.),('Terrasse',L(TU[0]+1.6,YT,-61.7),L(100,0,-100),6.),('Caves',L(-23,YC,0),L(-23,0,20),5.),('Caves2',L(22,YC,-4),L(0,0,-4),5.),('Galerie',L(28,YG,0),L(0,0,0),6.)):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(p+UP*.1))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def pirate(n,sa,u,v,y=0.,genre='rodeur',car='gars',act='garde',ronde=(),lacet=0.,plus=''):
    r=', '.join(f'{c:.2f}' for a,b_ in ronde for c in L(a,y,b_));O.append(f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(*P_(L(u,y+.1,v)),lacet)}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{genre}"\ncaractere = "{car}"\nactivite = "{act}"\n'+(f'ronde = PackedVector3Array({r})\n' if ronde else '')+plus)
pirate('Pillard1','mc1',-2.4,17.6,0,'rodeur','gars','repare',lacet=PI/2);pirate('Pillard2','mc1',-2.6,20.6,0,'rodeur','bleu','parle',lacet=PI/3);pirate('Ronde1','mc1',14.3,9.,0,'rodeur','gars','garde',((14.3,9.),(14.3,22.),(1.4,22.5),(1.4,5.5),(12.6,3.)))
pirate('Pillard3','mc2',3.,-14.2,0,'rodeur','dur','repare',lacet=-PI/2);pirate('Pillard4','mc2',2.6,-17.6,0,'rodeur','bleu','bras_croises',lacet=-PI/2);pirate('Guet','mc2',0.,-24.6,YG,'rodeur','gars','garde',plus='fixe = true\n') if False else None;pirate('Vigie','mc2',0.,0.,YG,'rodeur','meneur','garde',((0.,.6),(9.,.6),(9.,-.6),(0.,-.6)),PI)
pirate('Garde1','mc3',-19.,-14.6,0,'rodeur','dur','garde',lacet=PI);pirate('Garde2','mc3',-14.6,-3.,0,'rodeur','gars','garde',((-14.4,-3.),(-14.4,-20.),(-14.4,18.),(-14.4,2.)))
pirate('Dormeur','mc6',1.2,8.,YC,'rodeur','gars','dort',lacet=1.);pirate('Fouineur','mc6',-9.,-12.,YC,'rodeur','bleu','repare',lacet=2.)
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('Ricochet',*P_(L(-20,1.06,-36.)),20,'Le Ricochet. Un jouet oumé, monté sur ton canon : le tir rebondit quatre fois, et chaque rebond le rend plus fort. Le pointillé vert montre sa route.')
BL.objet('CarnetPillards',*P_(L(-2.6,.05,14.6)),7,'La liste des pillards : « Lampes, 40. Tissus, 12 ballots. Poisson : ne bouge pas, ne sent rien, on n\'y touche pas. » En dessous : « Le lieutenant est monté aux Archives avec un drap sur la tête. Interdit de rigoler. »')
BL.objet('CarnetJeu',*P_(L(-27.4,.05,-32.6)),7,'Les règles du jeu, gravées sur un banc : « On ne tire jamais en face. En face, c\'est pour les pressés. »')
BL.objet('ReserveLampes',*P_(L(30.6,YC+.05,2.2)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. Des centaines de lanternes neuves, jamais allumées, rangées par taille.')
BL.objet('EclatPerchoir',*P_(L(-11,hs+1.35,-24.4)),6,'Éclat de mémoire oumé. Un coussin, une gourde, une boîte de billes : un enfant regardait le marché d\'ici.')
BL.objet('MotCaves',*P_(L(-12.,YC+.05,10.4)),4,'Un mot oumé, peint sur un tonneau : « garder pour après ».');BL.objet('EclatTerrasse',*P_(L(TU[1]-1.2,YT+.05,-66.4)),6,'Éclat de mémoire oumé. Quelqu\'un est venu ici regarder l\'heure une dernière fois.')
# ------------------------------------------------------------------ l'habillage des caves
GARDE=dict(ha.MAILLES)
def extra(ch):
    ha.MAILLES.update(GARDE);q=tout;shapely.prepare(q)
    def dens(P):P=np.asarray(P,float);p=shapely.points(P[:,0]-XM,P[:,2]-ZM);d=np.where(shapely.contains(q,p),-1.,1.)*shapely.distance(q.boundary,p);return np.maximum(d,np.maximum(Y0+YC-P[:,1],P[:,1]-(Y0+YC+HC)))
    RE=RC.Recoin(dens);r=np.random.default_rng(9);FN=[lambda m,R,r:RE.tonneau(m,FO.pt(R,0,0,.45),1.1),RE.rayons([VD.fiole,VD.pain,VD.assiettes,VD.fiole],1.4),lambda m,R,r:[RE.tonneau(m,FO.pt(R,x,0,.4),.85) for x in(-.4,.42)],lambda m,R,r:RE.caisse(m,FO.pt(R,0,0,.5),math.atan2(R[1][2],R[1][0])+.1,1.2),None,lambda m,R,r:[RE.pot(m,FO.pt(R,x,0,.4),r,1.5) for x in(-.45,.1,.5)],lambda m,R,r:VD.niche(m,R,r,0.,2.3),RE.rayons([VD.etoffe(VD.RG),VD.etoffe(VD.BL_),VD.etoffe(VD.OC)],1.4),lambda m,R,r:RE.corde(m,FO.pt(R,0,0,.45),1.4),lambda m,R,r:RE.panier(m,FO.pt(R,0,0,.45),1.4),None]
    for i,(p,u,v,n,lg) in enumerate(PANS):
        c=p-np.array([XM,0,ZM]);sec=SEC.buffer(.3).contains(Point(c[0],c[2]));m=ha.MAILLES.setdefault(f'detail_cave_{int((c[0]+30)//13)}_{int((c[2]+30)//13)}',FO.M())
        if COU.buffer(.5).contains(Point(c[0],c[2])) or any(E[0]-.8<c[0]<E[1]+.8 and E[2]-.8<c[2]<E[3]+.8 for E in(E1,E2)) or c[2]>16.4 and c[0]>18:continue
        f=RE.rayons([lambda m,t,r:VD.lampion(m,t+UP*.16)],1.5,(.3,.85,1.4,1.95),.34) if sec else FN[int(r.integers(len(FN)))];f and f(m,(p,u,v,n),r)
        if i%3==0 and not sec:FO.tube(m,[FO.pt((p,u,v,n),-lg/2,HC-.35,.16),FO.pt((p,u,v,n),lg/2,HC-.35,.16)],.08,'#8a7348',FO.NU,7)
    for x,y,z in [(q_[0][0],q_[0][1],q_[0][2]) for q_ in LAMPES[-16:]]:VD.lampion(ha.MAILLES.setdefault(f'detail_cave_{int((x-XM+30)//13)}_{int((z-ZM+30)//13)}',FO.M()),V(x,y+.2,z))
    for a,b_,c,d in CB[:5]:                                                                       # des arcs, tous les quatre mètres, dans les galeries
        lo=d-c>b_-a;n=int(((d-c) if lo else (b_-a))/4.2)
        for k in range(1,n):
            t=(c if lo else a)+((d-c) if lo else (b_-a))*k/n;p0,p1=((a,t),(b_,t)) if lo else ((t,c),(t,d))
            if not all(tout.boundary.distance(Point(*p))<.05 for p in(p0,p1)) or trappe.buffer(.4).intersects(LineString([p0,p1])):continue
            A,B=L(p0[0],YC,p0[1]),L(p1[0],YC,p1[1]);w=np.linalg.norm(B-A);D=(B-A)/w;P=[A+D*.2,A+D*.2+UP*2.2,A+D*w*.22+UP*2.95,A+D*w*.5+UP*3.2,A+D*w*.78+UP*2.95,B-D*.2+UP*2.2,B-D*.2];FO.tube(MCV(*(((A+B)/2-np.array([XM,0,ZM]))[[0,2]])),P,.24,PS,FO.MAT,6)
    m=ha.MAILLES.setdefault('detail_perchoir',FO.M());p=L(-11,hs+1.32,-23.8);RE.coussin(m,p,1.,VD.RG);RE.tasse(m,p+Z1*.5,1.,'#5a86a8');[FO.tour(m,H(p+V(.25*math.cos(k),0,.8+.2*math.sin(k*2))),0,0,[(0,0),(.05,.03),(.05,.06),(0,.09)],['#58c88a','#5a86a8','#c08a3a'][k%3],FO.MAT,7) for k in range(6)]
ha.habiller(ZONE,lambda x,z:Y0+YC,{'':dict(genre='oume',propre=1,dens=0.)},extra)
S_=''.join(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(*P_(p))}\nlight_color = Color({c[0]}, {c[1]}, {c[2]}, 1)\nlight_energy = {f:.2f}\nomni_range = {q:.1f}\nomni_attenuation = 1.1\ndistance_fade_enabled = true\ndistance_fade_begin = 36.0\ndistance_fade_length = 8.0\nlight_cull_mask = 4294967293\n\n' for i,(p,f,q,c) in enumerate(LAMPES))
S_+=''.join(f'[node name="Nef{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(*P_(L(u,5.5,v)))}\nlight_color = Color(1, 0.78, 0.5, 1)\nlight_energy = 0.8\nomni_range = 17.0\nomni_attenuation = 1.0\nlight_cull_mask = 4294967293\n\n' for i,(u,v) in enumerate(((0,20),(0,-6),(-20,8),(-20,-14),(20,10),(20,-12))))
D=T.ecrire(ZONE+'_ville');s=open('scenes/region/faubourgs.tscn').read();DEH={}
for q in re.finditer(r'\[node name="([^"]+)" type="MeshInstance3D" parent="Ville"\]',s):
    n=q[1]
    if n.split('_')[0] in('mi','loin','monument','sol','tour','plaine','rosaces','pont','quais','ravin'):DEH[n]=f'res://scenes/region/faubourgs/{n}.res'
g0=re.search(r'shader_parameter/cadre = (Vector4\([^)]*\))',s)[1];l=VZ.LUNE
MAT_=f'''[sub_resource type="ShaderMaterial" id="mmarche"]
shader = ExtResource("sville")
shader_parameter/grain = ExtResource("grain")
shader_parameter/lumiere = ExtResource("lumiere_g")
shader_parameter/ombre = ExtResource("ombre_g")
shader_parameter/cadre = {C.cadre()}
shader_parameter/interieur = 1.0
shader_parameter/lune = Vector3({l[0]:.4f}, {l[1]:.4f}, {l[2]:.4f})

[sub_resource type="ShaderMaterial" id="mterrasse"]
shader = ExtResource("sville")
shader_parameter/grain = ExtResource("grain")
shader_parameter/lumiere = ExtResource("lumiere_g")
shader_parameter/ombre = ExtResource("ombre_g")
shader_parameter/cadre = {C.cadre()}
shader_parameter/lune = Vector3({l[0]:.4f}, {l[1]:.4f}, {l[2]:.4f})

'''
GX='[ext_resource type="Texture2D" path="res://scenes/region/marche/lumiere.res" id="lumiere_g"]\n[ext_resource type="Texture2D" path="res://scenes/region/marche/ombre.res" id="ombre_g"]\n';noms=[n for n in D]+list(DEH)
GR={n:'vue_haute' for n in DEH};GR.update({n:'vue_basse' for n in D if n not in('montee','terrasse','solide')})
VS.ecrire(ZONE,'Marche',DEPART,noms,g0,dict(porte_pont='porte_pont',timbre='timbre',porte_timbres='porte_timbres',solide='solide'),'\nvent = -36.0\nmines_attente = 9999.0\nniveau_eau = -90.0\nravin = false\nhaut_de_vue = %.1f'%(Y0+YT-3.),S_,{},solides=('solide',),mats={n:('mterrasse' if n=='terrasse' else 'mmarche') for n in D},ailleurs=DEH,groupes=GR,globals_x=GX,matieres=MAT_,cartes='faubourgs')
json.dump(dict(ES=P_(L(ES,0,26.)),O=[XM,Y0,ZM],E1=[P_(L((E1[0]+E1[1])/2,0,E1[3]+1)),P_(L((E1[0]+E1[1])/2,YC,E1[2]-1))],E2=[P_(L((E2[0]+E2[1])/2,0,E2[2]-1)),P_(L((E2[0]+E2[1])/2,YC,E2[3]+1))],ESC=[[P_(L(u,0,v1+np.sign(v1-v0)*.9)),P_(L(u,YG,v0-np.sign(v1-v0)*.9)),P_(L(np.sign(u)*28.,YG,v0-np.sign(v1-v0)*.9))] for u,v0,v1,s in ESC],TIMBRES=[[P_(p),P_(n)] for p,n in TIMBRES],TC=[P_(tC[0]),P_(tC[1])],SU=su,YL=YL,YT=YT,TU=TU,TV=TV),open('/tmp/marche_reperes.json','w'));print(round(time.time()-t0,1),'s')
