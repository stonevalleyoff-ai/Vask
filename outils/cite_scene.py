# suite de cite.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):return np.asarray(x,float)*0-20.
BL.sol=sol_;rr=np.random.default_rng(12)
def terre(x,z):return -20.
def noeud(g,n,p,script,plus,genre='Node3D'):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*p)}\nscript = ExtResource("{script}")\n{plus}\n')
def Bp(g,n,a,r0,r1,y0,y1,l,m,t=0.):
    """un bloc tourné vers le centre : de r0 à r1, large de l, décalé de t le long de la paroi"""
    c=pol(a,(r0+r1)/2)+T_(a)*t;B(g,n,(c[0]-(r1-r0)/2,c[0]+(r1-r0)/2),(y0,y1),(c[2]-l/2,c[2]+l/2),m,a*RAD)
def T_(a):return np.array([-math.sin(a*RAD),0.,-math.cos(a*RAD)])
def travee(g,n,p,q,y,l,m,ep=.4):
    """une passerelle droite entre deux points, à la hauteur y"""
    p,q=np.array(p,float),np.array(q,float);c=(p+q)/2;d=q-p;L=math.hypot(d[0],d[2]);B(g,n,(c[0]-L/2,c[0]+L/2),(y-ep,y),(c[2]-l/2,c[2]+l/2),m,math.atan2(-d[2],d[0]))
def marcher(a,m,y):p=au_mur(a,m,y);return [float(v) for v in p]
MAI={q['nom']:q for q in MAISONS}
DEPART=tuple(float(v) for v in pol(0.,39.5,YA_+.1))
# --- l'arrivée : un court tunnel, et tout le gouffre d'un coup
g=BL.groupe('CI1_Arrivee');rp=RY(0.,YA_)+1.9
for s in(-1,1):Bp(g,'Jambage',0.,rp-.6,rp+.6,YA_-.3,YA_+3.4,.9,PALE,s*2.05)
Bp(g,'Linteau',0.,rp-.7,rp+.7,YA_+3.3,YA_+4.3,5.,PALE);Bp(g,'LisereDore',0.,rp-3.6,rp-3.46,YA_,YA_+.04,3.2,DORE)
BL.panneau(g,*[float(v) for v in pol(0.,RY(0.,YA_)-1.4,YA_+.6)],'La cité suspendue. Tout en bas, la brume cache le fond.',5)
# --- la cascade : trente-trois dalles en l'air, et les ponts qui y mènent
g=BL.groupe('CI2_Cascade')
for k in range(33):
    Bp(g,'Pas',K_A(k),1.75,4.05,K_Y(k)-.45,K_Y(k),2.1,PALE)
    if k%4==0:Bp(g,'LisereDore',K_A(k),2.1,3.7,K_Y(k),K_Y(k)+.04,.12,DORE)
def bord_rue(a,y,avance):return RY(a,y)-avance
for k,av in((16,4.6),(19,2.),(32,4.)):
    a,y=K_A(k),K_Y(k);Bp(g,'Tablier',a,3.9,bord_rue(a,y,av)+.7,y-.42,y,2.1,PALE)
    for q in np.arange(7.5,bord_rue(a,y,av)-.5,3.6):Bp(g,'LisereDore',a,q-.06,q+.06,y,y+.04,1.7,DORE)
a,y=K_A(30),K_Y(30);b_=bord_rue(a,y,3.5);Bp(g,'Tablier',a,3.9,12.6,y-.42,y,2.1,PALE);Bp(g,'Tablier',a,17.2,b_+.7,y-.42,y,2.1,PALE)     # celui-ci est cassé : il faut sauter
for a in(133.,313.):
    for q in(7.3,9.8,12.):Bp(g,'Pas',a,q-.75,q+.75,EAU-1.4,EAU+.34,1.5,PALE,rr.uniform(-.2,.2))
BL.panneau(g,*[float(v) for v in pol(133.,13.6,-19.4)],'La cascade est creuse. À l\'intérieur, des dalles montent jusqu\'aux toits.',6)
# --- les rues du haut : la passerelle cassée entre l'ouest et le sud
g=BL.groupe('CI3_Toits');p0,p1=au_mur(204.8,-2.1,YB_),au_mur(233.4,-2.1,YC1);q0,q1=p0,p1
travee(g,'Passerelle',p0,p0+(p1-p0)*.40,YB_,1.9,PALE);travee(g,'Passerelle',p1+(p0-p1)*.30,p1,YC1,1.9,PALE)
travee(g,'Planche',au_mur(247.,-1.7,YN),au_mur(253.6,-3.3,YN),YN,1.7,PALE,.3)      # de la rue haute, une planche mène au toit de la première maison du sud
# des marches hautes, à côté des maisons : de là on attrape le toit
def marchepied(g,q,cote,h,dm=0.,ep=None):s=1 if cote=='g' else -1;Bp(g,'Marchepied',q['a'],q['r']-q['p']/2+.15+dm,q['r']-q['p']/2+1.65+dm,q['y']+(h-ep if ep else -.3),q['y']+h,1.5,PALE,s*(q['l']/2+.85))
for n,c in(('Toit2','d'),('Toit4','g'),('Atelier1','g'),('Atelier2','d'),('Sechoir','g')):marchepied(g,MAI[n],c,1.95)
# --- la cité : les marchepieds, la tour à grimper
g=BL.groupe('CI4_Cite')
for n,c in(('Est1','g'),('Est3','d'),('Est4','d'),('Sud1','g'),('Sud3','g')):marchepied(g,MAI[n],c,1.95 if n[0]=='E' else 1.9)
for n,L_ in(('Tour2',(1.55,3.1)),('Tour3',(1.4,2.9)),('Est4h',(1.5,2.9))):
    for i,h in enumerate(L_):marchepied(g,MAI[n],'g',h,dm=(0. if i==0 else 1.9),ep=.45)
for a,y,av in((240.,YM,5.),):pass
# --- les toiles roses : on y rebondit
g=BL.groupe('CI5_ToilesRoses');TR=[]
for n,a,m_,y,h in(('Rose1',146.,-4.5,6.1,8.6),('Rose2',155.,-4.9,12.1,9.6),('Rose3',240.,-8.,-18.4,21.)):
    p=au_mur(a,m_,y) if y>-10 else pol(a,RW(240.)-8.,y);TR.append((a,p));noeud(g,n,[float(v) for v in p],'toile',f'rayon = 2.4\nrebond = {h}','StaticBody3D')
BL.panneau(g,*[float(v) for v in pol(240.,RW(240.)-4.,-19.4)],'Une toile rose, tendue. Assez pour remonter jusqu\'à la rue basse.',4)
# --- la terrasse du ciel : deux colonnes de pierres qui tombent
g=BL.groupe('CI6_Ciel')
for i,a in enumerate((81.,91.)):
    for j in(0,1):noeud(g,f'Pierre{2*i+j+1}',[float(v) for v in pol(a,RW(a)-4.2,0.)],'chute',f'taille = Vector3(3, 0.9, 3)\nhaut = 35.0\nbas = 15.0\nvitesse = 3.6\ndecalage = {(j*.5+i*.25)%1}','AnimatableBody3D')
BL.panneau(g,*[float(v) for v in au_mur(88.,-4.2,20.2)],'Des pierres tombent sans fin, entre l\'arche et le vide. Au-dessus, une terrasse où rien ne monte.',5)
# --- les berges : des bancs, des gardiens
g=BL.groupe('CI7_Berges')
for a in(24.,176.,284.):p=pol(a,17.5,-20.);B(g,'Statue',(p[0]-.8,p[0]+.8),(-20.1,-16.8),(p[2]-.8,p[2]+.8),PALE,(a+180)*RAD)
for a,q in((40.,15.),(118.,15.5),(214.,16.)):Bp(g,'Colonne',a,q-.45,q+.45,-20.4,-20.+rr.uniform(1.4,5.),.9,PALE)
q=MAI['Noyee'];Bp(g,'Marchepied',q['a'],q['r']-.7,q['r']+.7,-20.3,-18.05,1.4,PALE,q['l']/2+.75);Bp(g,'Banc',q['a'],q['r']+.2,q['r']+1.5,-20.2,-19.1,1.6,PALE,-1.)
BL.panneau(g,*[float(v) for v in pol(q['a']-14,q['r'],-19.4)],'Une maison sans porte. Il doit bien y avoir une entrée.',4)
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
def boite_salle(c,d,y0,y1):return (float(c[0]-d),float(c[0]+d)),(y0,y1),(float(c[2]-d),float(c[2]+d))
P_=lambda p:tuple(round(float(v),2) for v in p)
BL.salle('ci2b','La loge du guetteur',*boite_salle(LOGE,2.6,10.7,14.2),P_(LOGE+(0,.1,0)),0.,-40.,secret=True)
BL.salle('ci3b','La réserve des tisserands',*boite_salle(RESERVE_T,3.4,-.3,3.9),P_(RESERVE_T+(0,.1,0)),0.,-40.,secret=True)
nq=pol(MAI['Noyee']['a'],MAI['Noyee']['r']);BL.salle('ci8b','La maison sans porte',*boite_salle(nq,2.7,-20.6,-16.9),P_(nq+(0,-19.9,0)),0.,-40.,secret=True)
tc=au_mur(85.5,.2,30.);BL.salle('ci9','La terrasse du ciel',(float(tc[0]-8),float(tc[0]+8)),(29.4,36.),(-46.,float(tc[2]+4.4)),P_(tc+(0,.1,0)),3.14,-40.,'Rien ne monte jusqu\'ici')
BL.salle('ci7','La cascade creuse',(-6.6,6.6),(-19.4,36.),(-6.6,6.6),P_(pol(K_A(0),2.9,K_Y(0)+.1)),0.,-40.,'Saute de dalle en dalle')
BL.salle('ci8','Les berges',(-46,46),(-30.,-8.),(-46,46),P_(pol(318.,15.,-19.8)),2.3,-40.,'L\'eau est glacée')
BL.salle('ci2','Les séchoirs',(-26.,11.),(15.2,29.),(13.,46.),P_(au_mur(250.,-1.,YC1+.1)),0.,-40.,'Un escalier descend dans la roche')
BL.salle('ci3','Les ateliers',(-46.,-4.),(17.4,29.),(-46.,46.),P_(au_mur(140.,-1.,YB_+.1)),-1.57,-40.,'La passerelle est cassée')
BL.salle('ci1','Les toits',(-46,46),(14.7,58.),(-46,46),DEPART,1.5708,-40.,'Fais le tour du gouffre')
BL.salle('ci4','La rue haute',(-46.,-9.4),(4.1,14.7),(-46.,46.),P_(au_mur(190.,-.4,YN+.1)),-1.57,-40.,'Les toits aussi sont un chemin')
BL.salle('ci6','Le quartier de l\'est',(-8.,46.),(-8.,14.7),(-46.,12.6),P_(au_mur(14.5,-.2,YE+.1)),1.57,-40.,'Une galerie passe derrière l\'eau')
BL.salle('ci5','La rue basse',(-46,46),(-8.,14.7),(-46,46),P_(au_mur(248.,-1.,YM+.1)),0.,-40.,'Traverse les maisons')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReserveCiel',*P_(tc+(0,.1,0)),0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('EclatLoge',*P_(LOGE+(0,.1,0)),6,'Éclat de mémoire oumé.')
BL.objet('EclatReserve',*P_(RESERVE_T+(0,.1,0)),6,'Éclat de mémoire oumé.')
BL.objet('EclatMaison',*P_(nq+(0,-19.9,0)),6,'Éclat de mémoire oumé.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# --- habillage
CREME_,OR_,GRIS_='#efe6d2','#e0a83c','#8f9aa8'
def extra(ch):
    r=np.random.default_rng(4);import details as De
    m=ha.MAILLES.setdefault('grand_maisons',FO.M());mc=ha.MAILLES.setdefault('grand_cercles',FO.M());ml=ha.MAILLES.setdefault('grand_lampes',FO.M());mk=ha.MAILLES.setdefault('grand_cordes',FO.M());mp=ha.MAILLES.setdefault('grand_paves',FO.M())
    up=np.array([0,1.,0])
    def repere(o,n):n=np.array(n,float);n/=np.linalg.norm(n);u=np.cross(up,n);return np.array(o,float),u,np.cross(n,u),n
    def porte(o,n,larg,haut,ep=.16):
        """un encadrement de pierre crème, un filet d'or au milieu"""
        o,u,v,n=repere(o,n)
        for s in(-1,1):FO.bloc(m,o+u*s*(larg/2+.10)+v*haut/2,(u,v,n),(.14,haut/2,ep),CREME_,FO.PIERRE,.04)
        FO.bloc(m,o+v*(haut+.12),(u,v,n),(larg/2+.34,.17,ep+.04),CREME_,FO.PIERRE,.05);FO.bloc(m,o+v*(haut+.12)+n*(ep+.05),(u,v,n),(larg/2+.2,.035,.02),OR_,FO.PEINT,.01)
    # les maisons : portes, œil rond sur le vide, bandeau du toit, poutres dessous, coiffe d'or des coupoles
    for q in MAISONS:
        U,T=pol(q['a'],1.),T_(q['a']);c=pol(q['a'],q['r'],q['y'])
        for d in q['portes']:
            if d in 'gd':s=1 if d=='g' else -1;porte(c+T*s*q['l']/2,T*s,1.6,2.42)
            else:s=1 if d=='i' else -1;porte(c+U*s*q['p']/2,U*s,1.7,2.42)
        if q['oeil']:
            Rr=repere(c-U*(q['p']/2+.02)+up*1.75,-U);FO.anneau(m,Rr,0,0,.86,1.12,.14,CREME_,FO.PIERRE,18);FO.anneau(m,Rr,0,0,.80,.87,.17,OR_,FO.PEINT,18)
        yh=q['haut']-.42
        for s in(-1,1):FO.bloc(m,c*(1,0,1)+up*yh+T*s*(q['l']/2-.03),(U,up,T),(q['p']/2-.75,.10,.08),OR_ if q['dome'] else GRIS_,FO.PEINT if q['dome'] else FO.PIERRE,.03)
        FO.bloc(m,c*(1,0,1)+up*yh-U*(q['p']/2-.03),(T,up,U),(q['l']/2-.75,.10,.08),OR_ if q['dome'] else GRIS_,FO.PEINT if q['dome'] else FO.PIERRE,.03)
        if q['base']>1 and q['nom']!='Noyee':
            for s in(-1,0,1):a_=c+T*s*(q['l']/2-1.1)-U*(q['p']/2-.5)-up*(q['base']-.5);FO.tube(m,[a_,a_+U*2.6-up*2.4],.17,'#6b5a4a',FO.MAT,6)
        if q['dome']:FO.tour(m,mi.SOL(c[0],q['haut']+1.18,c[2]),0,0,[(.62,0),(.5,.22),(.16,.34),(.10,.95),(0,1.05)],OR_,FO.PEINT,12)
        if q['trou']:FO.anneau(m,mi.SOL(c[0],q['haut']-.03,c[2]),0,0,1.32,1.6,.10,CREME_,FO.PIERRE,16)
        mi_=ha.MAILLES.setdefault('menu_maison_%s'%q['nom'],FO.M())                # à part : de loin, on ne dessine pas l'intérieur
        # dedans : un tapis rond de la couleur de l'étage, une étagère et ses pots, un rouleau de toile dans un coin
        co=dict(haut=['#5668c8','#e9dcc0'],cite=['#9a4fb0','#ecdcc4'],bas=['#3fae88','#dff0e6'])[etage(q['y'])];s=mi.SOL(c[0],q['y']+.02,c[2]);FO.disque(mi_,s,0,0,.95,co[0],FO.MAT,16,.02);FO.anneau(mi_,s,0,0,.62,.74,.03,co[1],FO.MAT,16)
        n_,tt,dm_=(T,U,q['l']/2) if 'g' not in q['portes'] else (-T,U,q['l']/2) if 'd' not in q['portes'] else (U,T,q['p']/2)
        w=c+n_*(dm_-.85-.17)
        if 'i' in q['portes'] and n_ is U:w=None
        if w is not None:
            for h_ in(1.05,1.65):
                FO.bloc(mi_,w+up*h_,(tt,up,n_),(.75,.035,.17),'#6b5a4a',FO.MAT,.01)
                for i_ in range(3):
                    if r.random()<.75:p_=w+up*(h_+.035)+tt*(i_-1)*.45;e_=r.uniform(.07,.12);FO.tour(mi_,mi.SOL(*p_),0,0,[(e_*.7,0),(e_,e_*.9),(e_*.55,e_*1.9),(e_*.7,e_*2.2)],[co[0],CREME_,'#b98a5a'][int(r.integers(3))],FO.PIERRE,8)
            for i_ in range(2):b_=w-n_*.05+tt*(.95+.2*i_)+up*.02;FO.tube(mi_,[b_,b_+up*r.uniform(.9,1.3)],.085,co[i_],FO.MAT,7)
    # les cordes des fanions, les haubans des ponts et des toiles roses
    for p0,p1,fl in CORDES:FO.tube(mk,FO.pend(p0,p1,fl,14),.035,'#d8c9a8',FO.MAT,4,False)
    for k,av in((16,4.6),(19,2.),(32,4.)):
        a,y=K_A(k),K_Y(k);b_=bord_rue(a,y,av)
        for s in(-1,1):
            for q in np.linspace(9.5,b_-3.,4):FO.tube(mk,[pol(a,q,y-.1)+T_(a)*s*1.05,au_mur(a+s*7.,-.1,y+7.+.35*(b_-q))],.03,'#c9b791',FO.MAT,4,False)
    for a,p in TR:
        for k in range(8):
            t=k*.7854+.39;e=p+np.array([math.cos(t),0,math.sin(t)])*2.5
            f=e+np.array([math.cos(t)*1.2,3.2,math.sin(t)*1.2]) if p[1]<-10 else None
            if p[1]<-10:
                if k%2==0:b_=p+np.array([math.cos(t),0,math.sin(t)])*3.5;FO.tube(mk,[b_*(1,0,1)-up*20.2,b_*(1,0,1)-up*16.6],.13,'#6b5a4a',FO.MAT,6);FO.tube(mk,[e,b_*(1,0,1)-up*16.9],.035,'#fff1f6',FO.MAT,4,False)
            else:
                w=au_mur(a+(math.degrees(math.atan2(e@T_(a)-p@T_(a),30.))),-.1,p[1]+(3.4 if (e-p)@pol(a,1.)>0 else 6.));FO.tube(mk,[e,w],.035,'#fff1f6',FO.MAT,4,False)
    # les lampes oumées : un disque d'or qui flotte, cerclé de pierre
    for x,y_,z,f,q,v in LAMPES:
        for a_ in(0.,1.5708):
            d=np.array([math.cos(a_),0,math.sin(a_)]);u=np.cross(up,d)
            for sg in(1,-1):FO.disque(ml,(np.array([x,y_,z]),u*sg,up,d*sg),0,0,.18,OR_,FO.LUEUR,8,.0)
        FO.anneau(ml,mi.SOL(x,y_-.02,z),0,0,.23,.31,.05,CREME_,FO.PIERRE,10)
    # les rues sont pavées : de grandes dalles posées de travers, un filet d'or de temps en temps
    for y,a0,a1,mm in((YA_,303.,421.,-1.1),(YB_,109.,205.,-.9),(YC1,233.,285.,-.7),(YN,121.,249.,-.2),(YM,151.,329.,.2),(YE,339.,459.,.2)):
        L_=np.arange(a0+1.5,a1-1,4.4)
        for k,a in enumerate(L_):
            if r.random()<.16:continue
            c=au_mur(a%360,mm+r.uniform(-.35,.35),y+.015)
            if dens(c[None]+(0,.8,0))[0]>-.2:continue
            t=a*RAD+r.uniform(-.06,.06);U=np.array([math.cos(t),0,-math.sin(t)]);T=np.array([-math.sin(t),0,-math.cos(t)]);FO.bloc(mp,c,(U,up,T),(r.uniform(1.,1.3),.045,r.uniform(.85,1.02)),['#cdc4b0','#bdb6a6','#a3aab2'][int(r.integers(3))],FO.PIERRE,.03)
            if k%4==1:FO.bloc(mp,c+up*.05,(U,up,T),(.05,.012,.8),OR_,FO.LUEUR,.005)
    # les séchoirs du sud
    for a,m_ in SECHOIRS:
        c=au_mur(a,m_,YC1);T=T_(a)
        for s in(-1.6,1.6):FO.tube(m,[c+T*s,c+T*s+up*3.35],[.10,.08],CREME_,FO.PIERRE,6)
        FO.tube(m,[c-T*1.8+up*3.1,c+T*1.8+up*3.1],.04,'#6b5a4a',FO.MAT,4)
    # de grands cercles gravés, sur les parois nues : on les voit d'une rive à l'autre
    def cercle(a,y,q,e_=.3):
        pr=next((s_ for s_ in np.arange(18.,42.,.25) if dens(pol(a,s_,y)[None])[0]>0),RY(a,y));c=pol(a,pr-e_,y);Rr=repere(c,-pol(a,1.))
        FO.anneau(mc,Rr,0,0,q*.86,q,.12,CREME_,FO.PIERRE,26);FO.anneau(mc,Rr,0,0,q*.80,q*.84,.14,OR_,FO.LUEUR,26);FO.anneau(mc,Rr,0,0,q*.30,q*.42,.12,CREME_,FO.PIERRE,16);FO.disque(mc,Rr,0,0,q*.12,OR_,FO.LUEUR,10,.12)
        for t in np.arange(0,6.2,6.283/6):FO.bloc(mc,FO.pt(Rr,math.cos(t)*q*.62,math.sin(t)*q*.62,.06),(Rr[1],Rr[2],Rr[3]),(q*.05,q*.05,.06),CREME_,FO.PIERRE,.02)
    for a,y,q in((40.,31.,2.4),(140.,27.5,1.8),(200.,29.,2.2),(258.,28.,2.6),(318.,31.,2.),(10.,-4.6,2.),(185.,-5.,2.2),(250.,-5.4,1.8),(345.,12.,1.7),(30.,13.,2.)):cercle(a,y,q)
    # des jarres devant les maisons, dans les passages et les recoins
    mj=ha.MAILLES.setdefault('grand_jarres',FO.M())
    R_=lambda p,a=0.:(np.array(p,float),np.array([math.cos(a),0,-math.sin(a)]),up,np.array([math.sin(a),0,math.cos(a)]))
    J=[pol(q['a'],q['r'],q['y'])+T_(q['a'])*(q['l']/2-1.6)*(1 if k%2 else -1)-pol(q['a'],1.)*(q['p']/2-1.5) for k,q in enumerate(MAISONS)]
    J+=[au_mur(a,1.,y) for a,y in((8.,YA_),(52.,YA_),(150.,YB_),(194.,YB_),(186.,YN),(226.,YN),(168.,YM),(246.,YM),(298.,YM),(36.,YE),(94.,YE))]+[RESERVE_T+(1.2,-.35,.8),RESERVE_T+(-1.1,-.35,-1.),LOGE+(.6,0,.5)]+[pol(a,q,-20.) for a,q in((165.,18.),(285.,21.),(80.,20.),(330.,20.))]
    for k,p in enumerate(J):De.amphores(mj,R_(p,k*1.7),None,r,{})
    # l'ombre du gouffre : une peau simplifiée, rentrée dans la roche, qui ne sert qu'à porter ombre sur ce qui bouge
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-6000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
STY={'CI2':dict(genre='oume',propre=1,dens=0.),'':dict(genre='oume',propre=1,dens=0.)}
ha.habiller('cite',terre,STY,extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Eau" type="MeshInstance3D" parent="."]\ntransform = {tr(0,EAU,0)}\nscript = ExtResource("eau")\ntaille = Vector2(84, 84)\nfond = Vector3(0.02, 0.24, 0.33)\nreflet = Vector3(0.20, 0.72, 0.74)\ndessin = true\n',
 f'[node name="Voliers" type="Node3D" parent="."]\ntransform = {tr(0,31,0)}\nscript = ExtResource("voliers")\n']
for i,(y,f,s_,q,c1,c2) in enumerate(((-6.5,.62,.44,31.,'0.88, 0.94, 0.96','0.56, 0.70, 0.79'),(13.6,.34,.52,31.,'0.94, 0.97, 0.98','0.76, 0.85, 0.90'))):
    S_PLUS.append(f'[node name="Brume{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr(0,y,0)}\nscript = ExtResource("brume")\nrayon = {q}\nforce = {f}\nseuil = {s_}\nclair = Vector3({c1})\ncreux = Vector3({c2})\n')
for i,(a,q_,y,q,fo) in enumerate(((262.,20.,0.,4.2,.07),(290.,17.,2.,3.4,.06),(230.,19.,4.,3.4,.06),(180.,12.,6.,3.,.05),(330.,16.,8.,3.2,.05))):
    p0=pol(a,q_,y);L=(56-y)/SOLEIL[1];p=p0+SOLEIL*L/2
    S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.95, 0.82, 1)\n')
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('chute','bloc_chute'),('toile','toile_tendue'),('brume','brume')))
RACINE='\nfroid = 5.0\nvent = -17.0\nmines_attente = 160.0'
v3_=lambda n,c:f'shader_parameter/{n} = Vector3({c[0]}, {c[1]}, {c[2]})\n'
PALETTE=''.join(v3_(n,c) for n,c in dict(strate_a=(.70,.63,.50),strate_b=(.50,.55,.60),strate_c=(.42,.46,.50),strate_d=(.88,.80,.63),terre_a=(.56,.50,.40),terre_b=(.69,.62,.49),neuf_a=(.97,.89,.73),neuf_b=(.88,.78,.61),
    mousse_a=(.07,.25,.13),mousse_b=(.13,.37,.17),ombre_froide=(.10,.15,.24),ombre_chaude=(.50,.40,.25)).items())
REMPLACE=[(f'shader_parameter/eau = {EAU}\n',f'shader_parameter/eau = {EAU}\n'+PALETTE),('path="res://scripts/canyon.gd"','path="res://scripts/cite.gd"'),
 ('shader = ExtResource("sciel")\n','shader = ExtResource("sciel")\nshader_parameter/ETOILE = Vector3(%.4f, %.4f, %.4f)\n'%tuple(SOLEIL)),('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.74, 0.86, 0.92, 1)')]
NOM='Cite'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot doit savoir faire (outils d'essai). « s » : il doit arriver posé à cette hauteur
W=lambda a,m_,y,s='s':marcher(a,m_,y)+([s] if s else [])
arc=lambda a0,a1,m_,y,n=9.:[W(a%360,m_,y) for a in np.arange(a0,a1,n if a1>a0 else -n)]
Pk=lambda k:[float(v) for v in pol(K_A(k),2.9,K_Y(k))]+['d'];Pr=lambda a,q,y:[float(v) for v in pol(a,q,y)]+['s']
def dans(n):q=MAI[n];return [float(v) for v in pol(q['a'],q['r'],q['y'])]+['s']
def cote(n,s,d=1.5,y=None):q=MAI[n];p=pol(q['a'],q['r'],q['y'] if y is None else y)+T_(q['a'])*s*(q['l']/2+d);return [float(v) for v in p]+['s']
def toit(n):q=MAI[n];return [float(v) for v in pol(q['a'],q['r']+(1.75 if q['dome'] else 0),q['haut'])]+['s']
def pied_(n,c):q=MAI[n];p=pol(q['a'],q['r']-q['p']/2+.9,q['y']+1.95)+T_(q['a'])*(1 if c=='g' else -1)*(q['l']/2+.85);return [float(v) for v in p]+['s']
ROUTES={'toits_est':[list(DEPART),[W(0.,-1.6,YA_),cote('Toit3',-1),dans('Toit3'),cote('Toit3',1),cote('Toit4',-1),dans('Toit4'),cote('Toit4',1,3.),W(54.,-1.4,YA_)]],
 'toits_sud':[W(0.,-1.6,YA_+.1),[cote('Toit2',1),dans('Toit2'),cote('Toit2',-1,1.6),cote('Toit1',1),dans('Toit1'),cote('Toit1',-1,1.6),W(306.,-1.4,YA_)]],
 'sur_toit':[cote('Toit2',-1,3.2),[pied_('Toit2','d'),toit('Toit2')]],
 'rochers_nord':[W(58.,-1.4,YA_+.1),[W(63.,-2.2,YA_)]+[[float(c) for c in(x,y+q*.5,z)]+['s'] for x,y,z,q in SUSPENDUS[:5]]+[W(111.,-1.2,YB_)]],
 'ateliers':[W(112.,-1.2,YB_+.1),[cote('Atelier1',-1,1.2),dans('Atelier1'),cote('Atelier1',1)]+arc(134,156,-1.2,YB_)+[cote('Atelier2',-1,1.),dans('Atelier2'),cote('Atelier2',1,.8)]],
 'passerelle':[W(198.,-1.2,YB_+.1),[W(203.5,-2.1,YB_),[float((q0+(q1-q0)*.37)[0]),YB_,float((q0+(q1-q0)*.37)[2]),'s'],[float((q1+(q0-q1)*.2)[0]),YC1,float((q1+(q0-q1)*.2)[2]),'s'],W(236.,-1.4,YC1)]],
 'sud_est':[W(283.,-1.6,YC1+.1),[[float(c) for c in(SUSPENDUS[5][0],17.8,SUSPENDUS[5][2])]+['s'],[float(c) for c in(SUSPENDUS[6][0],19.6,SUSPENDUS[6][2])]+['s'],W(304.5,-2.2,YA_)]],
 'escalier_tisserands':[W(238.,-1.4,YC1+.1),[W(235.5,.6,YC1),Pr(235.,RW(235.)+3.6,YC1),Pr(226.,RW(226.)+3.9,YC1-11.25*8/36),Pr(212.,RW(212.)+3.9,YC1-11.25*22/36),Pr(199.8,RW(199.8)+3.7,YN),W(199.5,-.2,YN)]],
 'rue_haute':[W(246.,-.2,YN+.1),arc(238,122,-.2,YN)],
 'chemin_des_toits':[W(244.,-.6,YN+.1),[W(247.,-1.6,YN),W(252.6,-3.1,YN),toit('Sud1'),cote('Tour2',-1,.9,4.4),dans('Tour2'),cote('Tour2',1,1.1,4.4),cote('Sud2h',-1,.7,4.4),dans('Sud2h'),cote('Sud2h',1,.7,4.4),toit('Sud3')[:3]+['d'],toit('Sud4')[:3]+['d']]],
 'rue_basse':[W(152.,.4,YM+.1),arc(158,328,.5,YM)],
 'maisons_basses':[cote('Bas2',-1,1.3),[dans('Bas2'),cote('Bas2',1),cote('Bas3',-1),dans('Bas3'),cote('Bas3',1)]],
 'saut_est':[W(326.,.2,YM+.1),[W(329.,-.8,YM),W(340.,-.8,YE),W(343.5,.4,YE)]],
 'quartier_est':[W(341.,.6,YE+.1),arc(349,458,.7,YE)],
 'galerie_rideau':[W(94.,.6,YE+.1),[W(97.,1.2,YE),Pr(98.5,RW(98.5)+4.3,YE),Pr(112.,RW(112.)+4.3,YE-16/61),Pr(126.,RW(126.)+4.3,YE-30/61),Pr(141.,RW(141.)+4.3,YE-45/61),Pr(155.,RW(155.)+4.3,YM),W(156.,.4,YM)]],
 'reserve':[Pr(124.,RW(124.)+4.3,.6)[:3],[Pr(128.,RW(128.)+5.,.4),[float(v) for v in RESERVE_T]+['s']]],
 'escalier_eau':[W(321.,.4,YM+.1),[W(325.,1.4,YM),Pr(325.,RW(325.)+4.9,YM),Pr(312.,RW(312.)+4.9,-20*14/62),Pr(298.,RW(298.)+4.9,-20*28/62),Pr(284.,RW(284.)+4.9,-20*42/62),Pr(267.,RW(267.)+4.9,-20*59/62)]],
 'berges':[Pr(264.,24.,-19.8)[:3],[Pr(264.,RW(264.)+3.,-20.)]+[Pr(a,RW(a)+3.2,-20.) for a in(252.,232.,214.)]+[Pr(203.,21.5,-20.),Pr(180.,20.5,-20.)]],
 'galerie_berges':[Pr(66.,24.,-19.8)[:3],[Pr(70.,RW(70.)+3.,-20.),Pr(70.,RW(70.)+10.3,-20.)]+[Pr(a,RW(a)+10.3,-20.) for a in(82.,94.,108.)]+[Pr(108.,RW(108.)+3.,-20.)]],
 'maison_sans_porte':[cote('Noyee',1,3.),[[float(v) for v in pol(MAI['Noyee']['a'],MAI['Noyee']['r'],-18.05)+T_(MAI['Noyee']['a'])*(MAI['Noyee']['l']/2+.75)]+['s'],[float(v) for v in nq+(0,-16.1,0)+T_(MAI['Noyee']['a'])*(MAI['Noyee']['l']/2-1.)]+['s'],[float(v) for v in nq+(0,-19.4,0)]+['d']]],
 'sortie_maison':[[float(v) for v in nq+(0,-19.8,0)],[[float(v) for v in nq+(0,-16.1,0)+T_(MAI['Noyee']['a'])*(MAI['Noyee']['l']/2-1.)]+['s']]],
 'entree_cascade':[Pr(133.,14.,-19.8)[:3],[Pr(133.,12.,EAU+.34)[:3]+['d'],Pr(133.,9.8,EAU+.34)[:3]+['d'],Pr(133.,7.3,EAU+.34)[:3]+['d'],Pk(0),Pk(1),Pk(2)]],
 'spirale':[Pk(0)[:3],[Pk(k) for k in range(1,33)]],
 'pont_est':[Pk(16)[:3],[Pr(45.,8.,YE),Pr(45.,20.,YE),W(45.,-1.,YE)]],
 'pont_ouest':[W(231.,-.2,YN+.1),[Pr(231.,20.,YN),Pr(231.,8.,YN),Pk(19)]],
 'pont_haut':[W(317.,-1.4,YA_+.1),[Pr(317.,20.,YA_),Pr(317.,8.,YA_),Pk(32)]],
 'pont_casse':[W(193.,-1.2,YB_+.1),[Pr(193.,18.2,YB_),Pr(193.,11.8,YB_),Pk(30)]],
 'tour':[toit('Sud1'),[cote('Tour2',-1,.9,4.4),dans('Tour2'),cote('Tour2',1,1.1,4.4)]]}
ROUTES={k:[v[0][:3],v[1]] for k,v in ROUTES.items()}
json.dump(ROUTES,open('/tmp/cite_routes.json','w'))
json.dump(dict(cheminee=[float(v) for v in pol(CHEM,RC_,YE)],haut=YA_,roses=[[float(v) for v in p] for a,p in TR],hb=YB_,tour={n:MAI[n]['haut'] for n in('Tour2','Tour3')}),open('/tmp/cite_reperes.json','w'))
print('reperes cite : rues',YA_,YB_,YC1,YN,YM,YE,'arrivée',DEPART)
