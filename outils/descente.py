"""La descente vers le camp des pirates : une vallée de dunes où le verre fondu a coulé.
Rien n'est construit : c'est le relief qui apprend à glisser. Le verre des pentes emporte Soren, le sable des replats le freine.
1. un versant doux et large ; 2. une cuvette qui tourne, dont les bords se remontent avec de l'élan ;
3. une pente qui finit en crête au-dessus d'une crevasse ; 4. un rocher tombé en travers, à passer couché ;
5. le grand versant, où tout se mélange, avec des drones.
Importé par region_dunes.py. Fournit aussi le relief du bassin du camp."""
import math, numpy as np
import blocs
from blocs import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
# ---------------------------------------------------------------- tracé, vu du dessus
XZ=np.array([(202,-178),(192,-190),(178,-201),(161,-207.5),(143,-208.5),(125,-203),(111,-191.5),(104.5,-176),(110,-160.5),(126,-151.5),(149,-148.5),(175,-149),(199,-150),(216,-150)],float)
_d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(XZ,axis=0),axis=1))];_C=CubicSpline(_d,XZ,bc_type='natural');_Q=_C(np.linspace(0,_d[-1],4000));S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_Q,axis=0),axis=1))];LONG=float(S[-1])
# ---------------------------------------------------------------- profil : (longueur, verre, dénivelé)
COUPES=[('epaule',14,0,-.3),('versant',27,1,-6.2),('replat',11,0,.3),('cuvette',44,1,-9.),('replat',10,0,.2),('crete',19,1,-6.6),('crevasse',8,0,-1.6),('replat',9,0,.1),('rocher',29,1,-6.),('replat',8,0,.1),('grand',58,1,-11.6),('plage',99,0,0)]
B_={};_s=0.;_y=40.6;ps=[0.];py=[_y]
for n,l,v,dy in COUPES:
    if n=='plage':l=LONG-_s
    B_.setdefault(n,[]).append((_s,_s+l));_s+=l;_y+=dy;ps.append(_s);py.append(_y)
_t=np.arange(0,LONG+.01,.5);_Y=gaussian_filter1d(np.interp(_t,ps,py),2.6,mode='nearest')
CREV=B_['crevasse'][0];CREV2=(B_['grand'][0][0]+37,B_['grand'][0][0]+42.5)          # la grande, puis une plus petite dans le grand versant
ROCHERS=[B_['rocher'][0][0]+19,B_['grand'][0][0]+22]                                # à passer couché
PROF=13.
def fond(s):
    """hauteur du sol au milieu de la vallée"""
    y=np.interp(s,_t,_Y)
    for a,b in(CREV,CREV2):
        t=np.clip((s-a+7)/7,0,1);y=y+np.where(s<=a,1.5*t*t,0)                      # la crête : la pente se relève avant le vide
        y=y-(PROF if a==CREV[0] else 9.)*lisse(a-.1,a+1.1,s)*(1-lisse(b-1.1,b+.1,s))
    return y
def verre(s):
    m=0.*s
    for i,(n,l,v,dy) in enumerate(COUPES):
        if v:m=np.maximum(m,lisse(ps[i]-1.5,ps[i]+1.5,s)*(1-lisse(ps[i+1]-1.5,ps[i+1]+1.5,s)))
    return m
def larg(s):a,b=B_['cuvette'][0];return 8.5+3.5*lisse(a-6,a+12,s)*(1-lisse(b-10,b+6,s))
def en(s):s=float(np.clip(s,0,LONG));return np.array([np.interp(s,S,_Q[:,0]),float(fond(np.array(s))),np.interp(s,S,_Q[:,1])])
def cap(s):
    v=en(min(LONG,s+.8))-en(max(0,s-.8));v[1]=0;return v/np.linalg.norm(v)
def droite(s):h=cap(s);return np.array([-h[2],0,h[0]])
# ---------------------------------------------------------------- relief du bassin du camp
CX0,CX1,CZ0,CZ1=0,360,-292,-120
_e=np.arange(0,LONG+.01,1.);_X=np.interp(_e,S,_Q[:,0]);_Z=np.interp(_e,S,_Q[:,1]);_YE=np.interp(_e,_t,_Y);_H=np.stack([cap(q) for q in _e])
CORNICHE=B_['cuvette'][0][0]+25                                                    # la corniche de la cuvette, sur le bord extérieur
def repere(x,z):
    """distance au milieu, abscisse le long, côté (positif = à droite), hauteur moyenne des environs"""
    f=np.shape(x);X=np.ravel(x)[:,None]-_X;Z=np.ravel(z)[:,None]-_Z;D2=X*X+Z*Z;i=D2.argmin(1);k=np.arange(len(i));dx,dz=X[k,i],Z[k,i];h=_H[i];long=dx*h[:,0]+dz*h[:,2];lat=-dx*h[:,2]+dz*h[:,0]
    w=1/(D2+4.)**3;yc=(w*_YE).sum(1)/w.sum(1);s=np.clip(_e[i]+long,-9,LONG);bout=(i==0)&(long<0)
    return np.sqrt(D2[k,i]).reshape(f),s.reshape(f),np.where(bout,np.hypot(lat,long)*np.sign(lat),lat).reshape(f),yc.reshape(f)
def relief(x,z,masque=False):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    base=16+(bruit(x*.045,z*.045)-.5)*9+(bruit(x*.2,z*.2)-.5)*2;camp_=lisse(0,9,np.minimum(boite(x,z,278,-161,64,31,8),boite(x,z,235,-126,4.6,12,2)))
    d,s,lat,yc=repere(x,z);L=larg(s)+(bruit(x*.13+3,z*.13)-.5)*3.;a=np.abs(lat);s0=np.maximum(s,0.)
    creux=np.interp(s0,[B_['cuvette'][0][0]-4,B_['cuvette'][0][0]+10,B_['cuvette'][0][1]-8,B_['cuvette'][0][1]+4],[.6,2.6,2.6,.6])
    # les crevasses se referment sur les bords
    y=np.interp(s0,_t,_Y);f=fond(s0);fuit=8.*((lat>0)&(s0<CREV[1]+2));ouvert=1-lisse(L+2+fuit,L+6+fuit,a);y=y+(f-y)*np.where(f<y,ouvert,1-lisse(L-1,L+4,a))
    sol=y+creux*(a/L)**2
    bord=np.interp(s0,[0,14,LONG-40,LONG-15],[4.5,8.5,8.5,6.]);grain=(bruit(x*.16,z*.16)-.5)*2.4*lisse(L-1,L+7,a)
    sol=sol+(bord*lisse(L-.5,L+8.5,a)+grain)*(1-np.clip((np.interp(s0,_t,_Y)-y)/6,0,1)*(lat>0))      # la crevasse entaille le bord droit
    # la corniche : un replat sur le bord extérieur de la cuvette, qu'on n'atteint qu'avec de l'élan
    k=(1-lisse(7.,9.5,np.abs(s0-CORNICHE)))*lisse(L+1.6,L+3.,lat)*(1-lisse(L+9.5,L+12.5,lat));sol=sol+(np.interp(CORNICHE,_t,_Y)+4.8-sol)*k
    loin_=yc+bord+grain;h=sol+(loin_-sol)*lisse(L+7+fuit,L+15+fuit*.6,a)
    h=h+(base-h)*np.maximum(lisse(28,60,d),lisse(-135,-122,z));h=h*camp_
    # rien ne dépasse à travers le fuselage
    ax,az,bx,bz=217.6,-137.6,201.6,-178.5;t=np.clip(((x-ax)*(bx-ax)+(z-az)*(bz-az))/((bx-ax)**2+(bz-az)**2),0,1);e=np.hypot(x-ax-t*(bx-ax),z-az-t*(bz-az));h=np.minimum(h,37.5+2.8*lisse(.84,.97,t)+3.*np.maximum(0,e-5.5)+30*(t>.985))
    if not masque:return h
    # le verre a coulé : son bord n'est jamais droit
    onde=(bruit(x*.21+9,z*.21)-.5)*7.+(bruit(x*.5,z*.5+4)-.5)*2.;m=verre(np.clip(s0+onde,0,LONG))*(1-lisse(L+2+onde*.5,L+5+onde*.5,a))*(s>-1)*camp_;return h,np.clip(m,0,1),lat
# le puits du forage, l'entrée du conduit d'évacuation et sa trappe de sortie
TROUS=((315,330,-166,-154),(309,315,-148,-145),(333,336,-148,-145))
def trou(x,z):return any(a<x<b and c<z<d for a,b,c,d in TROUS)
def ecrire_bassin(sable,coulee):
    """deux maillages qui se touchent : le sable, et le verre qui glisse. Mailles fines dans la vallée, larges ailleurs"""
    ax=lambda a,b,p:np.arange(a,b+.01,p)
    xs=np.unique(np.r_[CX0-.3,ax(CX0,84,3.),ax(84,216,1.5),ax(216,CX1,3.),CX1+.3]);zs=np.unique(np.r_[CZ0-.3,ax(-292,-229,3.),ax(-229,-133,1.5),ax(-133,CZ1,1.5)[::2],CZ1+.3])
    F_=lambda x,z:relief(x,z)-6.*((x<CX0)|(x>CX1)|(z<CZ0));X,Z=np.meshgrid(xs,zs);H,M,LAT=relief(X,Z,True);H=F_(X,Z);e=.6;nx=-(F_(X+e,Z)-F_(X-e,Z))/(2*e);nz=-(F_(X,Z+e)-F_(X,Z-e))/(2*e);l=np.sqrt(nx**2+nz**2+1)
    n=len(xs);G_=([],[]);
    for j in range(len(zs)-1):
        for i in range(n-1):
            if trou((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2):continue
            a=j*n+i;b=a+n;m=(M[j,i]+M[j,i+1]+M[j+1,i]+M[j+1,i+1])/4;g=G_[1 if m>.5 else 0]
            # couper chaque case dans le sens qui suit le mieux le relief
            if abs(H[j,i]-H[j+1,i+1])<abs(H[j,i+1]-H[j+1,i]):g+=[(a,b,b+1),(a,b+1,a+1)]
            else:g+=[(a,b,a+1),(a+1,b,b+1)]
    P=np.stack([X,H,Z],-1).reshape(-1,3);N_=np.stack([nx/l,1/l,nz/l],-1).reshape(-1,3);U=np.stack([M,LAT],-1).reshape(-1,2)
    for g,nom_,ch in((G_[0],'Bassin',sable),(G_[1],'Coulee',coulee)):
        u=np.unique(np.array(g));r=np.zeros(len(P),int);r[u]=np.arange(len(u))+1
        with open(ch,'w') as f:f.write(f'o {nom_}\n'+''.join('v %.2f %.3f %.2f\n'%tuple(q) for q in P[u])+''.join('vt %.3f %.2f\n'%tuple(q) for q in U[u])+''.join('vn %.3f %.3f %.3f\n'%tuple(q) for q in N_[u])+'s 1\n'+''.join('f '+' '.join(f'{r[k]}/{r[k]}/{r[k]}' for k in t)+'\n' for t in g))
        print(nom_,len(u),'points',len(g),'triangles')
def lacet(h):return math.atan2(-h[0],-h[2])
def travers(p,n,s,x,y,z,m,yaw=0.,tan=0.):
    """bloc posé dans le repère de la vallée : x en travers (droite), y au-dessus du sol, z le long"""
    q=en(s);h=cap(s);c0=droite(s);o=q+c0*(x[0]+x[1])/2+h*(z[0]+z[1])/2
    O.append(f'[node name="{nom(n,p)}" type="StaticBody3D" parent="{p}"]\ntransform = {tr(o[0],q[1]+(y[0]+y[1])/2,o[2],lacet(h)+yaw,1,tan)}\nscript = ExtResource("bloc")\ntaille = Vector3({x[1]-x[0]:.4g}, {y[1]-y[0]:.4g}, {z[1]-z[0]:.4g})\nmatiere = {m}\n');return o
def aiguille(p,s,lat,h,r):q=en(s)+droite(s)*lat;aig(p,q[0],q[2],h,r,float(relief(q[0],q[2])))
def construire():
    g=groupe('GrandeDescente')
    O.append(f'[node name="Coulee" type="StaticBody3D" parent="{g}" groups=["verre"]]\nscript = ExtResource("terrain")\n\n[node name="Dessin" type="MeshInstance3D" parent="{g}/Coulee"]\nmesh = ExtResource("coulee")\nmaterial_override = SubResource("mdune")\n')
    # un fuselage tombé fait le pont entre la cour et l'épaule de la dune
    B(g,'Seuil',(213.5,222),(40.2,41.3),(-138.6,-135.6),COQUE);a=np.array([217.6,-137.6]);b=np.array([201.6,-178.5]);m=(a+b)/2;l=float(np.hypot(*(b-a)));yaw=math.atan2(-(b-a)[0],-(b-a)[1]);c=np.array([math.cos(yaw),-math.sin(yaw)])
    def pont(n,x,y,long,m_):
        q=m+c*(x[0]+x[1])/2;O.append(f'[node name="{nom(n,g)}" type="StaticBody3D" parent="{g}"]\ntransform = {tr(q[0],(y[0]+y[1])/2,q[1],yaw)}\nscript = ExtResource("bloc")\ntaille = Vector3({x[1]-x[0]:.4g}, {y[1]-y[0]:.4g}, {long:.4g})\nmatiere = {m_}\n')
    pont('Fuselage',(-2.6,2.6),(40.3,41.2),l,COQUE);pont('Flanc',(-3.,-2.6),(40.3,42.3),l-3,ROUILLE);pont('Flanc',(2.6,3.),(40.3,42.3),l-3,ROUILLE)
    for t in(.12,.34,.56,.78):
        q=a+(b-a)*t;O.append(f'[node name="{nom("Cote",g)}" type="StaticBody3D" parent="{g}"]\ntransform = {tr(q[0],45.6,q[1],yaw)}\nscript = ExtResource("bloc")\ntaille = Vector3(6.6, 0.5, 0.6)\nmatiere = {SOMBRE}\n')
        for k in(-1,1):w=q+c*k*3.05;O.append(f'[node name="{nom("Cote",g)}" type="StaticBody3D" parent="{g}"]\ntransform = {tr(w[0],43,w[1],yaw)}\nscript = ExtResource("bloc")\ntaille = Vector3(0.5, 5.4, 0.6)\nmatiere = {SOMBRE}\n')
    # les rochers tombés en travers : une dalle calée entre les deux bords, le dessous à 1,3 m
    for i,s in enumerate(ROCHERS):
        travers(g,'Rocher',s,(-13.5,1.5),(1.32,4.6),(-1.5,1.7),ROCHE,.07);travers(g,'Rocher',s,(-1.,13.5),(1.36,4.),(-1.3,1.4),ROCHE,-.09);travers(g,'Rocher',s,(-6.,4.),(3.8,6.),(-1.,1.6),ROCHE,.3)
        for lat,h,r in((-12.5,9,1.9),(12.8,11,2.1),(-9.8,5,1.1)):aiguille(g,s+1.2,lat,h,r)
    # pointes de verre : de plus en plus serrées
    v=B_['versant'][0][0];cu=B_['cuvette'][0][0];gr=B_['grand'][0][0]
    for s,lat,h,r in((v+4,-10.5,12,1.8),(v+13,10.8,15,2.2),(cu+4,-10,9,1.5),(cu+31,11.5,14,2),(cu+39,-4.4,6,1.),(B_['crete'][0][0]+3,9.6,11,1.7),(B_['crete'][0][0]+15,-9.8,13,2.),(B_['rocher'][0][0]+7,5.8,6.5,1.1),
        (gr+7,-3.2,7,1.1),(gr+12,4.4,8,1.2),(gr+31,-.6,7.5,1.15),(gr+50,-4.8,8,1.2),(gr+52,4.2,6.5,1.),(LONG-22,-11,16,2.4),(LONG-26,11.5,13,2.),(8,-10.5,10,1.6)):aiguille(g,s,lat,h,r)
    # recoin 1 : la corniche de la cuvette
    q=en(CORNICHE)+droite(CORNICHE)*(larg(CORNICHE)+6.3);q[1]=float(relief(q[0],q[2]));g2=groupe('S22_CornicheDeLaCuvette');w=q+droite(CORNICHE)*3.4;aig(g2,w[0],w[2],9,1.6,float(relief(w[0],w[2])))
    sec=[('s22','Corniche de la cuvette',q,CORNICHE,'eclat')]
    # recoin 2 : dans la crevasse, une niche côté droit. On s'y laisse tomber, on remonte entre deux lames
    a_,b_=CREV;s3=(a_+b_)/2;g3=groupe('S23_DansLaCrevasse');y0=float(np.interp(a_,_t,_Y))-float(fond(np.array(s3)));bas_=y0-6.6
    o3=travers(g3,'Plancher',s3,(3.6,16.),(bas_-1,bas_),(-5.6,5.6),SOMBRE);travers(g3,'Fond',s3,(15.4,16.),(bas_,bas_+8.5),(-5.6,5.6),ROCHE);travers(g3,'Toit',s3,(9.4,16.),(bas_+3.2,bas_+4.),(-5.6,1.),ROCHE)
    for z in((-6.2,-5.6),(5.6,6.2)):travers(g3,'Paroi',s3,(8.,16.),(bas_-1,bas_+(4. if z[0]<0 else 8.)),z,ROCHE)
    travers(g3,'Lame',s3,(3.8,4.4),(bas_,bas_+7.9),(-.8,3.2),DORE);travers(g3,'Lame',s3,(7.4,8.),(bas_,bas_+8.7),(-.8,3.2),DORE)
    o=en(s3)+droite(s3)*12.5;o[1]=float(np.interp(a_,_t,_Y))-6.6;l_=en(s3)+droite(s3)*11;O.append(f'[node name="Lueur" type="OmniLight3D" parent="{g3}"]\ntransform = {tr(l_[0],o[1]+2.2,l_[2])}\nlight_color = Color(0.55, 1, 0.85, 1)\nlight_energy = 2.4\nomni_range = 12\nshadow_enabled = false\n')
    sec.append(('s23','Dans la crevasse',o,s3,'reserve'))
    rep=[1.]+[a+2.5 for n in('replat',) for a,b in B_[n]];chemin=[en(s) for s in np.arange(0,LONG,3.)];Y3=[float(np.interp(s,_t,_Y)) for s in np.arange(0,LONG,3.)]
    O.append('[node name="Descente" type="Node3D" parent="."]\nscript = ExtResource("descente")\ntrace = PackedVector3Array('+', '.join('%.2f, %.2f, %.2f'%(p[0],y,p[2]) for p,y in zip(chemin,Y3))+')\nreperes = PackedFloat32Array('+', '.join('%.1f'%r for r in rep)+')\ncrevasses = PackedVector2Array(%.1f, %.1f, %.1f, %.1f)\nrochers = PackedFloat32Array(%.1f, %.1f)\n'%(*CREV,*CREV2,*ROCHERS))
    return sec
if __name__=='__main__':
    print('long',round(LONG),{k:[(round(a),round(b)) for a,b in v] for k,v in B_.items()},'fin y',py[-1])
