"""Fabrique les portes qui séparent les zones : l'encadrement oumé, les vantaux de pierre, la grande porte du temple, les tôles des pirates.
Usage : python3 outils/portes.py   puis   godot --headless -s outils/portes_range.gd
Il faut : pip install manifold3d. Écrit /tmp/portes.json et .bin, rangés dans scenes/region/portes/. Le comportement est dans scripts/porte.gd.
Repère d'une porte : x traverse la porte, z le long des vantaux, y vers le haut ; l'origine est au milieu du seuil."""
import sys,os,json,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
from maconnerie import *
from formes import M as Tas,rep,dep,plaque,pave,bloc,tour as tourne_,rivet,disque,anneau as anneau_,tube,coude,pend,plat,feuille,tache,main_noire,ton,PEINT,NU as METAL,MAT,LUEUR
CREME,CREME2,NUIT,OR=np.array((.66,.57,.43)),np.array((.52,.45,.36)),np.array((.12,.20,.36)),np.array((.80,.56,.20))
MA={}
def grain(P):return np.sin(P[:,0]*3.1+P[:,2]*1.7+np.sin(P[:,1]*2.3))*np.sin(P[:,1]*2.9-P[:,2]*1.3)
def piece(nom,parts,pas=1.2,pli=.7):
    """pierre et métal oumés : couleur dans les points, et ce qui luit tout seul"""
    V,N_,K,F=[],[],[],[];o=0
    for p in parts:
        m,c=p[:2];lu=p[2] if len(p)>2 else 0.;a,b,q=sortir(m,pas,0,pli=pli);t=grain(a);V.append(a);N_.append(b);K.append(np.c_[np.clip(np.array(c)*(.94+.12*(t[:,None]>.1)),0,1),np.full(len(a),lu)]);F.append(q+o);o+=len(a)
    V=np.concatenate(V);MA[nom]=dict(v=V,n=np.concatenate(N_),c=np.concatenate(K),u=np.c_[np.zeros(len(V)),-np.ones(len(V))],f=np.concatenate(F))
def arche(l,h,r,n=8,bas=0.):
    """contour (z,y) d'une ouverture : demi-largeur l, hauteur h, coins du haut arrondis"""
    p=[(-l,bas),(l,bas)]
    for i in range(n+1):a=math.pi/2*i/n;p.append((l-r+r*math.cos(a),h-r+r*math.sin(a)))
    for i in range(n+1):a=math.pi/2+math.pi/2*i/n;p.append((-l+r+r*math.cos(a),h-r+r*math.sin(a)))
    return p
def ext(cs,x0,x1):
    """une forme dessinée en (z,y), épaisse de x0 à x1"""
    return cs.extrude(x1-x0).transform(np.array([[0,0,1,x0],[0,1,0,0],[1,0,0,0]],float))
def forme2(p):return CS([np.array(p if aire(p)>0 else p[::-1],float)])
def adouci(cs,e,q=((.0,-.20),(.06,-.09),(.14,-.03),(.24,0.))):
    """plaque aux bords ronds : e = demi-épaisseur"""
    return somme([ext(cs.offset(d,m3.JoinType.Round,2.,16) if d else cs,-e+a,e-a) for a,d in q])
def soleil(r0,r1,n,x):return somme([M.batch_hull([bo((-x,x),(r0,r0+.02),(-.075,.075)),bo((-x,x),(r1,r1+.02),(-.012,.012))]).rotate((a*360/n,0,0)) for a in range(n)])
def couronne(r0,r1,x,n=48):return (cy(0,0,-x,x,r1,n=n)-cy(0,0,-2,2,r0,n=n)).rotate((0,0,90))
# ================================================================ la porte oumée : ouverture de 4,6 m sur 5
L_,H_=2.3,5.
def cadre(nom,l,h,r,le,he,re_,e,sommet=True):
    ouv_=forme2(arche(l,h,r,bas=-1.2));dehors=forme2(arche(le,he,re_,bas=-.6))
    creux=[ext(ouv_,-3,3)]                                   # l'ouverture s'évase un peu vers le dehors
    for a,d in((.05,.16),(.12,.07),(.20,.02)):o=ouv_.offset(d,m3.JoinType.Round,2.,16);creux+=[ext(o,-3,-e+a),ext(o,e-a,3)]
    corps=adouci(dehors,e)-somme(creux)
    bande=lambda a,b,x:ext(ouv_.offset(b,m3.JoinType.Round,2.,20)-ouv_.offset(a,m3.JoinType.Round,2.,20),-x,x)^bo((-3,3),(-.02,50),(-50,50))
    or_=bande(.34,.46,e+.035);nuit=bande(.62,1.02 if le-l>1.6 else .80,e+.02)
    P=[(corps,CREME),(nuit,NUIT),(or_,OR)]
    if sommet:
        y=(h+he)/2+.10;R=min(.92,(he-h)*.36)
        P+=[(cy(0,0,-e-.10,e+.10,R,n=40).rotate((0,0,90)).translate((0,y,0)),CREME2),(couronne(R*.72,R*.88,e+.15).translate((0,y,0)),OR),(cy(0,0,-e-.13,e+.13,R*.66,n=36).rotate((0,0,90)).translate((0,y,0)),NUIT),(soleil(R*.24,R*.60,12,e+.16).translate((0,y,0)),OR)]
        g=[]
        for s in(-1,1):
            for q in range(3):g.append(cy(0,0,-e-.06,e+.06,.13,n=20).rotate((0,0,90)).translate((0,1.0+q*1.5,s*(l+.82))))
        P.append((somme(g),OR))
    # le seuil : une marche plate, en pente douce des deux côtés
    s=M.batch_hull([bo((-e,e),(-.3,.06),(-l-.3,l+.3)),bo((-e-.7,e+.7),(-.3,-.16),(-l-.3,l+.3))]);P+=[(s,CREME2),(bo((-.10,.10),(-.1,.075),(-l,l)),OR)]
    piece(nom,P,1.5)
def vantaux(nom,l,h,ep,yd,rd,pas=1.2,rayons=16):
    """deux vantaux, bord de rencontre en z=0. Le disque central tient au vantail droit"""
    for s,c in((1,'d'),(-1,'g')):
        f=lambda m:m if s>0 else m.mirror((0,0,1));dem=bo((-3,3),(-1,h+2),(.0,l+.6));pl=forme2([(.015,-.04),(l+.45,-.04),(l+.45,h+.35),(.015,h+.35)])
        corps=adouci(pl,ep,((.0,-.09),(.03,-.04),(.07,0.)))
        # panneaux creusés, laissés en bleu nuit
        pan=somme([bo((-3,3),(a,b),(.42,l-.02)) for a,b in((.45,yd-rd*1.75),(yd+rd*1.75,h-.40)) if b-a>.5]);creux=(pan^bo((ep-.07,3),(-1,h+2),(-9,9)))+(pan^bo((-3,-ep+.07),(-1,h+2),(-9,9)));corps=corps-creux
        bord=bo((-ep-.045,ep+.045),(.0,h+.3),(.012,.17));cerc=(couronne(rd*1.38,rd*1.56,ep+.05)+couronne(rd*1.12,rd*1.18,ep+.04)).translate((0,yd,0))^dem;ray=somme([M.batch_hull([bo((-ep-.045,ep+.045),(rd*1.62,rd*1.64),(-.07*rd,.07*rd)),bo((-ep-.045,ep+.045),(rd*2.15,rd*2.17),(-.012,.012))]).rotate((a*360/rayons,0,0)) for a in range(rayons)]).translate((0,yd,0))^bo((-3,3),(.2,h),(.03,l+.4))
        fond=(pan^bo((-ep+.055,ep-.055),(-1,h+2),(-9,9)))
        P=[(f(corps),CREME),(f(fond),NUIT),(f(bord+cerc+ray),OR)]
        for a,b in((.45,yd-rd*1.75),(yd+rd*1.75,h-.40)):
            if b-a>.9:
                m=(a+b)/2;P.append((f(somme([bo((-ep-.0,ep+.0),(m+k*.32*rd-.035,m+k*.32*rd+.035),(.62,l-.22)) for k in(-1,0,1)])),OR))
        piece(f'{nom}_{c}',P,pas)
        lu=somme([bo((-ep-.062,ep+.062),(.35,h),(.062,.112)),((couronne(rd*1.24,rd*1.31,ep+.055)).translate((0,yd,0))^dem)]);piece(f'{nom}_lueur_{c}',[(f(lu),(1,1,1))],pas)
    d=ep+.12;piece(f'{nom}_disque',[(cy(0,0,-d,d,rd,n=48).rotate((0,0,90)),CREME2),(couronne(rd*.84,rd*1.02,d+.04),OR),(cy(0,0,-d-.03,d+.03,rd*.80,n=44).rotate((0,0,90)),NUIT),(soleil(rd*.36,rd*.74,12,d+.055),OR),(couronne(rd*.26,rd*.33,d+.07),OR)],.8)
    piece(f'{nom}_coeur',[(M.sphere(rd*.24,20).scale((1.0,1,1)).translate((s*(d+.02),0,0)),(1,1,1)) for s in(-1,1)],.6)
cadre('oume_cadre',L_,H_,.9,4.75,7.9,1.6,.9);vantaux('oume',L_,H_,.28,2.55,.74)
# ================================================================ la grande porte du temple : 11,4 m sur 11,6
cadre('grande_cadre',5.7,11.6,.5,7.0,13.0,.6,1.28,False);vantaux('grande',5.7,11.6,.40,6.2,1.75,2.2,20)
# ================================================================ la porte des pirates : des tôles sur une porte oumée
BLEU,CR,ORA,ROU,NOI,AC,CUI='#3a4a66','#d8c49a','#c8703a','#a95c39','#1d1e24','#7f8793','#6b3a2b'
def garder(nom,m):P,N,C,U,W,F=m.fini();MA[nom]=dict(v=P,n=N,c=C,u=U,w=W,f=F,decor=1)
def face(s,z0=0.):return (np.array([s*.0,0.,z0]),np.array([0,0,-s*1.]),np.array([0,1.,0]),np.array([s*1.,0,0]))      # u va vers -z du côté +x
def vantail_pirate(s):
    r=np.random.default_rng(5 if s>0 else 8);m=Tas();l=L_+.42;X,Y,Z=np.eye(3);bloc(m,(0,2.62,s*(l/2+.01)),(X,Y,Z),(.17,2.68,l/2),NOI,PEINT,.03)
    for c in(1,-1):
        R=(np.array([c*.17,0,s*l/2]),np.array([0,0,-c*1.]),Y,X*c);q=l/2;k=-c*s                    # k : u du côté du bord de rencontre... vers l'extérieur
        # tôles rapportées, de tailles différentes, qui se chevauchent
        for y0,y1,a,b,co,z in((.0,1.55,-1,1,BLEU,.0),(1.50,2.9,-1,.12,CR,.02),(1.62,3.05,.05,1,ROU,.035),(2.95,4.3,-1,1,BLEU,.0),(4.22,5.28,-1,.35,ORA,.03),(4.30,5.28,.30,1,'#4a5a70',.015)):
            pave(m,R,(a+b)/2*q*.98,(y0+y1)/2,(b-a)/2*q*.98,(y1-y0)/2,.05+z*.6,ton(co,r.uniform(.94,1.06)),PEINT,.025,z)
            for t in np.linspace(-.88,.88,5):
                for v in(y0+.10,y1-.10):rivet(m,R,((a+b)/2+t*(b-a)/2)*q*.98,v,.04,AC,METAL,z+.05+z*.6)
        # nervures : deux fers en travers, un montant au bord de rencontre
        for y in(.42,2.92,4.95):pave(m,R,0,y,q*.99,.10,.15,AC,PEINT,.03,.05)
        e=k*q                                                                                 # côté de la rencontre : u de z=0
        for i in range(11):pave(m,R,e*.90,.24+i*.475,q*.10,.235,.17,CR if i%2 else NOI,PEINT,.02,.05)
        # chaîne et hublot
        an=k*-1*q*.45
        if s>0:anneau_(m,R,an,3.65,.30,.46,.12,AC,PEINT,14,.06);disque(m,R,an,3.65,.31,'#2b3140',MAT,14,.09)
        else:
            for i in range(3):pave(m,R,an,3.45+i*.22,.42,.045,.05,NOI,MAT,.01,.06)
    # la main noire, coupée en deux par la rencontre
    for c in(1,-1):
        R=(np.array([c*.285,2.30,0.]),np.array([0,0,-c*1.]),Y,X*c);t=Tas();main_noire(t,R,0,0,1.55,'#14141a',.0,.06);P,N,C,U,W,F=t.fini()
        # on garde les triangles du bon côté, découpés au bord
        o=[]
        for f in F:
            p=P[f];d=p[:,2]*s;k_=d>0
            if k_.all():o.append(p)
            elif k_.any():
                q_=[]
                for i in range(3):
                    a,b=p[i],p[(i+1)%3];da,db=d[i],d[(i+1)%3]
                    if da>0:q_.append(a)
                    if da*db<0:q_.append(a+(b-a)*da/(da-db))
                for i in range(1,len(q_)-1):o.append(np.array([q_[0],q_[i],q_[i+1]]))
        if o:P_=np.concatenate(o);m.add(P_,R[3],'#14141a',MAT,np.arange(len(P_)).reshape(-1,3))
    return m
for s,c in((1,'d'),(-1,'g')):garder(f'pirate_{c}',vantail_pirate(s))
# ce qu'ils ont vissé sur l'encadrement
m=Tas();X,Y,Z=np.eye(3);r=np.random.default_rng(3)
for c in(1,-1):
    R=(np.array([c*.93,0,0.]),np.array([0,0,-c*1.]),Y,X*c)
    for s in(-1,1):
        pave(m,R,s*2.62,2.6,.20,2.6,.16,ROU,PEINT,.03)
        for y in(.5,1.7,2.9,4.1):pave(m,R,s*2.95,y,.62,.09,.11,AC,PEINT,.02);[rivet(m,R,s*2.95+t*.45,y,.05,'#a8adb5',METAL,.11) for t in(-1,1)]
    pave(m,R,0,5.32,2.95,.26,.20,ROU,PEINT,.03);[rivet(m,R,t,5.32,.06,AC,METAL,.20) for t in np.linspace(-2.6,2.6,8)]
    for a in(-1.7,1.55):R2=dep(R,a,5.95,.16,.10*np.sign(a));pave(m,R2,0,0,.95,.52,.06,CR if a<0 else BLEU,PEINT,.03)
    main_noire(m,dep(R,-1.7,5.93,.16,-.1),0,0,.42,'#14141a',.075)
    # câbles et une lampe de chantier
    for a,b,f in(((-2.9,5.0),(-.2,5.62),.35),((.2,5.62),(2.9,4.9),.4),((-3.5,.3),(-3.3,5.6),-.0)):tube(m,pend(R[0]+R[1]*a[0]+Y*a[1]+R[3]*.26,R[0]+R[1]*b[0]+Y*b[1]+R[3]*.26,f,8),.05,NOI,MAT,6)
    tourne_(m,(R[0]+Y*5.62+R[3]*.2,R[1],R[2],R[3]),0,0,[(.20,0),(.20,.12),(.12,.20)],AC,PEINT,12)
garder('pirate_cadre',m)
# le boîtier à arracher : centré, sa face regarde +x
m=Tas();R=(np.zeros(3),np.array([0,0,-1.]),Y,X);bloc(m,(0,0,0),(X,Y,Z),(.13,.52,.40),ORA,PEINT,.035);R=(np.array([.13,0,0]),)+R[1:]
pave(m,R,0,.12,.30,.28,.03,CR,PEINT,.02);main_noire(m,R,0,.12,.21,'#14141a',.045)
for s in(-1,1):tube(m,coude([(.13,-.30,s*.24),(.26,-.30,s*.24),(.26,-.30,0)],.06),.035,AC,METAL,6)
for a,b in((-1,-1),(1,-1),(-1,1),(1,1)):rivet(m,R,a*.33,b*.45,.045,AC,METAL)
garder('pirate_boitier',m)
m=Tas()                                             # les fils qui restent au mur
for i in range(5):
    a=np.array([.0,.25-.12*i,(-.2,.12,-.05,.2,.0)[i]]);b=a+np.array([.28+.05*(i%2),-.18+.10*(i%3),(.12,-.1,.16,-.06,-.14)[i]]);tube(m,[a,(a+b)/2+np.array([.05,-.10,0]),b],.022,(ORA,BLEU,CR,NOI,'#7a2f28')[i],MAT,5)
bloc(m,(-.02,0,0),(X,Y,Z),(.02,.40,.30),NOI,MAT,.01);garder('pirate_fils',m)
if __name__=='__main__':
    J={}
    with open('/tmp/portes.bin','wb') as h:
        def ec(a,t):o=h.tell();h.write(np.ascontiguousarray(a,dtype=t).tobytes());return o
        for n,q in MA.items():J[n]=dict(n=len(q['v']),nf=len(q['f']),v=ec(q['v'],'f4'),nr=ec(q['n'],'f4'),c=ec(q['c'],'f4'),u=ec(q['u'],'f4'),f=ec(q['f'],'i4'),**({'w':ec(q['w'],'f4')} if 'w' in q else {}))
    json.dump(J,open('/tmp/portes.json','w'));print({n:len(q['f']) for n,q in MA.items()})
