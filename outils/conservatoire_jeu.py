# suite de conservatoire.py : ce qui meuble, la lumière, les automates, puis tout ce qui se joue, et la scène.
salles=unary_union([G,Point(0,0).buffer(14.),ER]);S.ombres(salles,0.)                                     # les murs d'abord, puis les lampes
TAP=['#6a3038','#9a907a','#8a6a38'];dens=lambda P:np.asarray(P,float)[:,1]*0-1.
RE=RC.Recoin(dens);gm=np.random.default_rng(77);K=lambda u,v,n='objets':S.m(u,v,n)
def perso(m,R,x,y,geste,e=1.,c='#c9bda8',balle=False):
    """un petit Oumé peint, qui fait un geste"""
    b=.0 if geste!='baisse' else -.22*e;h=.62*e+b;FO.plat(m,R,[(x-.24*e,y),(x+.24*e,y),(x+.13*e,y+h),(x-.13*e,y+h)],c,MAT,.06);FO.disque(m,R,x,y+h+.20*e,.17*e,c,MAT,14,.06);FO.anneau(m,R,x,y+h+.24*e,.24*e,.29*e,.02,OR,NU,18,.05)
    for s in(-1,1):
        q={'saute':(s*.34,.42),'baisse':(s*.36,-.10),'immobile':(s*.46,.02),'frappe':(.50,.10+.14*s)}[geste];FO.tube(m,[FO.pt(R,x+s*.10*e,y+h-.06*e,.07),FO.pt(R,x+q[0]*e,y+h+q[1]*e-.06*e,.07)],.045*e,c,MAT,5)
        FO.disque(m,R,x+s*.07*e,y+h+.21*e,.025*e,'#3a3050',MAT,8,.075)
    if geste=='saute':[FO.plaque(m,R,x+q_,y-.12*e-.05*abs(q_),.10*e,.018,OR,NU,.0,.06) for q_ in(-.22*e,0,.22*e)]
    if geste=='frappe':FO.disque(m,R,x+.78*e,y+h+.05*e,.20*e,'#b88a44',NU,16,.06);FO.anneau(m,R,x+.78*e,y+h+.05*e,.10*e,.13*e,.02,'#e0b868',NU,14,.075)
LECONS=[('nou-mé','saute','saute',210.),('ké-ssa','baisse','baisse-toi',150.),('i-laï','immobile','ne bouge plus',330.),('to-ro','frappe','frappe',30.)];REP=[]
for mot,geste,sens,a in LECONS:                                                                        # les quatre cabines
    d=dr(a);x=np.cross(UP,d);cA=pol(22.,a);m=K(22*math.cos(rad(a)),22*math.sin(rad(a)))
    p=pol(23.3,a);REP.append((p,math.atan2(d[0],d[2])+0.,geste));FO.tour(m,H(p),0,0,[(.62,0),(.62,.10),(.54,.16),(0,.16)],'#6e4d3c',MAT,20);FO.tour(m,H(p),0,0,[(.63,.03),(.63,.07)],OR,NU,20)
    for s in(-1,1):                                                                                    # sur les deux côtés, le geste, peint trois fois
        n=-x*s;R=(cA+x*s*2.4-d*.1+n*.10,np.cross(UP,n),UP,n);FO.pave(m,R,0,1.75,1.75,.86,.05,'#2c3a5e',MAT,.02);[FO.pave(m,R,0,1.75+q*.88,1.8,.045,.08,OR,NU,.01) for q in(-1,1)];[FO.pave(m,R,q*1.78,1.75,.045,.9,.08,OR,NU,.01) for q in(-1,1)]
        for k,q in enumerate((-1.1,0,1.1)):perso(m,R,q-(.25 if geste=='frappe' else 0),1.25+(.22 if geste=='saute' and k==1 else 0),geste if k else 'immobile' if geste!='immobile' else geste,1.15 if k else 1.0,['#9fb0c8','#e0d0b4','#c9bda8'][k])
    R=(pol(24.38,a),np.cross(UP,-d),UP,-d);RE.tenture([RG,BL_,VE,'#6a4f7c'][LECONS.index((mot,geste,sens,a))],CL,OR,.9,1.9,3.1)(m,R,gm)
    for s in(-1,1):RE.coussin(m,pol(20.6,a)+x*s*1.6,1.3,[RG,BL_][s>0]);q=pol(23.6,a)+x*s*1.5;VD.tambour(m,q,gm) if s>0 else RE.pot(m,q,gm,1.5)
    S.lanterne(pol(21.6,a,3.05),.85,7.5,None,1.)
# le foyer
m=K(0,23);p=L(-4.6,0,21.);[FO.bloc(m,p+UP*.52,(X1,UP,Z1),(1.5,.52,.4),'#6e4d3c',MAT,.04),FO.bloc(m,p+UP*1.07,(X1,UP,Z1),(1.6,.05,.5),'#8a6448',MAT,.02)];VM.cube(co,p+UP*.55,X1,Z1,(1.5,.55,.4));[FO.bloc(m,p+X1*(-1.1+.3*k)+UP*1.14-Z1*.1,(X1,UP,Z1),(.10,.03,.07),[CL,RG,BL_][k%3],MAT,.0) for k in range(8)];RE.bougie(m,p+X1*1.2+UP*1.12,1.4)
for s in(-1,1):                                                                                        # les vestiaires : les manteaux y sont encore
    for j in range(2):
        q0=L(s*5.4,0,23.2+j*2.2);FO.tube(m,[q0-X1*1.2+UP*1.75,q0+X1*1.2+UP*1.75],.04,OR,NU,6);[FO.tube(m,[q0+X1*e*1.2,q0+X1*e*1.2+UP*1.75],.045,'#6e4d3c',MAT,6) for e in(-1,1)];VM.cube(co,q0+UP*.8,X1,Z1,(1.25,.8,.15))
        for k in range(6):
            if (k+j+s)%5==0:continue
            q=q0+X1*(-1.0+.4*k)+UP*1.66;c=VM.ETO[(k*2+j)%5];w=.15;P=[q-X1*.06,q+X1*.06,q+X1*w-UP*.30,q+X1*(w+.05)-UP*1.05,q-X1*(w+.05)-UP*1.05,q-X1*w-UP*.30];[m.add([a_+Z1*e*.05 for a_ in P],Z1*e,c,MAT,[(0,1,2),(0,2,5),(5,2,3),(5,3,4)],None,None,False) for e in(-1,1)];FO.tour(m,H(q+UP*.02),0,0,[(.03,-.02),(.045,.05),(0,.08)],OR,NU,6)
VM.banc(m,co,L(2.6,0,20.4),PI,gm);RE.tapis(K(0,23),L(0,.02,23.),2.1,TAP)
for s in(-1,1):
    for v in(20.,25.):S.lanterne(L(s*3.2,3.0,v),.72,8.5)
m=K(0,27);VO.anneau(m,L(0,1.75,27.42),1.75,.22,C2,PIERRE,24,-Z1);FO.disque(m,(L(0,1.75,27.44),-X1,UP,-Z1),0,0,1.66,'#39508c',LUEUR,24,.0);[FO.plat(m,(L(0,1.75,27.42),-X1,UP,-Z1),[(x0,-1.3),(x1,-1.3),(x1,h_),(x0,h_)],c_,LUEUR,.02) for x0,x1,h_,c_ in((-1.1,-.5,.1,'#1c2850'),(-.5,.1,-.35,'#22305c'),(.1,.7,.25,'#1a254a'),(.7,1.1,-.2,'#22305c'))];[FO.disque(m,(L(0,1.75,27.42),-X1,UP,-Z1),x_,y_,.07,'#ffb45c',LUEUR,8,.04) for x_,y_ in((-.8,-.3),(.4,-.1),(.35,-.7),(-.2,-.8))]
# le couloir rond : entre les portes, des instruments au mur, des bancs, des niches
fx=[lambda m,R,r:VD.niche(m,R,r,0.,1.55),lambda m,R,r:VD.luth(m,FO.pt(R,0,1.25,.08),R),None,lambda m,R,r:(VD.tambour(m,FO.pt(R,-.35,0,.4),r),VD.tambour(m,FO.pt(R,.35,0,.35),r)),lambda m,R,r:RE.tenture(VM.ETO[int(r.integers(5))],CL,OR,.5,1.5,2.5)(m,R,r),None,RE.rayons([VD.livre,VD.livre,VD.fiole],1.4),lambda m,R,r:VM.banc(m,co,FO.pt(R,0,0,.4),math.atan2(R[3][0],R[3][2]),r)]
for i,(p,u,v,n,lg,nom) in enumerate(S.pans):
    q=p-S.O;r_=math.hypot(q[0],q[2]);a=math.degrees(math.atan2(q[2],q[0]))%360;mm=K(q[0],q[2])
    if q[1]<-1:                                                                                         # la loge du souffleur
        f=[RE.rayons([VD.livre,VD.livre],1.4),None,lambda m,R,r:RE.corde(m,FO.pt(R,0,0,.4),1.1),lambda m,R,r:VD.niche(m,R,r,0.,1.5),None][i%5]
    elif q[1]>3:f=[RE.rayons([VD.fiole,VD.fiole],1.4),None,lambda m,R,r:VD.niche(m,R,r,0.,1.5)][i%3]
    elif r_<19.5 and q[2]<18:f=fx[(i*3+1)%8] if min(abs((a-o+180)%360-180) for o in(0,90,180,270,30,150,210,330))>5.5 else None
    elif q[2]<-19:f=RE.rayons([VD.fiole,VD.livre],1.5,(.35,.85,1.35,1.85,2.35),.27) if abs(q[0])>.5 or q[2]<-29 else None
    else:f=None
    f and f(mm,(p,u,v,n),gm)
for a in range(0,360,20):S.lanterne(pol(16.9,a+10,3.15),.50,6.5,None,.8)
# la loge du souffleur : un tabouret, des textes, la corde du rideau
m=K(0,-10);RE.tabouret(m,L(0,-3.2,-9.6));RE.tapis(m,L(0,-3.18,-10.6),1.3,['#54406a','#9a907a','#8a6a38']);RE.coussin(m,L(-1.5,-3.2,-11.4),1.5,RG);S.C.lampe(*L(1.3,6.5,-11.),.55,4.5,True);VD.lampion(m,L(1.3,-1.1,-11.))
# la chambre d'écho : rien que de la pierre, et une conque
pe=pol(18.4,150,5.);m=K(18*math.cos(rad(150)),18*math.sin(rad(150)));d=-dr(150);R=(pe+UP*1.5+dr(150)*1.1,np.cross(UP,d),UP,d);FO.tour(m,R,0,0,[(.15,-.4),(.55,-.3),(.95,.05),(1.0,.14),(.9,.11),(.5,-.15),(0,-.25)],'#c2bcc4',PIERRE,22);FO.anneau(m,R,0,0,.93,1.03,.14,OR,NU,24);VD.lampion(m,pol(16.4,150,7.3))
# la chambre des voix : des rouleaux partout, et six boîtes encore pleines
VOIX=[(-4.3,-23.2),(-4.3,-26.6),(-1.6,-28.6),(1.6,-28.6),(4.3,-26.6),(4.3,-23.2)]
m=K(0,-25);RE.tapis(m,L(0,.02,-25),2.4,['#34507e','#9a907a','#8a6a38']);VM.banc(m,co,L(0,0,-24.4),0.,gm)
for u,v in((-3.,-25.),(3.,-25.),(0,-21.6)):S.lanterne(L(u,3.05,v),.72,8.)
# ------------------------------------------------------------------ la lumière de la grande salle : une couronne de lanternes, les fenêtres, la scène
m=T('lustre');FO.anneau(m,H(L(0,8.,0)),0,0,5.4,5.62,.16,OR,NU,40);[FO.tube(m,[pol(5.5,a,8.1),L(0,12.5,0)],.03,OR,NU,4,False) for a in range(0,360,45)];FO.tube(m,[L(0,12.5,0),L(0,19.5,0)],.04,OR,NU,4,False)
for a in range(0,360,30):p=pol(5.5,a+15,7.5);VZ.lanterne(m,None,p,None,1.05);C.lampe(p[0],L(0,6.2,0)[1],p[2],.17,15.,True)
C.lampe(*L(0,2.,0),.55,9.,True);[C.lampe(*pol(12.3,a,3.4),.5,7.5,True) for a in(20,65,115,160,200,340)];[C.lampe(*pol(11.5,a,4.6),.7,8.,True) for a in(236,304)]

C.finir(f'scenes/region/{ZONE}')
from PIL import Image
oc=np.hypot(C.X-O_[0]+1.2,C.Z-O_[2]-1.6)<2.3;Image.fromarray(np.where(oc,0,255).astype('u1'),'L').save('/tmp/ombre.png')      # la lune n'entre que par l'œil de la coupole
# ------------------------------------------------------------------ les pièces qui bougent
p0=V(0,0,0);FZ=(p0,-X1,UP,-Z1);BO,BC='#6e4d3c','#8a6448'
m=T('piece_rep_corps');[VB.quad(m,*q,n,BO,MAT) for q,n in(([V(s*.36,.05,-s*.30),V(s*.36,.05,s*.30),V(s*.17,1.05,s*.14),V(s*.17,1.05,-s*.14)],V(s,.2,0)) for s in(-1,1))];[VB.quad(m,V(-.36,.05,s*.30),V(.36,.05,s*.30),V(.17,1.05,s*.14),V(-.17,1.05,s*.14),V(0,.16,s),BO,MAT) for s in(-1,1)]
FO.bloc(m,UP*.05,(X1,UP,Z1),(.42,.05,.36),BC,MAT,.03);FO.bloc(m,UP*1.08,(X1,UP,Z1),(.21,.05,.18),BC,MAT,.03);RF=(V(0,.5,-.222),-X1,FO.unit(V(0,1,.16)),FO.unit(V(0,.16,-1)));FO.plaque(m,RF,0,0,.14,.36,'#2a2438',MAT,.02,.01);FO.plaque(m,FO.dep(RF,0,-.02,.03,.18),0,0,.018,.34,OR,NU,.0);FO.disque(m,FO.dep(RF,-.03,.16,.04),0,0,.06,'#ffcf7a',LUEUR,12,.0);[FO.plaque(m,RF,s*.10,-.28+.08*k,.02,.008,CL,MAT,.0,.02) for k in range(8) for s in(-1,1)]
for s in(-1,1):FO.tour(m,(V(s*.28,.95,0),Z1,UP,X1*s),0,0,[(.07,-.10),(.08,0),(.05,.05),(0,.06)],OR,NU,10)
m=T('piece_rep_tete');FO.tour(m,H(p0),0,0,[(.06,0),(.06,.10),(.13,.14),(.15,.24),(.11,.34),(0,.38)],'#b98c48',NU,14);[FO.disque(m,(V(s*.065,.24,-.135),-X1,UP,-Z1),0,0,.038,'#ffd890',LUEUR,10,.02) for s in(-1,1)];R=(V(0,.40,.02),X1,FO.unit(V(0,.5,.9)),FO.unit(V(0,.9,-.5)));FO.tour(m,R,0,0,[(.03,-.06),(.06,.02),(.14,.16),(.28,.26),(.30,.28),(.24,.24),(.08,.08),(0,.02)],'#c9a05a',NU,18);FO.tour(m,H(UP*.11),0,0,[(.17,0),(.18,.02),(.16,.05)],RG,MAT,12)
m=T('piece_rep_bras');FO.tube(m,[p0,V(.06,-.24,0),V(.04,-.44,-.04)],[.035,.03,.028],'#8a7348',NU,6);FO.tour(m,H(V(.04,-.50,-.05)),0,0,[(0,-.07),(.055,-.03),(.06,.03),(.03,.07)],CL,MAT,8);[FO.tube(m,[V(.04+.03*k,-.53,-.05),V(.04+.04*k,-.63,-.06)],.014,CL,MAT,4) for k in(-1,0,1)]
ND='#2f3a5c';m=T('piece_maitre_corps');FO.tour(m,H(p0),0,0,[(.66,0),(.70,.10),(.52,.35),(.40,.9),(.36,1.25),(.46,1.55),(.44,1.75),(.22,1.9),(.12,2.0)],ND,MAT,18);FO.tour(m,H(p0),0,0,[(.71,.04),(.73,.09),(.68,.15)],OR,NU,18);[FO.disque(m,(V(0,.75+.2*k,-.445+.05*k),-X1,UP,-Z1),0,0,.035,OR,NU,8,.02) for k in range(4)]
for s in(-1,1):FO.plat(m,(V(0,1.45,-.43),-X1,UP,-Z1),[(s*.02,-.28),(s*.17,.20),(s*.02,.24)],CL,MAT,.03);FO.tour(m,H(V(s*.44,1.62,0)),0,0,[(.17,-.10),(.19,.0),(.14,.10),(0,.14)],OR,NU,12)
for k in range(5):x_=-.3+.15*k;FO.plat(m,(V(x_,.75,.40),X1,UP,Z1),[(-.07,-.62),(.07,-.62),(.05,.35),(-.05,.35)],[ND,'#26304e'][k%2],MAT,.06+.02*(k%2))                  # la queue de son habit
m=T('piece_maitre_tete');FO.tour(m,H(p0),0,0,[(.09,0),(.10,.10),(.22,.16),(.27,.32),(.24,.50),(.14,.60),(0,.63)],'#b98c48',NU,16)
for s in(-1,1):FO.disque(m,(V(s*.11,.34,-.245),-X1,UP,-Z1),0,0,.062,'#ffd890',LUEUR,12,.02);FO.anneau(m,(V(s*.11,.34,-.245),-X1,UP,-Z1),0,0,.062,.085,.03,OR,NU,14);FO.bloc(m,V(s*.11,.435,-.27),(FO.unit(V(1,-s*.25,0)),UP,Z1),(.085,.018,.03),'#e6e0d0',MAT,.0);[FO.tour(m,(V(s*.25,.36,.02),Z1,UP,X1*s),0,0,[(.05,-.05),(.10,.05),(.20,.13),(.22,.15),(.14,.11),(0,.02)],'#c9a05a',NU,14)];FO.tube(m,[V(s*.02,.20,-.27),V(s*.13,.17,-.27),V(s*.22,.24,-.25)],[.03,.028,.008],'#e6e0d0',MAT,5)
for k in range(7):a_=-.9+.3*k;FO.tube(m,[V(.16*math.sin(a_),.56,.10),V(.34*math.sin(a_),.66-.04*abs(a_),.24),V(.42*math.sin(a_),.52-.05*abs(a_),.34)],[.06,.055,.01],'#e6e0d0',MAT,5)                # une crinière de chef d'orchestre
def bras_m(m):FO.tube(m,[p0,V(.12,-.36,.02),V(.08,-.70,-.06)],[.10,.085,.06],ND,MAT,8);FO.tour(m,H(V(.08,-.72,-.06)),0,0,[(.085,-.03),(.09,.03),(.07,.06)],CL,MAT,10);FO.tour(m,H(V(.08,-.80,-.07)),0,0,[(0,-.09),(.07,-.04),(.075,.03),(.04,.08)],CL,MAT,9)
bras_m(T('piece_maitre_bras'));m=T('piece_maitre_baguette');bras_m(m);FO.tube(m,[V(.08,-.80,-.02),V(.08,-.88,-.30),V(.09,-1.05,-.95)],[.022,.016,.006],CL,MAT,5);FO.tour(m,H(V(.08,-.80,-.02)),0,0,[(0,-.05),(.045,0),(0,.05)],RG,MAT,8)
m=T('piece_boite');FO.bloc(m,UP*.42,(X1,UP,Z1),(.30,.42,.26),BO,MAT,.04);FO.bloc(m,UP*.87,(X1,UP,Z1),(.36,.04,.31),BC,MAT,.02);FO.plaque(m,(V(0,.42,-.262),-X1,UP,-Z1),0,0,.22,.32,'#5a4034',MAT,.02,.01);[FO.bloc(m,V(s*.27,1.08,0),(X1,UP,Z1),(.03,.18,.10),OR,NU,.02) for s in(-1,1)];R=(V(0,1.30,.05),X1,FO.unit(V(0,.35,.94)),FO.unit(V(0,.94,-.35)));FO.tour(m,R,0,0,[(.03,-.12),(.05,.02),(.11,.18),(.25,.34),(.28,.37),(.22,.32),(.06,.10),(0,.04)],'#c9a05a',NU,18);FO.tube(m,[V(0,1.02,.12),V(0,1.20,.10)],.03,OR,NU,6)
m=T('piece_rouleau');FO.tour(m,(V(-.24,0,0),UP,Z1,X1),0,0,[(0,0),(.11,0),(.12,.03),(.12,.45),(.11,.48),(0,.48)],'#d8c49a',MAT,14);[FO.anneau(m,(V(-.20+.05*k,0,0),UP,Z1,X1),0,0,.12,.126,.02,'#a8803f',MAT,14) for k in range(9)]
# ------------------------------------------------------------------ le solide, et les nœuds
m=T('solide');Q=VB.triangles(co);Q=Q[np.isfinite(Q).all(1)];m.add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
O=BL.O;tr=BL.tr
def noeud(gr,n,p,script,plus='',genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{gr}"]\ntransform = {tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def repere(n,p,l):O.append(f'[node name="{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p),l)}\nmetadata/lacet = {l:.3f}\n')
BL.groupe('Portes');noeud('Portes','VersLesHauts',L(0,2.,26.9),'passage','taille = Vector3(4, 4, 1.5)\nvers = "jardins"\ncode = "jt2"\nentree = "conservatoire"');DEPART=P_(L(0,.1,25.2));repere('Arrivee_jardins',DEPART,0.)
noeud('Portes','PorteDesVoix',L(0,1.95,-19.3),'porte_timbres','taille = Vector3(2.6, 3.9, 0.5)\ncourse = 3.8\nattend = "langue_oume"\nrefus = "Une dalle gravée. Des signes, serrés. Tant que tu ne sais pas les lire, elle ne bougera pas."','AnimatableBody3D')
BL.groupe('Lecons')
for (p,l,geste),(mot,_,sens,a) in zip(REP,LECONS):noeud('Lecons','Repetiteur_'+geste,p+UP*.16,'repetiteur',f'mot = "{mot}"\ngeste = "{geste}"\nsens = "{sens}"\ncercle = Vector3(0, -0.16, -2.3)',lacet=math.atan2(dr(a)[0],dr(a)[2]))
tu=', '.join(f'{c:.2f}' for p,h,r in TUY[5:14] for c in p+UP*(h+.35));pm=pol(8.3,270,YT);noeud('Lecons','Maitre',pm,'maitre',f'scene = Vector3({O_[0]:.2f}, {O_[1]-3.2:.2f}, {O_[2]:.2f})\ntuyaux = PackedVector3Array({tu})',lacet=PI)
BL.groupe('Soufflerie');[noeud('Soufflerie',f'Colonne{i+1}',pol(10.7,a,y+.05),'colonne_air','haut = 7.6\nfait = "langue_oume"') for i,(a,y) in enumerate(AIR)]
BL.groupe('Voix');TX=[('Une mère','Ilo, si tu écoutes ça, c\'est que tu as encore désobéi. Descends. On t\'attend.',1.15),('Le placeur','Rang quatre. Je note que le rang cinq a poussé. Je note aussi que le rang cinq me regarde.',.8),('Une vieille dame','On nous a dit de prendre un manteau. Il fait donc froid, en bas ? Personne ne veut répondre.',1.0),('L\'allumeur','J\'ai laissé les lanternes allumées. Pour que la ville ne se sente pas seule.',.9),('Le chanteur','Je voulais finir la chanson. On m\'a dit : tu la finiras en revenant. Alors je la laisse ici, à la moitié.',1.05),('Le dernier','Il faut que quelqu\'un ferme la porte de l\'extérieur. Nous avons tiré au sort. J\'ai demandé qu\'on recompte.',.72)]
for i,((u,v),(nm,tx,h)) in enumerate(zip(VOIX,TX)):tx=tx.replace('"','');noeud('Voix',f'Boite{i+1}',L(u,0,v),'boite_voix',f'nom = "{nm}"\ntexte = "{tx}"\nhaut = {h}',lacet=math.atan2(u,v+25.))
BL.groupe('Indices');BL.panneau('Indices',*P_(L(0,1,21.)),'Les manteaux sont encore aux crochets. Ils sont partis sans les prendre, ou ils pensaient revenir vite.',4.);BL.panneau('Indices',*P_(L(0,1,16.2)),'Un couloir fait le tour de la grande salle. Des cabines donnent dessus. On y entend battre un métronome.',3.6)
BL.panneau('Indices',*P_(pol(12.6,90,1.)),'La salle est pleine de places vides. Sur la tribune, un automate tient sa baguette levée.',4.)
O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=YO-16.;B_=lambda u0,u1,y0,y1,v0,v1:((O_[0]+u0,O_[0]+u1),(YO+y0,YO+y1),(O_[2]+v0,O_[2]+v1))
BL.salle('cvs1','La loge du souffleur',*B_(-2.7,2.7,-4.,-.5,-12.7,-7.2),P_(L(0,-3.1,-9.)),PI,FD,secret=True);q=pol(17.6,150);BL.salle('cvs2','La chambre d\'écho',*B_(-20.5,-13.3,4.6,8.4,5.2,12.6),P_(pol(16.2,150,5.1)),0.,FD,secret=True)
BL.salle('cv5','La chambre des voix',*B_(-7,7,-.8,4.4,-30.4,-18.8),P_(L(0,.1,-21.)),0.,FD,'Les boîtes parlent quand on s\'approche');BL.salle('cv1','Le foyer',*B_(-7.4,7.4,-.8,4.4,18.4,28),DEPART,0.,FD,'Le couloir fait le tour. Quatre cabines, quatre mots')
BL.salle('cv3','La grande salle',*B_(-14.2,14.2,-4.2,21,-14.2,14.2),P_(pol(12.9,90,.1)),0.,FD,'Le Maître n\'écoute que ceux qui savent déjà quatre mots. Les cabines sont dans le couloir');BL.salle('cv2','Le couloir des cabines',*B_(-25,25,-.8,4.5,-20,19),P_(L(0,.1,17.)),0.,FD,'Dans chaque cabine, mets-toi sur le cercle et fais comme lui, deux fois')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n_,p,q,r in(('Entree',L(0,0,25),L(0,0,0),5.),('Couloir',L(0,0,17),L(0,0,0),4.),('Est',L(16.9,0,0),L(0,0,0),4.),('Ouest',L(-16.9,0,0),L(0,0,0),4.),('Nord',L(0,0,-17),L(0,0,-30),4.),('Salle',pol(12.8,90),L(0,0,0),5.),('Scene',L(0,-3.2,3.),L(0,0,-10),4.),('Voix',L(0,0,-21.4),L(0,0,-30),4.),('Balcon',pol(12.9,60,5.),L(0,0,0),4.),('Echo',pol(16.2,150,5.),pol(20,150,5.),3.)):O.append(f'[node name="{n_}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(p+UP*.1))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
O.append('[node name="Pirates" type="Node3D" parent="."]\n[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('CarnetSoua',*P_(L(-3.9,.05,24.9)),7,'Le règlement du Conservatoire, par chance traduit en marge par un pirate : « Un Oumé n\'obéit pas. Il accepte. Sans “soua”, on fait semblant de ne pas avoir entendu. »')
BL.objet('CarnetEleve',*P_(pol(20.9,330)+np.cross(UP,dr(330))*1.2+UP*.05),7,'Le cahier d\'un élève. La même ligne, quarante fois : « Je ne répondrai plus au Maître qu\'il chante faux. »')
BL.objet('ReserveSouffleur',*P_(L(1.5,-3.15,-9.)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. Le souffleur gardait ici tous les mots que les autres oubliaient.')
BL.objet('EclatEcho',*P_(pol(18.9,150,5.05)+np.cross(UP,dr(150))*1.2),6,'Éclat de mémoire oumé. Il était posé devant la conque, comme si on lui avait parlé longtemps.')
BL.objet('MotBalcon',*P_(pol(12.9,-20,5.05)),4,'Un mot oumé, gravé sous un fauteuil : « plus fort ».');BL.objet('EclatVoix',*P_(L(5.6,.05,-29.2)),6,'Éclat de mémoire oumé, dans un étui de rouleau. L\'étiquette dit : à effacer.')
D=T.ecrire(ZONE+'_ville');EXT=dict(porte_timbres='porte_timbres',repetiteur='repetiteur',maitre='maitre',colonne_air='colonne_air',boite_voix='boite_voix',solide='solide')
VS.ecrire(ZONE,'Conservatoire',DEPART,[n_ for n_ in D if not n_.startswith('piece_')],C.cadre(),EXT,'\nvent = -60.0\nmines_attente = 9999.0\nniveau_eau = -900.0\nravin = false\nhaut_de_vue = -999.0','',{},solides=('solide',),mats={'':'mdedans'},matieres=matiere(C),habits=False,lune_force=.0)
json.dump(dict(O=O_,DEPART=DEPART,REP=[[P_(pol(21.0,a)),P_(pol(19.0,a)),P_(pol(16.9,a)),geste] for (_,_,geste),(_,_,_,a) in zip(REP,LECONS)],SCENE=P_(L(0,-3.2,0)),AIR=[P_(pol(10.7,a,y)) for a,y in AIR]),open('/tmp/conservatoire_reperes.json','w'));print(round(time.time()-t0,1),'s')
