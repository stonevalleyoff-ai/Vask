# suite de vide.py : ce qui est construit, ce qui tombe, le camp du treuil, puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
def sol_(x,z):return np.asarray(x,float)*0-40.
BL.sol=sol_
def terre(x,z):return -40.
P_=lambda p:tuple(round(float(v),3) for v in p)
def noeud(g,n,p,script,plus,genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def bloc_(g,n,c,d,m,lacet=0.):c=np.array(c,float);B(g,n,(c[0]-d[0]/2,c[0]+d[0]/2),(c[1]-d[1]/2,c[1]+d[1]/2),(c[2]-d[2]/2,c[2]+d[2]/2),m,lacet)
vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
DEPART=(56.2,.1,7.4)
def porte_(g,c,cap,l=5.2,h=3.5,m=PALE):
    """un encadrement de pierre claire en travers d'un couloir. cap : le lacet du couloir"""
    c=np.array(c,float);u=np.array([math.cos(cap),0,-math.sin(cap)])
    for s in(-1,1):bloc_(g,'Jambage',c+u*s*2.1+(0,h/2-.1,0),(.9,h+.2,1.2),m,cap)
    bloc_(g,'Linteau',c+(0,h+.5,0),(l,1.,1.4),m,cap);bloc_(g,'LisereDore',c+(0,.02,0)+np.array([math.sin(cap),0,math.cos(cap)])*1.6,(3.2,.04,.14),DORE,cap)
# --- l'arrivée
g=BL.groupe('GV1_Arrivee');noeud(g,'VersLaCite',(58.7,1.8,12.8),'passage','taille = Vector3(5, 5, 2.0)\nvers = "cite"\ncode = "ci4"\nentree = "vide"')
O.append(f'[node name="Arrivee_cite" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = {vers(DEPART,(50.,0,4.)):.3f}\n')
porte_(g,(51.2,0.,float(ZC(48))+2.3),vers((56.,0,8.),(49.,0,3.)))
BL.panneau(g,46.5,.6,float(ZC(46)),'Partout ailleurs, les chutes sont figées. Ici, tout tombe encore.',5)
# --- le premier passage : deux colonnes de pierres
g=BL.groupe('GV2_Pierres');PI=[(33.4,float(ZC(33.4))-.6),(28.6,float(ZC(28.6))-3.4)]
def pierres(n,x,z,nb,t=(3.2,.9,3.2),haut=44.,bas=-20.,v=4.2,d=0.):
    for j in range(nb):noeud(g,f'{n}{j+1}',(x,0.,z),'chute',f'taille = Vector3{t}\nhaut = {haut}\nbas = {bas}\nvitesse = {v}\ndecalage = {(d+j/nb)%1:.3f}','AnimatableBody3D')
pierres('PierreA',*PI[0],4,d=.05);pierres('PierreB',*PI[1],4,d=.17)
BL.panneau(g,40.4,.6,float(ZC(40)),'L\'Ancre fige ce qui tombe. Trois à la fois, pas plus.',4)
# --- le pan de mur où courir, puis le pont à refaire
g=BL.groupe('GV3_Pan');zp=bz(-1,10.5,5.,-1.5);pierres('Pan',10.5,zp,2,(8.6,8.,.9),15.,-18.,3.5,.3)
BL.panneau(g,*P_(B_(-1,17.,YL2+.6,-2.2)),'Des pans de mur entiers. Arrêtés, on court dessus.',4)
g=BL.groupe('GV4_Pont');ZP=float(ZC(-3.));PT=[ZP-3.55,ZP,ZP+3.55]
for i,z in enumerate(PT):pierres(f'Travee{"ABC"[i]}',-3.,z,3,(3.6,.8,3.4),42.,-22.,3.6,(.1,.24,.38)[i])
for s,y in((-1,YL3),(1,YL4)):
    z=ZP+s*6.5
    for q in(-1,1):bloc_(g,'Pile',(-3.+q*2.4,y+1.2,z),(.8,3.2,.9),PALE)
BL.panneau(g,*P_(B_(-1,.6,YL3+.6,-2.6)),'Un pont, il y a mille ans. Ses morceaux passent encore, l\'un après l\'autre.',4)
# --- la grande chute
g=BL.groupe('GV5_GrandeChute');XK=-60.3;noeud(g,'Chute',(XK,15.5,ZA),'cascade','taille = Vector3(1.5, 63, 10.8)\ncourant = 17.0\nvolume = 2.0\nlumiere = Color(0.92, 0.96, 1, 1)','AnimatableBody3D')
BL.panneau(g,*P_(cb(214.,YL5+.6,-2.6)),'La seule chute qui tombe encore. On sent le sol trembler.',4)
BL.panneau(g,*P_(cb(112.,YL6+.6,-2.4)),'Des anneaux d\'or tombent avec les pierres. Le fil n\'y tient que si elles s\'arrêtent.',4)
for i,(x,z) in enumerate(((XA+1.8,ZA+.6),(XA-2.2,ZA-.6))):
    for j in range(2):noeud(g,f'Porteuse{2*i+j+1}',(x,0.,z),'porteuse',f'taille = Vector3(2.6, 1.2, 2.6)\nhaut = 43.0\nbas = 2.0\nvitesse = 3.4\ndecalage = {(j*.5+i*.25)%1}','AnimatableBody3D')
# --- la maison qui tombe, et le chemin du haut
g=BL.groupe('GV6_Haut');MX=-16.;MZ=bz(-1,MX,18.,-3.6)
for j in range(2):noeud(g,f'Maison{j+1}',(MX,0.,MZ),'maison',f'taille = Vector3(6.4, 5, 5.2)\nhaut = 47.0\nbas = 7.0\nvitesse = 2.9\ndecalage = {j*.5}','AnimatableBody3D')
BL.panneau(g,*P_(B_(-1,-25.,YL8+.6,-2.4)),'Une maison tombe, la table encore mise. Elle a deux portes.',4)
pierres('PierreC',9.4,bz(-1,9.4,20.,-3.4),2,haut=45.,bas=16.5,v=3.4);pierres('PierreD',19.8,bz(-1,19.8,22.,-3.4),2,haut=45.,bas=17.5,v=3.4,d=.2)
R_C=np.array([20.4,36.,float(ZC(20.4))+.6]);noeud(g,'AnneauCache',R_C,'anneau','')
porte_(g,B_(-1,XN,YL10,2.6),0.);noeud(g,'VersLesNids',B_(-1,XN,YL10+1.8,9.4),'passage','taille = Vector3(5, 5, 2.0)\nvers = "nids"\ncode = "nd1"\nentree = "vide"')
ani=B_(-1,XN,YL10+.1,1.6);O.append(f'[node name="Arrivee_nids" type="Marker3D" parent="."]\ntransform = {tr(*P_(ani))}\nmetadata/lacet = {math.pi:.3f}\n')
# --- la porte du Trône
g=BL.groupe('GV7_Trone');ct=cb(AT3,YT3,3.4);capT=(AT3-270.)*RAD+math.pi;porte_(g,ct,capT,6.4,4.4)
BL.panneau(g,*P_(cb(AT3,YT3+.6,-1.6)),'Derrière, quelque chose de très grand respire.',4)
noeud(g,'VersLeTrone',cb(AT3,YT3+1.8,10.8),'passage','taille = Vector3(6, 6, 4)\nvers = "trone"\ncode = "tr0"\nentree = "vide"')
atr=cb(AT3,YT3+.1,1.4);O.append(f'[node name="Arrivee_trone" type="Marker3D" parent="."]\ntransform = {tr(*P_(atr))}\nmetadata/lacet = {vers(atr,cb(AT3,YT3,-6.)):.3f}\n')
# --- le camp du treuil : des poutres, un tambour de câble, la benne qui pend dans le vide
g=BL.groupe('GV8_Treuil');TX=-15.;tz=bz(1,TX,YL4,0.)
for q in(-1.3,1.3):bloc_(g,'Montant',(TX+q,YL4+1.6,tz-3.2),(.36,3.4,.36),ROUILLE);bloc_(g,'Fleche',(TX+q,YL4+3.3,tz-5.),(.30,.36,6.4),ROUILLE)
bloc_(g,'Caisse',(-22.4,YL4+.6,bz(1,-22.4,YL4,.6)),(1.2,1.2,1.2),SOMBRE,.3);bloc_(g,'Caisse',(-20.6,YL4+.6,bz(1,-20.6,YL4,1.6)),(1.2,1.2,1.2),SOMBRE,-.2);bloc_(g,'Caisse',(-8.2,YL4+.6,bz(1,-8.2,YL4,-1.4)),(1.2,1.2,2.4),SOMBRE,.1)
bloc_(g,'Muret',(-5.4,YL4+.55,bz(1,-5.4,YL4,-2.8)),(2.6,1.1,.6),COQUE,.12);bloc_(g,'Muret',(-12.,YL4+.55,bz(1,-12.,YL4,-3.2)),(2.2,1.1,.6),COQUE,-.1)
# --- salles, reprises, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
def boite_salle(c,d,y0,y1):return (float(c[0]-d),float(c[0]+d)),(y0,y1),(float(c[2]-d),float(c[2]+d))
FD=-13.
BL.salle('gv7','La grotte de l\'eau',*boite_salle(GC,4.6,YL5-.8,YL5+4.4),P_(GC+(0,.1,0)),0.,FD,secret=True)
pse=B_(1,14.5,YSE,-.2);BL.salle('gv8','La niche aux draps',(8.,21.),(YSE-1.,YSE+4.6),(float(pse[2])-3.6,float(pse[2])+3.6),P_(pse+(0,.1,0)),vers(pse,(14.,0,0)),FD,secret=True)
BL.salle('gv0','La descente',(50.2,62.),(-1.,5.),(0.,18.),DEPART,vers(DEPART,(50.,0,4.)),FD,'Le bruit vient d\'en bas')
BL.salle('gv5','La porte du Trône',(-62.,-37.),(YT3-1.2,YT3+9.),(float(ZA)+4.,float(ZA)+34.),P_(cb(AT3,YT3+.1,-1.6)),capT,FD,'Le Trône est derrière')
BL.salle('gv2','Le cirque de la grande chute',(-70.,-31.),(-14.,56.),(-34.,30.),P_(cb(284.,YL5+.1,-1.6)),vers(cb(284.,0,-1.6),cir(180.,10.,0)),FD,'Seule l\'Ancre arrête une chute pareille')
BL.salle('gv3','Le chemin du haut',(-38.,48.),(15.4,56.),(-34.,34.),P_(B_(-1,-29.,YL8+.1,-1.8)),-math.pi/2,FD,'Des maisons passent')
BL.salle('gv4','Le camp du treuil',(-31.,1.),(1.6,9.6),(float(ZC(-14))+4.,30.),P_(B_(1,-4.,YL4+.1,-1.4)),math.pi/2,FD,'Ils descendent quelque chose au bout d\'un câble')
BL.salle('gv1','Le Grand Vide',(-31.,52.),(-16.,15.4),(-34.,34.),(46.,.1,float(ZC(46))),math.pi/2,FD,'Traverse sur ce qui tombe')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=5.):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+(0,.1,0)))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
bord_pt=lambda s,x,y,m=-1.8:B_(s,x,y,m)
reprise('Bord',(44.,0.,float(ZC(44))),(30.,0,float(ZC(30))),7.);reprise('Pan',bord_pt(-1,21.,YL2),bord_pt(-1,10.,YL2),6.);reprise('Pont',bord_pt(-1,-1.,YL3),(-3.,0,ZP+6),7.);reprise('Camp',bord_pt(1,-3.,YL4),bord_pt(1,-14.,YL4),5.);reprise('CampFond',bord_pt(1,-22.,YL4),bord_pt(1,-30.,YL4),7.)
reprise('Cirque',cb(270.,YL5,-1.8),cir(200.,14.,0),7.);reprise('Chute',cb(207.,YL5,-2.4),cir(160.,14.,0),4.5);reprise('CirqueNord',cb(145.,YL6,-1.8),cir(90.,0.,0),6.);reprise('Anneaux',cb(105.,YL6,-1.8),cir(0.,0.,0),6.)
reprise('Etage1',cb(258.,YT1,-1.8),cir(0.,0.,0),8.);reprise('Etage2',cb(105.,YT2,-1.8),cir(0.,0.,0),8.);reprise('Trone',cb(AT3,YT3,-1.8),cb(AT3,YT3,8.),8.)
reprise('Maison',bord_pt(-1,-28.,YL8),bord_pt(-1,-16.,YL8),7.);reprise('Haut',bord_pt(-1,-3.,YL9),bord_pt(-1,10.,YL9),7.);reprise('Rocher',(14.5,21.2,zr+2.4),bord_pt(-1,24.,YL10),3.4);reprise('Nids',bord_pt(-1,33.,YL10),B_(-1,33.,YL10,8.),8.);reprise('Niche',pse,(20.,0,0),4.5)
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def poste(n,sa,p,k,**o):
    t=f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(*P_(p),o.get("yaw",0))}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{k}"\n'
    if 'ronde' in o:t+='ronde = PackedVector3Array('+', '.join('%.2f, %.2f, %.2f'%P_(p) for p in o['ronde'])+')\n'
    if o.get('bouclier'):t+='bouclier = true\n'
    if 'qui' in o:t+=f'caractere = "{o["qui"]}"\n'
    if 'fait' in o:t+=f'activite = "{o["fait"]}"\n'
    if 'prev' in o:t+='prevenir = Vector3(%.2f, %.2f, %.2f)\n'%P_(o['prev'])
    O.append(t)
c_=lambda x,m,y=YL4+.1:B_(1,x,y,m);pv=c_(-20.,.6)
poste('Treuil1','gv4',c_(-16.8,-.6),'rodeur',yaw=math.pi,qui='gars',fait='repare');poste('Treuil2','gv4',c_(-4.4,-1.4),'rodeur',qui='gars',ronde=[c_(-3.6,-1.6),c_(-10.,-2.4),c_(-10.,1.4),c_(-4.,1.2)],prev=pv)
poste('Treuil3','gv4',c_(-21.4,-1.2),'rodeur',yaw=1.2,qui='meneur',bouclier=1,fait='garde');poste('Treuil4','gv4',c_(-24.6,1.8),'rodeur',yaw=.6,qui='bleu',fait='assis',prev=pv);poste('Treuil5','gv4',c_(-10.4,2.4),'crecelle')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReserveGrotte',*P_(GC+(0,.05,0)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. Il suffisait d\'aller voir derrière l\'eau.')
BL.objet('EclatNiche',*P_(pse+(2.,.05,0)),6,'Éclat de mémoire oumé. Quelqu\'un venait étendre ses draps ici, au-dessus de tout.')
BL.objet('EclatMaison',*P_(B_(-1,-7.6,YL9+.05,.6)),6,'Éclat de mémoire oumé, tombé d\'une maison qui passe.')
BL.objet('CarnetTreuil',*P_(c_(-23.4,2.6,YL4+.05)),7,'Carnet taché de graisse : « Câble descendu : trois cents mètres. Remonté : trois cents mètres. Le seau revient vide, et plus vieux que quand il est parti. »')
BL.objet('CarnetMaar',*P_(cb(236.,YL5+.05,.2)),7,'Un ordre, plié en quatre, signé M. Delk : « Le Géant garde une clé. N\'y allez pas à moins de vingt. J\'y suis allée seule, et j\'ai compté les vingt qui manquaient. »')
# --- habillage
HEX=['#3f4f96','#86395f','#58a082','#e6d6b2'];BOIS_=['#6b4a32','#8a6242','#5a3d2c','#7a5638']
def extra(ch):
    r=np.random.default_rng(6);import details as De;up=np.array([0,1.,0]);X1,Z1=np.array([1.,0,0]),np.array([0,0,1.]);CL,CL2,OR,NUI='#dccfb4','#c9bb9f','#e0a83c','#3a4a68';AC,NO,CR,ORA,BL_=ha.ACIER,ha.NOIR,ha.CREME,ha.ORANGE,ha.BLEUN
    R_=lambda p,a=0.:(np.array(p,float),np.array([math.cos(a),0,-math.sin(a)]),up,np.array([math.sin(a),0,math.cos(a)]))
    H_=lambda p:(np.array(p,float),X1,-Z1,up)
    M_=lambda n:ha.MAILLES.setdefault('fixe_'+n,FO.M())
    quart=lambda x:'%d'%int((x+64)//32)
    for a,b,fl in CORDES:FO.tube(M_('cordes'),FO.pend(a,b,fl,10),.022,'#c9b791',FO.MAT,3,False)
    # --- des racines énormes, arrachées, qui pendent du bord
    n=0
    for k in range(400):
        if n>=34:break
        s=1 if r.random()<.5 else -1;x=r.uniform(-58.,46.);y=r.uniform(26.,44.);p=B_(s,x,y,.4)
        if dens(p[None])[0]<0 or dens((p-(0,3.,s*3.2))[None])[0]>-1.:continue
        n+=1;L=r.uniform(5.,15.);a=r.uniform(-1.2,1.2);P=[p]
        for j in range(1,7):t=j/6;P.append(p+np.array([math.sin(a+t*3.)*1.3*t+a*t,-L*t**1.25,-s*(2.2*math.sin(t*2.4)+.5*math.sin(t*9+k))]))
        FO.tube(M_('racines_'+quart(x)),P,[r.uniform(.20,.36)*(1-.86*j/6) for j in range(7)],BOIS_[k%4],FO.MAT,6)
        for j in(2,3,4):q=P[j];v=np.array([r.normal(),-1.4,-s*r.random()]);v/=np.linalg.norm(v);FO.tube(M_('racines_'+quart(x)),[q,q+v*L*.12,q+v*L*.2+np.array([r.normal()*.4,-.4,0])],[.09,.05,.012],BOIS_[(k+1)%4],FO.MAT,4,False)
    # --- les niches : chacune a gardé quelque chose d'une maison
    for i,(p,e,s) in enumerate(NICHES):
        m=M_('niches_'+quart(p[0]));c=p+np.array([0,0,s*.35*e]);W=-Z1*s;U=np.cross(up,W);Rn=(p+up*1.0*e+W*.25*e,U,up,W)
        for t in np.linspace(0,math.pi,7):FO.bloc(m,FO.pt(Rn,math.cos(t)*1.12*e,math.sin(t)*1.16*e+.02),(U*math.cos(t)+up*math.sin(t),up*math.cos(t)-U*math.sin(t),W),(.13*e,.27*e,.22*e),[CL,CL2][int(t*3)%2],FO.PIERRE,.02)
        for q in(-1,1):FO.bloc(m,FO.pt(Rn,q*1.12*e,-.5*e),(U,up,W),(.13*e,.52*e,.22*e),CL2,FO.PIERRE,.02)
        if i%4==0:FO.tour(m,(c,X1,-Z1,up),0,0,[(.18*e,0),(.34*e,.2*e),(.38*e,.5*e),(.24*e,.86*e),(.16*e,.95*e),(.22*e,1.05*e)],['#a4583c','#c78a52'][i%2],FO.MAT,10)
        elif i%4==1:
            for q in(-.45,.1,.5):FO.tour(m,(c+U*q*e,X1,-Z1,up),0,0,[(.12*e,0),(.18*e,.12*e),(.16*e,.34*e),(.08*e,.44*e),(.10*e,.5*e)],[HEX[0],'#a4583c',HEX[2]][int(q*2)%3],FO.MAT,8)
        elif i%4==2:FO.tour(m,(c+up*.9*e,X1,-Z1,up),0,0,[(.0,-.1),(.17,0),(.18,.22),(.10,.34)],ha.AMBRE,FO.LUEUR,8);FO.tube(m,[c+up*(.9*e+.34),c+up*1.55*e],.016,'#c9b791',FO.MAT,3,False)
        else:De.lambeaux(m,(p+up*1.7*e+W*.3*e,U,up,W),1.4*e,r,HEX[i%4])
    # --- sur chaque replat : des dalles soulevées, des pots, des gravats, une vieille lampe. Le milieu reste libre
    import vide_pieces_formes as VF
    def solde(p):
        p=np.array(p,float)
        for h in np.arange(1.,-1.6,-.05):
            if dens((p+(0,h,0))[None])[0]>0:return p+(0,h+.02,0)
        return None
    REPL=[(lambda t,m_:B_(-1,16.+t*10,YL2,m_),YL2),(lambda t,m_:B_(-1,-7.+t*12,YL3,m_),YL3),(lambda t,m_:cb(206.+t*76,YL5,m_),YL5),(lambda t,m_:cb(80.+t*74,YL6,m_),YL6),(lambda t,m_:B_(-1,-34.+t*11,YL8,m_),YL8),(lambda t,m_:B_(-1,-9.+t*12,YL9,m_),YL9),(lambda t,m_:B_(-1,25.+t*15,YL10,m_),YL10),(lambda t,m_:cb(218.+t*78,YT1,m_),YT1),(lambda t,m_:cb(66.+t*80,YT2,m_),YT2),(lambda t,m_:cb(216.+t*80,YT3,m_),YT3)]
    for i,(f,y) in enumerate(REPL):
        for k in range(16):
            t=r.random();m_=(1.2 if k%3 else -3.6)+r.uniform(-.5,.5);p=solde(f(t,m_))
            if p is None or dens((p+up*1.)[None])[0]>-.3:continue
            m=M_('replats_%d'%(i//2));a=r.uniform(0,6.28);u=np.array([math.cos(a),0,math.sin(a)]);v=np.cross(up,u);q=k%6
            if q in(0,3):
                n_=FO.unit(up+r.normal(size=3)*.10);uu=FO.unit(np.cross(n_,v));FO.bloc(m,p+up*.05,(uu,n_,np.cross(uu,n_)),(r.uniform(.4,.8),.07,r.uniform(.3,.6)),[CL,CL2,'#b7a688'][k%3],FO.PIERRE,.03)
            elif q in(1,4):
                for j in range(4):VF.caillou(m,p+u*r.normal()*.5+v*r.normal()*.5+up*.10,r.uniform(.14,.42),r,['#b98a66','#8d6358','#77566a','#a9765a'][j],9)
            elif q==2:
                e=r.uniform(.7,1.2);FO.tour(m,(p,u,-v,up),0,0,[(.18*e,0),(.34*e,.2*e),(.38*e,.5*e),(.24*e,.86*e),(.16*e,.95*e),(.22*e,1.05*e)],['#a4583c','#c78a52',HEX[2],HEX[0]][k%4],FO.MAT,9)
            else:
                for j in range(5):b=r.uniform(0,6.28);FO.plat(m,(p+np.array([math.cos(b),0,math.sin(b)])*r.uniform(.1,.6),u,v,up),[(-.12,-.05),(.08,-.09),(.13,.05),(-.04,.10)],['#a4583c','#c78a52'][j%2],FO.MAT,.02)
    # --- la terrasse de l'arrivée : un vieux dallage rond, des bornes à lampe, une charrette de l'exode restée là
    c0=np.array([44.6,0.,float(ZC(44.6))]);m=ha.MAILLES.setdefault('grand_terrasse',FO.M())
    for q0,q1,c,k,e in((3.6,4.1,CL2,FO.PIERRE,.05),(3.3,3.42,OR,FO.LUEUR,.05),(1.5,2.1,CL2,FO.PIERRE,.05),(.6,.7,OR,FO.LUEUR,.05)):FO.anneau(m,H_(c0),0,0,q0,q1,e,c,k,30)
    for k in range(22):a=k*math.pi/11;q=2.72;FO.bloc(m,c0+np.array([math.cos(a)*q,.02,math.sin(a)*q]),(np.array([math.cos(a),0,math.sin(a)]),up,np.array([-math.sin(a),0,math.cos(a)])),(.50,.04,.33),[CL,CL2,NUI][k%3],FO.PIERRE,.02)
    for z_ in(-7.6,7.4):
        for x_ in(41.2,48.):
            p=solde((x_,0.,float(ZC(x_))+z_))
            if p is None:continue
            FO.tour(m,H_(p),0,0,[(.34,0),(.34,.2),(.22,.3),(.18,1.25),(.30,1.35),(.30,1.45),(0,1.5)],CL2,FO.PIERRE,10);FO.tour(m,H_(p+up*1.5),0,0,[(.14,0),(.17,.1),(.15,.3),(0,.42)],ha.AMBRE,FO.LUEUR,8)
    p=solde((47.6,0.,float(ZC(47.6))-5.));W_=(X1*.94+Z1*.34,up,Z1*.94-X1*.34)
    for k in range(5):FO.bloc(m,p+up*.75+W_[2]*(k-2)*.30,W_,(1.25,.04,.14),['#7a5236','#a77f55'][k%2],FO.MAT,.01)
    for s in(-1,1):
        FO.anneau(m,(p+up*.55+W_[2]*s*.86,W_[0]*s,up,W_[2]*s),0,0,.44,.56,.10,'#8a6242',FO.MAT,16);FO.tube(m,[p+up*.75+W_[2]*s*.6+W_[0]*1.2,p+up*.95+W_[2]*s*.5+W_[0]*2.5],.05,'#7a5236',FO.MAT,5)
        for k in range(4):a=k*math.pi/4;d_=(W_[0]*math.cos(a)+up*math.sin(a))*.5;FO.tube(m,[p+up*.55+W_[2]*s*.86-d_,p+up*.55+W_[2]*s*.86+d_],.03,'#a77f55',FO.MAT,4,False)
    for k in range(5):q=p+up*.8+W_[0]*r.uniform(-.9,.9)+W_[2]*r.uniform(-.4,.4);FO.tour(m,(q,X1,-Z1,up),0,0,[(.12,0),(.24,.14),(.25,.36),(.14,.56),(.18,.62)],[HEX[k%4],'#a4583c'][k%2],FO.MAT,9)
    # --- des cercles gravés, là où le chemin tourne
    for s,x,y,e in((-1,21.,9.,2.),(-1,-1.,11.5,2.2),(1,-14.,14.,2.8),(-1,-28.,25.5,2.2),(-1,-2.,27.,2.2),(-1,30.,32.,2.4),(1,44.,9.,3.),(-1,44.,9.,2.4)):
        w=next((q for q in np.arange(-6.,6.,.15) if dens(B_(s,x,y,q)[None])[0]>0),None)
        if w is None:continue
        p=B_(s,x,y,w);n_=normale(p[None])[0];u=FO.unit(np.cross(up,n_));Rg=(p+n_*.12,u,np.cross(n_,u),n_);m=M_('gravures')
        for q0,q1,c,k in((.86,1.,CL,FO.PIERRE),(.70,.75,OR,FO.LUEUR),(.38,.56,CL2,FO.PIERRE),(.24,.28,OR,FO.LUEUR)):FO.anneau(m,Rg,0,0,q0*e,q1*e,.16,c,k,26)
        for k in range(8):t=k*math.pi/4;FO.bloc(m,FO.pt(Rg,math.cos(t)*.63*e,math.sin(t)*.63*e,.05),(u*math.cos(t)+Rg[2]*math.sin(t),Rg[2]*math.cos(t)-u*math.sin(t),n_),(.05*e,.03*e,.05),NUI,FO.PIERRE,.01)
    # --- le pont : ce qui en reste, de chaque côté
    m=ha.MAILLES.setdefault('grand_pont',FO.M())
    for s,y in((-1,YL3),(1,YL4)):
        z=ZP+s*6.5
        for q in(-1,1):FO.tour(m,H_((-3.+q*2.4,y+2.8,z)),0,0,[(.62,0),(.62,.18),(.40,.30),(.34,.8),(.0,1.15)],CL2,FO.PIERRE,10);FO.anneau(m,H_((-3.+q*2.4,y+2.55,z)),0,0,.52,.60,.12,OR,FO.LUEUR,12);p=np.array([-3.+q*2.4,y+2.2,z-s*.4]);FO.tube(m,[p,p+np.array([q*.1,-1.6,-s*1.1]),p+np.array([q*.25,-4.2,-s*1.3]),p+np.array([q*.1,-6.4,-s*1.2])],[.06,.06,.05,.02],'#c9b791',FO.MAT,4,False)
        for k in range(5):FO.bloc(m,(-3.+r.uniform(-1.4,1.4),y+.03,z+s*(k-1.)*.72),(X1,up,Z1),(r.uniform(.5,.8),.04,.32),[CL,CL2][k%2],FO.PIERRE,.01)
    # --- le camp du treuil
    m=ha.MAILLES.setdefault('grand_treuil',FO.M());pz=lambda z,y,x=TX:np.array([x,y,z])
    FO.tour(m,(np.array([TX-1.,YL4+1.7,tz-3.2]),up,Z1,X1),0,0,[(0,0),(.62,0),(.62,.12),(.40,.14),(.44,.3),(.44,1.7),(.40,1.86),(.62,1.88),(.62,2.),(0,2.)],ORA,FO.PEINT,14)
    for k in range(9):FO.anneau(m,(np.array([TX-.78+k*.19,YL4+1.7,tz-3.2]),up,Z1,X1),0,0,.42,.50,.17,NO if k%2 else '#4a4038',FO.MAT,12)
    FO.tube(m,[(TX,YL4+2.15,tz-3.2),(TX,YL4+3.55,tz-7.6)],.04,NO,FO.MAT,4,False);FO.tour(m,(np.array([TX-.12,YL4+3.5,tz-7.9]),up,Z1,X1),0,0,[(0,0),(.34,0),(.26,.12),(.34,.24),(0,.24)],AC,FO.NU,12);FO.tube(m,[(TX,YL4+3.5,tz-8.2),(TX+.2,-4.,tz-8.2),(TX-.1,-22.,tz-8.1)],.04,NO,FO.MAT,4,False)
    p=np.array([TX+.15,-1.6,tz-8.2]);FO.tour(m,H_(p-up*1.3),0,0,[(.0,0),(.62,0),(.80,1.2),(.86,1.24),(.78,1.26),(.60,.2)],BL_,FO.PEINT,12)
    for a in range(3):t=a*2.1;FO.tube(m,[p+np.array([math.cos(t)*.8,-.1,math.sin(t)*.8]),p+up*1.6],.025,NO,FO.MAT,3,False)
    Q=B_(1,-22.,YL4,2.6);mi.bache(m,[Q+(-2.4,2.7,-1.6),Q+(2.4,2.5,-1.7),Q+(2.6,3.2,1.8),Q+(-2.6,3.4,1.8)],BL_,r)
    for q in((-2.3,-1.5),(2.3,-1.6)):mi.mat(m,Q+(q[0],0,q[1]),Q+(q[0],2.6,q[1]))
    mi.feu(m,*P_(B_(1,-19.,YL4,2.2)),r);mi.banniere(m,B_(1,-12.,YL4+4.6,2.2)-(0,0,0),(-1.,0,0),2.,3.4,ORA,r);mi.fanions(m,B_(1,-26.,YL4+4.2,-1.),B_(1,-9.,YL4+4.4,-2.),.8,r,11);mi.ampoules(m,(TX+1.3,YL4+3.6,tz-3.),B_(1,-22.,YL4+4.,-.6),.7,r,7)
    for i,(x,m_) in enumerate(((-25.6,3.6),(-13.,3.6),(-9.,3.4),(-6.4,3.2),(-17.4,3.7))):Rm=R_(B_(1,x,YL4,m_),math.pi+r.uniform(-.3,.3));[De.caissettes,De.bidons,De.ferraille,De.caissettes,De.bidons][i](ha.MAILLES.setdefault('detail_treuil',FO.M()),Rm,2.4,r,{})
    # --- la grotte de l'eau : on y laissait une tasse pour chacun de ceux qui partaient
    import recoins;RE=recoins.Recoin(dens);r2=np.random.default_rng(14);m=ha.MAILLES.setdefault('menu_grotte',FO.M());Q=GC;TERRES=['#a4583c','#58a082','#c78a52','#3f4f96','#e6d6b2','#86395f']
    R=RE.paroi(Q,180.,1.2)
    if R is not None:            # la porteuse d'eau, dans sa niche, et les marches couvertes de tasses
        q,u,_,n=R;b=np.array([q[0],Q[1],q[2]]);Rn=(b,u,up,n);arc_=[(math.cos(t)*1.0,2.05+math.sin(t)*1.0) for t in np.linspace(0,math.pi,12)]
        FO.feuille(m,Rn,[(-1.28,.0),(1.28,.0)]+[(x*1.28,2.05+(y-2.05)*1.28) for x,y in arc_],CL2,FO.PIERRE,.22,.02);FO.plat(m,Rn,[(-1.06,.55),(1.06,.55)]+[(x*1.06,2.05+(y-2.05)*1.06) for x,y in arc_],OR,FO.LUEUR,.25);FO.plat(m,Rn,[(-1.0,.60),(1.0,.60)]+arc_,'#2c3560',FO.MAT,.262)
        T=(b+n*.52+up*.62,u,-n,up)
        FO.tour(m,T,0,0,[(.50,0),(.46,.12),(.34,.30),(.26,.80),(.33,1.12),(.30,1.34),(.12,1.44),(.10,1.52),(.21,1.62),(.24,1.80),(.16,1.98),(0,2.02)],CL,FO.PIERRE,14)
        FO.tour(m,(T[0]+up*2.0,u,-n,up),0,0,[(.12,0),(.24,.08),(.30,.26),(.20,.44),(.17,.52),(.24,.60),(.20,.60),(.10,.50)],TERRES[3],FO.MAT,12);FO.anneau(m,(T[0]+up*2.24,u,-n,up),0,0,.29,.33,.05,OR,FO.LUEUR,14)
        for s_ in(-1,1):FO.tube(m,[T[0]+u*s_*.28+up*1.28,T[0]+u*s_*.52+up*1.62+n*.05,T[0]+u*s_*.34+up*2.12],[.09,.075,.06],CL,FO.PIERRE,8);FO.tube(m,[T[0]+u*s_*.05+up*2.2+n*.28,T[0]+u*s_*.12+up*1.5+n*.36,T[0]+u*s_*.16+up*.7+n*.40,T[0]+u*s_*.30-up*.05+n*.55],[.03,.035,.03,.05],'#187a70',FO.LUEUR,5)
        for i in range(3):FO.bloc(m,b+n*(.62+.40*i)+up*(.52-.18*i)*.5+up*.0,(u,up,n),(1.35+.18*i,(.60-.18*i)/2,.22),[CL,CL2,CL][i],FO.PIERRE,.03)
        for i in range(3):
            for k in range(9+i):
                x=(k-(8+i)/2)*(.29+.015*i)+r2.uniform(-.04,.04);t=b+n*(.66+.40*i+r2.uniform(-.06,.06))+u*x+up*((.52-.18*i)*.5+(.60-.18*i)/2+.005)
                if i==0 and abs(x)<.62:continue
                RE.tasse(m,t,r2.uniform(.75,1.15),TERRES[int(r2.integers(6))],'#187a70' if (k*5+i)%4==0 else None)
    for k in range(70):          # il n'y avait plus de place : elles ont gagné le sol, tout autour
        a=r2.uniform(100.,260.)*RAD if k%3 else r2.uniform(60.,320.)*RAD;q=RE.sol(Q+recoins.rond(a,r2.uniform(2.45,3.5)))
        if RE.libre(q+up*.5):RE.tasse(m,q,r2.uniform(.8,1.5),TERRES[int(r2.integers(6))],['#187a70','#26784a'][k%2] if k%6==0 else None)
    for a_e in(62.,300.):        # deux planches de tasses, et les noms gravés au-dessus
        R=RE.paroi(Q,a_e,1.0)
        if R is None:continue
        q,u,_,n=R
        for y in(.0,.50,1.0):
            FO.bloc(m,q+up*y+n*.10,(u,up,n),(1.05,.045,.22),CL2,FO.PIERRE,.02)
            for k in range(7):RE.tasse(m,q+up*(y+.05)+u*((k-3)*.29+r2.uniform(-.04,.04))+n*.18,r2.uniform(.85,1.2),TERRES[(k+int(y*4))%6],'#187a70' if (k+int(y*2))%5==0 else None)
        for k in range(5):FO.anneau(m,(q+up*1.55+n*.03,u,up,n),(k-2)*.40,0,.10,.145,.03,[OR,CL][k%2],[FO.LUEUR,FO.PIERRE][k%2],12);FO.bloc(m,q+up*1.55+u*(k-2)*.40+n*.03,(u,up,n),(.018,.05+.02*(k%3),.02),OR,FO.PIERRE,.005)
    for k,(a_e,h_) in enumerate(((92.,1.9),(120.,2.5),(146.,1.5),(214.,1.5),(238.,2.5),(268.,1.9),(330.,2.4),(40.,2.5))):
        R=RE.paroi(Q,a_e,h_)
        if R is None:continue
        q,u,_,n=R
        if k%4==0:RE.racines(m,q,n,r2,4)
        elif k%4==1:RE.etageres(m,q,n,1.4)
        elif k%4==2:RE.cristaux(m,q-up*.3,n,r2,('#8a6ac8','#5a3fa0','#a88ae0','#4a48b0','#7a5ac0'),['#6a5a68','#584a5c','#7a6470'])
        else:RE.etageres(m,q,n,1.1,'#26784a');RE.touffe(m,q-up*.2+n*.12,.9,r2,n=7)
    for k in range(24):
        a=k*2.4+.4;q=Q+recoins.rond(a,.7+2.9*((k*.618)%1));y=RE.plafond(q)
        if y is None:continue
        if k%3==0:RE.stalactite(m,q,y,r2.uniform(.4,1.1),['#6a5a68','#584a5c'][k%2])
        elif k%3==1:RE.touffe(m,q+up*(y+.05),r2.uniform(.6,1.3),r2,n=6)
        else:RE.racine_plafond(m,q,y,k)
    for k in range(9):
        a=(70.+k*28.)*RAD;q=RE.sol(Q+recoins.rond(a,2.2+.5*(k%2)))
        if RE.libre(q+up*.5):FO.tache(m,H_(q),0,0,[.7,.5,.85][k%3],['#4a3a44','#3f7a5a','#56453f'][k%3],r2,FO.MAT,14,.012+.003*k);RE.champi(m,q,r2) if k%3==1 else None
    FO.tour(m,H_(RE.sol(Q)),0,0,[(1.25,.0),(1.25,.02),(0,.03)],NUI,FO.PIERRE,28)          # la dalle ronde du milieu
    for q0,q1,c,kk in((1.02,1.16,CL2,FO.PIERRE),(.84,.90,OR,FO.LUEUR),(.36,.58,CL,FO.PIERRE)):FO.anneau(m,H_(RE.sol(Q)+up*.03),0,0,q0,q1,.02,c,kk,30)
    # --- la niche aux draps : les fils, le linge, les paniers
    m=ha.MAILLES.setdefault('detail_draps',FO.M());Q=pse;LIN=['#e6d6b2','#c86a5a','#5a78b8','#d8a24a','#7aa890','#e6d6b2'];fils=[]
    for (xa,za),(xb,zb),h_ in(((-4.6,1.6),(3.2,2.3),2.5),((-4.4,.2),(3.0,.8),2.75)):
        A_,B__=Q+np.array([xa,h_,za*1.]),Q+np.array([xb,h_+.05,zb*1.]);L_=FO.pend(A_,B__,.28,16);FO.tube(m,L_,.018,'#c9b791',FO.MAT,3,False)
        for E_ in(A_,B__):e=RE.sol(np.array([E_[0],Q[1],E_[2]]));FO.tube(m,[e,E_+up*.12],[.07,.05],BOIS_[2],FO.MAT,6) if RE.libre(e+up*.5) else None
        for k in range(6):
            i=2+k*2;c0,c1=L_[i],L_[i+1]+(L_[i+1]-L_[i])*.55;u=FO.unit(c1-c0);l=r2.uniform(.75,1.35);w=np.linalg.norm(c1-c0);n=FO.unit(np.cross(u,up));P=[(0,0),(w,0),(w*.98,-l*.6),(w*1.02,-l),(w*.5,-l*1.05),(-.02,-l*.97),(.02,-l*.5)]
            if not RE.libre(c0-up*l):continue
            FO.feuille(m,(c0,u,up,n),P[::-1],LIN[(k+len(fils))%6],FO.MAT,.03)
            FO.feuille(m,(c0-n*.012+u*w,-u,up,-n),[(w-x,y) for x,y in P],LIN[(k+len(fils))%6],FO.MAT,.03)
            if k%2:FO.plaque(m,(c0,u,up,n),w/2,-l*.84,w*.9,.07,LIN[(k+3)%6],FO.MAT,.01,.02)
        fils.append(1)
    for k,(x,z) in enumerate(((-3.6,2.7),(-1.6,2.8),(.6,2.9),(3.4,2.6),(2.6,1.8))):
        q=RE.sol(Q+np.array([x,0,z]))
        if not RE.libre(q+up*.5):continue
        e=[1.3,1.,1.2,1.4,.9][k];RE.panier(m,q,e)
        for j in range(3):FO.tour(m,H_(q+up*(.30+.07*j)*e+recoins.rond(j*2.1,.08*e)),0,0,[(0,0),(.17*e,.03),(.18*e,.08),(0,.13)],LIN[(j+k)%6],FO.MAT,9)
    for k,a_e in enumerate((60.,80.,100.,120.)):
        R=RE.paroi(Q,a_e,1.5,.8,6.)
        if R is None:continue
        q,u,_,n=R
        if k%2:
            for y in(.0,.6):
                FO.bloc(m,q+up*(y-.3)+n*.12,(u,up,n),(.8,.035,.24),BOIS_[1],FO.MAT,.012)
                for j in range(3):[FO.bloc(m,q+up*(y-.3+.06+.075*i)+u*(j-1)*.5+n*.14,(u,up,n),(.19-.01*i,.034,.15),LIN[(i+j+k)%6],FO.MAT,.012) for i in range(2+(j+k)%3)]
        else:RE.racines(m,q,n,r2,4);RE.touffe(m,q+up*.4+n*.15,.9,r2,n=7)
    for k in range(9):
        q=Q+np.array([-4.+k*.95,0,1.2+.9*(k%3)]);y=RE.plafond(q)
        if y is not None:(RE.touffe(m,q+up*(y+.05),r2.uniform(.5,1.1),r2,n=6) if k%2 else RE.racine_plafond(m,q,y,k))
    # --- les galeries : par ici la cité s'est vidée, et tout le monde n'a pas tout emporté
    pot=lambda m,t,r:RE.pot(m,t,r,.8);r5=np.random.default_rng(51);RO=['#6a5a68','#584a5c','#7a6470'];cail=RE.cailloux(RO);TE=[HEX[0],HEX[1],HEX[2],HEX[3],'#c78a52']
    pan=lambda m,p,r:(RE.panier(m,p,1.1),[RE.coussin(m,p+up*.30+recoins.rond(j*2.1,.10),.42,TE[(j+int(p[0]))%5]) for j in range(3)]);bal=lambda m,p,r:[FO.tour(m,H_(p+up*.18*j),0,0,[(0,0),(.26,.02),(.30,.10),(.24,.18),(0,.19)],TE[(j+int(abs(p[2])))%5],FO.MAT,10) for j in range(2)]
    noms=RE.m_gravure(OR,CL2,1.7);cha=RE.m_champi('#187a70',1.3);chb=RE.m_champi('#26784a',1.7);cri=RE.m_cristaux(('#8a6ac8','#5a3fa0','#a88ae0','#4a48b0','#7a5ac0'),RO,.3)
    m=ha.MAILLES.setdefault('detail_gal_arrivee',FO.M());RE.galerie(m,ARR[:-1],r5,[noms,cha,RE.tenture(HEX[1],HEX[3],OR,.5,1.5,2.4),noms,chb,RE.m_racines],[RE.p_racine,RE.p_touffe,RE.p_pierre()],[pan,cail,pot,bal,RE.champi,pan,cail],1.8,.8)
    m=ha.MAILLES.setdefault('detail_gal_treuil',FO.M());RE.galerie(m,MONT1[1:-1],r5,[RE.m_racines,RE.m_fleche(),cha,None,cri,chb],[RE.p_racine,RE.p_touffe,RE.p_pierre()],[cail,None,RE.champi,lambda m,p,r:RE.caisse(m,p,.5,.9),cail,None],2.0,1.)
    m=ha.MAILLES.setdefault('detail_gal_haut',FO.M());RE.galerie(m,MONT2[1:-1],r5,[cri,RE.m_racines,cha,noms,None,chb],[RE.p_pierre(),RE.p_touffe,RE.p_racine],[RE.champi,cail,None,cail,pot,RE.champi],2.0,1.)
    m=ha.MAILLES.setdefault('detail_gal_nids',FO.M());RE.galerie(m,NID2,r5,[RE.m_racines,lambda m,R,r:RE.cerf_volant(m,R,1.7,.7,HEX[0],HEX[3],OR),noms,chb],[RE.p_touffe,RE.p_racine],[lambda m,p,r:(RE.nid(m,p,.42,r),RE.oeuf(m,p+up*.06,.6,'#b8d8d0')),lambda m,p,r:[RE.plume(m,p+recoins.rond(k*2.1,.18)+up*.02,k*2.,.36,['#22303f','#c98a68','#e6d6b2'][k]) for k in range(3)],cail],1.9,2.2)
    m=ha.MAILLES.setdefault('detail_gal_trone',FO.M());RE.galerie(m,TRO,r5,[noms,noms,RE.tenture(HEX[0],HEX[3],OR,.55,1.7,2.6),RE.tenture(HEX[0],HEX[3],OR,.55,1.7,2.6)],[RE.p_touffe,RE.p_pierre()],[lambda m,p,r:[RE.bougie(m,p+recoins.rond(k*1.3,.10+.07*(k%2)),1.1) for k in range(5)],lambda m,p,r:[RE.tasse(m,p+recoins.rond(k*2.1,.16),1.2,TE[k]) for k in range(3)],pot],2.0,2.4)
    # les lampes oumées
    for x,y_,z,f,q,v in LAMPES[3:]:
        m=M_('lampes');Rr=mi.SOL(x,y_-.16,z);FO.tour(m,Rr,0,0,[(.10,0),(.15,.06),(.15,.24),(.10,.30)],ha.AMBRE,FO.LUEUR,8);FO.tour(m,Rr,0,0,[(.0,.44),(.20,.30),(.17,.28)],CL2,FO.PIERRE,9);FO.tour(m,Rr,0,0,[(.17,.02),(.14,-.05),(.0,-.10)],CL2,FO.PIERRE,9)
        h=next((h_ for h_ in np.arange(.3,6.,.1) if dens(np.array([[x,y_+h_,z]]))[0]>0),1.5);FO.tube(m,[(x,y_+.28,z),(x,y_+h,z)],.016,'#c9b791',FO.MAT,3,False)
    v,f,_,_=marching_cubes(D[::2,::2,::2],2.2,spacing=(PAS*2,)*3);v=v+LO;u_,inv=np.unique(f,return_inverse=True);v=v[u_];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-6000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
ha.habiller('vide',terre,{'GV8':dict(genre='pirate',propre=.6,dens=.6),'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ la scène
libres=[(PI[0][0],PI[0][1],3.6),(PI[1][0],PI[1][1],3.6),(10.5,zp,5.6),(-3.,ZP-3.5,3.6),(-3.,ZP,3.6),(-3.,ZP+3.5,3.6),(MX,MZ,5.),(9.4,bz(-1,9.4,20.,-3.4),3.4),(19.8,bz(-1,19.8,22.,-3.4),3.4),(XA+1.8,ZA+.6,3.4),(XA-2.2,ZA-.6,3.4),(XK,ZA,6.),(TX,tz-8.2,2.)]
v3s=lambda L:', '.join('%.2f'%v for v in L)
def debris_(n,mil,demi,nb,pcs):S_PLUS.append(f'[node name="{n}" type="Node3D" parent="."]\nscript = ExtResource("debris")\npieces = PackedStringArray({", ".join(chr(34)+p+chr(34) for p in pcs)})\nnombre = {nb}\nmilieu = Vector3({v3s(mil)})\ndemi = Vector3({v3s(demi)})\nlibres = PackedVector3Array({v3s([v for q in libres for v in q])})\n')
S_PLUS=[]
debris_('DebrisOuest',(XA,16.,ZA),(10.,34.,10.),44,['rocher_a','rocher_b','poutre','jarre'])
debris_('DebrisMilieu',(-10.,16.,float(ZC(-10))),(22.,34.,6.),72,['rocher_a','rocher_b','poutre','porte','jarre','banc','dome','rocher_b'])
debris_('DebrisEst',(26.,16.,float(ZC(26))),(15.,34.,6.),50,['rocher_b','rocher_a','porte','poutre','jarre'])
for i,(y,f,s_,c,k) in enumerate(((-7.,.5,.5,(.42,.55,.66),(.20,.30,.44)),(-11.,.75,.40,(.24,.34,.48),(.10,.16,.28)),(-15.,1.,.10,(.09,.14,.25),(.05,.08,.17)),(-18.,1.,.0,(.045,.075,.16),(.04,.065,.14)))):
    S_PLUS.append(f'[node name="Brume{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr(-6,y,0)}\nscript = ExtResource("brume")\nrayon = 84.0\nforce = {f}\nseuil = {s_}\nclair = Vector3{c}\ncreux = Vector3{k}\n')
for i,(x,y_,z,f,q,v) in enumerate(LAMPES):
    if v:S_PLUS.append(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(x,y_,z)}\nlight_color = Color(1, 0.8, 0.5, 1)\nlight_energy = {1.1*f:.2f}\nomni_range = {q*1.5:.1f}\nomni_attenuation = 1.4\n')
for i,(p,q,fo) in enumerate(((B_(-1,30.,6.,-5.),3.2,.06),((-20.,2.,float(ZC(-20))),3.6,.06),(cir(300.,6.,0.),3.8,.06),((6.,0.,float(ZC(6))),2.8,.05))):
    p0=np.array(p,float);L=(56-p0[1])/SOLEIL[1];S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p0+SOLEIL*L/2)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.93, 0.78, 1)\n')
EXT_PLUS=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in(('chute','bloc_chute'),('cascade','cascade_vive'),('porteuse','pierre_anneau'),('maison','maison_chute'),('debris','debris'),('brume','brume'),('anneau','anneau')))
RACINE='\nvent = -15.0\nmines_attente = 90.0'
v3_=lambda n,c:f'shader_parameter/{n} = Vector3({c[0]}, {c[1]}, {c[2]})\n'
PALETTE=''.join(v3_(n,c) for n,c in dict(strate_a=(.66,.47,.40),strate_b=(.50,.36,.38),strate_c=(.36,.30,.40),strate_d=(.80,.66,.52),terre_a=(.46,.38,.34),terre_b=(.58,.48,.40),neuf_a=(.86,.76,.62),neuf_b=(.74,.62,.50),mousse_a=(.13,.34,.27),mousse_b=(.24,.48,.32),ombre_froide=(.09,.14,.29),ombre_chaude=(.42,.30,.26)).items())
REMPLACE=[('shader_parameter/eau = -100.0\n','shader_parameter/eau = -100.0\n'+PALETTE),('path="res://scripts/canyon.gd"','path="res://scripts/grand_vide.gd"'),('shader = ExtResource("sciel")\n','shader = ExtResource("sciel")\nshader_parameter/ETOILE = Vector3(%.4f, %.4f, %.4f)\n'%tuple(SOLEIL)),
 ('fog_light_color = Color(0.66, 0.76, 0.8, 1)','fog_light_color = Color(0.42, 0.52, 0.64, 1)'),('fog_density = 0.0032','fog_density = 0.0062'),('ambient_light_color = Color(0.56, 0.64, 0.86, 1)','ambient_light_color = Color(0.46, 0.56, 0.86, 1)')]
NOM='GrandVide'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot sait faire sans l'Ancre
X_=lambda p,s='s':[float(v) for v in p]+([s] if s else [])
ROUTES={'arrivee':[list(DEPART),[X_((51.4,0,4.6)),X_((44.,0,float(ZC(44))))]],
 'montee_cirque':[P_(bord_pt(1,-20.,YL4+.1)),[X_(B_(1,-26.5,YL4,.6)),X_(MONT1[1]),X_(MONT1[2]),X_(MONT1[3]),X_(cb(286.,YL5,-1.4)),X_(cb(250.,YL5,-2.)),X_(cb(208.,YL5,-2.2))]],
 'grotte':[P_(cb(210.,YL5+.1,-2.)),[X_(cb(203.,YL5,-1.)),X_(cb(192.,YL5,-.7)),X_(cb(185.,YL5,2.)),X_(GC)]],
 'cirque_haut':[P_(cb(140.,YL6+.1,-1.8)),[X_(cb(100.,YL6,-1.8)),X_(cb(81.,YL6,-1.2))]+[X_(q) for q in MONT2[1:]]+[X_(bord_pt(-1,-26.,YL8))]],
 'vers_nids':[P_(bord_pt(-1,28.,YL10+.1)),[X_(bord_pt(-1,33.,YL10,-1.)),X_(B_(-1,33.,YL10,7.4))]],
 'porte_trone':[P_(cb(285.,YT3+.1,-1.8)),[X_(cb(258.,YT3,-1.8)),X_(cb(AT3,YT3,8.))]],
 'cache_draps':[P_(bord_pt(-1,27.4,YL10+.1,-2.)),[[float(v) for v in pse]+['h']+[float(v) for v in R_C]]],
 'etage1':[P_(cb(282.,YT1+.1,-1.8)),[X_(cb(230.,YT1,-1.8))]],'etage2':[P_(cb(75.,YT2+.1,-1.8)),[X_(cb(140.,YT2,-1.8))]]}
ROUTES={k:[v[0][:3],v[1]] for k,v in ROUTES.items()}
json.dump(ROUTES,open('/tmp/vide_routes.json','w'))
json.dump(dict(PI=PI,pan=[10.5,zp],ZP=ZP,PT=PT,MX=MX,MZ=MZ,XK=XK,ZA=ZA,XA=XA,C=[9.4,bz(-1,9.4,20.,-3.4)],D=[19.8,bz(-1,19.8,22.,-3.4)],Y=dict(L2=YL2,L3=YL3,L4=YL4,L5=YL5,L6=YL6,L8=YL8,L9=YL9,L10=YL10,T1=YT1,T2=YT2,T3=YT3),bouts=[P_(cir(201.,14.2,YL5)),P_(cir(159.,14.2,YL6))]),open('/tmp/vide_reperes.json','w'))
