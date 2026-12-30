# suite de terrasses.py : ce qui est construit (blocs habillés par outils/habillage.py), puis la scène
import re,blocs as BL,habillage as ha,mises_en_scene as mi,formes as FO
O=BL.O;B=BL.B;tr=BL.tr;PALE,DORE,SOMBRE,COQUE,ROUILLE,FERME=BL.PALE,BL.DORE,BL.SOMBRE,BL.COQUE,BL.ROUILLE,BL.FERME
BL.sol=sol_;rr=np.random.default_rng(12)
def terre(x,z):return H_T*etage(x,z) if etage(x,z) else float(sol_(np.array(float(x)),np.array(float(z))))
def noeud(g,n,x,y,z,script,plus):O.append(f'[node name="{n}" type="Node3D" parent="{g}"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("{script}")\n{plus}\n')
def le_long(pts,pas):
    pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for d in np.arange(0,L[-1],pas):
        i=min(np.searchsorted(L,d,'right')-1,len(pts)-2);t=(d-L[i])/(L[i+1]-L[i]);p=pts[i]*(1-t)+pts[i+1]*t;u=pts[i+1]-pts[i];yield p[0],p[1],math.atan2(-u[1],u[0])
DEPART=(15.4,EAU+.45,ZE)
# --- la porte de l'est : on vient du Défilé, par la rivière
g=BL.groupe('TE1_PorteDuDefile')
for s in(-1,1):B(g,'Jambage',(21.2,23.4),(-5,7.2),(min(ZE+s*2.6,ZE+s*7.),max(ZE+s*2.6,ZE+s*7.)),PALE)
B(g,'Linteau',(21.2,23.4),(5.2,8.6),(ZE-7.,ZE+7.),PALE)
noeud(g,'VersLeDefile',25.6,.5,ZE,'passage','taille = Vector3(2.4, 9, 5.2)\nvers = "chutes"\ncode = "ch1"\nentree = "terrasses"')
O.append(f'[node name="Arrivee_defile" type="Marker3D" parent="."]\ntransform = {tr(*DEPART)}\nmetadata/lacet = 1.5708\n')
for k,(x,z,a) in enumerate(le_long([(19.4,ZE),(12.,float(ZC(12.))),(6.,float(ZC(6.))+1.),(2.,float(ZC(2.))+4.6)],3.1)):B(g,'Pas',(x-.75,x+.75),(EAU-1.2,EAU+.28),(z-.65,z+.65),PALE,a+rr.uniform(-.3,.3))
# --- la promenade : le filet d'or qui mène aux gradins, deux gardiens de pierre, des bancs
g=BL.groupe('TE3_Promenade')
for k,(x,z,a) in enumerate(le_long([(-.5,float(ZC(0.))+7.5),(-10.,5.),(-19.,8.6),(-23.4,10.2)],2.2)):
    B(g,'Voyant',(x-1.16,x+1.16),(-.2,.04),(z-.045,z+.045),DORE,a)
    if k%5==2:B(g,'Voyant',(x-.2,x+.2),(-.2,.045),(z-.2,z+.2),DORE,.785)
CUVES=[(-58.,3.,1.7,'#3c4a8c'),(-62.4,6.4,1.4,'#3f8f88'),(-66.6,2.6,1.6,'#d9cfb4'),(-70.8,6.8,1.3,'#5a4470'),(-75.,3.4,1.7,'#3f8f88'),(-79.4,7.,1.4,'#3c4a8c'),(-84.,3.,1.5,'#d9cfb4')]
# l'ancienne allée : des dalles claires dans la terre, entre les deux rangs de séchoirs. Il en manque, et elle contourne les cuves
for k,(x,z,a_) in enumerate(le_long([(-30.,6.)]+[(x,6.+1.1*math.sin(x/9.)) for x in np.arange(-36.,-137.,-6.)],2.7)):
    if rr.random()<.2 or any(math.hypot(x-cx,z-cz)<q+1.6 for cx,cz,q,_ in CUVES):continue
    x+=rr.uniform(-.3,.3);z+=rr.uniform(-.3,.3);B(g,'Dalle',(x-1.05,x+1.05),(-.3,.07),(z-.75,z+.75),PALE,a_+rr.uniform(-.15,.15))
    if k%3==0:B(g,'LisereDore',(x-.8,x+.8),(.07,.11),(z-.07,z+.07),DORE,a_)
for x,z in((-21.,6.6),(-27.6,6.6)):B(g,'Statue',(x-.8,x+.8),(0,3.3),(z-.8,z+.8),PALE)
for x,z,h in((-6.,9.6,4.6),(-58.,-1.,2.2),(-96.,1.5,5.2),(-126.,9.,3.4)):B(g,'Colonne',(x-.45,x+.45),(-.4,h),(z-.45,z+.45),PALE)
for x in(-44.,-88.,-116.):B(g,'Banc',(x-1.3,x+1.3),(0,.46),(10.4,11.1),PALE)
for z0,z1 in((float(ZC(GOUFFRE))+6.,2.2),(7.8,11.)):B(g,'Muret',(GOUFFRE+1.2,GOUFFRE+1.8),(-.3,.9),(z0,z1),PALE)     # le parapet s'ouvre devant l'escalier des Bassins
BL.panneau(g,-64,.6,5.,'Les cuves des teinturiers. La couleur a séché au fond.',5);BL.panneau(g,GOUFFRE+5,.6,4.,'La rivière tombait ici vers les Bassins du bas. Elle s\'est arrêtée en route.',6)
# --- le pont
g=BL.groupe('TE5_Pont');zc=float(ZC(-50.));B(g,'Tablier',(-51.6,-48.4),(-.1,.5),(zc-7.6,zc+7.6),PALE)
for x in(-51.6,-48.7):B(g,'Parapet',(x,x+.3),(.5,1.15),(zc-7.2,zc+7.2),PALE)
# --- les gradins : un escalier d'un gradin au suivant, tantôt à l'est, tantôt à l'ouest, et des murets au bord
g=BL.groupe('TE2_Gradins')
for k,xe,s in ESCALIERS:
    z0=Z_T+L_T*k
    for i in range(9):x0=xe+s*i;B(g,'Marche',(min(x0,x0+s),max(x0,x0+s)),(H_T*k-.6,H_T*k+.5*(i+1)),(z0-2.4,z0+.8),PALE)
    B(g,'LisereDore',(min(xe,xe+s),max(xe,xe+s)),(H_T*k+.5,H_T*k+.54),(z0-2.4,z0-2.25),DORE)
for k in range(1,N_T+1):
    ze=Z_T+L_T*(k-1)+.6;xe,s=next((a,b) for kk,a,b in ESCALIERS if kk==k-1)
    for xa in np.arange(-122.,-18.,8.):
        if rr.random()<.26 or min(xe,xe+9*s)-1.5<xa+8 and xa<max(xe,xe+9*s)+1.5 or any(xa-1.4<q<xa+9.4 for q in RIGOLES):continue
        B(g,'Muret',(xa+.2,xa+7.8),(H_T*k-.3,H_T*k+.55),(ze+.35,ze+1.),PALE)
for x in RIGOLES:                                                       # les rigoles : deux bordures de pierre, l'eau figée entre elles
    for k in range(1,N_T+1):
        for s in(-1,1):B(g,'Bordure',(min(x+s*.3,x+s*.5),max(x+s*.3,x+s*.5)),(H_T*k-.3,H_T*k+.14),(Z_T+L_T*(k-1)+.5,Z_T+L_T*k-.5),PALE)
# --- la porte du Grand Vide, en haut des gradins ; l'escalier des Bassins, au bord du gouffre ; la porte blindée du chantier
g=BL.groupe('TE4_PorteDuGrandVide');x=-116.;zp=Z_T+L_T*N_T;yp=H_T*N_T
for s in(-1,1):B(g,'Jambage',(min(x+s*1.9,x+s*2.7),max(x+s*1.9,x+s*2.7)),(yp-.3,yp+5.2),(zp-.8,zp+1.4),PALE)
B(g,'Linteau',(x-2.7,x+2.7),(yp+4.6,yp+6.),(zp-.8,zp+1.4),PALE);B(g,'PorteDuGrandVide',(x-1.9,x+1.9),(yp-.3,yp+4.6),(zp-.2,zp+.5),FERME)
BL.panneau(g,x,yp+.6,zp-4.,'La porte du Grand Vide. Cette zone reste à construire.',5)
g=BL.groupe('TE7_EscalierDesBassins');xb=GOUFFRE+3.2
for z in(2.6,7.4):B(g,'Colonne',(xb-.4,xb+.4),(-.4,3.6),(z-.4,z+.4),PALE)
B(g,'Linteau',(xb-.5,xb+.5),(3.6,4.4),(2.,8.),PALE)
for i in range(4):B(g,'Marche',(xb-1.-i,xb-i),(-3.,-.5*i),(3.,7.),PALE)
for z in(2.6,7.4):B(g,'Rampe',(xb-4.,xb-.4),(-3.,.9-.0),(z-.3,z+.3),PALE)
noeud(g,'VersLesBassins',xb-3.2,-.2,5.,'passage','taille = Vector3(1.6, 4.4, 3.6)\nvers = "bassins"\ncode = "ba1"\nentree = "terrasses"')
O.append(f'[node name="Arrivee_bassins" type="Marker3D" parent="."]\ntransform = {tr(xb+2.4,.1,5.)}\nmetadata/lacet = -1.5708\n')
BL.panneau(g,xb+3.5,.6,5.,'L\'escalier des Bassins du bas. Il descend au fond du gouffre.',5)
g=BL.groupe('TE8_PorteDuChantier');xc=-124.;zw=paroi(xc,1.6,-1);yc=terre(xc,zw+3.)
B(g,'Cadre',(xc-3.,xc+3.),(yc-.4,yc+5.4),(zw-1.,zw+.9),COQUE);B(g,'PorteDuChantier',(xc-2.,xc+2.),(yc-.2,yc+4.2),(zw+.9,zw+1.25),FERME)
BL.panneau(g,xc,yc+.8,zw+5.,'Une porte blindée de la Main Noire. Derrière, le chantier du Boutefeu. Cette zone reste à construire.',6)
# --- les maisons du nord : l'escalier de la berge à la corniche, celui de la corniche du haut, les seuils, un lit par maison
g=BL.groupe('TE6_Maisons')
for vol,bas in((VOLEE_BAS,None),(VOLEE_HAUT,YB-.3)):
    for x0,x1,y,z0,z1 in vol:B(g,'Marche',(min(x0,x1),max(x0,x1)),(y-1.6 if bas is None else bas,y),(z0,z1),PALE)
for k,(x,yl,zm) in enumerate(MAISONS):
    for s in(-1,1):B(g,'Jambage',(min(x+s*1.,x+s*1.5),max(x+s*1.,x+s*1.5)),(yl-.2,yl+2.5),(zm-.5,zm+.35),PALE)
    B(g,'Linteau',(x-1.5,x+1.5),(yl+2.5,yl+3.),(zm-.5,zm+.35),PALE);B(g,'Lit',(x+(.7 if k%2 else -1.7),x+(1.7 if k%2 else -.7)),(yl,yl+.45),(zm-6.,zm-4.1),SOMBRE)
BL.panneau(g,-67.,YB+.6,MAISONS[2][2]+1.6,'Les maisons sont vides, mais rien n\'est rangé. Ils comptaient revenir.',4)
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n');mh=MAISONS[-1]
BL.salle('te1b','La maison du haut',(mh[0]-3.3,mh[0]+3.3),(YH-.5,YH+4.),(mh[2]-8.,mh[2]+.5),(mh[0],YH+.1,mh[2]-3.),0.,-30.,secret=True)
BL.salle('te1c','Derrière la rigole',(CACHE[0]-2.8,CACHE[0]+2.8),(CACHE[1]-.5,CACHE[1]+3.6),(Z_T+2*L_T+.9,CACHE[2]+3.2),(CACHE[0],CACHE[1]+.1,CACHE[2]),0.,-30.,secret=True)
BL.salle('te2','Le bord du gouffre',(-176,-112),(-40,8.),(-30,12.4),(-124.,.1,6.),1.57,-7.,'La rivière s\'arrête au bord')     # qui tombe dans le gouffre reprend ici, pas à la porte de l\'est
BL.salle('te1','Les Terrasses',(-176,34),(-40,72),(-64,84),DEPART,1.57,-9.,'Monte les gradins')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
BL.objet('ReserveMaison',mh[0]+.2,YH+.1,mh[2]-5.2,0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
BL.objet('EclatRigole',CACHE[0],CACHE[1]+.1,CACHE[2]+1.2,6,'Éclat de mémoire oumé.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# --- habillage
def extra(ch):
    r=np.random.default_rng(4);m=ha.MAILLES.setdefault('grand_cuves',FO.M())
    # les cuves des teinturiers : un anneau de pierre, et au fond la couleur séchée
    for x,z,q,c in CUVES:
        Rr=mi.SOL(x,0.,z);FO.tour(m,Rr,0,0,[(q,0),(q,.5),(q-.2,.58),(q-.3,.3)],'#cfc5b2',FO.PIERRE,16);FO.disque(m,Rr,0,0,q-.3,c,FO.MAT,16,.22);FO.anneau(m,Rr,0,0,q-.34,q-.3,.05,'#e0a83c',FO.PIERRE,16,.3)
    import details as De
    R_=lambda x,y_,z,a=0.:(np.array([x,y_,z],float),np.array([math.cos(a),0,-math.sin(a)]),np.array([0,1.,0]),np.array([math.sin(a),0,math.cos(a)]))
    for x,yl,zm in MAISONS:De.amphores(m,R_(x+(-1.4 if r.random()<.5 else 1.1),yl,zm-2.2,r.uniform(0,6)),None,r,{})
    for k in range(1,N_T+1):
        for x in r.uniform(-120,-20,3):De.amphores(m,R_(x,H_T*k+.02,Z_T+L_T*k-.9,math.pi),None,r,{})
    De.amphores(m,R_(CACHE[0]-1.2,CACHE[1],CACHE[2]+.6,1.),None,r,{});De.amphores(m,R_(-60.,.02,9.4,2.),None,r,{});De.amphores(m,R_(-73.,.02,9.8,4.),None,r,{})
    # sur la paroi du nord, à l'ombre, de grands cercles oumés gravés : leur filet d'or luit encore
    mc=ha.MAILLES.setdefault('grand_cercles',FO.M())
    for x,yb,q in((-45.,10.6,1.3),(-63.,17.6,1.7),(-77.,9.8,1.1),(-95.,18.4,1.5),(-112.,8.,1.6),(-24.,9.,1.4),(-130.,15.,1.2)):
        zp=paroi(x,yb,-1);zh=paroi(x,yb+q*.8,-1);zb=paroi(x,yb-q*.8,-1);n=FO.unit((0,-(zh-zb),q*1.6));u=np.array([1.,0,0]);v=np.cross(n,u);Rr=(np.array([x,yb,zp])+n*.38,u,v,n)
        FO.anneau(mc,Rr,0,0,q*.86,q,.10,'#cfc5b2',FO.PIERRE,22);FO.anneau(mc,Rr,0,0,q*.80,q*.84,.12,'#e0a83c',FO.LUEUR,22);FO.anneau(mc,Rr,0,0,q*.30,q*.42,.10,'#cfc5b2',FO.PIERRE,14);FO.disque(mc,Rr,0,0,q*.12,'#e0a83c',FO.LUEUR,10,.1)
        for a in np.arange(0,6.2,6.283/6):FO.bloc(mc,FO.pt(Rr,math.cos(a)*q*.62,math.sin(a)*q*.62,.05),(u,v,n),(q*.05,q*.05,.05),'#cfc5b2',FO.PIERRE,.02)
    mi.banniere(m,(-124.,terre(-124.,ZN(-124.)+4.)+7.4,paroi(-124.,6.,-1)+.9),(1.,0,0),1.7,2.4,ha.BLEUN,r)
    # l'ombre du canyon : une peau simplifiée, rentrée dans la roche, qui ne sert qu'à porter ombre sur ce qui bouge.
    # Ici on part du volume entier : une peau plus grossière coupait les angles des gradins et les mettait à l'ombre
    v,f,_,_=marching_cubes(D,2.2,spacing=(PAS,)*3);v=v+LO;loin=(lit(mur0,v)>14)&(v[:,1]>30);f=f[~loin[f].all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
    v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_reduction=max(0.,1-6000/len(f)));v=v.astype(float);ha.MAILLES['ombre_canyon']=mo=FO.M();mo.add(v,normale(v),'#000000',FO.MAT,f)
STY={'TE2':dict(genre='oume',propre=1,dens=.25),'TE8':dict(genre='camp',dens=1.2),'':dict(genre='oume',propre=1,dens=.8)}
ha.habiller('terrasses',terre,STY,extra)
# ------------------------------------------------------------------ la scène
S_PLUS=[f'[node name="Voliers" type="Node3D" parent="."]\ntransform = {tr(-70,36,16)}\nscript = ExtResource("voliers")\n',
 f'[node name="Eau" type="MeshInstance3D" parent="."]\ntransform = {tr((GOUFFRE+31)/2,EAU,-14)}\nscript = ExtResource("eau")\ntaille = Vector2({31-GOUFFRE}, 62)\nfond = Vector3(0.03, 0.36, 0.44)\nreflet = Vector3(0.30, 0.78, 0.76)\ndessin = true\n']
for i,(x,z,q,fo) in enumerate(((-40,20,4.6,.07),(-64,36,5.5,.065),(-88,26,4.,.07),(-108,44,5.,.06),(-26,40,3.6,.065),(-76,50,3.,.06),(-12,6,3.4,.06))):
    L=(64-terre(x,z))/SOLEIL[1];p=np.array([x,terre(x,z),z])+SOLEIL*L/2
    S_PLUS.append(f'[node name="Rai{i+1}" type="MeshInstance3D" parent="."]\ntransform = {tr3(base(SOLEIL),p)}\nscript = ExtResource("rai")\nrayon = {q}\nhauteur = {L:.1f}\nforce = {fo}\nteinte = Color(1, 0.9, 0.66, 1)\n')
NOM='Terrasses'
exec(open('outils/canyon_scene.py').read())
# --- les parcours que le robot doit savoir faire (outils d'essai)
E_=lambda k:next((a,b) for kk,a,b in ESCALIERS if kk==k)
route=[[6.,0,float(ZC(6.))+1.],[-.5,0,float(ZC(0.))+7.5],[-19.,0,8.6]]
for k in range(N_T):
    xe,s=E_(k);z0=Z_T+L_T*k-1.;route+=[[xe-s*3.5,H_T*k,z0-(3.5 if k else 1.)],[xe-s*1.4,H_T*k,z0],[xe+s*8.5,H_T*(k+1),z0,'s'],[xe+s*8.5,H_T*(k+1),z0+3.6,'s']]
route+=[[-116.,H_T*N_T,Z_T+L_T*N_T-3.,'s']]
vb=VOLEE_BAS;vh=VOLEE_HAUT;C_=lambda x,y:fond(x,y)+2.4;M_=lambda v,i:(v[i][3]+v[i][4])/2
json.dump({'gradins':[[DEPART[0],DEPART[1],DEPART[2]],route],
 'pont':[[-50.,.6,6.],[[-50.,.5,float(ZC(-50.))],[-50.,0,float(ZC(-50.))-10.]]],
 'maisons':[[vb[-1][1]+6.,0,M_(vb,-1)+3.],[[vb[-1][1]+1.5,0,M_(vb,-1)],[-26.5,YB,M_(vb,0),'s'],[-30.,YB,C_(-30.,YB),'s'],[-34.6,YB,M_(vh,-1),'s'],[-49.5,YH,M_(vh,0),'s'],[-53.,YH,C_(-53.,YH),'s'],[-62.,YH,C_(-62.,YH),'s'],[-70.,YH,C_(-70.,YH),'s'],[-77.8,YH,C_(-77.8,YH),'s'],[-85.2,YH,C_(-85.2,YH),'s'],[mh[0],YH,mh[2]+1.4,'s'],[mh[0],YH,mh[2]-3.,'s']]],
 'lits':[[-55.,YB+.2,MAISONS[1][2]+2.],[[-55.,YB,MAISONS[1][2]-3.,'s'],[-55.,YB,MAISONS[1][2]+2.,'s'],[-67.,YB,C_(-67.,YB),'s'],[-67.,YB,MAISONS[2][2]-3.,'s']]],
 'cache':[[CACHE[0]-6.,2*H_T+.1,Z_T+L_T+4.],[[CACHE[0]-1.6,2*H_T,Z_T+2*L_T-.6],[CACHE[0]-.9,2*H_T,CACHE[2]-.4],[CACHE[0],2*H_T,CACHE[2]+.8]]]},open('/tmp/terrasses_routes.json','w'))
print('reperes ZE %.1f maisons %s'%(ZE,[(a,b,round(c,1)) for a,b,c in MAISONS]))
