"""La grande descente : piste de verre en creux, du haut de la cour du guet jusqu'au camp des pirates.
Importé par region_dunes.py. Fournit aussi le relief du bassin du camp."""
import math, numpy as np
import blocs
from blocs import *
from scipy.interpolate import CubicSpline
PTS=np.array([(217.75,41.2,-136),(217.75,39.7,-150),(213,36.8,-171),(199,33.8,-193),(174,31.2,-207),(145,28.8,-209),(116,26.6,-199),(91,24.6,-213),(62,22.4,-226),(38,20.4,-209),(37,18.4,-181),(55,16.2,-161),(82,14.,-165),(110,11.8,-177),(138,9.2,-170),(162,6.4,-157),(186,3.,-152),(206,.9,-150),(217,.12,-150)])
d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PTS,axis=0),axis=1))];C=CubicSpline(d,PTS,bc_type='natural')
u=np.linspace(0,d[-1],4000);Q=C(u);S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];LONG=S[-1]
def en(s):return np.array([np.interp(s,S,Q[:,k]) for k in range(3)])
def cap(s):
    v=en(min(LONG,s+.6))-en(max(0,s-.6));v[1]=0;return v/np.linalg.norm(v)
VIDES=[(96,106),(214,228),(352,367)]                 # sauts : début et fin
BARRES=[150,262,318]                                  # barres basses : il faut glisser
LARG,CREUX=5.2,2.3
def y_piste(s):
    y=en(s)[1]
    for a,b in VIDES:
        if a-9<s<=a:t=(s-a+9)/9;y+=1.5*t*t          # tremplin
    return y
def devers(s):
    a,b=cap(max(0,s-5)),cap(min(LONG,s+5));return float(np.clip((a[0]*b[2]-a[2]*b[0])*2.1,-.34,.34))
def cadre(s):
    """origine, cap, côté droit et verticale de la piste"""
    p=en(s);p[1]=y_piste(s);h=cap(s);c=np.array([-h[2],0,h[0]]);a=devers(s);haut=np.array([0,1.,0]);return p,h,c*math.cos(a)-haut*math.sin(a),haut*math.cos(a)+c*math.sin(a)
def ecrire_piste(chemin):
    v=[];n=[];t=[];f=[];K=11
    prec=None
    for s in np.arange(0,LONG+.01,1.5):
        for a,b in VIDES:
            if a<s<b:s=None;break
        if s is None:prec=None;continue
        # bords francs aux sauts
        for a,b in VIDES:
            if 0<=a-s<1.5:s=a
            elif 0<=s-b<1.5:s=b
        p,h,c,k=cadre(s);o=len(v)
        plat=1-lisse(LONG-22,LONG-4,s);debut=lisse(2,14,s)
        for i in range(K):
            w=i/(K-1)*2-1;haut=CREUX*abs(w)**2.5*(plat*.92+.08)*(debut*.8+.2);dh=CREUX*2.5*abs(w)**1.5*np.sign(w)*(plat*.92+.08)*(debut*.8+.2)/LARG
            q=p+c*w*LARG+k*haut;m=k-c*dh;m/=np.linalg.norm(m);v.append(q);n.append(m);t.append((w*.5+.5,s/8))
        if prec is not None:
            for i in range(K-1):
                a,b=prec+i,o+i;f+=[(a,b,a+1),(a+1,b,b+1)]
        prec=o
    # sens des faces : la normale doit regarder vers le haut
    a,b,c=(v[k] for k in f[0]);
    if np.cross(b-a,c-a)[1]<0:f=[(i,k,j) for i,j,k in f]
    with open(chemin,'w') as g:
        g.write('o Piste\n'+''.join('v %.3f %.3f %.3f\n'%tuple(q) for q in v)+''.join('vt %.3f %.3f\n'%q for q in t)+''.join('vn %.3f %.3f %.3f\n'%tuple(q) for q in n)+'s 1\n'+''.join('f '+' '.join(f'{k+1}/{k+1}/{k+1}' for k in q)+'\n' for q in f))
    print('piste',round(LONG),'m',len(f),'triangles')
# ---------------------------------------------------------------- relief du bassin du camp
CX0,CX1,CZ0,CZ1=0,360,-292,-120
def relief(x,z):
    base=16+(bruit(x*.045,z*.045)-.5)*9+(bruit(x*.2,z*.2)-.5)*2
    s=np.minimum(boite(x,z,278,-161,64,31,8),boite(x,z,235,-126,4.6,12,2))
    h=base*lisse(0,9,s)
    ss=np.arange(0,LONG,3.);L=np.array([en(q) for q in ss]);f=x.shape;X=x.ravel();Z=z.ravel();D=np.hypot(X[:,None]-L[None,:,0],Z[:,None]-L[None,:,2]);i=D.argmin(1);dm=D.min(1).reshape(f);y=L[i,1].reshape(f)
    creux_=np.interp(np.abs(ss[i]-361),[17,25],[7.,0]).reshape(f)          # place pour le recoin sous la piste
    fond_=y-np.interp(y,[0,1,9],[.5,.8,5.5])-creux_;creuse=fond_+(h-fond_)*lisse(7.5+creux_,20+creux_,dm);h=np.minimum(h,creuse)
    return h
# le puits du forage, l'entrée du conduit d'évacuation et sa trappe de sortie
TROUS=((315,330,-166,-154),(309,315,-148,-145),(333,336,-148,-145))
def trou(x,z):return any(a<x<b and c<z<d for a,b,c,d in TROUS)
def ecrire_bassin(chemin):
    blocs.V.clear();blocs.N.clear();blocs.F.clear()
    xs=np.r_[CX0-.3,np.arange(CX0,CX1+.1,3.),CX1+.3];zs=np.r_[CZ0-.3,np.arange(CZ0,CZ1+.1,3.),CZ1+.3]
    ajoute(xs,zs,lambda x,z:relief(x,z)-6.*((x<CX0)|(x>CX1)|(z<CZ0)),trou)
    ecrire_relief(chemin)
def lacet(h):return math.atan2(-h[0],-h[2])
def travers(p,n,s,x,y,z,m):
    """bloc posé dans le repère de la piste : x en travers (droite), y au-dessus du creux, z le long"""
    q,h,c,k=cadre(s);yaw=math.atan2(-h[0],-h[2]);cx=(x[0]+x[1])/2;cz=(z[0]+z[1])/2;c0=np.array([-h[2],0,h[0]]);o=q+c0*cx+h*cz
    O.append(f'[node name="{nom(n,p)}" type="StaticBody3D" parent="{p}"]\ntransform = {tr(o[0],q[1]+(y[0]+y[1])/2,o[2],yaw)}\nscript = ExtResource("bloc")\ntaille = Vector3({x[1]-x[0]:.4g}, {y[1]-y[0]:.4g}, {z[1]-z[0]:.4g})\nmatiere = {m}\n');return o
def construire():
    g=groupe('GrandeDescente')
    O.append(f'[node name="Piste" type="StaticBody3D" parent="{g}" groups=["piste", "lisse"]]\nscript = ExtResource("terrain")\n\n[node name="Dessin" type="MeshInstance3D" parent="{g}/Piste"]\nmesh = ExtResource("piste")\nmaterial_override = ExtResource("mpiste")\n')
    B(g,'Seuil',(213.5,222),(40.2,41.3),(-138.2,-135.6),COQUE)
    for s in np.arange(16,LONG-40,24):
        if any(a-6<s<b+6 for a,b in VIDES):continue
        p=en(s);sol=float(relief(np.array([p[0]]),np.array([p[2]]))[0])
        if p[1]-sol>3 and not(208<p[0]<226 and -162<p[2]<-138):B(g,'Pylone',(p[0]-.7,p[0]+.7),(sol-2,p[1]-.5),(p[2]-.7,p[2]+.7),SOMBRE)
    for s in BARRES:
        travers(g,'Barre',s,(-6.6,6.6),(1.25,3.6),(-.5,.5),DORE)
        for k in(-1,1):travers(g,'Montant',s,(k*6.6-.4,k*6.6+.4),(-1.5,3.6),(-.5,.5),SOMBRE)
    for a,b in VIDES:                                    # liseré avant chaque saut
        for k in(-1,1):travers(g,'Balise',a-1,(k*5.7-.3,k*5.7+.3),(0,5.5),(-.3,.3),DORE)
    # l'épave traversée : une coque ouverte, en arceaux
    for i,s in enumerate(np.arange(282,312,6)):
        for k in(-1,1):travers(g,'Flanc',s,(k*6.4-.4,k*6.4+.4),(-2,7),(-2.4,2.4),COQUE if i%2 else ROUILLE)
        travers(g,'Toit',s,(-6.8,6.8),(7,7.6),(-2.4,2.4),ROUILLE if i%2 else COQUE)
    # pics à contourner
    for s,x in((68,-2.4),(126,2.2),(180,-2.4),(188,1.8),(246,0),(330,2.4),(338,-2.2),(390,0),(410,-2.6)):
        p,h,c,k=cadre(s);q=p+c*x;O.append(f'[node name="{nom("Pics",g)}" type="Node3D" parent="{g}"]\ntransform = {tr(q[0],q[1]+CREUX*abs(x/LARG)**2.5,q[2])}\nscript = ExtResource("verre")\nrayon = Vector2(1.1, 1.1)\ngrands_pics = true\ndegats = 10.0\n')
    # recoin 1 : une plateforme à côté du premier saut, à gauche
    g2=groupe('S22_CornicheDuSaut');o=travers(g2,'Corniche',107,(-14,-7.6),(-.6,.4),(-7,9),COQUE);travers(g2,'Dossier',107,(-14.6,-14),(-.6,3),(-7,9),ROUILLE);travers(g2,'Bout',107,(-14,-7.6),(.4,3),(9,9.6),ROUILLE)
    sec=[('s22','Corniche du saut',o,107,'eclat')]
    # recoin 2 : sous le troisième saut. On s'y laisse tomber, on remonte de mur en mur
    g3=groupe('S23_SousLaPiste');o3=travers(g3,'Plancher',359,(-5,9.6),(-8.4,-7.6),(-8,16),SOMBRE)
    travers(g3,'Fond',359,(-5,5),(-7.6,-2.6),(15.4,16),SOMBRE)
    travers(g3,'Lame',359,(6.2,6.8),(-7.6,3.6),(6,14),DORE);travers(g3,'Lame',359,(9.6,10.2),(-7.6,4.4),(6,14),DORE)
    sec.append(('s23','Sous la piste',o3,359,'reserve'))
    y0=y_piste
    chemin=[en(s) for s in np.arange(0,LONG,3.)]
    O.append('[node name="Descente" type="Node3D" parent="."]\nscript = ExtResource("descente")\ntrace = PackedVector3Array('+', '.join('%.2f, %.2f, %.2f'%(p[0],y_piste(s),p[2]) for s,p in zip(np.arange(0,LONG,3.),chemin))+')\nvides = PackedVector2Array('+', '.join(f'{a}, {b}' for a,b in VIDES)+')\n')
    return sec
