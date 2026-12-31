# suite de nids.py : ce qui est construit (blocs habillés par outils/habillage.py), les branches, puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):return np.asarray(x,float)*0-20.
BL.sol=sol_;rr=np.random.default_rng(14)
def terre(x,z):return -20.
P_=lambda p:tuple(round(float(v),3) for v in p)
def noeud(g,n,p,script,plus,genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def T_(a):return np.array([-math.sin(a*RAD),0.,-math.cos(a*RAD)])
def Bp(g,n,a,r0,r1,y0,y1,l,m,t=0.,o=(0.,0.)):
    """un bloc tourné vers le centre (ou vers o) : de r0 à r1, large de l, décalé de t le long de la paroi"""
    c=pol(a,(r0+r1)/2)+T_(a)*t;c=c+(o[0],0,o[1]);B(g,n,(c[0]-(r1-r0)/2,c[0]+(r1-r0)/2),(y0,y1),(c[2]-l/2,c[2]+l/2),m,a*RAD)
vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))                      # le lacet d'un regard de p vers q
DEPART=P_(pol(ANG_E,55.,YA+.1))
# --- l'arrivée : un couloir, une porte de pierre claire, et tout le ciel d'un coup
g=BL.groupe('NI1_Arrivee');q=RY(ANG_E,YA)+1.4
for s in(-1,1):Bp(g,'Jambage',ANG_E,q-.6,q+.6,YA-.3,YA+3.5,.9,PALE,s*2.1)
Bp(g,'Linteau',ANG_E,q-.7,q+.7,YA+3.4,YA+4.4,5.2,PALE);Bp(g,'LisereDore',ANG_E,q-3.4,q-3.26,YA,YA+.04,3.2,DORE)
noeud(g,'VersLaCite',pol(ANG_E,57.6,YA+1.8),'passage','taille = Vector3(5, 5, 2.0)\nvers = "cite"\ncode = "ci9"\nentree = "nids"')
O.append(f'[node name="Arrivee_cite" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = {vers(DEPART,(0,0,0)):.3f}\n')
BL.panneau(g,*P_(pol(ANG_E-2.,RY(ANG_E,YA)-1.6,YA+.6)),'Les nuages sont en dessous. Au-dessus, des nids grands comme des barques.',5)
# --- la galerie du Grand Vide
for s in(-1,1):Bp(g,'Jambage',VID_,RY(VID_,YA)+1.6,RY(VID_,YA)+2.6,YA-.3,YA+3.2,.8,PALE,s*2.)
noeud(g,'VersLeGrandVide',VIDE_[2]+pol(VID_,-1.)+(0,1.6,0),'passage','taille = Vector3(4.6, 5, 4.6)\nvers = "vide"\ncode = "gv3"\nentree = "nids"')
c=pol(VID_,RY(VID_,YA)-.4,YA+.1);O.append(f'[node name="Arrivee_vide" type="Marker3D" parent="."]\ntransform = {tr(*P_(c))}\nmetadata/lacet = {vers(c,(0,0,0)):.3f}\n')
BL.panneau(g,*P_(au_mur(287.,-1.4,YA+.6)),'Une galerie descend. Du fond monte un grondement d\'eau.',4)
# --- la course du vent : un pan de pierre claire où courir
g=BL.groupe('NI2_Vent');AV,LV=235.3,9.2;FV=min(float(RY(a,16.)) for a in np.arange(229.,242.,1.))-1.25
Bp(g,'Pan',AV,FV,FV+.8,12.4,19.6,LV,PALE);Bp(g,'LisereDore',AV,FV-.05,FV+.02,15.3,15.4,LV-.5,DORE)
BL.panneau(g,*P_(au_mur(249.5,-2.,YA+.6)),'Le premier nid tient encore. Après lui, un vieux pan de mur : Soren court dessus.',4)
# --- les pierres qui tombent : l'Ancre les arrête
g=BL.groupe('NI3_Pierres')
for i,a in enumerate((179.9,174.6)):
    for j in(0,1):noeud(g,f'Pierre{2*i+j+1}',pol(a,RY(a,24.)-4.1,0.),'chute',f'taille = Vector3(3.2, 0.9, 3.2)\nhaut = 43.0\nbas = 3.0\nvitesse = 3.4\ndecalage = {(j*.5+i*.27)%1}','AnimatableBody3D')
BL.panneau(g,*P_(au_mur(186.5,-2.,YC_+.6)),'Des pierres se décrochent du bord, sans fin. L\'Ancre peut les arrêter.',4)
# --- la tour du fileur : son métier, ses bobines, et le dévidoir sur son socle
g=BL.groupe('NI4_Tour')
c=TC+(0,YT,0);B(g,'Stele',(c[0]-.55,c[0]+.55),(YT-.1,YT+.62),(c[2]-.55,c[2]+.55),PALE,AE*RAD)
for a,l in((AO+42.,1.7),(AO-40.,1.7)):Bp(g,'Banc',a,RT-2.,RT-1.2,YT-.1,YT+.5,l,PALE,0.,(TC[0],TC[2]))
for s in(-1,1):Bp(g,'Jambage',AE,RT-1.1,RT+.35,YT-.2,YT+2.9,.55,PALE,s*1.4,(TC[0],TC[2]))
Bp(g,'Linteau',AE,RT-1.15,RT+.4,YT+2.9,YT+3.5,3.5,PALE,0.,(TC[0],TC[2]));Bp(g,'LisereDore',AE,RT+1.,RT+1.12,YT,YT+.04,3.,DORE,0.,(TC[0],TC[2]))
BL.panneau(g,*P_(TC+pol(AO,2.6)+(0,YT+.6,0)),'La maison d\'un fileur. Son fil d\'or part dans le vide, d\'anneau en anneau.',3)
# --- les anneaux d'or
ANN={}
def anneau_(n,p):ANN[n]=np.array(p,float);noeud('NI5_Anneaux',n,p,'anneau','')
BL.groupe('NI5_Anneaux')
BT=T_C+DN*7.9;R1=BT+DN*12.6+(0,YT+9.6,0);anneau_('Tour',R1)                                                    # de la tour à l'aiguille du nord
gn=(GN-N_C)*(1,0,1);gn/=np.linalg.norm(gn);BN=N_C+gn*5.3;anneau_('Nord1',BN+gn*11.+(0,YN+10.6,0));anneau_('Nord2',BN+gn*22.6+(0,YN+16.5,0))      # deux de suite, jusqu'au grand nid
gm=(M_C-GN)*(1,0,1);gm/=np.linalg.norm(gm);BG=GN*(1,0,1)+gm*4.6;anneau_('Nid',BG+gm*10.+(0,YG+13.8,0))                              # du grand nid à l'escalier
anneau_('Depart',(2.4,YA+12.6,27.6));anneau_('Oubliee',(-19.,YB_+9.4,21.8))                                      # le raccourci du départ, et l'aire oubliée
BL.panneau('NI5_Anneaux',*P_(au_mur(270.,-3.6,YA+.6)),'Un anneau d\'or flotte au-dessus du vide. Il attend un fil.',4)
# --- sous l'aiguille du milieu, une toile rose ; sous la tour, une autre
g=BL.groupe('NI6_Toiles');noeud(g,'RoseEpaule',S_C+(0,YS+.75,.5),'toile','rayon = 2.4\nrebond = 28.0','StaticBody3D');bt=T_C+pol(252.,12.6);noeud(g,'RoseBalcon',bt+(0,20.2,0),'toile','rayon = 1.7\nrebond = 11.5','StaticBody3D')
# --- l'escalier des nuées : deux grands piliers, un cercle d'or, un sol de dalles
g=BL.groupe('NI7_Escalier');ZE=float(M_C[2]-6.4)
for s in(-1,1):
    x=M_C[0]+s*3.9;B(g,'Pilier',(x-.75,x+.75),(YM-.6,YM+7.2),(ZE-.75,ZE+.75),PALE);B(g,'Chapiteau',(x-1.05,x+1.05),(YM+7.2,YM+8.),(ZE-1.05,ZE+1.05),PALE);B(g,'LisereDore',(x-.8,x+.8),(YM+6.7,YM+6.84),(ZE+.74,ZE+.80),DORE)
B(g,'Seuil',(M_C[0]-2.9,M_C[0]+2.9),(YM-.5,YM+.12),(ZE-1.2,ZE+.9),PALE);B(g,'LisereDore',(M_C[0]-.06,M_C[0]+.06),(YM,YM+.03),(ZE+1.,M_C[2]+5.6),DORE)
for a in(205.,335.):Bp(g,'Stele',a,5.3,5.9,YM-.2,YM+2.3,1.3,PALE,0.,(M_C[0],M_C[2]))
PIED=(float(M_C[0]),YM+.12+.30,ZE-2.35)
BL.panneau(g,*P_(M_C+(0,YM+.6,1.)),'L\'escalier des nuées. La ville est là-haut, au bout. Quelqu\'un a posé des paquets sous les marches.',4.5)
# --- salles, reprises, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
def boite_salle(c,d,y0,y1):return (float(c[0]-d),float(c[0]+d)),(y0,y1),(float(c[2]-d),float(c[2]+d))
BL.salle('nd7','Le terrier',*boite_salle(TER+pol(228.6,1.2),2.9,YB_-.6,YB_+2.8),P_(TER+(0,.1,0)),0.,1.5,secret=True)
BL.salle('nd8','L\'aire oubliée',*boite_salle(L_C,3.6,12.4,17.),P_(L_C+(0,13.1,0)),vers(L_C,S_C),1.5,secret=True)
BL.salle('nd9','L\'atelier sous la tour',*boite_salle(ATE,4.6,19.,23.2),P_(ATE+(0,.1,0)),0.,1.5,secret=True)
BL.salle('nd0','La falaise',*boite_salle(pol(ANG_E,50.),9.,YA-1.,YA+5.),DEPART,vers(DEPART,(0,0,0)),1.5,'La sortie est au bout du couloir')
BL.salle('nd2','La crèche',*boite_salle(CR_,9.6,YB_-1.,YB_+7.),P_(pol(218.,RW(218.)+5.,YB_+.1)),vers(pol(218.,1.),(0,0,0))+math.pi,1.5,'Les petits ne disent rien quand on passe')
BL.salle('nd3','La tour du fileur',*boite_salle(T_C,8.6,YT-1.,YT+9.),P_(T_C+pol(AO,7.4)+(0,YT+.1,0)),vers(P1,TC),1.5,'Le fil part de la porte de l\'est')
BL.salle('nd6','L\'escalier des nuées',*boite_salle(M_C,8.4,YM-1.5,YM+12.),P_(M_C+(0,YM+.1,3.)),0.,1.5,'La ville est au bout')
BL.salle('nd5','Le grand nid',*boite_salle(GN,8.,YG-1.5,YG+8.),P_(GN+(0,.1,0)),vers(GN,M_C),1.5,'La mère n\'est jamais loin')
BL.salle('nd4','L\'aiguille du nord',*boite_salle(N_C,6.4,YN-1.5,YN+7.),P_(N_C+(0,YN+.1,0)),vers(N_C,GN),1.5,'Deux anneaux de suite')
BL.salle('nd1','Les Nids',(-52.,52.),(-2.,56.),(-50.,50.),P_(au_mur(ANG_E,-2.,YA+.1)),vers(pol(ANG_E,40.),(0,0,0)),1.5,'Monte par l\'ouest, de nid en nid')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=5.):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+(0,.1,0)))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
reprise('Depart',au_mur(ANG_E,-2.,YA),(0,0,0),7.);reprise('Ouest',au_mur(253.,-1.6,YA),au_mur(243.4,-2.4,YA),6.);reprise('Est',au_mur(290.,-1.8,YA),(0,0,0),6.);reprise('Vent',au_mur(222.,-1.6,YB_),au_mur(235.,-1.6,YB_),7.);reprise('Creche',CR_,pol(203.,50.),6.5)
reprise('Pierres',au_mur(190.,-1.6,YC_),au_mur(180.,-3.6,YC_),8.);reprise('Aire',au_mur(166.,-1.8,YD),P0,6.);reprise('Pont',au_mur(152.,-1.8,YD),T_C,6.);reprise('Tour',T_C+pol(AE,6.6)+(0,YT,0),R1,3.4);reprise('TourOuest',T_C+pol(AO,7.)+(0,YT,0),TC,3.)
reprise('Nord',N_C+(0,YN,0),GN,6.);reprise('GrandNid',GN,M_C,8.);reprise('Escalier',M_C+(0,YM,2.),M_C+(0,0,-9.),7.);reprise('Epaule',S_C+(-2.6,YS,-1.),ANN['Depart'],3.6);reprise('Oubliee',L_C+(0,13.,0),au_mur(218.,0.,YB_),3.4);reprise('Balcon',B_C+(0,19.5,0),ATE,3.)
O.append('[node name="Pirates" type="Node3D" parent="."]\n')          # personne : la falaise est aux bêtes. Le nœud reste, region.gd le cherche
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('Grappin',*P_(TC+(0,YT+.62,0)),18,'Le Grappin : le dévidoir d\'un fileur oumé. Son fil s\'accroche aux anneaux d\'or. Regarde un anneau, puis appuie sur Grappin. Saute pour lâcher.')
BL.objet('ReserveNid',*P_(GN+pol(150.,1.6)+(0,.05,0)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. Les petits s\'en servaient d\'oreiller.')
BL.objet('EclatTerrier',*P_(TER+pol(228.6,1.5)+(0,.05,0)),6,'Éclat de mémoire oumé. Quelque chose l\'avait rangé là, avec d\'autres choses qui brillent.')
BL.objet('EclatOublie',*P_(L_C+(0,13.05,0)),6,'Éclat de mémoire oumé. Le nid est froid. Les œufs, eux, ont bien éclos.')
BL.objet('ReserveAtelier',*P_(ATE+pol(70.,2.1)+(0,.05,0)),0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('CarnetGrimpeur',*P_(au_mur(163.2,-1.,YD)+(0,.05,0)),7,'Cahier d\'un pirate, picoré sur les bords : « Monté chercher des œufs pour la cantine. Il y a la mère. Je redescends par où je peux. »')
BL.objet('CarnetFileur',*P_(ATE+pol(200.,1.9)+(0,.05,0)),7,'Des nœuds sur une corde, une ligne par jour. La visière traduit la dernière : « Demain, je finis le fil jusqu\'en bas. »')
# --- habillage
HEX=['#3f4f96','#86395f','#58a082','#e6d6b2','#3f4f96','#58a082'];BOIS_=['#6b4a32','#8a6242','#a77f55','#5a3d2c','#c2a27a','#7a5638'];PAILLE='#cfae6a'
def extra(ch):
    r=np.random.default_rng(6);import details as De;up=np.array([0,1.,0]);CL,CL2,OR,NUI='#dccfb4','#c9bb9f','#e0a83c','#3a4a68'
    R_=lambda p,a=0.:(np.array(p,float),np.array([math.cos(a),0,-math.sin(a)]),up,np.array([math.sin(a),0,math.cos(a)]))
    M_=lambda n:ha.MAILLES.setdefault(('grand_' if n in('tour','escalier') else 'fixe_')+n,FO.M())             # seuls les deux grands monuments portent ombre
    # --- les nids : des centaines de branches entrecroisées, de la paille au fond, des lés de tissu glissés entre elles
    def ruban(m,P,l,c):
        """un lé de tissu, à plat le long d'une ligne"""
        P=np.array(P,float);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;v=np.tile(up,(len(P),1));n=np.cross(t,v);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;v=np.cross(n,t);k=len(P)
        for s in(1,-1):m.add(np.r_[P+v*l/2+n*s*.012,P-v*l/2+n*s*.012],np.r_[n*s,n*s],c if s>0 else FO.ton(c,.85),FO.MAT,[f for i in range(k-1) for f in((i,i+1,k+i),(i+1,k+i+1,k+i))])
    def oeuf(m,p,e,k):
        a=r.uniform(0,6.28);t=r.uniform(.1,.5);n=FO.unit([math.cos(a)*t,1.,math.sin(a)*t]);u=FO.unit(np.cross(n,[0,0,1.]));FO.tour(m,(np.array(p,float),u,np.cross(n,u),n),0,0,[(.0,-.5*e),(.30*e,-.36*e),(.40*e,-.02*e),(.30*e,.38*e),(.14*e,.60*e),(0,.66*e)],['#a9d6cc','#c9e2d2','#9ccbc6'][k%3],FO.MAT,9)
        for q in range(4):b=r.uniform(0,6.28);FO.disque(m,(np.array(p)+n*.12*e+(u*math.cos(b)+np.cross(n,u)*math.sin(b))*.375*e,n,np.cross(n,u*math.cos(b)+np.cross(n,u)*math.sin(b)),u*math.cos(b)+np.cross(n,u)*math.sin(b)),0,0,.06*e,'#4f7f8a',FO.MAT,6,.012)
    def un_nid(i,q):
        c,R0,h=q['c'],q['r'],max(q['h'],.22);m=M_(f'nid_{i}');e=(R0/2.6)**.5
        for k in range(int(q['n']*1.45)):
            a=r.uniform(0,6.283)
            if q['ouvert'] is not None and h>.4 and abs(((math.degrees(-a)-q['ouvert']+180)%360)-180)*RAD*R0<1.3 and r.random()<.85:continue
            niv=r.random()**.8;y=c[1]+(-.55*e+niv*(h+.62*e));q_=R0+r.normal()*.24*e-.10*(1-niv)*e+(.10 if niv>.8 else 0);d=np.array([-math.sin(a),0,math.cos(a)]);n=np.array([math.cos(a),0,math.sin(a)]);L=r.uniform(.55,1.25)*e*1.25
            d2=FO.unit(d*(1 if r.random()<.5 else -1)+n*r.normal()*.34+up*r.normal()*.24);p=c*(1,0,1)+n*q_+up*y;b=L*L/(2*R0)
            FO.tube(m,[p-d2*L-n*b*.9,p+n*.03,p+d2*L-n*b*.9],[r.uniform(.025,.05)*e,r.uniform(.055,.105)*e,r.uniform(.014,.034)*e],BOIS_[int(r.integers(6))],FO.MAT,4,False)
        FO.tour(m,(c+up*.03,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,[(R0*.93,.10),(R0*.70,.035),(R0*.35,.03),(0,.05)],PAILLE,FO.MAT,16)
        for k in range(int(18*R0)):
            a=r.uniform(0,6.283);q_=R0*r.random()**.5*.86;d=r.uniform(0,3.14);p=c+np.array([math.cos(a)*q_,.07,math.sin(a)*q_]);v=np.array([math.cos(d),r.uniform(-.05,.16),math.sin(d)])*r.uniform(.2,.5);FO.tube(m,[p-v,p+v],.018,['#e3c98a','#b9965a','#d8b878'][k%3],FO.MAT,3,False)
        if q['pend']:
            # celui qui pend : un cône de branches dessous, et les cordes qui le tiennent à la paroi
            for k in range(70):
                a=r.uniform(0,6.283);t=r.random();q_=R0*(1-.75*t**1.5);y=c[1]-.2-1.5*t;d=np.array([-math.sin(a),0,math.cos(a)]);n=np.array([math.cos(a),0,math.sin(a)]);p=c*(1,0,1)+n*q_+up*y;v=FO.unit(d+up*r.normal()*.5)*r.uniform(.5,1.);FO.tube(m,[p-v-n*.15,p+n*.05,p+v-n*.15],[.03,.06,.02],BOIS_[int(r.integers(6))],FO.MAT,4,False)
        for k in range(q['drapes']):
            a0=r.uniform(0,6.28);da=r.uniform(.5,1.3)*(1 if r.random()<.5 else -1);y=c[1]+r.uniform(-.25,h*.75);P=[c*(1,0,1)+np.array([math.cos(a0+da*t),0,math.sin(a0+da*t)])*(R0+.10+.16*math.sin(t*12+k))+up*(y+.12*math.sin(t*7+k)) for t in np.linspace(0,1,8)];ruban(m,P,r.uniform(.16,.32)*e,HEX[int(r.integers(6))])
        for k in range(q['oeufs']):a=k*2.1+i;oeuf(m,c+np.array([math.cos(a),0,math.sin(a)])*R0*.38+up*.38*min(1.3,.75+R0*.12),min(1.3,.62+R0*.12),k)
        for k in range(3):a=r.uniform(0,6.28);FO.tour(m,(c+np.array([math.cos(a),0,math.sin(a)])*R0*.66+up*.05,np.array([1.,0,0]),np.array([0,0,-1.]),FO.unit(up+r.normal(size=3)*.4)),0,0,[(.03,.0),(.15,.05),(.21,.16),(.20,.24)],['#c9e2d2','#e6efe0'][k%2],FO.MAT,7)      # des coquilles vides
    for i,q in enumerate(NIDS):un_nid(i,q)
    # --- les nids des niches : une demi-galette au bord du trou, de la paille, un œuf ou un lé de tissu
    for i,(p,e,a) in enumerate(NICHES):
        m=M_('niches_%d'%(int(a)//45));U=pol(a,1.);T=T_(a)
        for k in range(26):
            t=r.uniform(-1.35,1.35);n_=-U*math.cos(t)+T*math.sin(t);d=U*math.sin(t)+T*math.cos(t);c=p+n_*.92*e+up*r.uniform(-.22,.22)*e;v=FO.unit(d+up*r.normal()*.25+n_*r.normal()*.25)*r.uniform(.35,.75)*e;FO.tube(m,[c-v-n_*.06,c,c+v-n_*.06],[.03*e,.065*e,.02*e],BOIS_[int(r.integers(6))],FO.MAT,4,False)
        FO.tour(m,(p-up*.02,T,U,up),0,0,[(1.0*e,.02),(.5*e,-.04),(0,-.03)],PAILLE,FO.MAT,9)
        for k in range(i%3):oeuf(m,p+T*(k-.5)*.42*e+up*.18*e,.55*e,k)
        if i%2:s=1 if i%4==1 else -1;ruban(m,[p-U*(.95*e)+T*s*.5*e+up*.12,p-U*(1.12*e)+T*s*.52*e-up*.2,p-U*(1.10*e)+T*s*.58*e-up*(.7+.3*e),p-U*(1.0*e)+T*s*.55*e-up*(1.1+.5*e)],.42*e,HEX[i%6])
    # --- des paniers tressés, pendus sous les surplombs : les tout petits nids
    cand=np.flatnonzero((N[:,1]<-.45)&(V[:,1]>9)&(dens(V+np.array([0,-3.4,0]))<-1.2)&(dens(V+np.array([0,.5,0]))>.1));cand=cand[r.permutation(len(cand))];pris=[]
    for i in cand:
        p=V[i]
        if len(pris)>=46 or any(np.linalg.norm(p-q)<2.0 for q in pris) or sum(np.linalg.norm(p-q)<7 for q in pris)>=5:continue
        pris.append(p);L=r.uniform(.5,1.9);e=r.uniform(.30,.52);m=ha.MAILLES.setdefault('fixe_paniers_%d'%(int((math.degrees(math.atan2(-p[2],p[0]))%360)//60) if np.hypot(p[0],p[2])>31 else 9),FO.M());b=p-up*L
        FO.tube(m,[p+up*.2,b],.022,'#c9b791',FO.MAT,3,False);k0=int(r.integers(6));prof=[(.03,0.),(.30,-.25),(.62,-.75),(.85,-1.25),(.72,-1.75),(.34,-2.05),(0,-2.12)]
        for j in range(6):FO.tour(m,(b,np.array([1.,0,0]),np.array([0,0,1.]),up),0,0,[(prof[j+1][0]*e,prof[j+1][1]*e),(prof[j][0]*e,prof[j][1]*e)],[PAILLE,HEX[k0],'#b98f55',HEX[(k0+1)%6],PAILLE,'#8a6242'][j],FO.MAT,8)
        a=math.atan2(-p[2],-p[0])+r.uniform(-.6,.6);n=np.array([math.cos(a),0,math.sin(a)]);FO.disque(m,(b-up*1.15*e+n*.80*e,np.cross(up,n),up,n),0,0,.27*e,'#2a1c18',FO.MAT,8,.03);FO.anneau(m,(b-up*1.15*e+n*.80*e,np.cross(up,n),up,n),0,0,.26*e,.38*e,.06,'#e3c98a',FO.MAT,9)
    print('paniers',len(pris))
    # --- les fils d'or du fileur : ils partent du toit de la tour et traversent tout le vide
    m=M_('fils');som=SOM-up*.75;FO.tour(m,(som-up*.6,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,[(.5,0),(.42,.25),(.16,.4),(.13,1.1),(.34,1.25),(.34,1.45),(0,1.7)],CL,FO.PIERRE,10);FO.anneau(m,(som+up*.72,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,.32,.42,.10,OR,FO.LUEUR,12)
    for a,b,fl in CORDES:FO.tube(M_('cordes'),FO.pend(a,b,fl,10),.022,'#c9b791',FO.MAT,3,False)
    for k,q in enumerate(FILS):
        d=np.linalg.norm(q-SOM);P=fil_(k);FO.tube(m,P,.032,OR,FO.LUEUR,3,False);FO.tour(m,(np.array(q,float)-up*.35,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,[(.16,0),(.18,.2),(.10,.4),(0,.45)],CL,FO.PIERRE,7)
        for t in np.linspace(.12,.9,int(d/5)):
            j=t*9;i=int(j);p=P[i]*(1-(j-i))+P[min(i+1,9)]*(j-i);FO.bloc(m,p,(FO.unit(q-som),up,np.cross(FO.unit(q-som),up)),(.10,.09,.09),[CL,NUI,OR][int(j*3)%3],FO.PIERRE,.02)
    # --- la tour : un toit cerclé, des bandes peintes, et dedans le métier rond, les bobines, les fils tendus
    m=M_('tour')
    ro=(TC+up*YT,np.array([1.,0,0]),np.array([0,0,-1.]),up);FO.tour(m,ro,0,0,[(RT+.32,HT-.55),(RT+.44,HT-.45),(RT+.44,HT-.10),(RT+.20,HT+.02)],CL2,FO.PIERRE,28);FO.tour(m,ro,0,0,[(RT+.06,HT-1.02),(RT+.10,HT-.98),(RT+.10,HT-.90),(RT+.06,HT-.86)],OR,FO.LUEUR,28)
    for a in np.arange(0,360,30.):p=TC+pol(a,RT+.40)+up*(YT+HT-.28);FO.bloc(m,p,(T_(a),up,pol(a,1.)),(.16,.16,.10),NUI,FO.PIERRE,.03)
    am=AO+88.;U=pol(am,1.);cm=TC+U*(RT-1.45)*-1+up*(YT+2.1);Rm=(cm,np.cross(up,U),up,U)                # le métier rond, contre le mur
    FO.anneau(m,Rm,0,0,1.42,1.62,.14,'#8a6242',FO.MAT,22);FO.anneau(m,Rm,0,0,.10,.20,.16,OR,FO.PEINT,12)
    for k in range(24):a=k*math.pi/12;FO.tube(m,[FO.pt(Rm,math.cos(a)*.15,math.sin(a)*.15,.09),FO.pt(Rm,math.cos(a)*1.48,math.sin(a)*1.48,.09)],.010,'#e3c98a',FO.MAT,3,False)
    for q0,q1,c in((.20,.46,HEX[0]),(.46,.62,HEX[3]),(.62,.92,HEX[1]),(.92,1.02,HEX[3])):FO.anneau(m,Rm,0,0,q0,q1,.035,c,FO.MAT,22,.08)
    FO.plat(m,Rm,[(0,.02)]+[(math.cos(a)*1.22,math.sin(a)*1.22) for a in np.linspace(.5,2.9,12)],HEX[2],FO.MAT,.10)            # il s'est arrêté au milieu d'un motif
    for a,q,h in((AO+30.,3.1,.5),(AO+42.,3.2,.5),(AO+54.,3.05,.5),(AO-30.,3.1,.5),(AO-48.,3.15,.5),(AE+34.,3.3,.0),(AE-36.,3.3,.0),(AE+46.,3.2,.0)):
        p=TC+pol(a,q)+up*(YT+h);c=HEX[int(r.integers(6))];FO.tour(m,(p,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,[(.20,0),(.20,.05),(.11,.07)],'#8a6242',FO.MAT,10);FO.tour(m,(p,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,[(.10,.07),(.17,.11),(.17,.42),(.10,.46)],c,FO.MAT,10);FO.tour(m,(p,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,[(.11,.46),(.20,.48),(.20,.53),(0,.54)],'#8a6242',FO.MAT,10)
    for k in range(18):
        a=r.uniform(0,360);b=a+r.uniform(110,250);y0,y1=r.uniform(4.2,5.4,2);FO.tube(m,FO.pend(TC+pol(a,RT-1.15)+up*(YT+y0),TC+pol(b,RT-1.15)+up*(YT+y1),r.uniform(.1,.5),5),.014,[OR,'#e3c98a',HEX[k%6]][k%3],FO.LUEUR if k%3==0 else FO.MAT,3,False)
    # par terre, un grand tapis rond, usé au milieu ; aux fenêtres, un cadre de pierre
    def tapis(m,c,e,n0):
        R0=(np.array(c,float),np.array([1.,0,0]),np.array([0,0,-1.]),up);q=0.
        for k,l in enumerate((.42,.16,.36,.10,.52,.16,.40,.12,.44,.18)):FO.anneau(m,R0,0,0,q*e,(q+l)*e,.03,[HEX[(n0)%6],HEX[3],HEX[(n0+1)%6],PAILLE,HEX[(n0+2)%6],HEX[3],HEX[n0%6],PAILLE,HEX[(n0+1)%6],HEX[3]][k],FO.MAT,30);q+=l
        for k in range(64):a=k*math.pi/32;FO.tube(m,[FO.pt(R0,math.cos(a)*q*e,math.sin(a)*q*e,.012),FO.pt(R0,math.cos(a+.02)*(q*e+.20),math.sin(a+.02)*(q*e+.20),.012)],.014,'#e3c98a',FO.MAT,3,False)
    tapis(m,TC+up*(YT+.0),1.18,0)
    for da in(92.,-86.):
        U=pol(AO+da,1.);T=T_(AO+da)
        for s,q_ in((1,RT-.02),(-1,RT-1.12)):FO.anneau(m,(TC+U*q_+up*(YT+2.95),T*s,up,U*s),0,0,.72,1.12,.16,CL2,FO.PIERRE,18)
    for s,q_,k in((-1,RT-1.16,0),(1,RT+.05,1)):          # la porte de l'ouest : un encadrement arrondi
        U=pol(AO,1.);T=T_(AO)
        for t in np.linspace(0,math.pi,9):FO.bloc(m,TC+U*q_+T*math.cos(t)*1.18+up*(YT+1.75+math.sin(t)*1.10),(T*math.cos(t)+up*math.sin(t),up*math.cos(t)-T*math.sin(t),U),(.20,.23,.16),[CL,CL2][int(t*3)%2],FO.PIERRE,.03)
        for t in(-1,1):FO.bloc(m,TC+U*q_+T*t*1.18+up*(YT+.85),(T,up,U),(.20,.90,.16),CL,FO.PIERRE,.03)
    # --- l'atelier d'en dessous : des étagères de bobines, un banc, des cordes à nœuds
    m=M_('atelier');tapis(m,ATE+up*.02,.86,1)
    for a in(20.,70.,118.,160.,205.):
        w=next((t for t in np.arange(1.5,6.,.1) if dens((ATE+pol(a,t)+up*1.2)[None])[0]>0),3.4);U=pol(a,1.);T=T_(a)
        for h in(.6,1.25,1.9):
            FO.bloc(m,ATE+U*(w-.30)+up*h,(T,up,U),(.75,.035,.24),'#7a5238',FO.MAT,.01)
            for k in range(4):
                if r.random()<.8:p=ATE+U*(w-.30)+up*(h+.035)+T*(k-1.5)*.36;c=HEX[int(r.integers(6))];FO.tour(m,(p,T,-U,up),0,0,[(.12,0),(.12,.03),(.10,.05),(.13,.10),(.13,.28),(.08,.32),(.12,.34),(0,.36)],c,FO.MAT,8)
        for k in range(3):q=ATE+U*(w-.22)+up*2.75+T*(k-1)*.5;FO.tube(m,[q,q-up*r.uniform(.5,.8)],.02,'#c9b791',FO.MAT,3,False)
    # --- l'aiguille de l'escalier : des cercles gravés au sol, un cercle d'or entre les piliers, la grande porte des nuées tout au bout du ciel
    m=M_('escalier');Rs=(M_C+up*(YM+.0),np.array([1.,0,0]),np.array([0,0,-1.]),up)
    for q0,q1,c,k,e in((4.9,5.5,CL2,FO.PIERRE,.05),(4.6,4.72,OR,FO.LUEUR,.05),(2.5,3.1,CL2,FO.PIERRE,.05),(1.2,1.32,OR,FO.LUEUR,.05),(.5,1.05,CL,FO.PIERRE,.05)):FO.anneau(m,Rs,0,0,q0,q1,e,c,k,34)
    for k in range(16):a=k*math.pi/8;FO.bloc(m,FO.pt(Rs,math.cos(a)*3.85,math.sin(a)*3.85,.03),(Rs[1]*math.cos(a)+Rs[2]*math.sin(a),Rs[2]*math.cos(a)-Rs[1]*math.sin(a),up),(.55,.16,.03),[CL,NUI][k%2],FO.PIERRE,.02)
    Ra=(np.array([M_C[0],YM+8.4,ZE]),np.array([1.,0,0]),up,np.array([0,0,1.]));k0=26
    for q0,q1,e,c,k in((4.35,5.05,.9,CL,FO.PIERRE),(4.10,4.22,.5,OR,FO.LUEUR),(5.12,5.24,.4,OR,FO.LUEUR)):
        for s in(1,-1):FO.anneau(m,(Ra[0]-Ra[3]*0,Ra[1]*s,Ra[2],Ra[3]*s),0,0,q0,q1,e*.5,c,k,34)
    # la porte des nuées : trop loin pour y aller, assez grande pour qu'on la voie de partout
    global LOIN_;m=M_('porte_loin');c,cap=LOIN_
    Rl=(np.array(c,float)+up*9.,np.array([-math.sin(cap),0,-math.cos(cap)]),up,np.array([math.cos(cap),0,-math.sin(cap)]))
    for q0,q1,e,co,k in((10.,12.6,2.4,CL,FO.PIERRE),(9.2,9.6,1.2,OR,FO.LUEUR),(13.0,13.4,1.,OR,FO.LUEUR)):
        for s in(1,-1):FO.anneau(m,(Rl[0],Rl[1]*s,Rl[2],Rl[3]*s),0,0,q0,q1,e*.5,co,k,40)
    for k in range(12):a=k*math.pi/6;FO.bloc(m,FO.pt(Rl,math.cos(a)*11.3,math.sin(a)*11.3,0.),(Rl[1]*math.cos(a)+Rl[2]*math.sin(a),Rl[2]*math.cos(a)-Rl[1]*math.sin(a),Rl[3]),(.9,.5,1.5),NUI,FO.PIERRE,.1)
    # --- les cercles gravés dans la falaise, là où les Oumé marquaient le chemin du fil
    for a,y,e in((262.,31.,3.2),(222.,23.4,2.2),(193.,29.5,2.4),(156.,37.,2.6),(334.,43.,3.),(302.,33.,2.8),(8.,14.,3.),(24.,34.,3.4),(284.,17.6,1.6),(40.,16.,2.4)):
        w=next((s_ for s_ in np.arange(30.,56.,.2) if dens(pol(a,s_,y)[None])[0]>0),None)
        if w is None:continue
        p=pol(a,w,y);n=normale(p[None])[0];u=FO.unit(np.cross(up,n));Rg=(p+n*.12,u,np.cross(n,u),n);m=M_('gravures')
        for q0,q1,c,k in((.86,1.,CL,FO.PIERRE),(.70,.75,OR,FO.LUEUR),(.38,.56,CL2,FO.PIERRE),(.24,.28,OR,FO.LUEUR)):FO.anneau(m,Rg,0,0,q0*e,q1*e,.16,c,k,26)
        for k in range(8):t=k*math.pi/4;FO.bloc(m,FO.pt(Rg,math.cos(t)*.63*e,math.sin(t)*.63*e,.05),(u*math.cos(t)+Rg[2]*math.sin(t),Rg[2]*math.cos(t)-u*math.sin(t),n),(.05*e,.03*e,.05),NUI,FO.PIERRE,.01)
    # --- la crèche : des arêtes de poisson, des plumes, ce que les bêtes ont rapporté de la cité
    m=M_('creche')
    for k in range(26):
        a=r.uniform(0,360);q=r.uniform(1.5,6.4);p=CR_+pol(a,q)
        if any(np.linalg.norm((p-n_['c'])*(1,0,1))<n_['r']+.5 for n_ in NIDS) or dens((p+up*.6)[None])[0]>-.3:continue
        t=r.uniform(0,6.28);d=np.array([math.cos(t),0,math.sin(t)]);n_=np.cross(up,d)
        if k%3==0:
            FO.tube(m,[p-d*.4+up*.05,p+up*.07,p+d*.4+up*.05],[.02,.03,.012],'#e9e0c8',FO.MAT,4,False)
            for j in range(7):x=p+d*(-.28+j*.09)+up*.06;FO.tube(m,[x-n_*.13*(1-abs(j-3)/5)-d*.05,x,x+n_*.13*(1-abs(j-3)/5)-d*.05],.009,'#e9e0c8',FO.MAT,3,False)
            FO.tour(m,(p-d*.48+up*.07,n_,up,-d),0,0,[(.07,0),(.09,.05),(.03,.17)],'#e9e0c8',FO.MAT,6)
        elif k%3==1:FO.plat(m,(p+up*.02,d,n_,up),[(-.32,0),(-.12,.06),(.2,.05),(.34,0),(.2,-.05),(-.12,-.06)],['#22303f','#c98a68'][k%2],FO.MAT,.015)
        else:De.amphores(ha.MAILLES.setdefault('detail_nids_creche',FO.M()),R_(p,t),None,r,{}) if k%2 else ruban(m,[p+d*(x_*.5)+up*(.05+.05*math.sin(x_*6)) for x_ in np.linspace(-1,1,7)],.34,HEX[k%6])
    # de la paille en tas, des branches en réserve, des lés de tissu qu'elles n'ont pas encore tressés
    for k in range(9):
        a=k*40.+r.uniform(-12,12);q=r.uniform(3.2,6.2);p=CR_+pol(a,q)
        if any(np.linalg.norm((p-n_['c'])*(1,0,1))<n_['r']+.7 for n_ in NIDS) or dens((p+up*.7)[None])[0]>-.4:continue
        FO.tour(m,(p+up*.0,np.array([1.,0,0]),np.array([0,0,-1.]),up),0,0,[(1.1,.02),(.8,.14),(.4,.24),(0,.27)],'#a98850',FO.MAT,11)
        for j in range(34):b=r.uniform(0,6.28);c=p+np.array([math.cos(b),0,math.sin(b)])*r.uniform(.2,1.2)+up*r.uniform(.05,.25);v=np.array([math.cos(b*3),r.uniform(-.1,.3),math.sin(b*3)])*r.uniform(.25,.6);FO.tube(m,[c-v,c+v],.022,['#e3c98a','#b9965a','#d8b878'][j%3],FO.MAT,3,False)
        for j in range(5):b=r.uniform(0,3.14);c=p+np.array([r.normal()*.4,.18+.1*j,r.normal()*.4]);v=np.array([math.cos(b),0,math.sin(b)])*r.uniform(.6,1.1);FO.tube(m,[c-v,c,c+v],[.03,.07,.02],BOIS_[int(r.integers(6))],FO.MAT,4,False)
        b=r.uniform(0,6.28);d=np.array([math.cos(b),0,math.sin(b)]);ruban(m,[p+d*(x_*.8)+up*(.30-.22*abs(x_)+.05*math.sin(x_*8)) for x_ in np.linspace(-1.2,1.2,9)],.40,HEX[k%6])
    # du duvet et des plumes tombés près des nids, dehors
    for q in NIDS[:9]:
        for k in range(7):
            a=r.uniform(0,6.28);p=q['c']+np.array([math.cos(a),0,math.sin(a)])*(q['r']+r.uniform(.5,1.8));h=next((h_ for h_ in np.arange(-.4,1.2,.05) if dens((p-up*h_)[None])[0]>0),None)
            if h is None:continue
            t=r.uniform(0,6.28);d=np.array([math.cos(t),0,math.sin(t)]);FO.plat(M_('plumes'),(p-up*(h-.03),d,np.cross(up,d),up),[(-.34,0),(-.12,.065),(.2,.05),(.36,0),(.2,-.05),(-.12,-.065)],['#22303f','#c98a68','#e6d6b2'][k%3],FO.MAT,.015)
    # les lampes de la crèche, du terrier et de l'atelier : des coques claires, une flamme ambrée
    for x,y_,z,f,q,v in LAMPES[:7]:
        m=M_('lampes');Rr=mi.SOL(x,y_-.16,z);FO.tour(m,Rr,0,0,[(.10,0),(.15,.06),(.15,.24),(.10,.30)],ha.AMBRE,FO.LUEUR,8);FO.tour(m,Rr,0,0,[(.0,.44),(.20,.30),(.17,.28)],CL2,FO.PIERRE,9);FO.tour(m,Rr,0,0,[(.17,.02),(.14,-.05),(.0,-.10)],CL2,FO.PIERRE,9)
        h=next((h_ for h_ in np.arange(.3,5.,.1) if dens(np.array([[x,y_+h_,z]]))[0]>0),1.5);FO.tube(m,[(x,y_+.28,z),(x,y_+h,z)],.016,'#c9b791',FO.MAT,3,False)
    # --- le terrier et l'atelier : ce qu'une bête a volé, ce qu'un fileur a laissé (outils/recoins.py)
    import recoins as RC;RE=RC.Recoin(dens);MR=lambda n:ha.MAILLES.setdefault('menu_'+n,FO.M());rr=np.random.default_rng(41);BLEU,LIE,JADE,LIN_,OCRE,OR2='#3f4f96','#86395f','#58a082','#e6d6b2','#c78a52','#e0a83c';TEINT=[BLEU,LIE,JADE,LIN_,OCRE]
    m=MR('terrier');Q=TER+pol(228.6,1.2);c=RE.sol(Q-pol(228.6,.1)+T_(228.6)*1.15);RE.nid(m,c,1.05,rr);[RE.oeuf(m,c+up*.12+RC.rond(k*2.2,.28),[1.,.85][k%2],['#b8d8d0','#e8dcc4'][k%2]) for k in range(3)]
    for k in range(34):          # le trésor : tout ce qui brille, et quelques os
        q=RE.sol(Q+RC.rond(k*2.4,.75+1.5*((k*.618)%1)))
        if not RE.libre(q+up*.3):continue
        g_=k%8
        if g_==0:FO.anneau(m,(q+up*.10,RC.rond(k,1.),FO.unit(up+RC.rond(k+1.,.5)),np.cross(RC.rond(k,1.),FO.unit(up+RC.rond(k+1.,.5)))),0,0,.10,.16,.04,OR2,FO.LUEUR,12)
        elif g_==1:RE.tasse(m,q,1.6,TEINT[k%5])
        elif g_==2:RE.os(m,q,k,.45)
        elif g_==3:RE.plume(m,q+up*.02,k,.5,['#22303f','#c98a68'][k%2])
        elif g_==4:[FO.eclat(m,q+RC.rond(j*2.1,.10),FO.unit(up+RC.rond(j*2.1,.6)),.30,.05,['#5fc4e6','#247a9e','#a8dce8'][j],rr,FO.LUEUR if j==1 else FO.MAT) for j in range(3)]
        elif g_==5:RE.bobine(m,q,.9,TEINT[k%5])
        elif g_==6:FO.tour(m,RC.H(q),0,0,[(.09,0),(.09,.02),(0,.03)],OR2,FO.PIERRE,10);FO.tour(m,RC.H(q+RC.X1*.15),0,0,[(.07,0),(.07,.02),(0,.03)],'#c9bb9f',FO.PIERRE,10)
        else:RE.plume(m,q+up*.02,k+1.,.4,'#e6d6b2','#8a6242')
    def longe(m,R,r):RE.racines(m,R[0]+up*.7,R[3],r,4)
    RE.garnir(m,Q,rr,[longe,RE.m_champi(y=1.0),longe,None],[],[],n=9,k1=3.6,h=.7);RE.nature(m,Q,rr,2.5,roc=['#a07a5c','#8a6550','#b58c66'],sols=('#6b4a34','#4f7a4a','#7a5638'),n_sol=6,n_haut=14)
    m=MR('atelier_plus');Q=ATE;ech=lambda m,q,r:RE.echeveau(m,q,r.uniform(.5,.9),TEINT[int(r.integers(5))]);TD=[]
    for R in RE.murs(Q,24,1.2,1.5,6.):
        a_=math.degrees(math.atan2(-(R[0]-Q)[2],(R[0]-Q)[0]))%360;d_=min(abs((a_-b+180)%360-180) for b in (20.,70.,118.,160.,205.))
        if d_>34 and all(np.linalg.norm(R[0]-e)>2.3 for e in TD):(RE.m_metier(JADE,LIN_,OR2) if len(TD)%2==0 else RE.m_rouleaux([BLEU,LIN_,LIE,OCRE]))(m,R,rr);TD.append(R[0])
    RE.garnir(m,Q,rr,[],[lambda m,p,r:RE.panier(m,p,1.4),lambda m,p,r:RE.bobine(m,p,2.2,LIE),lambda m,p,r:RE.tabouret(m,p),lambda m,p,r:RE.coussin(m,p,1.2,JADE),lambda m,p,r:RE.panier(m,p,1.),lambda m,p,r:RE.bobine(m,p,1.7,BLEU)],[ech]*14,n=10,k1=5.,ray=.66)
    # l'ombre de la falaise : une peau simplifiée, rentrée dans la roche, qui ne sert qu'à porter ombre sur ce qui bouge
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-7000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
def loin_():
    """le bout de l'escalier des nuées : même calcul que dans scripts/nids.gd"""
    p=np.array(PIED,float);cap=math.pi/2
    for i in range(66):cap+=(.35+i*.045)*RAD;p=p+np.array([math.cos(cap),0,-math.sin(cap)])*2.36+(0,.62,0)
    return p,cap
LOIN_=loin_()
ha.habiller('nids',terre,{'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Nuages" type="MeshInstance3D" parent="."]\nscript = ExtResource("nuages")\netoile = Vector3({SOLEIL[0]:.3f}, {SOLEIL[1]:.3f}, {SOLEIL[2]:.3f})\n',
 f'[node name="Brume" type="MeshInstance3D" parent="."]\ntransform = {tr(0,4.6,0)}\nscript = ExtResource("brume")\nrayon = 90.0\nforce = 0.40\nseuil = 0.50\nclair = Vector3(1.0, 0.97, 0.91)\ncreux = Vector3(0.86, 0.88, 0.90)\n']
PERCH=[(GN+pol(20.,4.9)+(0,.9,0),GN)]+[(c+pol(40.+60*i,a_*.7)+(0,y+.22,0),None) for i,(c,y,a_,b_,e_) in enumerate(GUETS)]+[(N_C+DN*6.+pol(150.,1.5)+(0,41.72,0),None),(A1*.5+A0*.5+(0,2.62,0),None),(TC+(0,YT+HT+2.55,0)+pol(300.,.9)*0+pol(300.,1.6)-(0,.35,0),None),(M_C+(-3.9,YM+8.,-6.4),None),(M_C+(3.9,YM+8.,-6.4),None),
 (au_mur(160.,-3.4,YD),None),(au_mur(192.,-3.2,YC_),None),(au_mur(215.,-3.4,YB_),None),(au_mur(294.,-3.4,YA),None),(L_C+pol(330.,2.4)+(0,13.4,0),None),(GUETS[1][0]+pol(200.,1.6)+(0,24.2,0),None)]
def sol_de(p):
    """le premier sol sous un point : une bête ne flotte pas"""
    p=np.array(p,float)
    for h in np.arange(1.2,-3.,-.05):
        if dens((p+(0,h,0))[None])[0]>0:return p+(0,h+.03,0)
    return p
PERCH=[(sol_de(p) if i not in(9,10) else p,q) for i,(p,q) in enumerate(PERCH)]
PETITS=[]
for i,q in enumerate(NIDS):
    for k in range(q['petits']):a=k*6.283/max(q['petits'],1)+i;PETITS+=[float(v) for v in(q['c']+np.array([math.cos(a),0,math.sin(a)])*q['r']*.52+(0,.06,0))]+[a]
DENTS_=[(T_C,8.6,39.),(N_C,6.,YN+1),(N_C+DN*6.,3.4,41.5),(M_C,8.,YM+9.),(S_C,4.6,YS+1),(L_C,3.6,14.),(B_C,3.6,20.5)]+[(c,a_+.4,y) for c,y,a_,b_,e_ in GUETS]
fv=lambda L:', '.join('%.3f'%v for v in L)
S_PLUS.append(f'[node name="Nichee" type="Node3D" parent="."]\nscript = ExtResource("nichee")\nperchoirs = PackedVector3Array({fv([v for p,q in PERCH for v in p])})\nlacets = PackedFloat32Array({fv([math.atan2((q if q is not None else np.zeros(3))[0]-p[0],(q if q is not None else np.zeros(3))[2]-p[2]) for p,q in PERCH])})\npetits = PackedFloat32Array({fv(PETITS)})\ndents = PackedFloat32Array({fv([v for c,a_,y in DENTS_ for v in(c[0],c[2],a_,y)])})\n')
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
for i,(p,q,fo) in enumerate(((au_mur(262.,-7.,2.),3.,.05),(T_C+(5.,0,14.),3.6,.05),((14.,0.,30.),3.2,.05),((-28.,0.,8.),3.4,.05))):
    p0=np.array(p,float);L=(56-p0[1])/SOLEIL[1];S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p0+SOLEIL*L/2)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.93, 0.76, 1)\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('chute','bloc_chute'),('toile','toile_tendue'),('brume','brume'),('nuages','nuages'),('nichee','nichee'),('anneau','anneau')))
RACINE=f'\nvent = -14.0\nmines_attente = 190.0\npied = Vector3({PIED[0]:.3f}, {PIED[1]:.3f}, {PIED[2]:.3f})'
v3_=lambda n,c:f'shader_parameter/{n} = Vector3({c[0]}, {c[1]}, {c[2]})\n'
PALETTE=''.join(v3_(n,c) for n,c in dict(strate_a=(.78,.55,.42),strate_b=(.64,.43,.37),strate_c=(.50,.36,.37),strate_d=(.90,.77,.59),terre_a=(.62,.48,.34),terre_b=(.73,.59,.42),neuf_a=(.96,.87,.70),neuf_b=(.86,.75,.58),
    mousse_a=(.20,.41,.20),mousse_b=(.36,.55,.24),ombre_froide=(.13,.17,.29),ombre_chaude=(.56,.38,.24)).items())
REMPLACE=[('shader_parameter/eau = -100.0\n','shader_parameter/eau = -100.0\n'+PALETTE),('path="res://scripts/canyon.gd"','path="res://scripts/nids.gd"'),
 ('shader = ExtResource("sciel")\n','shader = ExtResource("sciel")\nshader_parameter/ETOILE = Vector3(%.4f, %.4f, %.4f)\n'%tuple(SOLEIL)),('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.88, 0.86, 0.80, 1)'),('fog_density = 0.0032','fog_density = 0.0030'),
 ('ambient_light_color = Color(0.56, 0.64, 0.86, 1)','ambient_light_color = Color(0.64, 0.68, 0.84, 1)')]
NOM='Nids'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot doit savoir faire (outils d'essai). « h » : il s'accroche à l'anneau donné, et lâche pour tomber sur le but
W=lambda a,m_,y,s='s':[float(v) for v in au_mur(a,m_,y)]+([s] if s else [])
X_=lambda p,s='s':[float(v) for v in p]+([s] if s else [])
H_=lambda p,n:[float(v) for v in p]+['h']+[float(v) for v in ANN[n]]
def gl(P):Q=trace_(P,5.);return [[float(v) for v in q]+['x'] for q in Q[1:]]
nd=lambda i:NIDS[i]['c'];ln=lambda a,d,t,y,f='s':[float(v) for v in pol(a,d,y)+T_(a)*t]+[f]
ROUTES={'vers_vide':[P_(au_mur(287.,-2.,YA+.1)),[X_(VIDE_[0]),X_(VIDE_[1])]],'arrivee':[list(DEPART),[X_(pol(ANG_E,46.,YA)),W(ANG_E,-1.6,YA)]],
 'corniche':[W(ANG_E,-1.6,YA+.1),[W(280.,-1.4,YA),W(289.,-2.,YA)]],
 'vent':[W(262.,-2.2,YA+.1),[W(251.,-2.2,YA),X_(nd(0)),ln(AV,FV-.85,LV/2-1.1,14.,'m'),W(226.4,-2.2,YB_),W(221.,-1.8,YB_)]],
 'creche':[W(221.,-1.8,YB_+.1),[X_(pol(218.6,RW(218.)+4.,YB_)),X_(CR_+pol(20.,1.)),X_(MONT[0])]+[X_(q) for q in MONT[1:]]+[W(192.,-1.5,YC_)]],
 'terrier':[P_(CR_+(0,.1,0)),[X_(pol(221.5,RW(221.)+11.4,YB_)),X_(pol(224.5,RW(221.)+13.6,YB_),'g'),X_(TER+pol(228.6,1.2))]],
 'aire_ouest':[W(168.,-2.,YD+.1),[W(166.,-3.4,YD),W(153.,-3.,YD)]],
 'pont':[W(153.,-2.6,YD+.1),[X_(P0+(PONT[1]-P0)*.62),X_(P1-(P1-PONT[1])*.30),X_(T_C+pol(AO,7.2)+(0,YT,0))]],
 'tour':[P_(T_C+pol(AO,7.2)+(0,YT+.1,0)),[X_(TC+pol(AO,2.6)+(0,YT,0)),X_(TC+pol(AO+75.,1.9)+(0,YT,0)),X_(TC+pol(AE,2.8)+(0,YT,0)),X_(T_C+DN*7.2+(0,YT,0))]],
 'balcon':[P_(T_C+pol(252.,7.4)+(0,YT+.1,0)),[X_(T_C+pol(252.,10.2)+(0,19.5,0),'d'),X_(ATE)]],
 'anneau_nord':[P_(T_C+DN*6.4+(0,YT+.1,0)),[H_(N_C+(0,YN,0),'Tour')]],
 'anneau_nord_retour':[P_(N_C-DN*2.+(0,YN+.1,0)),[H_(T_C+DN*6.2+(0,YT,0),'Tour')]],
 'deux_anneaux':[P_(N_C+gn*3.4+(0,YN+.1,0)),[H_(ANN['Nord1']+gn*7.+(0,-6.,0),'Nord1'),H_(GN,'Nord2')]],
 'nid_escalier':[P_(GN+gm*3.+(0,.1,0)),[H_(M_C+(0,YM,0),'Nid')]],
 'escalier_nid':[P_(M_C-gm*4.+(0,YM+.1,0)),[H_(GN,'Nid')]],
 'depart_epaule':[P_(au_mur(268.,-1.6,YA+.1)),[H_(S_C+(0,YS,.4),'Depart')]],
 'aire_oubliee':[W(218.,-1.4,YB_+.1),[H_(L_C+(0,13.,0),'Oubliee')]],
 'oubliee_retour':[P_(L_C+(1.2,13.1,0)),[H_(au_mur(217.,-2.4,YB_),'Oubliee')]],
 'torrent':[W(347.,-3.,YG+.1),[X_(TOR[0]),X_(TOR[1])[:3]]+gl(TOR[1:])+[W(292.,-2.,YA)]],
 'escalier':[P_(M_C+(0,YM+.1,3.)),[X_((M_C[0],YM,ZE+.4)),X_((M_C[0],YM+.42,ZE-2.3))]]}
ROUTES={k:[v[0][:3],v[1]] for k,v in ROUTES.items()}
json.dump(ROUTES,open('/tmp/nids_routes.json','w'))
json.dump(dict(rose=P_(S_C+(0,YS+.75,.5)),rose2=P_(bt+(0,20.2,0)),YM=YM,YT=YT,M=P_(M_C),T=P_(T_C),PIED=PIED,GN=P_(GN),pierres=[P_(pol(a,RY(a,24.)-4.1,0.)) for a in(179.9,174.6)],YC=YC_,YD=YD),open('/tmp/nids_reperes.json','w'))
print('reperes nids : FV %.1f AO %.0f AE %.0f'%(FV,AO,AE),'perchoirs',len(PERCH),'petits',len(PETITS)//4,'porte au loin',P_(LOIN_[0]))
