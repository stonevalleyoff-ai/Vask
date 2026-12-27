"""Le dessin et les briques communes des salles d'épreuve oumées : pierre bleu nuit, joints de lumière, filets d'or, solides qui flottent.
Les salles elles-mêmes sont dans outils/epreuve.py."""
import math, numpy as np
import blocs
from blocs import *
import habillage as ha
from formes import *
NUIT_=['#27324d','#2b3753','#232d46','#2e3b59'];MURS_=['#1f2840','#232d48','#1c2439'];IVOIRE,TURQ_,OR2,OR_='#cdb893','#2f9c9a','#c98a35','#d8963c'
blocs.sol=lambda x,z:np.full(np.shape(x),-500.);DALLES=[];LIBRES=set();MONDE={}
DIRS={'+x':((0,0,-1),(0,1,0),(1,0,0)),'-x':((0,0,1),(0,1,0),(-1,0,0)),'+z':((1,0,0),(0,1,0),(0,0,1)),'-z':((-1,0,0),(0,1,0),(0,0,-1)),'+y':((1,0,0),(0,0,-1),(0,1,0)),'-y':((1,0,0),(0,0,1),(0,-1,0))}
def dalle(n,p,t,d,sol=False):
    x,y,z=[np.array(a,float) for a in DIRS[d]];m=np.stack([x,y,z],1);DALLES.append((np.array(p,float),x,y,z,t))
    O.append(f'[node name="{n}" type="StaticBody3D" parent="Dalles"]\ntransform = Transform3D({", ".join("%g"%v for v in m.ravel())}, {p[0]}, {p[1]}, {p[2]})\nscript = ExtResource("dalle")\ntaille = Vector2({t[0]}, {t[1]})\n'+('au_sol = true\n' if sol else ''))
def sol_troue(g,n,x,y,z,tx,tz,m=SOMBRE):
    """dalle de sol percée : tx, tz = le trou"""
    for a,b in(((x[0],x[1]),(tz[1],z[1])),((x[0],x[1]),(z[0],tz[0])),((x[0],tx[0]),tz),((tx[1],x[1]),tz)):
        if a[1]-a[0]>.05 and b[1]-b[0]>.05:B(g,n,a,y,b,m)
def noeud(p,n,x,y,z,s,props='',yaw=0,genre='Node3D'):O.append(f'[node name="{n}" type="{genre}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\nscript = ExtResource("{s}")\n{props}\n')

def herse(g,n,x,y,z,t):
    """porte fermée, rouge et crème : Bloc.ouvrir() la fait disparaître"""
    O.append(f'[node name="{n}" type="StaticBody3D" parent="{g}"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("bloc")\ntaille = Vector3({t[0]}, {t[1]}, {t[2]})\nmatiere = {FERME}\n')
def v3(p):return f'Vector3({p[0]}, {p[1]}, {p[2]})'
def mobile(g,n,x,y,z,t,regime,course,periode,**k):
    noeud(g,n,x,y,z,'mobile',f'taille = {v3(t)}\nregime = "{regime}"\ncourse = {v3(course)}\nperiode = {periode}\n'+'\n'.join(f'{a} = {b}' for a,b in k.items()),genre='AnimatableBody3D')
def terminaux(x0,x1,y,z,yaw=0,combat=None):
    noeud('.','Sortie',x0,y,z,'terminal','texte = "Retour à la zone d\'essai. Reste devant."',yaw);noeud('.','Debut',x1,y,z,'terminal','texte = "Recommencer les épreuves. Reste devant."',yaw)
    if combat:noeud('.','Combat',*combat,'terminal','texte = "Appeler deux Rôdeurs. Reste devant."',yaw)
# ======================================================================= dessin
def ligne(m,R,cx,cy,w,h,c=TURQ_,z=.006):m.add([pt(R,cx+a*w,cy+b*h,z) for a,b in ha._BB],R[3],c,LUEUR,[(0,1,2),(0,2,3)])
def cadre(m,R,cx,cy,w,h,e,c,z=.006):
    for x,y,a,b in((0,h-e,w,e),(0,-h+e,w,e),(w-e,0,e,h-2*e),(-w+e,0,e,h-2*e)):ligne(m,R,cx+x,cy+y,a,b,c,z)
def cercle(m,R,cx,cy,r,e,c,k=LUEUR,z=.008,nb=28,a0=0.,a1=2*math.pi):
    an=np.linspace(a0,a1,nb+1);P=[pt(R,cx+math.cos(t)*q,cy+math.sin(t)*q,z) for t in an for q in(r-e,r+e)];m.add(P,R[3],c,k,[t for i in range(nb) for t in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2))])
def dessin(ch,k,b):
    r=b.rng;m=ha.coque_(b.gr+'_%d'%(b.o[2]//24));p=min(b.t);n=b.base
    if n=='Colonne':
        R=(b.o-A([0,b.t[1]/2,0]),b.B[:,0],-b.B[:,2],A([0,1.,0]));w,H=b.t[0]/2,b.t[1];tour(m,R,0,0,[(w*1.15,0),(w*1.15,.35),(w*.72,.7),(w*.66,H*.5),(w*.72,H-.7),(w*1.15,H-.35),(w*1.15,H)],'#b7a083',PIERRE,12)
        for y in(1.4,H*.5,H-1.4):tour(m,R,0,0,[(w*.71,y-.07),(w*.80,y-.03),(w*.80,y+.03),(w*.71,y+.07)],TURQ_ if y==H*.5 else OR_,LUEUR if y==H*.5 else PIERRE,12)
        return
    for i,s,R,tu,tv,ep in ha.faces(b):
        if tu<.05 or tv<.05:continue
        if i==1 and s>0 and min(tu,tv)>1.2:                                   # sol : grandes pierres arrondies, joints de lumière
            nx,ny=max(1,round(tu/3.)),max(1,round(tv/3.));L=[((x+.5)/nx*tu-tu/2,(y+.5)/ny*tv-tv/2,tu/nx/2,tv/ny/2) for x in range(nx) for y in range(ny)]
            for x,y,w,h in ha.visibles(ch,k,R,L):
                ligne(m,R,x,y,w,h,'#1c5f64',-.05);plaque(m,R,x,y,w-.03,h-.03,ton(NUIT_[r.integers(4)],r.uniform(.94,1.06)),PIERRE,.05);q=r.random()
                if q<.10:cercle(m,R,x,y,min(w,h)*.62,.035,TURQ_);cercle(m,R,x,y,min(w,h)*.30,.05,OR2)
                elif q<.18:cadre(m,R,x,y,w*.66,h*.66,.03,TURQ_)
                elif q<.24:
                    for t in(-.5,0,.5):ligne(m,R,x+t*w,y,.03,h*.6*(1-abs(t)*.6),TURQ_)
        elif i==1 and s<0 and min(tu,tv)>2:                                   # dessous : gradins, comme un cristal renversé
            for x,y,w,h in ha.visibles(ch,k,R,[(0,0,tu/2,tv/2)]):
                plaque(m,R,x,y,w,h,MURS_[0],PIERRE,.1)
                if n!='Plafond':
                    for z in range(3):pave(m,R,0,0,w*(.78-.22*z),h*(.78-.22*z),1.1,ton(MURS_[z],1.1),PIERRE,.12,1.1*z);cadre(m,R,0,0,w*(.78-.22*z)-.2,h*(.78-.22*z)-.2,.05,TURQ_ if z!=2 else OR2,1.1*(z+1)+.01)
                else:cadre(m,R,0,0,w*.96,h*.96,.05,TURQ_);cadre(m,R,0,0,w*.62,h*.62,.04,OR2)
        else:
            if min(tu,tv)<.5:
                for q in ha.visibles(ch,k,R,[(0,0,tu/2,tv/2)]):plaque(m,R,*q,MURS_[1],PIERRE,.05)
                continue
            nx=max(1,round(tu/3.4));ny=max(1,round(tv/2.6));L=[((x+.5)/nx*tu-tu/2,(y+.5)/ny*tv-tv/2,tu/nx/2,tv/ny/2) for x in range(nx) for y in range(ny)]
            for x,y,w,h in ha.visibles(ch,k,R,L):
                ligne(m,R,x,y,w,h,'#174a52',-.06);plaque(m,R,x,y,w-.02,h-.03,ton(MURS_[r.integers(3)],r.uniform(.94,1.08)),PIERRE,.07);q=r.random()
                if q<.16 and min(w,h)>.8:cadre(m,R,x,y,w*.78,h*.74,.025,TURQ_);cercle(m,R,x,y,min(w,h)*.36,.03,OR2)
                elif q<.26 and min(w,h)>.8:cercle(m,R,x,y,min(w,h)*.70,.03,TURQ_);cercle(m,R,x,y,min(w,h)*.48,.03,TURQ_,a0=.4,a1=4.6);disque(m,R,x,y,min(w,h)*.14,OR_,PIERRE,12,.01)
                elif q<.36:
                    for t in(-.6,-.2,.2,.6):ligne(m,R,x+t*w,y-h*.1,.025,h*(.35+.35*r.random()),TURQ_)
    # filet d'or au bord des sols : on voit où ils s'arrêtent
    if n in('Sol','Corniche','Balcon','Estrade','Moignon') and b.gr not in LIBRES or n=='Estrade':
        R=(b.o+A([0,b.t[1]/2,0]),A([1.,0,0]),A([0,0,-1.]),A([0,1.,0]));w,h=b.t[0]/2,b.t[2]/2
        for x,y,a,c in((0,h-.12,w,.035),(0,-h+.12,w,.035),(w-.12,0,.035,h),(-w+.12,0,.035,h)):
            q=pt(R,x*(1+.3/max(w,.1)),y*(1+.3/max(h,.1)),-.3)
            if not ch.dedans([q],k)[0]:ligne(m,R,x,y,a,c,OR2,.012)
def extra(ch):
    Zc,Zf=MONDE['centre'],MONDE['fin']
    r=np.random.default_rng(3);g=lambda n:ha.MAILLES.setdefault('grand_'+n,M())
    for i,(p,x,y,z,t) in enumerate(DALLES):                                   # la pierre claire : bords ronds, cadre d'or, cercles gravés
        m=g('dalles%d'%(p[2]//40));R=(p,x,y,z);w,h=t[0]/2,t[1]/2;plaque(m,R,0,0,w,h,IVOIRE,PIERRE,.08);S=.035
        for a,b,c,d in((0,h-.16,w-.16,S),(0,-h+.16,w-.16,S),(w-.16,0,S,h-.16),(-w+.16,0,S,h-.16)):pave(m,R,a,b,c,d,.012,'#e0a24a',PIERRE,.004)
        for q in(.34,.62,.88):cercle(m,R,0,0,min(w,h)*q,.018,'#cbb48e',PIERRE,.004)
        for a,b in ha._BB:cercle(m,R,a*(w-.16),b*(h-.16),.16,.05,'#e0a24a',PIERRE,.006,14)
        R2=(p-z*.62,-x,y,-z);plaque(m,R2,0,0,w,h,'#85765f',PIERRE,.1)
    S0=lambda x,y,z:(A([x,y,z],float),A([1.,0,0]),A([0,0,-1.]),A([0,1.,0]))
    # très bas, le plan de lumière : cercles et rayons
    m=g('plan')
    for q,c in((14,OR2),(26,TURQ_),(40,TURQ_),(58,OR2),(80,TURQ_),(108,TURQ_),(140,OR2),(180,TURQ_)):cercle(m,S0(0,-52,Zc),0,0,q,.10+q*.0016,ton(c,.8),nb=56)
    for i in range(24):a=i*math.pi/12;R=dep(S0(0,-52.2,Zc),0,0,0,a);ligne(m,R,101,0,79,.09,ton(TURQ_,.55));
    # arches au-dessus du chemin et du vide
    for z,y,q in MONDE['arches']:
        m=g('arches');P=[A([math.cos(t)*q,y+math.sin(t)*q,z]) for t in np.linspace(-.25,math.pi+.25,30)]
        for i in range(29):
            if i%5==4:continue
            c=(P[i]+P[i+1])/2;t=unit(P[i+1]-P[i]);no=unit(c-A([0,y,z]));bloc(m,c,(t,no,A([0,0,1.])),(np.linalg.norm(P[i+1]-P[i])*.49,.55,.8),['#b7a083','#a58c70','#2b3753'][i%3],PIERRE,.12);bloc(m,c-no*.56,(t,no,A([0,0,1.])),(np.linalg.norm(P[i+1]-P[i])*.42,.03,.10),TURQ_,LUEUR,0)
    # grands anneaux au loin et solides qui flottent
    import mises_en_scene as mi
    for x,y,z,q,c in((-70,8,Zc+26,24,.9),(82,14,Zc-24,30,-.7),(-60,20,Zc-84,22,.4)):mi.anneau_geant(g('loin%d'%(x+100)),(x,y,z),c,q,r,(.05,.14))
    m=g('solides')
    for i in range(46):
        a=r.uniform(0,6.28);q=r.uniform(24,95);x,y,z=math.cos(a)*q,r.uniform(-34,34),Zc+math.sin(a)*q*1.3
        if abs(x)<19 and Zf-3<z<12:continue
        s=r.uniform(.5,2.6);B_=np.linalg.qr(r.normal(size=(3,3)))[0]
        if i%3==0:tour(m,(A([x,y,z]),B_[0],B_[1],B_[2]),0,0,[(0,-s*1.6),(s,0),(0,s*1.6)],['#2b3753','#b7a083'][i%2],PIERRE,4,0,True)
        elif i%3==1:bloc(m,(x,y,z),B_,(s,s,s),NUIT_[i%4],PIERRE,.12*s);R=(A([x,y,z])+B_[2]*s,B_[0],B_[1],B_[2]);cadre(m,R,0,0,s*.7,s*.7,.05*s,TURQ_ if i%2 else OR2,.02)
        else:anneau(m,(A([x,y,z]),B_[0],B_[1],B_[2]),0,0,s*.8,s*1.25,s*.3,['#b7a083','#a58c70'][i%2],PIERRE,16)
    # colonnes de lumière : des filets qui montent du plan jusqu'aux plateformes
    m=g('filets')
    for x,y,z in MONDE['filets']:tube(m,[(x,-52,z),(x,y,z)],.05,TURQ_,LUEUR,4,False)

SCRIPTS=dict(dalle='dalle_portail',interrupteur='interrupteur',eclat='eclat_portail',objet_libre='objet_libre',terminal='terminal',portails='portails',mobile='mobile_oume',chute='bloc_chute',ancre='ancre',memoire='memoire',souvenir='souvenir',oume='petit_oume',code='code_glyphes',glyphe='glyphe',champ='champ_dalles',echo='echo',plaque='plaque_oume',serrure='serrure',temps='moteur_temps',helice='helice',trophee='trophee')
TETE='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/epreuve.gd" id="region"]
[ext_resource type="Script" path="res://scripts/bloc.gd" id="bloc"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/ciel_epreuve.gdshader" id="ciel"]
RESSOURCES
[sub_resource type="ShaderMaterial" id="mciel"]
shader = ExtResource("ciel")

[sub_resource type="Sky" id="sky"]
sky_material = SubResource("mciel")
radiance_size = 2

[sub_resource type="Environment" id="env"]
background_mode = 2
sky = SubResource("sky")
ambient_light_source = 2
ambient_light_color = Color(0.52, 0.66, 0.84, 1)
ambient_light_energy = 0.80
tonemap_mode = 0

[node name="Epreuve" type="Node3D"]
script = ExtResource("region")
PROPS
[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Jour" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.866, 0.354, -0.354, 0, 0.707, 0.707, 0.5, -0.612, 0.612, 0, 40, 0)
light_color = Color(0.86, 0.95, 1, 1)
light_energy = 0.55
shadow_enabled = true
shadow_bias = 0.06
directional_shadow_mode = 1
directional_shadow_max_distance = 60.0

'''
def ecrire(nom,etapes,centre,fin,arches,filets,presse=False):
    """etapes : [reprise (x,y,z), seuil en z, titre, conseil]. arches : (z, y, rayon) ; filets : (x, y du haut, z)"""
    MONDE.update(centre=centre,fin=fin,arches=arches,filets=filets)
    O.append('[node name="Volants" type="Node3D" parent="."]\n');ha.habiller('epreuve_'+nom,lambda x,z:-500.,{'':{}},extra,dessin);txt='\n'.join(O)
    res=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in SCRIPTS.items() if f'ExtResource("{i}")' in txt)+f'[ext_resource type="PackedScene" path="res://scenes/region/epreuve_{nom}_habits.scn" id="habits"]\n'
    if presse:res+='[ext_resource type="PackedScene" path="res://scenes/presse.tscn" id="presse"]\n'
    q=lambda s:'"'+s.replace('"','\\"')+'"'
    props=f'pouvoir = "{nom}"\nreprises = PackedVector3Array('+', '.join('%g'%v for e in etapes for v in e[0])+')\nseuils = PackedFloat32Array('+', '.join('%g'%e[1] for e in etapes)+')\ntitres = PackedStringArray('+', '.join(q(e[2]) for e in etapes)+')\nconseils = PackedStringArray('+', '.join(q(e[3]) for e in etapes)+')\n'
    open(f'scenes/epreuve_{nom}.tscn','w').write(TETE.replace('RESSOURCES',res).replace('PROPS',props)+txt+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(*etapes[0][0])}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',nom,txt.count('[node '),'noeuds')
