# suite de forges.py : la lumière de la braise, puis les maillages et la scène.
import blocs as BL,forges_bete
def lit(n):return endroit(TAS[n].fini())
def endroit(t):return (*t[:5],t[5][:,::-1])                  # formes.py range les faces dans l'ordre de Godot : on les remet dans celui d'ici
EL=V(2.5,.74,.155)                                         # ce que donne le lac, en moyenne
S_T,S_E,S_A=[],[],[]                                       # triangles, lumière propre, clarté
def dans(v,f,e=None,alb=None):S_T.append(v[f]);S_E.append(np.broadcast_to(V(0,0,0) if e is None else e,(len(f),3)));S_A.append(np.broadcast_to(V(.1,.1,.1) if alb is None else alb,(len(f),3)))
# la couleur propre de la roche : prune sombre, plus brune près du feu, plus bleue vers le plafond
bas=np.clip(1-(vv[:,1]-LAVE)/16,0,1)[:,None];haut=np.clip((vv[:,1]-2)/22,0,1)[:,None];tn=map_coordinates(N1,((vv-LO)/PAS).T,order=1,mode='nearest')[:,None]
PR=V(.215,.172,.205)*(1-bas)*(1-haut)+V(.265,.150,.135)*bas+V(.150,.142,.215)*haut;PR=np.clip(PR*(1+tn*.9),.05,1)
GROS=gaussian_filter(D,2.6);con=map_coordinates(GROS,((vv-LO)/PAS).T,order=1,mode='nearest');cle=cKDTree(vv[con>np.quantile(con,.86)]);creux_d=cle.query(vv)[0]
Lv=np.array([(-70,LAVE,-75),(70,LAVE,-75),(70,LAVE,70),(-70,LAVE,70)],float);dans(Lv,np.array([(0,1,2),(0,2,3)]),EL)
dans(vv,ff,None,PR[ff].mean(1))
LIT={n:lit(n) for n in TAS};BATI=[n for n in LIT]
for n in BATI:
    P,N,C,U,W,F=LIT[n];lu=np.round(C[F[:,0],3]*5)==5;S_T.append(P[F]);S_E.append(np.where(lu[:,None],V(5.,1.9,.42),0.));S_A.append(C[F][:,:,:3].mean(1)*.8)
# les fours, la chute et le canal
FEU={}
def disque_(c,n,r):
    n=FO.unit(n);s=np.cross(UP,n);a=np.arange(28)*2*PI/28;P=np.vstack([c,[c+(s*math.cos(t)+UP*math.sin(t))*r for t in a]]);U=np.vstack([(0,0),[(math.cos(t)*r,math.sin(t)*r) for t in a]]);return P,np.repeat(n[None],29,0),U,np.array([(0,i+1,(i+1)%28+1) for i in range(28)])
q=[disque_(c-FO.unit(n)*.35,n,r+.5) for c,n,r in FOURS];k=0;A_=[[],[],[],[]]
for P,N,U,F in q:[a.append(b) for a,b in zip(A_,(P,N,U,F+k))];k+=len(P)
FEU['four']=[np.concatenate(a) for a in A_]
def ruban(L,w,nx=3,u0=0.):
    """un ruban de braise le long de L ; w : sa largeur, par point"""
    L=np.array(L,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];P=[];U=[];N=[];F=[]
    for i,p in enumerate(L):
        t=FO.unit(L[min(i+1,len(L)-1)]-L[max(i-1,0)]);s=np.cross(UP,V(t[0],0,t[2]) if math.hypot(t[0],t[2])>.05 else COTE);s=FO.unit(s);n=np.cross(t,s)
        for j in range(nx+1):x=(j/nx-.5)*2;b=.28*w[i]*(1-x*x);P.append(p+s*x*w[i]/1.+n*b*.6);U.append((x*w[i],d[i]));N.append(FO.unit(n+s*x*.8))
    for i in range(len(L)-1):
        for j in range(nx):a=i*(nx+1)+j;F+=[(a,a+1,a+nx+2),(a,a+nx+2,a+nx+1)]
    return np.array(P),np.array(N),np.array(U),np.array(F)
COTE=V(.35,0,1.);co=FO.unit(COTE);c0=CH+V(-3.,-3.4,-5.);L=[c0-co*3,c0,c0+co*3.5+UP*-.1,c0+co*6.+UP*-.8]+[c0+co*(6.+1.9*math.sqrt(t))-UP*(.8+t*26.5) for t in np.linspace(.06,1.1,12)];w=[2.9,2.8,2.5,2.1]+[2.0+.5*math.sin(t*3)*t+.9*t for t in np.linspace(.06,1.1,12)]
r1=ruban(L,w,4);r2=ruban([p+UP*.02 for p in CAN],[1.25]*len(CAN),2);l2=CAN[-1];r3=ruban([l2+V(0,.02,0),l2+V(-.2,-.3,-1.),l2+V(-.35,-1.8,-2.),l2+V(-.5,-6,-2.6),l2+V(-.6,-17.5,-3.)],[1.25,1.2,1.05,.95,1.1],2);k=0;A_=[[],[],[],[]]
for R in(r1,r2,r3):[a.append(b) for a,b in zip(A_,(R[0],R[1],R[2],R[3]+k))];k+=len(R[0])
FEU['coulee']=[np.concatenate(a) for a in A_]
dans(FEU['four'][0],FEU['four'][3],V(5.2,2.1,.50));dans(FEU['coulee'][0],FEU['coulee'][3],V(4.6,1.55,.32))
# la masse de la bête fait de l'ombre, et la roue aussi : on les y met sans les éclairer
B_=forges_bete.faire(FO,prisme,MAT);LACB=math.atan2(.36,.93);ECH=1.25;Rb=np.array([[math.cos(LACB),0,math.sin(LACB)],[0,1,0],[-math.sin(LACB),0,math.cos(LACB)]]);BP=bete+V(0,-1.1,0);dans(B_[0]@Rb.T*ECH+BP,B_[5]);rw=endroit(ROUE.fini());dans(rw[0]+RO,rw[5])
S_T=np.concatenate(S_T).astype('f4');S_E=np.concatenate(S_E).astype('f4');S_A=np.concatenate(S_A).astype('f4');sc=rs.EmbreeScene();TriangleMesh(sc,S_T);print('scène de lumière',len(S_T),round(time.time()-t0,1))
nd=420;i_=np.arange(nd)+.5;ph_=PI*(1+5**.5)*i_;ct=1-2*i_/nd;DIR=np.stack([np.sqrt(1-ct*ct)*np.cos(ph_),ct,np.sqrt(1-ct*ct)*np.sin(ph_)],1).astype('f4')
LAMPES=[(c,V(1.,.70,.36),r) for c,r in LAMPES]
def lance(P,N,rad):
    """la lumière reçue en chaque point : la moyenne de ce que l'on voit, selon l'angle"""
    o=np.zeros((len(P),3),'f4');PA=900
    for i in range(0,len(P),PA):
        p,n=P[i:i+PA],N[i:i+PA];c=n@DIR.T;a,b=np.nonzero(c>.02);h=sc.run((p[a]+n[a]*.06+DIR[b]*.02).astype('f4'),DIR[b],query='INTERSECT');m=h>=0;e=np.zeros((len(a),3),'f4');e[m]=rad[h[m]];w=c[a,b]
        for j in range(3):o[i:i+PA,j]=np.bincount(a,w*e[:,j],len(p))/np.maximum(np.bincount(a,w,len(p)),1e-6)
    return o
def direct(P,N):
    """ce qui tombe du puits : un jour froid, tout droit ; et quelques lanternes oubliées"""
    o=np.zeros((len(P),3),'f4');d=np.hypot(P[:,0]-FOR[0],P[:,2]-FOR[2]);k=np.nonzero((d<8.5)&(N[:,1]>-.2))[0]
    if len(k):
        up=np.repeat(V(0,1,0)[None],len(k),0).astype('f4');t=sc.run((P[k]+N[k]*.08+up*.05).astype('f4'),up,query='INTERSECT',output=1)
        lib=(t['primID']<0)|(P[k,1]+t['tfar']>20);o[k]+=(V(1.05,1.55,2.15)*((1-lis(3.6,8.2,d[k]))*lib*np.clip(N[k,1]*.85+.15,0,1))[:,None])
    for c,col,r in LAMPES:
        v=c-P;l=np.linalg.norm(v,axis=1);k=np.nonzero(l<r)[0]
        if len(k):u=(v[k]/l[k,None]);t=sc.run((P[k]+N[k]*.06).astype('f4'),u.astype('f4'),query='INTERSECT',output=1);lib=(t['primID']<0)|(t['tfar']>l[k]-.45);o[k]+=(col*((1-l[k]/r)**2*2.6/(1+.25*l[k]**2)*3*lib*np.clip((N[k]*u).sum(1)*.8+.2,0,1))[:,None])
    return o
TP=[vv]+[LIT[n][0] for n in BATI];TN=[nr]+[LIT[n][1] for n in BATI];ou=np.cumsum([0]+[len(a) for a in TP]);TP=np.concatenate(TP).astype('f4');TN=np.concatenate(TN).astype('f4');TN/=np.maximum(np.linalg.norm(TN,axis=1,keepdims=True),1e-9)
cl,iv=np.unique(np.round(np.c_[TP*8,TN*6]).astype('i2'),axis=0,return_inverse=True);iv=iv.ravel();un=np.zeros(len(cl),int);un[iv]=np.arange(len(iv));print('points',len(TP),'uniques',len(un))
from concurrent.futures import ProcessPoolExecutor
def _l(a):return lance(*a)
import multiprocessing as mp
def _t(x):i,j,r=x;return lance(TP[un[i:j]],TN[un[i:j]],RAD[r])
RAD={0:S_E};CO=[(i,min(i+12000,len(un)),0) for i in range(0,len(un),12000)]
with mp.get_context('fork').Pool(2) as po:L0=np.concatenate(po.map(_t,CO,1))
L0+=direct(TP[un],TN[un]);print('premier passage',round(time.time()-t0,1))
# un rebond : ce que renvoient les parois déjà éclairées
ar=cKDTree(TP[un]);cen=S_T.mean(1);nt=np.cross(S_T[:,1]-S_T[:,0],S_T[:,2]-S_T[:,0]);nt/=np.maximum(np.linalg.norm(nt,axis=1,keepdims=True),1e-9);_,vo=ar.query(cen,k=4);RAD[1]=(S_E+S_A*L0[vo].mean(1)*.9).astype('f4')
with mp.get_context('fork').Pool(2) as po:L1=np.concatenate(po.map(_t,[(i,j,1) for i,j,_ in CO],1))
L1+=direct(TP[un],TN[un]);LU=L1[iv];print('second passage',round(time.time()-t0,1),'lumière',np.round(np.quantile(LU.mean(1),[.05,.25,.5,.75,.95]),3))
# l'air absorbe : ce qui est haut au-dessus du lac reçoit moins
LU*=np.exp(-np.maximum(TP[:,1]-LAVE-8,0)/58)[:,None]*2.3
# la voûte rougeoie un peu partout : les sols qui tournent le dos au lac ne sont jamais noirs
LU+=V(.105,.052,.068)*(np.clip(TN[:,1],0,1)*.8+.2)[:,None]
# ------------------------------------------------------------------ les maillages
DO={};tampon=[];pos=0
def ecrit(a):
    global pos
    b=np.ascontiguousarray(a).tobytes();tampon.append(b);o=pos;pos+=len(b);return o
def maille(n,P,N,C,U,W,F):DO[n]=dict(n=len(P),nf=len(F),nw=6,v=ecrit(P.astype('<f4')),nr=ecrit(N.astype('<f4')),c=ecrit(C.astype('<f4')),u=ecrit(U.astype('<f4')),w=ecrit(W.astype('<f4')),f=ecrit(F[:,::-1].astype('<i4')))
lr=LU[:len(vv)];CC=np.c_[np.sqrt(np.clip(lr*np.maximum(PR,.03)*1.5/4,0,1)),np.zeros(len(vv))];ve=np.clip(nr[:,1]*1.6-.35,0,1);fis=np.clip((1-(vv[:,1]-LAVE)/15)*1.1+tn[:,0]*2.6-.35,0,1)*(nr[:,1]<.55);UU=np.c_[-fis,creux_d/3.];WW=np.c_[PR,np.zeros(len(vv)),np.zeros(len(vv)),ve]
ca=(vv[ff].mean(1)[:,[0,2]]//44).astype(int);cles=np.unique(ca,axis=0);ROC=[]
for i,c in enumerate(cles):
    m=(ca==c).all(1);f=ff[m];u_,j=np.unique(f,return_inverse=True);ROC.append(f'roche_forges_{i}');maille(ROC[-1],vv[u_],nr[u_],CC[u_],UU[u_],WW[u_],j.reshape(-1,3))
for i,n in enumerate(BATI):
    P,N,C,U,W,F=LIT[n];l=np.sqrt(np.clip(LU[ou[i+1]:ou[i+2]]/4,0,1));maille(n,P,N,C,U,np.c_[l,np.ones(len(P)),W],F)
P,N,C,U,W,F=rw;maille('roue',P,N,C,U,np.c_[np.ones((len(P),4)),W],F)
P,N,C,U,W,F=B_;maille('couveuse',P,N,C,U,np.c_[np.ones((len(P),4)),W],F)
for n,(P,N,U,F) in FEU.items():maille('feu_'+n,P,N,np.ones((len(P),4)),U,np.ones((len(P),6)),F)
G_=np.array([(x,LAVE,z) for x in np.linspace(-66,66,23) for z in np.linspace(-72,66,23)],float);F_=np.array([t for i in range(22) for j in range(22) for a in(i*23+j,) for t in((a,a+1,a+24),(a,a+24,a+23))]);maille('feu_lac',G_,np.repeat(UP[None],len(G_),0),np.ones((len(G_),4)),G_[:,[0,2]],np.ones((len(G_),6)),F_)
os.makedirs('scenes/region/forges',exist_ok=True);json.dump(dict(maillages=DO,semis={}),open('/tmp/forges.json','w'));open('/tmp/forges.bin','wb').write(b''.join(tampon));print({n:d['nf'] for n,d in DO.items()})
# ------------------------------------------------------------------ la scène
tr=BL.tr;O=BL.O;O.clear();R=''.join(f'[ext_resource type="ArrayMesh" path="res://scenes/region/forges/{n}.res" id="x_{n}"]\n' for n in DO);S=[]
def mi(n,mat,par='Decor',plus=''):S.append(f'[node name="{n}" type="MeshInstance3D" parent="{par}"]\ncast_shadow = 0\nmesh = ExtResource("x_{n}")\nmaterial_override = SubResource("{mat}")\n{plus}')
for i,n in enumerate(ROC):S.append(f'[node name="Roche_{i}" type="StaticBody3D" parent="."]\nscript = ExtResource("roche")\n\n[node name="Dessin" type="MeshInstance3D" parent="Roche_{i}"]\ncast_shadow = 0\nmesh = ExtResource("x_{n}")\nmaterial_override = SubResource("mroche")\n')
S.append('[node name="Decor" type="Node3D" parent="."]\n')
for n in BATI:
    mi(n,'mbati','Decor',f'visibility_range_end = {TAS[n].proche:.1f}\n' if TAS[n].proche else '')
    if TAS[n].choc:S.append(f'[node name="Solide_{n}" type="StaticBody3D" parent="Decor"]\nscript = ExtResource("solide")\nchoc = ExtResource("x_{n}")\n')
mi('feu_lac','mlac');mi('feu_coulee','mcoulee');mi('feu_four','mfour')
S.append(f'[node name="Roue" type="Node3D" parent="Decor"]\ntransform = {tr(*RO)}\nscript = ExtResource("roue")\n');mi('roue','mmobile','Decor/Roue')
S.append(f'[node name="Couveuse" type="Node3D" parent="Decor"]\ntransform = Transform3D({", ".join("%.5f"%v for v in (Rb*ECH).ravel())}, {BP[0]:.3f}, {BP[1]:.3f}, {BP[2]:.3f})\nscript = ExtResource("couveuse")\n');mi('couveuse','mbete','Decor/Couveuse')
S.append(f'[node name="Flammeches" type="MultiMeshInstance3D" parent="Decor"]\ntransform = {tr(0,LAVE,-4)}\nscript = ExtResource("flammeches")\nmaterial_override = SubResource("mflam")\n')
S.append(f'[node name="RaiDuPuits" type="MeshInstance3D" parent="Decor"]\ntransform = {tr(FOR[0],8.,FOR[2])}\ncast_shadow = 0\nmesh = SubResource("cone")\nmaterial_override = SubResource("mrai")\n')
BL.groupe('Indices');BL.panneau('Indices',*(SC+V(-3.,.1,4.)),'Un sceau oumé, en or, avec une phrase tout autour : « Plus bas, on ne creuse pas. » Le foret est passé au travers. Les pierres sont soulevées vers le haut.',5.)
BL.panneau('Indices',*(ENC+V(2.,.1,-3.)),'Ils sont partis en courant. Il y a un casque, une seule chaussure, et une tasse encore pleine.',4.)
O.append('[node name="Salles" type="Node3D" parent="."]\n');BL.salle('fd1','Au-dessus de la fournaise',(-62,62),(LAVE-10,30),(-66,60),(0,HE+.2,41.),0.,LAVE+1.4,'')
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
for n,p,l,r in(('Entree',(0,HE+.1,42.),0.,3.),('Balcon',(0,.2,32),0.,6.),('Corniche',(33,-7.9,18),0.,5.),('Encorbellement',(34,-14.8,-13),1.5,7.),('Ile',(7.5,-17.8,-7.),1.,6.),('Ouest',tuple(OUE+UP*.2),1.5,6.)):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*p)}\nmetadata/lacet = {l:.3f}\nmetadata/rayon = {r}\n')
O.append('[node name="Pirates" type="Node3D" parent="."]\n');O.append('[node name="Objets" type="Node3D" parent="."]\n');BL.objet('CarnetForges',*(ILE+V(6.2,.1,5.8)),7,'Le carnet du chef de forage : « Jour 41. On a dépassé le sceau. Le chef dit que c\'est une décoration. Jour 42. Le trou respire. Jour 43. Ce n\'est pas le trou. »')
T='\n\n'
open('scenes/region/forges.tscn','w').write(f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/forges.gd" id="region"]
[ext_resource type="Script" path="res://scripts/panneau.gd" id="panneau"]
[ext_resource type="Script" path="res://scripts/salle.gd" id="salle"]
[ext_resource type="Script" path="res://scripts/roche.gd" id="roche"]
[ext_resource type="Script" path="res://scripts/solide.gd" id="solide"]
[ext_resource type="Script" path="res://scripts/roue_braise.gd" id="roue"]
[ext_resource type="Script" path="res://scripts/couveuse.gd" id="couveuse"]
[ext_resource type="Script" path="res://scripts/flammeches.gd" id="flammeches"]
[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/grotte_dessin.gdshader" id="sroche"]
[ext_resource type="Shader" path="res://shaders/forge_bati.gdshader" id="sbati"]
[ext_resource type="Shader" path="res://shaders/braise.gdshader" id="sbraise"]
[ext_resource type="Shader" path="res://shaders/couveuse.gdshader" id="sbete"]
[ext_resource type="Shader" path="res://shaders/etincelles.gdshader" id="sflam"]
[ext_resource type="Shader" path="res://shaders/rai.gdshader" id="srai"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
{R}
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
shader_parameter/plaques = 0.93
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
shader_parameter/bete = Vector3({bete[0]}, {bete[2]}, 21.0)

[sub_resource type="ShaderMaterial" id="mcoulee"]
shader = ExtResource("sbraise")
shader_parameter/mode = 1

[sub_resource type="ShaderMaterial" id="mfour"]
shader = ExtResource("sbraise")
shader_parameter/mode = 2

[sub_resource type="ShaderMaterial" id="mbete"]
shader = ExtResource("sbete")
shader_parameter/grain = ExtResource("grain")
shader_parameter/braise_y = {LAVE}

[sub_resource type="ShaderMaterial" id="mflam"]
shader = ExtResource("sflam")

[sub_resource type="ShaderMaterial" id="mrai"]
shader = ExtResource("srai")
shader_parameter/grain = ExtResource("grain")
shader_parameter/teinte = Vector3(0.45, 0.66, 0.95)
shader_parameter/force = 0.34
shader_parameter/hauteur = 52.0

[sub_resource type="CylinderMesh" id="cone"]
top_radius = 3.6
bottom_radius = 6.2
height = 52.0
radial_segments = 32
rings = 1
cap_top = false
cap_bottom = false

[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0.10, 0.035, 0.05, 1)
ambient_light_source = 2
ambient_light_color = Color(0.62, 0.40, 0.44, 1)
ambient_light_energy = 0.55
tonemap_mode = 0
fog_enabled = true
fog_light_color = Color(0.36, 0.095, 0.080, 1)
fog_density = 0.0030
fog_sky_affect = 0.0

[node name="Forges" type="Node3D"]
script = ExtResource("region")
nom_zone = "forges"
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
transform = {tr(0,HE+.1,42.)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène écrite',round(time.time()-t0,1))
