# suite de profondeurs.py : les arbres et les bulles à leur place, le sceau, la gorge, le four et sa bête, le nid, puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME,VERRE=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME,BL.VERRE;PI=math.pi
BL.sol=lambda x,z:np.asarray(x,float)*0-60.
def terre(x,z):return -60.
P_=lambda p:tuple(round(float(v),3) for v in p)
def noeud(g,n,p,script,plus='',genre='Node3D',lacet=0.,T=None):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {T or tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def bloc_(g,n,c,d,m,lacet=0.):c=np.array(c,float);B(g,n,(c[0]-d[0]/2,c[0]+d[0]/2),(c[1]-d[1]/2,c[1]+d[1]/2),(c[2]-d[2]/2,c[2]+d[2]/2),m,lacet)
vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
def arb(g,n,p,forme,lacet=0.,solide=True,e=1.):noeud(g,n,p,'arbre',('' if solide else 'solide = false\n')+f'forme = "{forme}"','StaticBody3D',lacet,tr(*P_(p),lacet,e) if e!=1. else None)
def repere(g,n,p,l):O.append(f'[node name="{n}" type="Marker3D" parent="{g}"]\ntransform = {tr(*P_(p),l)}\nmetadata/lacet = {l:.3f}\n')
DEPART=(PUI[0]+.6,YE+7.,PUI[2]-.4)
# ------------------------------------------------------------------ le puits de sable
g=BL.groupe('PR1_Puits');noeud(g,'VersLesGrottes',(PUI[0],YE+13.6,PUI[2]),'passage','taille = Vector3(6, 2.4, 6)\nvers = "grottes"\ncode = "g5"\nentree = "profondeurs"')
repere('.','Arrivee_puits',DEPART,0.);noeud(g,'Vitre',(0.,YE+1.0,33.4),'vitre','portee = 5.5','StaticBody3D');BUL0=(0.,YE+3.6,31.0)
def bulle(g,n,p,plus=''):noeud(g,n,p,'bulle','fixe = true\n'+plus,'AnimatableBody3D')
bulle(g,'BulleLecon',(-.4,YE+4.1,35.6),'grosseur = 0.8\ndegats = 6.0\n')
BL.panneau(g,1.6,YE+2.2,36.6,'Une vitre, et une bulle de verre avec du feu dedans. Recule un peu avant de tirer.',2.6)
# ------------------------------------------------------------------ la forêt
g=BL.groupe('PR2_Foret')
for i in range(5):arb(g,f'Arbres{i}',(0,0,0),f'arbres_{i}')
for n in('couronne','branches_o','branches_e'):arb(g,n.capitalize(),(0,0,0),n)
for i in FIXES_:bulle(g,f'Bulle{i+1:02d}',BULLES_[i])
for k,e in enumerate(EVENTS):y=sol_(e[0],e[2]);noeud(g,f'Bouche{k+1}',(e[0],y-.05,e[2]),'bouche',f'haut = {BULLES_[TROUS[k]][1]-y+4.2:.2f}')
V4=(4.0,sol_(4.0,2.6)-.05,2.6);noeud(g,'BoucheMere',V4,'bouche','haut = 18.5\nvitesse = 2.4\ntoutes = 3.0\ngrosseur = 1.25')
V5=(.2,sol_(.2,4.5)-.05,4.5);noeud(g,'BoucheMere2',V5,'bouche','haut = 18.5\nvitesse = 2.4\ntoutes = 3.0\ngrosseur = 1.25')
noeud(g,'Sceau',SCEAU,'sceau','besoin = 22','StaticBody3D');noeud(g,'AnneauHaut',(-3.6,25.4-4.6,1.6),'anneau','')
BL.panneau(g,0.,YE+.6,20.4,'Des centaines d\'arbres, et tous de travers. Personne n\'a construit ça.',4)
BL.panneau(g,0.,9.1,1.2,'La ligne de bulles est coupée à trois endroits. En dessous, des bouches en soufflent d\'autres.',3.4)
BL.panneau(g,0.,sol_(0.,-19.5)+.6,-19.5,'Trois cercles, dans le verre. Il faudrait que tout saute d\'un coup.',3.4)
def dalle(g,n,p,t,lacet):noeud(g,n,p,'dalle',f'taille = Vector2({t[0]}, {t[1]})\nau_sol = true','StaticBody3D',lacet)
DALLES=[('DalleForet',(-28.62,1.78,14.2),(4.2,3.5),PI/2),('DalleAtelier',(-36.02,ATE[1]+1.78,ATE[2]),(4.2,3.5),PI/2)]
for n,p,t,l in DALLES:dalle(g,n,p,t,l)
noeud(g,'BlocsAtelier',(-33.4,ATE[1],ATE[2]+2.4),'eclats_portail','')
# ------------------------------------------------------------------ la gorge
g=BL.groupe('PR3_Gorge');noeud(g,'Souffle',(0,0,0),'souffle','chemin = PackedVector3Array('+', '.join(f'{x:.2f}, {y:.2f}, {z:.2f}' for x,y,z in GORGE[::2])+')')
for k,f in enumerate((.24,.52,.66,.80)):p=GORGE[int(f*(len(GORGE)-1))];bulle(g,f'BulleGorge{k+1}',p+(0,3.7,0),'grosseur = 0.75\nrepousse = 6.0\ndegats = 8.0\n')
# ------------------------------------------------------------------ le four
g=BL.groupe('PR4_Four');noeud(g,'Souffleuse',FOUR,'souffleuse',f'sortie = Vector3({RF-6.2:.2f}, 0, -3.4)')
for k in range(5):a=.40+k*T_/5 if False else .95+k*2*PI/5;noeud(g,f'Colonne{k+1}',FOUR+(11.4*math.cos(a),0,11.4*math.sin(a)),'colonne','','StaticBody3D',k*1.3)
E0=GORGE[-1];E1=GORGE[-4];le=vers(E1,E0);repere(g,'Entree',(GORGE[-3][0],FOUR[1],GORGE[-3][2]),le)
xn=FOUR[0]+RF+.4;noeud(g,'VitreNid',(xn,FOUR[1]-.2,-.9),'vitre','sourde = true\nrefus = "Le verre est épais. Il y a quelque chose, derrière."','StaticBody3D',PI/2)
# ------------------------------------------------------------------ le nid, et la remontée
g=BL.groupe('PR5_Nid');arb(g,'Nid',NID+(1.4,-.12,.6),'nid',0.,False,1.2);noeud(g,'Petit',NID+(1.5,.42,.6),'petit','echelle = 0.9','Node3D',-1.9)
gp=np.random.default_rng(3)
for k in range(11):
    a=k*2*PI/11+.3;q=3.4+.5*math.sin(k*2.7);p=NID+(q*math.cos(a),0,q*math.sin(a))
    if p[0]<NID[0]-.8 and abs(p[2]-NID[2])<3.6 or p[2]<NID[2]-2.4 and abs(p[0]-NID[0]+1.)<1.8:continue
    arb(g,f'Pousse{k+1}',p,f'pousse_{k%3}',k*1.1,False,.8+.5*gp.random())
noeud(g,'BulleMonte',(CHE[0],NID[1]+1.35,CHE[2]),'monte',f'course = {-NID[1]-1.35+.1:.2f}','AnimatableBody3D')
noeud(g,'Couvercle',(CHE[0],-.12,CHE[2]),'bloc','taille = Vector3(5.0, 0.3, 5.0)\nmatiere = 7','StaticBody3D')
BL.panneau(g,CHE[0]+1.2,NID[1]+.6,CHE[2]+3.4,'Une bulle, énorme, sans braise. Elle t\'attend. Monte dessus.',2.6)
# ------------------------------------------------------------------ salles, reprises, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=-60.
BL.salle('prs1','La première feuille',(-3.6,3.6),(16.8,24.),(-5.6,1.6),(0.,17.75,.2),0.,FD,secret=True)
BL.salle('prs2','Le premier arbre',(ARB[0]-4.2,ARB[0]+4.2),(ARB[1]-.6,ARB[1]+4.2),(ARB[2]-3.6,ARB[2]+4.),P_(ARB+(0,.1,-2.)),PI,FD,secret=True)
BL.salle('prs3','L\'atelier des verriers',(-36.6,-27.9),(ATE[1]-.6,ATE[1]+4.8),(ATE[2]-4.6,ATE[2]+4.6),P_(ATE+(-1.4,.1,0.)),-PI/2,FD,secret=True)
BL.salle('pr5','Le nid',(FOUR[0]+RF+.9,38.),(NID[1]-1.,-1.4),(-15.,3.4),P_(NID+(-3.0,.1,.4)),-PI/2,FD,'Il dort')
BL.salle('pr4','Le four',(FOUR[0]-RF-1.,FOUR[0]+RF+.8),(FOUR[1]-1.,FOUR[1]+15.),(FOUR[2]-RF-1.,FOUR[2]+RF+1.),P_(GORGE[-1]+(0,.1,0)),0.,FD,'La chaleur est insupportable. Quelque chose respire')
BL.salle('pr1','Le puits de sable',(-5.,5.),(YE-1.,YE+18.),(28.6,44.),DEPART,0.,FD,'Le sable t\'a porté jusqu\'ici. Il y a de la lumière, plus bas')
BL.salle('pr2','La forêt de verre',(-FX-1.,FX+1.),(-1.7,FH+2.),(-FZ-.4,36.),(0.,YE+.1,24.),0.,FD,'Rends la ligne entière : fige une bulle dans chaque trou, puis tire')
BL.salle('pr3','La gorge',(-34.,4.),(-28.,7.),(-34.6,24.),P_(GORGE[2]+(0,.1,0)),0.,FD,'Le feu remonte la galerie. Va de creux en creux')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=4.,plus=''):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+(0,.1,0)))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n{plus}')
f0=lambda x,z:(x,sol_(x,z),z)
for n,p,q,r_ in(('Puits',(0.,YE+2.,37.4),(0,0,30.),3.),('Balcon',(0.,YE,23.),(0,0,0),5.),('ParTerreSud',f0(8.6,16.4),(0,0,-10.),5.),('ParTerreOuest',f0(-16.,3.),(0,0,-10.),5.),('ParTerreEst',f0(17.6,2.4),(0,0,-10.),5.),('Sceau',f0(0.,-20.6),(0,0,-40.),5.),('Mere',(2.9,8.55,-3.6),(0,0,-20.),4.),
 ('PlateauA',(-15.,12.65,11.4),(0,0,-10.),2.6),('PlateauB',(14.9,12.05,12.4),(0,0,-10.),2.6),('Racines',P_(ARB+(0,0,-1.6)),ARB,3.),('Four',GORGE[-1]+(.4,.0,-.6),FOUR,4.),('Nid',NID+(-3.2,0,.4),NID,4.),('Cheminee',(CHE[0]-1.2,sol_(20.6,CHE[2]),CHE[2]) if False else f0(20.4,CHE[2]),(0,0,0),4.)):reprise(n,p,q,r_)
for k,c in enumerate(ABRIS):reprise(f'Abri{k+1}',c,GORGE[min(len(GORGE)-1,int(ABRIS_F[k][0]*(len(GORGE)-1))+3)],2.6)
O.append('[node name="Pirates" type="Node3D" parent="."]\n[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReserveFeuille',-1.7,17.68,-3.0,0,'Réserve d\'énergie : 20 points de plus, pour toujours. D\'ici, toute la forêt penche du même côté. Vers la gorge.')
BL.objet('EclatPremier',*P_(ARB+(-1.7,.05,.9)),6,'Éclat de mémoire oumé. Quelqu\'un l\'a posé au pied du plus petit arbre, comme on pose une fleur.')
BL.objet('MotPremier',*P_(ARB+(1.8,.05,.6)),4,'Un mot oumé, gravé dans la pierre : « première fois ».')
BL.objet('EclatAtelier',*P_(ATE+(.9,.05,-2.0)),6,'Éclat de mémoire oumé, dans une lentille ratée.')
BL.objet('CarnetAtelier',*P_(ATE+(1.2,.05,1.9)),7,'Des tablettes, traduites mot à mot : « Elle souffle, nous taillons. Les trois lentilles de l\'Observatoire sont à elle. On lui apporte du sable propre, elle nous laisse tranquilles. Ne jamais entrer quand elle inspire. »')
BL.objet('CanonTrempe',*P_(NID+(-1.0,.05,2.7)),19,'Anneau de verre trempé. Il épouse ton canon : une charge tient deux fois plus longtemps avant de surchauffer.')
BL.objet('CarnetNid',*P_(NID+(-1.6,.05,-3.0)),4,'Un mot oumé, au-dessus du nid, très haut. Eux aussi l\'avaient trouvé : « ne pas réveiller ».')
# ------------------------------------------------------------------ habillage
def extra(ch):
    import details as De,vide_pieces_formes as VF,recoins as RC,formes as FO;up=np.array([0,1.,0]);X1,Z1=np.array([1.,0,0]),np.array([0,0,1.]);unit_=FO.unit;H_=lambda p:(np.array(p,float),X1,-Z1,up)
    SOEUR={};FM=FO
    def MM(n):
        m=ha.MAILLES.setdefault(n,FM.M());SOEUR[id(m)]=n+'_verre';return m
    def soeur(m):n=SOEUR.get(id(m));return ha.MAILLES.setdefault(n,FM.M()) if n else m
    class Verrier:
        """les outils de formes.py ; ce qu'on demande en VITRE va dans le maillage de verre soufflé (alpha 0 : pas de braise)"""
        def __getattr__(s,n):
            f=getattr(FM,n);i=dict(tube=3,tour=5,bloc=4,disque=5,anneau=6,eclat=6).get(n)
            if i is None:return f
            def g(m,*a,**k):
                a=list(a)
                if n=='eclat' and len(a)==6:a.append(FM.VITRE)
                if len(a)>i and a[i]==FM.VITRE:a[i]=0.;m=soeur(m)
                return f(m,*a,**k)
            return g
    FO=Verrier();RE=RC.Recoin(dens);D1=lambda p:float(dens(np.array(p,float)[None])[0]);OR='#e0a83c'
    V1,V2,V3_,V4_='#1a4f42','#2c7a62','#5bb393','#a9e2c4';NOI,PRU,BRU,SAB,SAB2='#1c1a24','#3a2c38','#4a3830','#8a6846','#6d5038';BR1,BR2='#ff8a2c','#ffc266'
    def brins(m,p,n,h,g,cs=(V2,V3_,V1)):
        """une touffe d'herbe de verre : des lames fines, toutes du même côté"""
        w=g.uniform(0,6.28);d=np.array([math.cos(w),0,math.sin(w)])
        for i in range(n):
            q=p+RC.rond(g.uniform(0,6.28),g.uniform(0,.30)*h);l=h*g.uniform(.55,1.15);b=d*l*g.uniform(.15,.5)+RC.rond(g.uniform(0,6.28),.12*l);u=unit_(np.cross(b+up*l,Z1+.01))*.035*(1+h);t=q+up*l+b;k=q+up*l*.55+b*.35
            nn=unit_(np.cross(u,up*l+b));soeur(m).add([q-u,q+u,k+u*.7,k-u*.7,t],nn,cs[i%len(cs)],0.,[(0,1,2),(0,2,3),(3,2,4),(2,1,0),(3,2,0),(4,2,3)])
    def galet(m,p,e,g,c):VF.caillou(m,p,e,g,c,8)
    def gout(m,p,e,c,k=3):FO.tour(m,H_(p-up*e*1.5),0,0,[(0,0),(e*.62,e*.14),(e,e*.62),(e*.72,e*1.12),(e*.24,e*1.55),(.02,e*2.1)],c,k,7)
    def champi(m,p,h,r,g,c,c2):b=RC.rond(g.uniform(0,6.28),h*.18);FO.tube(m,[p-up*.05,p+up*h*.5+b*.4,p+up*h+b],[r*.28,r*.18,r*.16],c2,FO.VITRE,6);FO.tour(m,H_(p+up*h+b),0,0,[(r*.15,-.04*r),(r*.8,-.10*r),(r,.02*r),(r*.72,.36*r),(0,.52*r)],c,FO.VITRE,10);FM.tour(soeur(m),H_(p+up*(h-.07*r)+b),0,0,[(r*.70,0),(r*.2,.02)],BR1,5.,9)
    # =========================================================== la forêt : le sol
    g=np.random.default_rng(12);LIB=lambda x,z:(abs(x)/FX)**2.4+(abs(z)/FZ)**2.4<.86;loin_=lambda x,z:min([math.hypot(x-a[0],z-a[1])-a[2]*1.3 for a in ARBRES]+[math.hypot(x-e[0],z-e[2])-1.5 for e in EVENTS+[V4,V5]])
    def tirer(n,marge=.4):
        k=0
        while k<n:
            x,z=g.uniform(-FX,FX),g.uniform(-FZ,FZ+0.)
            if LIB(x,z) and loin_(x,z)>marge and not(abs(x)<2.6 and z<-15.) and not(z>17 and abs(x)<8):k+=1;yield np.array([x,sol_(x,z),z])
    m=[MM('detail_foret_herbe_%d'%i) for i in range(4)];quad=lambda p:(0 if p[0]<0 else 1)+(0 if p[2]<0 else 2)
    for i in range(80):                                         # par bosquets
        c=next(iter(tirer(1)));
        for j in range(int(g.integers(3,8))):
            x,z=c[0]+g.normal()*.9,c[2]+g.normal()*.9
            if LIB(x,z):brins(m[quad(c)],np.array([x,sol_(x,z)-.05,z]),int(g.integers(4,8)),g.uniform(.45,1.5),g)
    m=[MM('menu_foret_%d'%i) for i in range(4)]
    for i,p in enumerate(tirer(170,.2)):q=quad(p);galet(m[q],p+up*.05,g.uniform(.10,.34),g,[NOI,PRU,V1,BRU][i%4]) if i%3 else FO.eclat(m[q],p-up*.05,(g.normal()*.5,1,g.normal()*.5),g.uniform(.25,.8),g.uniform(.05,.12),[V2,V3_][i%2],g,FO.VITRE)
    m=[MM('detail_foret_champ_%d'%i) for i in range(4)]
    for i,c in enumerate(tirer(34,.5)):
        for j in range(int(g.integers(2,6))):
            x,z=c[0]+g.normal()*.6,c[2]+g.normal()*.6
            if LIB(x,z):h=g.uniform(.3,1.3)*(1.5 if j==0 else .8);champi(m[quad(c)],np.array([x,sol_(x,z),z]),h,h*g.uniform(.30,.5),g,[V2,V3_,'#3f6f8a'][i%3],V1)
    m=[MM('grand_foret_sol_%d'%i) for i in range(4)]
    for i,p in enumerate(tirer(46,.9)):                           # du verre tombé : de grosses branches mortes, des feuilles, des bulles vides
        q=m[quad(p)];w=g.uniform(0,6.28);d=np.array([math.cos(w),0,math.sin(w)])
        if i%3==0:l=g.uniform(1.4,3.4);P=[p+d*l*t+up*(.12+.25*math.sin(t*3.1)+sol_(*(p+d*l*t)[[0,2]])-p[1] if LIB(*(p+d*l*t)[[0,2]]) else .12) for t in(-.4,-.1,.2,.5)];FO.tube(q,P,[.08,.20,.17,.06],V1,FO.VITRE,7)
        elif i%3==1:e=g.uniform(.5,1.1);FO.tour(q,(p+up*e*.35,d,np.cross(d,up),unit_(up+d*.5)),0,0,[(0,-e*.5),(e*.6,-e*.35),(e*.8,.05),(e*.72,.35*e),(e*.55,.30*e),(e*.6,0),(0,-.3*e)],V2,FO.VITRE,11)
        else:
            for j in range(3):e=g.uniform(.5,1.2);s=p+RC.rond(w+j*2.1,.7)+up*.12;nn=unit_(up+g.normal(size=3)*.35);uu=unit_(np.cross(nn,X1));FO.tour(q,(s,uu,np.cross(nn,uu),nn),0,0,[(e,0),(e*.9,.07),(0,.04)],[V2,V3_][j%2],FO.VITRE,9)
    m=MM('fixe_foret_braise')                                    # des braises et du sable cuit, autour des bouches
    for e in EVENTS+[V4,V5]:
        for j in range(26):a=g.uniform(0,6.28);q=1.6+abs(g.normal())*1.3;x,z=e[0]+q*math.cos(a),e[2]+q*math.sin(a);y=sol_(x,z);s=g.uniform(.05,.16);FO.bloc(m,(x,y+s*.3,z),(unit_((1,g.normal()*.3,g.normal())),up,Z1),(s,s*.5,s*.8),[BR1,BR2,NOI,SAB2][j%4],[FO.LUEUR,FO.LUEUR,FO.MAT,FO.MAT][j%4],.0)
        for q0,c in((1.75,SAB2),(2.5,NOI)):FO.tour(m,(np.array([e[0],sol_(e[0]+1.9,e[2])-.02,e[2]]),X1,-Z1,up),0,0,[(q0+.5,-.06),(q0+.1,.06),(1.3,.03)],c,FO.MAT,20)
    # les fils : chaque bulle pend de la voûte, au bout d'un cheveu de verre
    m=MM('grand_foret_fils')
    for i in FIXES_:
        b=BULLES_[i];h=next((y for y in np.arange(b[1]+1.,26.,.1) if D1((b[0],y,b[2]))>0),24.);t=np.linspace(0,1,7);P=[(b[0]+.25*math.sin(q*5+i),b[1]+1.05+(h-b[1]-1.)*q,b[2]+.25*math.cos(q*4+i)) for q in t];FO.tube(m,P,.028,V3_,FO.VITRE,3,False);gout(m,np.array(P[0])+up*.1,.13,V3_)
        for j in(2,4):gout(m,np.array(P[j]),.09,V2)
    # la voûte : des pendeloques par centaines
    m=[MM('grand_foret_voute_%d'%i) for i in range(2)];k=0
    while k<150:
        x,z=g.uniform(-FX,FX),g.uniform(-FZ,FZ)
        if not LIB(x,z) or math.hypot(x,z+2)<2.6:continue
        k+=1;h=next((y for y in np.arange(9.,26.,.15) if D1((x,y,z))>0),None)
        if h is None:continue
        l=g.uniform(.5,3.2);p=np.array([x,h+.2,z]);FO.tube(m[k%2],[p,p-up*l],[.09,.02],V1,FO.VITRE,5,False);gout(m[k%2],p-up*(l+.15),g.uniform(.12,.34),[V2,V3_,V4_][k%3])
    # les parois : des coulées de verre figées, et des étagères
    m=MM('grand_foret_parois');k=0
    while k<64:
        a=g.uniform(0,6.28);y=g.uniform(1.5,15.);d=np.array([math.cos(a),0,math.sin(a)]);q=next((q for q in np.arange(8.,36.,.15) if D1((d[0]*q,y,d[2]*q))>0),None);k+=1
        if q is None or d[2]>.6 and y>8 or abs(d[0])<.2 and d[2]<0:continue
        p=d*(q+.15)+up*y;u=np.cross(up,d)
        if k%3==0:[FO.tour(m,H_(p-d*.1+u*j*.5+up*j*.6),0,0,[(0,-.1),(.5-.08*j,-.06),(.62-.08*j,.03),(.4,.12),(0,.14)],[V2,V3_][j%2],FO.VITRE,9) for j in range(3)]
        else:
            l=g.uniform(1.5,5.);P=[p+up*l*.5-d*.05,p+up*l*.2-d*.35,p-up*l*.2-d*.42,p-up*l*.5-d*.30];FO.tube(m,P,[.34,.30,.22,.05],[V1,V2][k%2],FO.VITRE,7);gout(m,P[-1]-up*.1,.16,V3_)
            for j in(-1,1):FO.tube(m,[P[0]+u*j*.35,P[1]+u*j*.4,P[2]+u*j*.38+up*l*.15],[.2,.17,.04],V2,FO.VITRE,6)
    # le balcon et la rampe
    m=MM('detail_balcon')
    for i in range(16):x=g.uniform(-6.2,6.2);z=g.uniform(18.4,27.);p=np.array([x,YE,z]);(brins(m,p,6,g.uniform(.4,.9),g) if abs(x)>3 else galet(m,p,g.uniform(.1,.25),g,[NOI,PRU][i%2]))
    for s in(-1,1):FO.eclat(m,(s*6.2,YE-.2,18.8),(s*.2,1,-.2),2.4,.34,V2,g,FO.VITRE);FO.eclat(m,(s*5.6,YE-.2,19.6),(-s*.3,1,.2),1.4,.24,V3_,g,FO.VITRE)
    RE.galerie(m,list(RAMPE[2:-3]),np.random.default_rng(91),[RE.m_cristaux((V1,V2,V3_,V1,V2),[NOI,PRU]),RE.m_racines,None],[lambda m,q,r:gout(m,q-up*.3,.2,V2),None],[lambda m,q,r:brins(m,q,6,.6,r),RE.cailloux((NOI,PRU)),lambda m,q,r:champi(m,q,r.uniform(.3,.7),.22,r,V2,V1)],1.5)
    # =========================================================== le puits : du sable, encore du sable, et ce qui est tombé avec
    m=MM('fixe_puits');Q=PUI;FO.tour(m,H_(Q-up*.1),0,0,[(3.2,.0),(2.4,.25),(1.2,.9),(.35,1.25),(0,1.28)],SAB,FO.MAT,20);FO.tour(m,H_(Q+(0,.0,-3.)),0,0,[(2.2,.0),(1.5,.12),(.6,.32),(0,.36)],SAB2,FO.MAT,16)
    m=MM('detail_puits')
    for i in range(12):a=g.uniform(0,6.28);p=Q+RC.rond(a,g.uniform(1.6,2.8))+up*.15;galet(m,p,g.uniform(.12,.4),g,[NOI,PRU,'#5a4436'][i%3])
    FO.tube(m,[Q+(1.9,.3,.8),Q+(1.4,1.0,1.4),Q+(.6,1.1,1.9)],.09,'#d9cbb0',FO.MAT,7);[FO.tube(m,[Q+(1.8-.3*j,.5+.14*j,.95+.22*j),Q+(1.5-.3*j,1.1+.05*j,.5+.2*j),Q+(1.1-.3*j,.9,.2+.25*j)],[.05,.045,.02],'#d9cbb0',FO.MAT,5) for j in range(4)]    # des côtes, prises dans le sable
    # =========================================================== la gorge : la suie, le verre qui a coulé, et des creux où l'on a attendu
    m=MM('grand_gorge');g2=np.random.default_rng(21)
    for i in range(3,len(GORGE)-3,2):
        p=GORGE[i];d=GORGE[i+1]-GORGE[i-1];d/=np.linalg.norm(d);u=unit_(np.cross(up,d))
        for s in(-1,1):
            y=g2.uniform(1.6,3.8);q=next((q for q in np.arange(.6,5.,.1) if D1(p+u*s*q+up*y)>0),None)
            if q is None or q>3.4:continue
            c=p+u*s*(q+.10)+up*y;l=g2.uniform(1.,2.6);f=d*l*.5*(-1)                      # tout est couché vers le haut, dans le sens du souffle
            FO.tube(m,[c+f*-.8,c-u*s*.28,c+f*.8-u*s*.22+up*.15,c+f*1.7-u*s*.05+up*.25],[.10,.26,.20,.04],[V1,NOI,V2][i%3],FO.VITRE,7)
        if i%4==1:
            h=next((h for h in np.arange(1.5,8.,.1) if D1(p+up*h)>0),5.)
            for j in range(3):c=p+up*(h+.1)+u*(j-1)*1.1;l=g2.uniform(.5,1.3);FO.tube(m,[c,c-up*l*.6-d*.3*l,c-up*l-d*1.0*l],[.22,.13,.03],[V1,NOI][j%2],FO.VITRE,6)
    m=MM('detail_gorge')
    for i in range(2,len(GORGE)-2):
        p=GORGE[i]
        for j in range(4):q=p+RC.rond(g2.uniform(0,6.28),g2.uniform(.6,2.1));y=next((y for y in np.arange(q[1]+1.2,q[1]-1.5,-.05) if D1((q[0],y,q[2]))>0),None);y and (galet(m,np.array([q[0],y+.03,q[2]]),g2.uniform(.06,.22),g2,[NOI,PRU,V1][j%3]) if j else FO.disque(m,H_((q[0],y+.02,q[2])),0,0,g2.uniform(.12,.3),[BR1,NOI][i%2],[FO.LUEUR,FO.MAT][i%2],8))
    for k,c in enumerate(ABRIS):
        RE.garnir(m,np.array(c),np.random.default_rng(300+k),[RE.m_cristaux((V1,V2,V3_,V2,V1),[NOI,PRU]),RE.m_gravure(OR,'#c9bb9f') if k%2 else None,RE.m_racines],[lambda m,p,r:RE.pot(m,p,r,1.1),lambda m,p,r:brins(m,p,6,.5,r),RE.cailloux((NOI,PRU)),lambda m,p,r:champi(m,p,.5,.2,r,V3_,V1)],(),n=8,k1=3.4,k0=.6)
        RE.bougie(m,np.array(c)+RC.rond(k*1.7,1.1)+up*.02,1.3)
    # =========================================================== le four : un sol de verre fondu, des anneaux d'essais ratés, des tas de sable
    m=MM('fixe_four');Q=FOUR;C0=(Q+up*.015,X1,-Z1,up)
    for q0,q1,c,k in((0,3.4,'#241c22',FO.MAT),(3.5,3.65,BR1,FO.LUEUR),(3.7,7.6,'#2c2229',FO.MAT),(12.9,13.05,BR1,FO.LUEUR),(13.1,17.6,'#30262a',FO.MAT)):FO.anneau(m,C0,0,0,q0,q1,.012,c,k,56)
    g3=np.random.default_rng(31)
    for k in range(34):                                            # des fissures où ça rougeoie
        a=k*2*PI/34+g3.normal()*.05;q=g3.uniform(3.7,6.);P=[Q+up*.03+RC.rond(a+g3.normal()*.06*j,q+j*1.5) for j in range(int(g3.integers(3,7)))];FO.tube(m,P,[.05]*(len(P)-1)+[.01],[BR1,'#c4431c'][k%2],FO.LUEUR,4,False)
    m=MM('grand_four')
    for k in range(26):
        a=k*2*PI/26+.1;q=next((q for q in np.arange(14.,22.,.1) if D1(Q+RC.rond(a,q)+up*1.6)>0),None)
        if q is None or q>19.3:continue
        p=Q+RC.rond(a,q-.5)
        if math.hypot(p[0]-GORGE[-3][0],p[2]-GORGE[-3][2])<3.4 or abs(p[2]+.6)<2.8 and p[0]>18:continue
        if k%3==0:e=g3.uniform(1.0,1.7);FO.tour(m,H_(p-up*.05),0,0,[(e*1.6,0),(e*1.15,.3*e),(e*.5,.75*e),(0,.9*e)],[SAB,SAB2][k%2],FO.MAT,13)
        elif k%3==1:[FO.eclat(m,p+RC.rond(j*2.1,.5),(-math.cos(a)*.35+g3.normal()*.3,1,-math.sin(a)*.35+g3.normal()*.3),g3.uniform(1.4,3.8),g3.uniform(.2,.42),[V1,V2,V3_][j%3],g3,FO.VITRE) for j in range(4)]
        else:e=g3.uniform(.7,1.2);FO.tour(m,(p+up*e*.7,RC.rond(a+1.57,1.),up,-RC.rond(a,1.)),0,0,[(0,-e*.5),(e*.7,-e*.4),(e*.95,.0),(e*.85,.3*e),(e*.7,.25*e),(e*.75,0),(0,-.3*e)],V2,FO.VITRE,13)
    for k in range(22):                                            # la voûte noire, et ce qui en pend
        a=g3.uniform(0,6.28);q=g3.uniform(2.,14.);h=next((h for h in np.arange(4.,15.,.1) if D1(Q+RC.rond(a,q)+up*h)>0),None)
        if h:l=g3.uniform(.8,2.6);c=Q+RC.rond(a,q)+up*(h+.2);FO.tube(m,[c,c-up*l],[.34,.05],[NOI,V1][k%2],FO.VITRE,6,False);gout(m,c-up*(l+.2),g3.uniform(.18,.4),[V2,V3_][k%2])
    m=MM('detail_four')
    for k in range(70):a=g3.uniform(0,6.28);q=g3.uniform(4.,16.6);p=Q+RC.rond(a,q);galet(m,p+up*.03,g3.uniform(.07,.24),g3,[NOI,PRU,V1,'#d9cbb0'][k%4])
    # =========================================================== le nid : du sable fin, des tentatures de fils, des galets rangés
    m=MM('detail_nid');Q=NID;FO.tour(m,H_(Q+(1.4,-.02,.6)),0,0,[(3.0,.0),(2.5,.10),(1.4,.16),(0,.12)],SAB,FO.MAT,22);g4=np.random.default_rng(41)
    for k in range(15):a=k*2*PI/15;galet(m,Q+(1.4,.12,.6)+RC.rond(a,2.7),.16+.05*math.sin(k*3.),g4,[V3_,'#e6d6b2','#c78a52'][k%3])
    RE.garnir(m,Q,g4,[RE.m_cristaux((V1,V2,V3_,V4_,V2),[NOI,PRU]),RE.m_racines,None],[lambda m,p,r:brins(m,p,7,.8,r),lambda m,p,r:champi(m,p,r.uniform(.4,.9),.3,r,V3_,V1),RE.cailloux((NOI,PRU))],[lambda m,q,r:gout(m,q-up*.4,.24,V3_),lambda m,q,r:gout(m,q-up*.7,.16,V4_)])
    for k in range(30):a=g4.uniform(0,6.28);q=g4.uniform(.4,3.8);t=Q+RC.rond(a,q)+up*g4.uniform(2.2,3.6);h=next((h for h in np.arange(t[1]-Q[1],6.,.1) if D1((t[0],Q[1]+h,t[2]))>0),4.6);FO.tube(m,[t,(t[0],Q[1]+h+.1,t[2])],.01,V3_,FO.VITRE,3,False);gout(m,t,g4.uniform(.05,.12),['#ffe0a0',V4_,V3_][k%3],[FO.LUEUR,FO.VITRE,FO.VITRE][k%3])
    m=MM('detail_cheminee')
    for k in range(34):
        a=g4.uniform(0,6.28);y=g4.uniform(NID[1]+1.,-1.6);d=RC.rond(a,1.);p=np.array([CHE[0],y,CHE[2]])+d*2.42;FO.tube(m,[p+up*.7,p-d*.16,p-up*.8-d*.05],[.16,.14,.03],[V1,V2,V3_][k%3],FO.VITRE,6)
    # =========================================================== le premier arbre, tout petit, sous les racines du plus grand
    m=MM('detail_racines');Q=ARB;g5=np.random.default_rng(51);FO.tour(m,H_(Q+(0,-.02,.4)),0,0,[(1.5,0),(1.3,.16),(.7,.26),(0,.27)],SAB,FO.MAT,18);FO.anneau(m,H_(Q+(0,.05,.4)),0,0,1.55,1.68,.10,OR,FO.LUEUR,30)
    for k in range(9):a=k*2*PI/9;galet(m,Q+(0,.05,.4)+RC.rond(a,2.05),.13,g5,['#e6d6b2','#c9bb9f',V3_][k%3])
    RE.garnir(m,Q,g5,[RE.m_gravure(OR,'#c9bb9f'),RE.m_racines,RE.m_cristaux((V1,V2,V3_,V4_,V2),[NOI,PRU]),RE.m_racines],[lambda m,p,r:RE.pot(m,p,r,1.2),lambda m,p,r:[RE.bougie(m,p+RC.rond(j*2.1,.18),1.2) for j in range(3)],lambda m,p,r:brins(m,p,6,.7,r),lambda m,p,r:champi(m,p,.7,.28,r,V3_,V1)],[RE.p_racine,lambda m,q,r:gout(m,q-up*.3,.2,V3_)])
    # =========================================================== l'atelier des verriers
    m=MM('detail_atelier');Q=ATE;g6=np.random.default_rng(61);CL,CL2,NUI='#dccfb4','#c9bb9f','#3a4a68';verres=lambda m,t,r:(FO.anneau(m,(t+up*.16,X1,up,Z1),0,0,.10,.14,.05,OR,FO.LUEUR,14),FO.disque(m,(t+up*.16+Z1*.02,X1,up,Z1),0,0,.10,'#9fdfe4',FO.LUEUR,12,.01));fiole=lambda m,t,r:FO.tour(m,H_(t),0,0,[(.09,0),(.13,.08),(.11,.2),(.04,.3),(.05,.36)],[V2,V3_,'#c78a52'][int(r.integers(3))],FO.VITRE,9);tas_=lambda m,t,r:RE.tasse(m,t,1.2,'#c78a52')
    p=Q+(-.3,0,-1.2);FO.bloc(m,p+up*.42,(X1,up,Z1),(1.25,.42,.62),CL2,FO.PIERRE,.06);FO.bloc(m,p+up*.88,(X1,up,Z1),(1.35,.06,.72),CL,FO.PIERRE,.03)
    for j in range(4):FO.tube(m,[p+(-.9+.55*j,.96,-.3),p+(-.9+.55*j+.2,1.0,.45)],.03,['#8a6242',OR][j%2],FO.MAT,5);verres(m,p+(-.95+.6*j,.94,.15),g6)
    for k,(dx,dz,l) in enumerate(((-2.9,2.7,2.2),(-2.6,2.95,2.0),(-2.3,3.1,2.3))):FO.tube(m,[Q+(dx,.02,dz),Q+(dx-.25,l,dz+.45)],.028,'#8d8f94',FO.NU,6);gout(m,Q+(dx-.25,l+.30,dz+.45),.16,[V3_,V2,V4_][k])                    # leurs cannes, avec le dernier verre au bout
    RE.garnir(m,Q,g6,[RE.rayons([fiole,verres,fiole,tas_],1.8,(.6,1.15,1.7),.32,CL2,FO.PIERRE),RE.m_carte(.9,.6),RE.rayons([verres,verres,fiole],1.6,(.6,1.15,1.7),.32,'#8a6242',FO.MAT),RE.tenture('#58a082','#e6d6b2',OR,.5,1.4,2.2)],[lambda m,p,r:RE.panier(m,p,1.1),lambda m,p,r:RE.tabouret(m,p),lambda m,p,r:RE.pot(m,p,r,1.3)],[lambda m,q,r:gout(m,q-up*.3,.18,V3_)])
    for k in range(9):z=ATE[2]-1.6+.4*k;FO.tube(m,[(-27.9,ATE[1]+1.12,z),(-27.9,ATE[1]+3.5,z)],.04,OR,FO.LUEUR,5,False)
    for n,p,t,l in DALLES:
        z=np.array([math.sin(l),0,math.cos(l)]);x=np.array([math.cos(l),0,-math.sin(l)]);p=np.array(p,float);R=(p-z*.30,x,up,z);FO.pave(m,R,0,0,t[0]/2,t[1]/2,.29,'#efe6d2',FO.PIERRE,.04)
        for s in(-1,1):FO.plaque(m,(p,x,up,z),s*(t[0]/2+.09),0,.09,t[1]/2+.18,OR,FO.LUEUR,.01,.03);FO.plaque(m,(p,x,up,z),0,s*(t[1]/2+.09),t[0]/2,.09,OR,FO.LUEUR,.01,.03)
    # le tour du sceau : un bourrelet de verre, soufflé d'un seul jet, et des côtes
    m=MM('grand_foret_sceau');S=SCEAU+(0,0,.35)
    for k in range(26):a=k*2*PI/26;d=X1*math.cos(a)+up*math.sin(a);FO.bloc(m,S+d*4.75,(d,np.cross(Z1,d),Z1),(.55+.12*math.sin(k*2.3),.60,.62),[V1,V2,NOI][k%3],FO.VITRE,.12)
    for s in(-1,1):FO.eclat(m,S+(s*5.6,-3.1,.6),(s*.35,1,.1),4.6,.62,V2,g,FO.VITRE);FO.eclat(m,S+(s*6.7,-3.1,.9),(s*.5,1,.1),2.8,.42,V3_,g,FO.VITRE)
ha.habiller('profondeurs',terre,{'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ la scène
arb('PR2_Foret','PremierArbre',ARB+(0,.22,.4),'pousse_1',0.,False,1.1)
S_PLUS=[]
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    c=(.62,.96,.80) if y_>6. and z<16. and x>-27. else (1.,.62,.32)
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color({c[0]}, {c[1]}, {c[2]}, 1)\nlight_energy = {1.05*f:.2f}\nomni_range = {q*1.45:.1f}\nomni_attenuation = 1.4\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('arbre','arbre_verre'),('bulle','bulle_verre'),('bouche','bouche_verre'),('sceau','sceau_verre'),('vitre','vitre_verre'),('souffle','souffle_gorge'),('souffleuse','souffleuse'),('colonne','colonne_verre'),('petit','petit_souffleur'),('monte','bulle_monte'),('anneau','anneau'),('dalle','dalle_portail'),('eclats_portail','eclat_portail')))
RACINE='\nvent = -30.0\nmines_attente = 9999.0'
REMPLACE=[('path="res://shaders/canyon.gdshader"','path="res://shaders/verre_noir.gdshader"'),('path="res://scripts/canyon.gd"','path="res://scripts/profondeurs.gd"'),('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.13, 0.20, 0.19, 1)'),('fog_density = 0.0032','fog_density = 0.012'),('ambient_light_color = Color(0.56, 0.64, 0.86, 1)','ambient_light_color = Color(0.44, 0.60, 0.62, 1)'),('ambient_light_energy = 0.56','ambient_light_energy = 0.66'),('light_energy = 0.7','light_energy = 0.0'),('shadow_enabled = true\nshadow_bias = 0.06','shadow_enabled = false\nshadow_bias = 0.06')]
NOM='Profondeurs'
exec(open('outils/canyon_scene.py').read())
json.dump(dict(GORGE=[P_(p) for p in GORGE],ABRIS=[P_(p) for p in ABRIS],BULLES=[P_(p) for p in BULLES_],TROUS=TROUS,EVENTS=EVENTS,FOUR=P_(FOUR),NID=P_(NID),CHE=P_(CHE),ARB=P_(ARB),ATE=P_(ATE),RAMPE=[P_(p) for p in RAMPE],RACINES=[P_(p) for p in trace_(RACINES_P,1.4)],V4=V4,V5=V5),open('/tmp/profondeurs_reperes.json','w'))
