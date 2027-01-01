# La lumière de la braise et l'écriture des maillages, pour toutes les zones des Forges. Se lance par exec() après forges_formes.py.
import multiprocessing as mp,blocs as BLOCS
EL=V(2.5,.74,.155)                                         # ce que donne un lac de braise, en moyenne
S_T,S_E,S_A=[],[],[];FEU={};COTE=V(.35,0,1.);ECLATS_=[]     # triangles, lumière propre, clarté ; les nappes de feu ; ce qui fait de l'ombre sans être éclairé
def endroit(t):return (*t[:5],t[5][:,::-1])                # formes.py range les faces dans l'ordre de Godot : on les remet dans celui d'ici
def dans(v,f,e=None,alb=None):S_T.append(v[f]);S_E.append(np.broadcast_to(V(0,0,0) if e is None else e,(len(f),3)));S_A.append(np.broadcast_to(V(.1,.1,.1) if alb is None else alb,(len(f),3)))
def joindre(L):
    k=0;A_=[[],[],[],[]]
    for P,N,U,F in L:[a.append(b) for a,b in zip(A_,(P,N,U,F+k))];k+=len(P)
    return [np.concatenate(a) for a in A_]
def disque_(c,n,r):
    n=FO.unit(n);s=np.cross(UP,n);a=np.arange(28)*2*PI/28;P=np.vstack([c,[c+(s*math.cos(t)+UP*math.sin(t))*r for t in a]]);U=np.vstack([(0,0),[(math.cos(t)*r,math.sin(t)*r) for t in a]]);return P,np.repeat(n[None],29,0),U,np.array([(0,i+1,(i+1)%28+1) for i in range(28)])
def ruban(L,w,nx=3,bombe=.28):
    """un ruban de braise le long de L ; w : sa demi-largeur, par point"""
    L=np.array(L,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];P=[];U=[];N=[];F=[]
    for i,p in enumerate(L):
        t=FO.unit(L[min(i+1,len(L)-1)]-L[max(i-1,0)]);s=np.cross(UP,V(t[0],0,t[2]) if math.hypot(t[0],t[2])>.05 else COTE);s=FO.unit(s);n=np.cross(t,s)
        for j in range(nx+1):x=(j/nx-.5)*2;b=bombe*w[i]*(1-x*x);P.append(p+s*x*w[i]+n*b*.6);U.append((x*w[i],d[i]));N.append(FO.unit(n+s*x*.8))
    for i in range(len(L)-1):
        for j in range(nx):a=i*(nx+1)+j;F+=[(a,a+1,a+nx+2),(a,a+nx+2,a+nx+1)]
    return np.array(P),np.array(N),np.array(U),np.array(F)
def nappe(x0,x1,z0,z1,y,pas=6.):
    """un lac plat, découpé en carreaux"""
    nx,nz=max(1,int((x1-x0)/pas)),max(1,int((z1-z0)/pas));G_=np.array([(x,y,z) for x in np.linspace(x0,x1,nx+1) for z in np.linspace(z0,z1,nz+1)],float);return G_,np.repeat(UP[None],len(G_),0),G_[:,[0,2]],np.array([t for i in range(nx) for j in range(nz) for a in(i*(nz+1)+j,) for t in((a,a+1,a+nz+2),(a,a+nz+2,a+nz+1))])
def couleur_roche(bas0=16.,haut0=(2,22)):
    """prune sombre, plus brune près du feu, plus bleue vers le plafond"""
    bas=np.clip(1-(vv[:,1]-LAVE)/bas0,0,1)[:,None];haut=np.clip((vv[:,1]-haut0[0])/haut0[1],0,1)[:,None];tn=map_coordinates(N1,((vv-LO)/PAS).T,order=1,mode='nearest')[:,None];return np.clip((V(.215,.172,.205)*(1-bas)*(1-haut)+V(.265,.150,.135)*bas+V(.150,.142,.215)*haut)*(1+tn*.9),.05,1),tn
nd=420;i_=np.arange(nd)+.5;ph_=PI*(1+5**.5)*i_;ct=1-2*i_/nd;DIR=np.stack([np.sqrt(1-ct*ct)*np.cos(ph_),ct,np.sqrt(1-ct*ct)*np.sin(ph_)],1).astype('f4');RAD={}
def lance(P,N,rad):
    """la lumière reçue en chaque point : la moyenne de ce que l'on voit, selon l'angle"""
    o=np.zeros((len(P),3),'f4');PA=900
    for i in range(0,len(P),PA):
        p,n=P[i:i+PA],N[i:i+PA];c=n@DIR.T;a,b=np.nonzero(c>.02);h=sc.run((p[a]+n[a]*.06+DIR[b]*.02).astype('f4'),DIR[b],query='INTERSECT');m=h>=0;e=np.zeros((len(a),3),'f4');e[m]=rad[h[m]];w=c[a,b]
        for j in range(3):o[i:i+PA,j]=np.bincount(a,w*e[:,j],len(p))/np.maximum(np.bincount(a,w,len(p)),1e-6)
    return o
def lanternes(P,N):
    o=np.zeros((len(P),3),'f4')
    for c,col,r in LAMPES:
        v=c-P;l=np.linalg.norm(v,axis=1);k=np.nonzero(l<r)[0]
        if len(k):u=(v[k]/l[k,None]);t=sc.run((P[k]+N[k]*.06).astype('f4'),u.astype('f4'),query='INTERSECT',output=1);lib=(t['primID']<0)|(t['tfar']>l[k]-.45);o[k]+=(col*((1-l[k]/r)**2*2.6/(1+.25*l[k]**2)*3*lib*np.clip((N[k]*u).sum(1)*.8+.2,0,1))[:,None])
    return o
def _t(x):i,j,r=x;return lance(TP[un[i:j]],TN[un[i:j]],RAD[r])
def cuire(jour=None,gain=2.3,bas=8.,portee=58.,voute=V(.105,.052,.068)):
    """calcule la lumière de toute la zone, avec un rebond. jour(P,N) : une lumière en plus (un puits, une fenêtre)"""
    global S_T,S_E,S_A,sc,TP,TN,un,LIT,ou,LU,BATI
    LIT={n:endroit(TAS[n].fini()) for n in TAS if TAS[n].P};BATI=list(LIT);dans(vv,ff,None,PR[ff].mean(1))
    for n in BATI:
        P,N,C,U,W,F=LIT[n];lu=np.round(C[F[:,0],3]*5);S_T.append(P[F]);S_E.append(np.where((lu==5)[:,None],V(5.,1.9,.42),np.where((lu==3)[:,None],C[F[:,0],:3]*4.,0.)));S_A.append(C[F][:,:,:3].mean(1)*.8)
    S_T,S_E,S_A=[np.concatenate(a).astype('f4') for a in(S_T,S_E,S_A)];sc=rs.EmbreeScene();TriangleMesh(sc,S_T);print('scène de lumière',len(S_T),round(time.time()-t0,1))
    TP=[vv]+[LIT[n][0] for n in BATI];TN=[nr]+[LIT[n][1] for n in BATI];ou=np.cumsum([0]+[len(a) for a in TP]);TP=np.concatenate(TP).astype('f4');TN=np.concatenate(TN).astype('f4');TN/=np.maximum(np.linalg.norm(TN,axis=1,keepdims=True),1e-9)
    cl,iv=np.unique(np.round(np.c_[TP*8,TN*6]).astype('i2'),axis=0,return_inverse=True);iv=iv.ravel();un=np.zeros(len(cl),int);un[iv]=np.arange(len(iv));RAD[0]=S_E;CO=[(i,min(i+12000,len(un))) for i in range(0,len(un),12000)]
    DI=lanternes(TP[un],TN[un])+(jour(TP[un],TN[un]) if jour else 0)
    with mp.get_context('fork').Pool(2) as po:L0=np.concatenate(po.map(_t,[(i,j,0) for i,j in CO],1))+DI
    # un rebond : ce que renvoient les parois déjà éclairées
    _,vo=cKDTree(TP[un]).query(S_T.mean(1),k=4);RAD[1]=(S_E+S_A*L0[vo].mean(1)*.9).astype('f4')
    with mp.get_context('fork').Pool(2) as po:L1=np.concatenate(po.map(_t,[(i,j,1) for i,j in CO],1))+DI
    LU=L1[iv];print('lumière',len(un),'points',round(time.time()-t0,1),np.round(np.quantile(LU.mean(1),[.05,.25,.5,.75,.95]),3))
    # l'air absorbe : ce qui est haut au-dessus du lac reçoit moins ; et la voûte rougeoie un peu partout, aucun sol n'est jamais noir
    LU=LU*np.exp(-np.maximum(TP[:,1]-LAVE-bas,0)/portee)[:,None]*gain+(voute(TP,TN) if callable(voute) else voute*(np.clip(TN[:,1],0,1)*.8+.2)[:,None])
DO={};tampon=[];pos=0
def ecrit(a):
    global pos
    b=np.ascontiguousarray(a).tobytes();tampon.append(b);o=pos;pos+=len(b);return o
def maille(n,P,N,C,U,W,F):DO[n]=dict(n=len(P),nf=len(F),nw=6,v=ecrit(P.astype('<f4')),nr=ecrit(N.astype('<f4')),c=ecrit(C.astype('<f4')),u=ecrit(U.astype('<f4')),w=ecrit(W.astype('<f4')),f=ecrit(F[:,::-1].astype('<i4')))
def libre(n,t):
    """une pièce qui bouge : pas de lumière rangée, sa matière la devine"""
    P,N,C,U,W,F=t;maille(n,P,N,C,U,np.c_[np.ones((len(P),4)),W],F)
ROC=[]
def ranger(zone,carre=44,fissures=1.1,couches=None):
    """découpe la roche, range le bâti et le feu, écrit /tmp/<zone>.json et .bin"""
    GROS=gaussian_filter(D,2.6);con=map_coordinates(GROS,((vv-LO)/PAS).T,order=1,mode='nearest');creux_d=cKDTree(vv[con>np.quantile(con,.86)]).query(vv)[0];lr=LU[:len(vv)];CC=np.c_[np.sqrt(np.clip(lr*np.maximum(PR,.03)*1.5/4,0,1)),np.zeros(len(vv))];ve=np.clip(nr[:,1]*1.6-.35,0,1)
    fis=np.clip((1-(vv[:,1]-LAVE)/15)*fissures+tn[:,0]*2.6-.35,0,1)*(nr[:,1]<.55);UU=np.c_[-fis,creux_d/3.];WW=np.c_[PR,np.zeros(len(vv)),np.zeros(len(vv)),ve];ca=(vv[ff].mean(1)[:,[0,2]]//carre).astype(int) if couches is None else np.searchsorted(couches,vv[ff].mean(1)[:,1])[:,None]
    for i,c in enumerate(np.unique(ca,axis=0)):m=(ca==c).all(1);f=ff[m];u_,j=np.unique(f,return_inverse=True);ROC.append(f'roche_{zone}_{i}');maille(ROC[-1],vv[u_],nr[u_],CC[u_],UU[u_],WW[u_],j.reshape(-1,3))
    for i,n in enumerate(BATI):P,N,C,U,W,F=LIT[n];l=np.sqrt(np.clip(LU[ou[i+1]:ou[i+2]]/4,0,1));maille(n,P,N,C,U,np.c_[l,np.ones(len(P)),W],F)
    for n,(P,N,U,F) in FEU.items():maille('feu_'+n,P,N,np.ones((len(P),4)),U,np.ones((len(P),6)),F)
    os.makedirs(f'scenes/region/{zone}',exist_ok=True)
    for f in os.listdir(f'scenes/region/{zone}'):
        if f.endswith('.res') and f[:-4] not in DO:os.remove(f'scenes/region/{zone}/{f}')
    json.dump(dict(maillages=DO,semis={}),open(f'/tmp/{zone}.json','w'));open(f'/tmp/{zone}.bin','wb').write(b''.join(tampon));print({n:d['nf'] for n,d in DO.items()},'total',sum(d['nf'] for d in DO.values()))
tr=BLOCS.tr;O=BLOCS.O;O.clear();SC_=[]
def mi(n,mat,par='Decor',plus=''):SC_.append(f'[node name="{n}" type="MeshInstance3D" parent="{par}"]\ncast_shadow = 0\nmesh = ExtResource("x_{n}")\nmaterial_override = SubResource("{mat}")\n{plus}')
def noeud(par,n,p,script,plus='',genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{par}"]\ntransform = {tr(*p,lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def repere(n,p,lacet=0.,par='.',rayon=None):O.append(f'[node name="{n}" type="Marker3D" parent="{par}"]\ntransform = {tr(*p)}\nmetadata/lacet = {lacet:.3f}\n'+(f'metadata/rayon = {rayon}\n' if rayon else ''))
va=lambda P:'PackedVector3Array('+', '.join(f'{v:.3f}' for p in P for v in p)+')'
def ecrire_scene(zone,nom,script,depart,lacet,ext,feux,bete=(0,0,0),materiaux='',brume='Color(0.36, 0.095, 0.080, 1)',dens=.003,ambiance='Color(0.62, 0.40, 0.44, 1)',montre=(),roches=None):
    roches=roches or ['mroche']*len(ROC)
    """feux : nom de la nappe -> matière (mlac, mcoulee, mfour)"""
    S=[]
    for i,n in enumerate(ROC):S.append(f'[node name="Roche_{i}" type="StaticBody3D" parent="."]\nscript = ExtResource("roche")\n\n[node name="Dessin" type="MeshInstance3D" parent="Roche_{i}"]\ncast_shadow = 0\nmesh = ExtResource("x_{n}")\nmaterial_override = SubResource("{roches[i]}")\n')
    S.append('[node name="Decor" type="Node3D" parent="."]\n');avant=list(SC_);SC_.clear()
    for n in BATI:
        mi(n,'mbati','Decor',(f'visibility_range_end = {TAS[n].proche:.1f}\n' if TAS[n].proche else ''))
        if TAS[n].choc:SC_.append(f'[node name="Solide_{n}" type="StaticBody3D" parent="Decor"]\nscript = ExtResource("solide")\nchoc = ExtResource("x_{n}")\n')
    for n,m in feux.items():mi('feu_'+n,m)
    S+=SC_+avant;R=''.join(f'[ext_resource type="ArrayMesh" path="res://scenes/region/{zone}/{n}.res" id="x_{n}"]\n' for n in DO);x=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in ext.items())
    noms=re.findall(r'\[node name="([^"]+)".*? parent="([^"]+)"','\n'.join(S+O));double={n for n in noms if noms.count(n)>1};assert not double,list(double)[:5]
    open(f'scenes/region/{zone}.tscn','w').write(f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/{script}.gd" id="region"]
[ext_resource type="Script" path="res://scripts/panneau.gd" id="panneau"]
[ext_resource type="Script" path="res://scripts/salle.gd" id="salle"]
[ext_resource type="Script" path="res://scripts/roche.gd" id="roche"]
[ext_resource type="Script" path="res://scripts/solide.gd" id="solide"]
[ext_resource type="Script" path="res://scripts/passage.gd" id="passage"]
[ext_resource type="Script" path="res://scripts/flammeches.gd" id="flammeches"]
{x}[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/grotte_dessin.gdshader" id="sroche"]
[ext_resource type="Shader" path="res://shaders/forge_bati.gdshader" id="sbati"]
[ext_resource type="Shader" path="res://shaders/braise.gdshader" id="sbraise"]
[ext_resource type="Shader" path="res://shaders/etincelles.gdshader" id="sflam"]
[ext_resource type="Shader" path="res://shaders/rai.gdshader" id="srai"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
{R}{materiaux.split("@@")[0]}
[sub_resource type="ShaderMaterial" id="mroche"]
shader = ExtResource("sroche")
shader_parameter/grain = ExtResource("grain")
shader_parameter/dessus_a = Vector3(0.235, 0.205, 0.230)
shader_parameter/dessus_b = Vector3(0.325, 0.282, 0.300)
shader_parameter/plaque_a = Vector3(0.170, 0.130, 0.160)
shader_parameter/plaque_b = Vector3(0.215, 0.160, 0.175)
shader_parameter/monte = 0.62
shader_parameter/touffes = 0.0
shader_parameter/hexa = 1.15
shader_parameter/plaques = 2.0
shader_parameter/filon = Vector3(0.98, 0.40, 0.07)
shader_parameter/energie = 1.0
shader_parameter/neutre = 0.16
shader_parameter/fissures = 0.55
shader_parameter/penombre = 1.35

[sub_resource type="ShaderMaterial" id="mbati"]
shader = ExtResource("sbati")
shader_parameter/grain = ExtResource("grain")

[sub_resource type="ShaderMaterial" id="mmobile"]
shader = ExtResource("sbati")
shader_parameter/grain = ExtResource("grain")
shader_parameter/mobile = true
shader_parameter/braise_y = {LAVE}

[sub_resource type="ShaderMaterial" id="mlac"]
shader = ExtResource("sbraise")
shader_parameter/mode = 0
shader_parameter/bete = Vector3({bete[0]}, {bete[1]}, {bete[2]})

[sub_resource type="ShaderMaterial" id="mcoulee"]
shader = ExtResource("sbraise")
shader_parameter/mode = 1

[sub_resource type="ShaderMaterial" id="mfour"]
shader = ExtResource("sbraise")
shader_parameter/mode = 2

[sub_resource type="ShaderMaterial" id="mflam"]
shader = ExtResource("sflam")

{materiaux.split("@@")[1] if "@@" in materiaux else ""}
[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0.10, 0.035, 0.05, 1)
ambient_light_source = 2
ambient_light_color = {ambiance}
ambient_light_energy = 0.55
tonemap_mode = 0
fog_enabled = true
fog_light_color = {brume}
fog_density = {dens}
fog_sky_affect = 0.0

[node name="{nom}" type="Node3D"]
script = ExtResource("region")
nom_zone = "{zone}"
niveau_eau = -200.0
vent = -34.0
mines_attente = 9999.0

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Braise" type="DirectionalLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 0.3, -0.954, 0, 0.954, 0.3, 0, -60, 0)
light_color = Color(1, 0.46, 0.18, 1)
light_energy = 0.9

'''+'\n'.join(S)+'\n'+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(*depart,lacet)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',zone,len(S)+len(O),'nœuds',round(time.time()-t0,1))
import re
