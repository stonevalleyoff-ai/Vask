# suite de cadran.py : la lumière, la ville autour, ce qui se joue, la scène.
S.mobilier(29,.58);S.eclairer(6)
for x,z in((-5.6,ZN-9),(5.6,ZN-9),(-24.5,-9.),(24.5,-9.),(-26.,18.),(26.,18.),(-10.,33.),(10.,33.),(ARC[0]-6.,ARC[1]+24),(ARC[0]+6.,ARC[1]+24)):y=sol1(x,z);S.lanternes.append((V(x,y+3.5,z),None,y,None))
S.poser_lanternes()
for k,b in DED.items():i,t=b['trou'];q=b['P'][i]+b['ar'][1][i]*t+b['ar'][3][i]*.8;C.lampe(q[0],b['sol']+1.6,q[1],.9,8.)
for k in range(12):p=BORNES[k];d=FO.unit(V(p[0]-cD[0],0,p[2]-cD[2]));p=V(*p)+d*.92+V(-d[2],0,d[0])*1.02;C.lampe(p[0],p[1]+1.1,p[2],.75 if k%3 else 1.2,9.,True);FO.tour(m:=T('grand_cadran'),H(V(*p)),0,0,[(.10,0),(.13,.10),(.05,.2),(.05,.45)],'#9a9cb0',PIERRE,8);FO.tour(m,H(V(*p)+UP*.45),0,0,[(0,0),(.16,.06),(.20,.2),(.14,.34),(0,.40)],'#ffd27a',LUEUR,10)
C.finir(f'scenes/region/{ZONE}');print('lumière',round(time.time()-t0,1));DEH=S.autour(region=region)
def grande_baie(o,but,nom):
    """une porte ronde dans le mur du quartier ; rend sa place et son lacet"""
    pc,dc,nc,lc=o;lK=math.atan2(nc[0],nc[1]);lK=lK if np.dot(nc,np.array(but)-pc)>0 else lK+PI;m=T('murs_quartier');yk=sol1(*pc);N3,D3=V(math.sin(lK),0,math.cos(lK)),V(math.cos(lK),0,-math.sin(lK));o3=V(pc[0],yk,pc[1])
    for s in(-1,1):w=max(.3,(lc/2-2.2)/2+.2);c=o3+D3*s*(2.2+w);FO.bloc(m,c+UP*3.4,(D3,UP,N3),(w,3.9,.9),'#5b6888',PIERRE,.08);VM.cube(co,c+UP*4.4,D3,N3,(w,4.6,.9))
    FO.bloc(m,o3+UP*6.2,(D3,UP,N3),(lc/2,1.3,.95),'#6c7490',PIERRE,.08);VM.cube(co,o3+UP*6.2,D3,N3,(lc/2,1.3,.95));[VO.anneau(m,o3+UP*2.2+N3*s*.95,2.38,.26,'#9a9cb0',PIERRE,24,N3*s) for s in(-1,1)];[VB.quad(m,*[o3+D3*x+UP*y+N3*s*.6 for x,y in((-2.4,4.3),(2.4,4.3),(2.4,5.),(-2.4,5.))],N3*s,'#6c7490',PIERRE) for s in(-1,1)];VM.cube(co,o3+UP*2.6-N3*2.3,D3,N3,(2.8,2.8,.2));return o3,lK,N3
qJ,lJ,nJ=grande_baie(oJ[0],(0,9),'jardins');qG,lG,nG=grande_baie(oG[0],(0,9),'porte')
cd=[];PANS={}
for k,b in DED.items():PANS[k]=VD.dedans(b,cd,'m_'+k,np.random.default_rng(b['g']))
S.coll.append(VB.triangles(cd));S.solide();CENTRES={};GARDE=dict(ha.MAILLES)
def extra(ch):
    ha.MAILLES.update(GARDE)
    for k,b in DED.items():
        for (Q,ra),f in zip(VD.meubler(k,b,PANS[k],'m_'+k,np.random.default_rng(b['g']+1)),range(9)):S.LAMPES.append((Q[0],PANS[k][f][1]-1.15,Q[2],1.15,max(6.,ra+4.)));CENTRES.setdefault(k,[]).append((Q,ra))
ha.habiller(ZONE,lambda x,z:sol1(x,z),{'':dict(genre='oume',propre=1,dens=0.)},extra)
O=BL.O;tr=BL.tr;se=lambda x,z:(x,sol1(x,z)+.1,z);ss=lambda x,z:(x,sol1(x,z),z)
def noeud(g,n,p,script,plus='',genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def repere(n,p,l):O.append(f'[node name="{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p),l)}\nmetadata/lacet = {l:.3f}\n')
def boite(l):return 'taille = Vector3(4.4, 4.6, 4.4)'
BL.groupe('Portes')
noeud('Portes','VersLesFaubourgs',(0,12.,ZN+5.),'passage','taille = Vector3(8.4, 7., 2.4)\nvers = "faubourgs"\ncode = "fb5"\nentree = "cadran"');DEPART=P_(se(0,ZN-5.5));repere('Arrivee_faubourgs',DEPART,0.)
noeud('Portes','VerrouJardins',qJ,'porte_pont','besoin = 1\nverrou = true\nattend = "verrou_jardins"',lacet=lJ);noeud('Portes','VersLesHauts',qJ+UP*2.2-nJ*1.9,'passage','taille = Vector3(3.6, 4.4, 3.6)\nvers = "jardins"\ncode = "jt3"\nentree = "cadran"');a=qJ+nJ*4.;repere('Arrivee_jardins',(a[0],sol1(a[0],a[2])+.1,a[2]),vers(a,(0,0,9)))
noeud('Portes','VerrouMarche',PF,'porte_pont','besoin = 1\nverrou = true\nattend = "verrou_marche"',lacet=PI);noeud('Portes','VersLeMarche',PF+UP*2.2+Z1*1.4,'passage','taille = Vector3(4, 4.4, 1.6)\nvers = "marche"\ncode = "mc5"\nentree = "cadran"');a=PF-Z1*4.;repere('Arrivee_marche',(a[0],sol1(a[0],a[2])+.1,a[2]),0.)
noeud('Portes','PorteGrande',qG,'porte_pont','besoin = 1\nattend = "voile"\nrefus = "La rue de la Grande Porte. Trois verrous de la Main Noire, l\'un sur l\'autre, et une seule serrure : celle du lieutenant."',lacet=lG);noeud('Portes','VersLaGrandePorte',qG+UP*2.2-nG*1.9,'passage','taille = Vector3(3.6, 4.4, 3.6)\nvers = "grande_porte"\ncode = "gp1"\nentree = "cadran"');a=qG+nG*4.;repere('Arrivee_grande_porte',(a[0],sol1(a[0],a[2])+.1,a[2]),vers(a,(0,0,9)))
noeud('Portes','VersLesArchives',(fA[0],yA+2.2,fA[1]+.9),'passage','taille = Vector3(5, 4.6, 1.6)\nvers = "archives"\ncode = "ac1"\nentree = "cadran"');a=(fA[0],0,fA[1]+6.);repere('Arrivee_archives',(a[0],sol1(a[0],a[2])+.1,a[2]),PI)
BL.groupe('Heures');O.append('[node name="Quai" type="StaticBody3D" parent="Heures"]\nscript = ExtResource("souvenir_ville")\ndessin = ExtResource("x_present_quai")\nchoc = ExtResource("x_present_quai_solide")\ndu_passe = false\nlisse = true\n\n[node name="GrandPont" type="StaticBody3D" parent="Heures"]\nscript = ExtResource("souvenir_ville")\ndessin = ExtResource("x_pont_hier")\nchoc = ExtResource("x_pont_hier_solide")\n');noeud('Heures','LieuQuai',(0,sol1(0,ZN-4.5),ZN-4.5),'lieu_memoire','rayon = 7.5\nduree = 15.0\nphrase = "Le grand pont, côté ville haute. Il ne tient que tant qu\'on s\'en souvient."')
va=lambda Q:'PackedVector3Array('+', '.join(f'{float(c):.2f}' for p in Q for c in p)+')'
noeud('.','Voile',cD,'voile',f'bornes = {va(BORNES)}\nrayon = {RD}')
noeud('.','LieuCadran',cD+Z1*6.,'lieu_memoire','rayon = 24.0\nduree = 16.0\nphrase = "La place du Cadran. Toute la ville venait y vérifier son retard."')
O.append('[node name="Fantomes" type="Node3D" parent="."]\n')
for k,(r,a0,n_,v_,ph) in enumerate(((25.6,20,7,1.9,'Il est moins quatre.'),(25.,200,7,-2.1,'Pardon, il est quatre. Regardez mieux.'),(26.4,110,6,1.6,''),(21.4,300,8,-1.7,'Ne marchez pas sur les heures, voyons.'),(24.4,70,6,2.3,''))):
    ch=[pD(r,math.radians(a0)+(1 if v_>0 else -1)*i*.24) for i in range(n_)];O.append(f'[node name="Passant{k+1}" type="Node3D" parent="Fantomes"]\ntransform = {tr(*P_(ch[0]))}\nscript = ExtResource("petit_oume")\nchemin = {va(ch+ch[-2:0:-1])}\nvitesse = {abs(v_)}\n'+(f'paroles = PackedStringArray("{ph}")\n' if ph else ''))
noeud('.','PapillonsDeNuit',(0,0,0),'papillons','lanternes = PackedVector3Array('+', '.join(f'{p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f}' for p,_,_,il in S.lanternes if il is None or il[0]!='v')+')','MultiMeshInstance3D')
O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=-30.;YS=(-6,90)
BL.salle('cds1','Le guichet de la barricade',(xb-3.2,xb+.6),(yb+HBA-.9,yb+HBA+3.),(ZB-1.4,ZB+1.4),P_((xb-1.5,yb+HBA+.1,ZB)),0.,FD,secret=True) if False else None
BL.salle('cd1','La grande avenue',(-44,50),YS,(37,172),DEPART,0.,FD,'Une barricade barre l\'avenue. Un saut ne suffit pas ; deux, peut-être');BL.salle('cd2','La place du Cadran',(-48,66),YS,(-60,37),P_(se(0,35.)),0.,FD,'Douze bornes, deux aiguilles, et personne. Les Archives sont à l\'ouest');BL.salle('cd3','La rue des Archives',(-210,-48),YS,(-84,62),P_(se(-60.,-6.)),PI/2,FD,'Le fil d\'or mène aux Archives')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=6.):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+UP*.1))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
for n_,x,z,q in(('Pont',0,ZN-5.5,(0,0,0)),('Barricade',0,ZB+8,(0,0,0)),('Avenue',0,44,(0,0,0)),('Place',0,34.5,(0,0,0)),('Ouest',-26,-7,(-100,0,-10)),('Rue',-90,-17,(-168,0,-20)),('Duel',0,34.5,(0,0,0)),('Archives',ARC[0],ARC[1]+24,(ARC[0],0,ARC[1]))):reprise(n_,ss(x,z),q,8.)
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
def pirate(n,sa,x,z,genre='rodeur',car='gars',act='garde',ronde=(),lacet=0.,plus=''):
    r=', '.join(f'{c:.2f}' for a,b_ in ronde for c in ss(a,b_));O.append(f'[node name="{n}" type="Marker3D" parent="Pirates"]\ntransform = {tr(*P_(se(x,z)),lacet)}\nscript = ExtResource("apparition")\nsalle = "{sa}"\ngenre = "{genre}"\ncaractere = "{car}"\nactivite = "{act}"\n'+(f'ronde = PackedVector3Array({r})\n' if ronde else '')+plus)
pirate('Barricade1','cd1',-2.2,ZB+4.5,'rodeur','dur','bras_croises',lacet=PI);pirate('Barricade2','cd1',2.6,ZB+5.2,'rodeur','bleu','parle',lacet=PI/2+.6);pirate('Barricade3','cd1',3.,ZB+12.,'rodeur','gars','garde',((3.,ZB+12.),(3.,ZB+24.),(-3.,ZB+24.),(-3.,ZB+12.)));pirate('Derriere','cd1',-1.5,ZB-6.,'ferrailleur','dur','garde',lacet=PI)
O.append('[node name="Objets" type="Node3D" parent="."]\n');ce=lambda k,f=0:CENTRES[k][min(f,len(CENTRES[k])-1)];pres=lambda k,f,a,d=.0:P_(ce(k,f)[0]+RC.rond(a,max(.3,ce(k,f)[1]-.55-d))+UP*.05)
BL.objet('CarnetBarricade',*P_(se(xa+3.,ZB-4.)),7,'Un ordre, épinglé : « On ferme l\'avenue. Le lieutenant ne veut pas être dérangé. Si quelqu\'un vous demande où il est : il n\'est nulle part, il y tient beaucoup. »')
if 'horloger' in DED:BL.objet('CarnetCadran',*pres('horloger',1,.6),7,'Une page de l\'horloger du Cadran : « J\'ai bloqué les aiguilles à onze heures quatre. Personne ne m\'a dit merci. Personne ne m\'a dit de ne pas le faire non plus. »')
if 'bureau' in DED:BL.objet('EclatBureau',*pres('bureau',1,2.),6,'Éclat de mémoire oumé, sous une pile de formulaires : « demande de quitter la ville, en trois exemplaires ».')
if 'musicien' in DED:BL.objet('MotMusicien',*pres('musicien',1,2.),4,'Un mot oumé, en haut d\'une partition : « doucement ».')
if 'ecole' in DED:BL.objet('CarnetEcoleCadran',*pres('ecole',0,1.),7,'Un dessin d\'enfant : une grande porte ronde, et plein de petits bonshommes qui descendent. En dessous : « moi je veux pas y aller en premier ».')
BL.objet('CarnetKiosque',KI[0]+1.3,yK+.5,KI[1]+1.1,7,'Le grand livre du kiosque. Chacun y écrivait une ligne en passant. La dernière, toute petite : « Je reprends demain, là où j\'en étais. »')
BL.objet('EclatBorne',*P_(np.array(BORNES[9])+UP*.05),6,'Éclat de mémoire oumé, posé sur neuf heures. Il faut vraiment vouloir monter là.')
S_=''.join(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(*P_((x,y,z)))}\nlight_color = Color(1, 0.76, 0.46, 1)\nlight_energy = {f:.2f}\nomni_range = {q:.1f}\nomni_attenuation = 1.1\ndistance_fade_enabled = true\ndistance_fade_begin = 34.0\ndistance_fade_length = 8.0\nlight_cull_mask = 4294967293\n\n' for i,(x,y,z,f,q) in enumerate(S.LAMPES))
D=T.ecrire(ZONE+'_ville');GX=''.join(f'[ext_resource type="ArrayMesh" path="res://scenes/region/{ZONE}/{n}.res" id="x_{n}"]\n' for n in D if n.startswith('present_'))+''.join(f'[ext_resource type="ArrayMesh" path="res://scenes/region/faubourgs/passe_pont{e}.res" id="x_pont_hier{e}"]\n' for e in('','_solide'))
VS.ecrire(ZONE,'Cadran',DEPART,[n for n in D if not n.startswith(('piece_','present_'))]+list(DEH),C.cadre(),dict(porte_pont='porte_pont',papillons='papillons',solide='solide',voile='voile',lieu_memoire='lieu_memoire',petit_oume='petit_oume',souvenir_ville='souvenir_ville'),'\nvent = -31.0\nmines_attente = 9999.0\nniveau_eau = -90.0\nravin = false\nhaut_de_vue = -99.0',S_,S.portee,solides=('solide',),ailleurs=DEH,globals_x=GX)
json.dump(dict(DEPART=DEPART,R1=R1,R2=R2,ZB=ZB,yb=yb,HBA=HBA,CD=P_(cD),BORNES=BORNES,ARC=[fA[0],yA,fA[1]],PF=P_(PF),QJ=P_(qJ),NJ=P_(nJ),QG=P_(qG),NG=P_(nG),PORTES={k:[P_(V(*(b['P'][b['trou'][0]]+b['ar'][1][b['trou'][0]]*b['trou'][1]+b['ar'][3][b['trou'][0]]*s)[:1],b['sol'],(b['P'][b['trou'][0]]+b['ar'][1][b['trou'][0]]*b['trou'][1]+b['ar'][3][b['trou'][0]]*s)[1])) for s in(1.4,-1.2)] for k,b in DED.items()}),open(f'/tmp/{ZONE}_reperes.json','w'));print(round(time.time()-t0,1),'s')
