"""Les monuments de la Cité muette, vus de loin : ce sont eux qu'on reconnaît depuis partout. Chacun est à la place de sa vraie zone (ville_plan.MONUMENTS)."""
import math,numpy as np,formes as FO,ville_bati as VB,ville_plan as VP
MAT,FAC,NU,FEN,PIERRE,LUEUR=range(6);V=VB.V;UP=VB.UP;X,Z=V(1,0,0),V(0,0,-1);PI=math.pi
C1,C2,C3,C4='#6f7a9c','#8f93ac','#4c5878','#3b4670';OR='#c89a48';FEU='#ffb658';TUR='#58d8cc';T1,T2='#2c5f6a','#46436c'
H=lambda p:(np.array(p,float),X,Z,UP)
rond=lambda r,n,c=(0,0),ph=0.:np.array([(c[0]+r*math.cos(ph+k*2*PI/n),c[1]+r*math.sin(ph+k*2*PI/n)) for k in range(n)])
def fut(m,c,y,h,r0,r1,n=16,col=C1,fen=True):
    """un étage de tour, avec ses fenêtres peintes"""
    a=np.arange(n+1)*2*PI/n;l=2*PI*r0/n;nt=max(1,round(l/2.7));P=[];N=[];U=[];F=[]
    for i in range(n):
        p,q=V(math.cos(a[i]),0,math.sin(a[i])),V(math.cos(a[i+1]),0,math.sin(a[i+1]));b=np.array([c[0],0,c[1]]);k=len(P);P+=[b+p*r0+UP*y,b+q*r0+UP*y,b+q*r1+UP*(y+h),b+p*r1+UP*(y+h)];N+=[p+q]*4;U+=[(0,0),(nt,0),(nt,h),(0,h)];F+=[(k,k+1,k+2),(k,k+2,k+3)]
    m.add(P,N,col,FAC if fen else PIERRE,F,U,(l/nt,.37+r0*.01),False)
def coupole(m,c,y,r,h,col=T1,n=16,cotes=8,fleche=True):
    pr=[(r,0),(r*.97,h*.22),(r*.84,h*.52),(r*.60,h*.80),(r*.30,h*.96),(0,h)];FO.tour(m,H((c[0],y,c[1])),0,0,pr,col,MAT,n)
    for k in range(cotes):a=k*2*PI/cotes;FO.tube(m,[(c[0]+math.cos(a)*q*1.01,y+t+.05,c[1]+math.sin(a)*q*1.01) for q,t in pr[:-1]],r*.018+.05,OR,NU,3,False)
    if fleche:e=r*.09+.25;FO.tour(m,H((c[0],y+h-.1,c[1])),0,0,[(e,0),(e*1.2,e*.6),(e*.4,e*1.1),(e*.3,e*4),(e*.8,e*4.8),(0,e*8)],OR,NU,7)
def anneau(m,p,r,ep,col,k,n=28,axe=Z):
    """un anneau debout, de face"""
    x=FO.unit(np.cross(UP,axe));FO.tube(m,[np.array(p)+x*math.cos(a)*r+UP*math.sin(a)*r for a in np.linspace(0,2*PI,n+1)],ep,col,k,5,False)
def corniche(m,c,y,r,n=16,col=C2,e=.5):FO.tour(m,H((c[0],y,c[1])),0,0,[(r,-e),(r+e,-e*.3),(r+e,e*.3),(r-.2,e*.5)],col,PIERRE,n)
def cadran(m,x,z,y):
    """la tour du Cadran : l'heure du départ, visible de toute la ville"""
    c=(x,z-26.);fut(m,c,y-2,14,12.5,11.5,18);corniche(m,c,y+12,11.5,18);fut(m,c,y+12,26,9.2,8.2,18);corniche(m,c,y+38,8.3,18)
    p=V(c[0],y+52,c[1]);FO.tour(m,(p,X,UP,V(0,0,1)),0,0,[(15.6,-3.4),(16.2,-2.2),(16.2,2.2),(15.2,3.2),(13.6,3.2),(13.4,2.7),(0,2.7)],C1,PIERRE,36);FO.tour(m,(p,X,UP,V(0,0,1)),0,0,[(13.4,2.75),(0,2.75)],'#dfe3ea',MAT,36);FO.tour(m,(p,X,UP,V(0,0,-1)),0,0,[(16.2,2.2),(15.,3.4),(0,3.4)],C3,PIERRE,36)
    m.add([p+V(math.cos(a)*12.9,math.sin(a)*12.9,2.8) for a in np.linspace(0,2*PI,36,False)]+[p+V(0,0,2.8)],V(0,0,1),'#ffd9a0',LUEUR,[(36,i,(i+1)%36) for i in range(36)],None,None,False)
    for r,e,k,q in((14.4,.42,NU,OR),(9.6,.16,NU,C3)):anneau(m,p+V(0,0,3.0),r,e,q,k,36)
    for k in range(12):a=k*PI/6;d=V(math.cos(a),math.sin(a),0);FO.bloc(m,p+d*11.4+V(0,0,3.),(d,V(-d[1],d[0],0),V(0,0,1)),(1.3 if k%3==0 else .7,.34,.18),C4,MAT,.05)
    for a,l,w in((2.05,7.2,.62),(.62,10.6,.40)):d=V(math.cos(a),math.sin(a),0);e=V(-d[1],d[0],0);m.add([p-d*2-e*w+V(0,0,3.25),p-d*2+e*w+V(0,0,3.25),p+d*l*.8+e*w*1.3+V(0,0,3.25),p+d*l+V(0,0,3.25),p+d*l*.8-e*w*1.3+V(0,0,3.25)],V(0,0,1),'#2a3358',MAT,[(0,1,2),(0,2,4),(4,2,3)],None,None,False)
    FO.tour(m,(p+V(0,0,3.2),X,UP,V(0,0,1)),0,0,[(1.3,0),(1.0,.5),(0,.7)],OR,NU,12)
    for s in(-1,1):q=(c[0]+s*15.5,c[1]+1);fut(m,q,y-2,30,4.2,3.6,12);corniche(m,q,y+28,3.7,12);coupole(m,q,y+28,3.9,5.2,T2,12,6);FO.tube(m,[(q[0],y+24,q[1]),(q[0]-s*5,y+31,q[1]),(q[0]-s*8.5,y+33,q[1])],1.1,C2,PIERRE,6)
    coupole(m,c,y+68,5.,7.,T1,14)
def palais(m,x,z,y):
    c=(x,z)
    for r,h,yy in((44,12,-3),(36,12,9),(27,13,21)):fut(m,c,y+yy,h,r,r-.8,30);corniche(m,c,y+yy+h,r-.8,30,C2,.8)
    coupole(m,c,y+34,19.,21.,T1,26,14)
    for k,(a,r,h) in enumerate(((.35,38,40),(1.0,40,52),(2.14,40,46),(2.8,38,36),(3.9,34,58),(5.5,34,50),(4.71,38,66))):q=(x+math.cos(a)*r,z+math.sin(a)*r);fut(m,q,y-4,h,5.4,4.2,12);corniche(m,q,y+h-4,4.3,12);fut(m,q,y+h-4,6,3.2,3.,10,C2);coupole(m,q,y+h+2,3.5,5.,[T1,T2][k%2],12,6)
    anneau(m,V(x,y+70,z),9.,.55,FEU,LUEUR,32);anneau(m,V(x,y+70,z),11.4,.3,OR,NU,32,X);FO.eclat(m,V(x,y+65,z),UP,10.,1.5,'#ffe2a8',np.random.default_rng(1),LUEUR,6,.02)
def memoire(m,x,z,y):
    c=(x,z);fut(m,c,y-2,16,20,18,24,C1,False);corniche(m,c,y+14,18,24);porche(m,x,z+19.8,y,2.9,2.1,3.6,(0,1),False,('#2f8f8c','#4fc0b6','#9fe6da'),'#4f7480',False);coupole(m,c,y+14,16,17,T2,24,12,False)
    for k in range(24):                                                                             # le grand mur : des pilastres, des arcs aveugles, et des vitraux d'où vient une lumière turquoise
        a=(k+.5)*PI/12;d=V(math.cos(a),0,math.sin(a));b_=V(d[2],0,-d[0]);r0=lambda h:20-.125*(h+2)+.02
        if abs(a-PI/2)<.30:continue
        R=(V(x,y+6.,z)+d*(r0(6.)*math.cos(PI/24)),b_,FO.unit(UP*16-d*2.),FO.unit(d*16+UP*2.));FO.plaque(m,FO.dep(R,-2.55,0,.18),0,0,.34,7.4,C2,PIERRE,.06)
        P=[(-1.35,-4.6),(1.35,-4.6),(1.35,1.6)]+[(math.cos(t)*1.35,1.6+math.sin(t)*1.35) for t in np.linspace(.2,PI-.2,7)]+[(-1.35,1.6)];FO.plat(m,R,P,C4,MAT,.05)
        if k%2:[FO.plat(m,R,[(q[0]*.34+u_,q[1]*.34+v_) for q in P],['#2f8f8c','#58c8bc','#3a6f9a'][(k+j)%3],LUEUR,.09) for j,(u_,v_) in enumerate(((0,1.3),(-.62,-1.6),(.62,-1.6)))]
        else:FO.anneau(m,R,0,.6,.72,.90,.10,OR,NU,20);FO.disque(m,R,0,.6,.34,'#2f8f8c',LUEUR,14,.08)
        FO.tube(m,[FO.pt(R,p[0]*1.08,p[1]+.02,.1) for p in P+P[:1]],.11,C2,PIERRE,5,False)
    for h_,c_,k_ in((.9,C2,PIERRE),(12.6,OR,NU)):VO_r=20-.125*(h_+2);FO.tour(m,H((x,y,z)),0,0,[(VO_r,h_-.2),(VO_r+.35,h_-.12),(VO_r+.35,h_+.12),(VO_r-.1,h_+.2)],c_,k_,24)
    for k in range(3):t=np.linspace(0,1.6*PI,18);FO.tube(m,[(x+math.cos(a+k*2.09)*(13-5*u),y+17+26*u,z+math.sin(a+k*2.09)*(13-5*u)) for a,u in zip(t,np.linspace(0,1,18))],np.linspace(1.3,.35,18),C2,PIERRE,6)
    FO.tour(m,H((x,y+44,z)),0,0,[(0,-3.4),(2.4,-1.8),(3.,0),(2.4,1.8),(0,3.4)],TUR,LUEUR,12);anneau(m,V(x,y+44,z),5.4,.32,OR,NU,28)
def conservatoire(m,x,z,y):
    for k in range(17):a=PI+k*PI/16;h=16+22*math.sin((k+.5)/17*PI)**1.4+4*math.sin(k*2.1);r=17.5;q=(x+math.cos(a)*r,z+math.sin(a)*r*.8+4);FO.tour(m,H((q[0],y-2,q[1])),0,0,[(1.9,0),(1.9,h*.86),(2.5,h*.93),(2.5,h),(1.7,h+.2),(1.5,h-3.)],[C1,C2][k%2],PIERRE,9);FO.tour(m,H((q[0],y+h-2.6,q[1])),0,0,[(1.6,0),(0,.1)],FEU,LUEUR,8)
    fut(m,(x,z+2),y-2,12,15,14,22);corniche(m,(x,z+2),y+10,14,22);coupole(m,(x,z+2),y+10,14,9,T1,22,10);porche(m,x,z+16.8,y,2.7,2.0,3.2,(0,1),False)
def archives(m,x,z,y):
    for k in range(5):e=22-3.6*k;P=np.array([(x-e,z-e*.7),(x+e,z-e*.7),(x+e,z+e*.7),(x-e,z+e*.7)]);
    for k in range(5):
        e=22-3.6*k;P=VB.ferme(__import__('shapely').box(x-e,z-e*.7,x+e,z+e*.7).buffer(1.6,quad_segs=2));Q,d,l,n=VB.aretes(P);yy=y-2+7*k
        for i in range(len(P)):nt=max(1,round(l[i]/2.7));VB.quad(m,V(P[i][0],yy,P[i][1]),V(Q[i][0],yy,Q[i][1]),V(Q[i][0],yy+7,Q[i][1]),V(P[i][0],yy+7,P[i][1]),V(n[i][0],0,n[i][1]),[C1,C3][k%2],FAC if l[i]>2 else MAT,[(0,0),(nt,0),(nt,7),(0,7)],(l[i]/nt,.2+k*.13))
        VB.bandeau(m,P,yy+6.6,yy+7.1,.1,.5,C2);VB.dalle(m,P,yy+7.1,C4)
    FO.eclat(m,V(x,y+33,z),UP,13.,2.2,OR,np.random.default_rng(4),NU,4,.0)
def marche(m,x,z,y):
    """la halle : trois voûtes de verre, encore allumées"""
    for k in(-1,0,1):
        L=26 if k else 34;r=9.5 if k else 12.5;xc=x+k*20;a=np.linspace(0,PI,11);h=y+(6 if k else 9)
        for i in range(10):
            p,q=(math.cos(a[i])*r,math.sin(a[i])*r),(math.cos(a[i+1])*r,math.sin(a[i+1])*r);n=V(p[0]+q[0],p[1]+q[1],0)
            for j in range(8):
                z0,z1=z-L+j*L/4,z-L+(j+1)*L/4;lum=(i+j*3+k)%4!=0;P=[V(xc+p[0],h+p[1],z0+.35),V(xc+q[0],h+q[1],z0+.35),V(xc+q[0],h+q[1],z1-.35),V(xc+p[0],h+p[1],z1-.35)];m.add(P,n,'#c98a4a' if lum else '#2c5f6a',LUEUR if lum else MAT,[(0,1,2),(0,2,3)],None,None,False)
        for j in range(9):zz=z-L+j*L/4;FO.tube(m,[(xc+math.cos(t)*(r+.2),h+math.sin(t)*(r+.2),zz) for t in a],.42,C2,PIERRE,5,False)
        for s in(-1,1):VB.quad(m,V(xc+s*r,y-3,z-L),V(xc+s*r,y-3,z+L),V(xc+s*r,h,z+L),V(xc+s*r,h,z-L),V(s,0,0),C1,FAC,[(0,0),(L//1.4,0),(L//1.4,h-y+3),(0,h-y+3)],(2.8,.4))
        for s in(-1,1):m.add([V(xc,h,z+s*L)]+[V(xc+math.cos(t)*r,h+math.sin(t)*r,z+s*L) for t in a],V(0,0,s),C1,PIERRE,[(0,i,i+1) for i in range(1,11)],None,None,False);VB.quad(m,V(xc-r,y-3,z+s*L),V(xc+r,y-3,z+s*L),V(xc+r,h,z+s*L),V(xc-r,h,z+s*L),V(0,0,s),C1,PIERRE);anneau(m,V(xc,h+r*.25,z+s*(L+.2)),r*.52,.35,OR,NU,20);m.add([V(xc,h+r*.25,z+s*(L+.1))]+[V(xc+math.cos(t)*r*.5,h+r*.25+math.sin(t)*r*.5,z+s*(L+.1)) for t in np.linspace(0,2*PI,17)],V(0,0,s),'#e09a50',LUEUR,[(0,i,i+1) for i in range(1,17)],None,None,False)
def grande_porte(m,x,z,y,trou=None):
    """trou : (demi-largeur, hauteur), pour percer le disque au ras du sol, là où s'ouvre la petite porte"""
    d=V(-.6,0,.8);p=V(x,y+17,z);anneau(m,p,19.,2.6,C2,PIERRE,34,d);anneau(m,p+d*2.,17.2,.5,FEU,LUEUR,34,d);anneau(m,p+d*2.,20.8,.4,OR,NU,34,d)
    x_=FO.unit(np.cross(UP,d))
    if trou is None:m.add([p]+[p+x_*math.cos(t)*17+UP*math.sin(t)*17 for t in np.linspace(0,2*PI,25)],d,C4,PIERRE,[(0,i,i+1) for i in range(1,25)],None,None,False)
    else:
        import shapely
        q=shapely.Polygon([(math.cos(t)*17,math.sin(t)*17) for t in np.arange(36)*2*PI/36]).difference(shapely.box(-trou[0],-19,trou[0],-17+trou[1]))
        for t in shapely.constrained_delaunay_triangles(q).geoms:m.add([p+x_*u+UP*v for u,v in list(t.exterior.coords)[:3]],d,C4,PIERRE,[(0,1,2)],None,None,True)
    for s in(-1,1):q=p+x_*s*25;fut(m,(q[0],q[2]),y-3,40,5.6,4.6,12);corniche(m,(q[0],q[2]),y+37,4.7,12);coupole(m,(q[0],q[2]),y+37,5.,6.5,T1,12,6)
def nuees(m,x,z,y):anneau(m,V(x,y+13,z),14,1.5,C2,PIERRE,28,X);anneau(m,V(x,y+13,z),12.2,.35,TUR,LUEUR,28,X);[fut(m,(x+4,z+s*19),y-3,24,3.6,3.,10) or coupole(m,(x+4,z+s*19),y+21,3.3,4.4,T2,10,6) for s in(-1,1)]
def porche(m,x,z,y,r=3.1,h=2.2,l=3.6,f=(0,-1),horloge=True,feu=('#d98a3e','#eba851','#f7c678'),pierre='#8f6f60',escaliers=True):
    """l'entrée d'un monument : un porche rond, tout allumé, qui avance sur la place. (x, y, z) : le pied du mur ; f : vers où il s'ouvre, en plan"""
    F_=FO.unit(V(f[0],0,f[1]));X_=FO.unit(np.cross(F_,UP));W=lambda u,v,w:V(x,y,z)+X_*u+UP*v+F_*w
    a=np.linspace(-.72,PI+.72,23);n=len(a);A_=lambda q,w:[W(math.cos(t)*q,h+math.sin(t)*q,w) for t in a];N_=lambda s_:[(X_*math.cos(t)+UP*math.sin(t))*s_ for t in a]
    F=[(i,i+1,n+i+1) for i in range(n-1)]+[(i,n+i+1,n+i) for i in range(n-1)];u=np.arange(n)*.36
    m.add(A_(r,-1.)+A_(r,l),N_(-1)*2,pierre,PIERRE,F,[(t,0) for t in u]+[(t,l) for t in u],None,False);m.add(A_(r+.75,-1.)+A_(r+.75,l),N_(1)*2,C1,PIERRE,F,[(t,0) for t in u]+[(t,l) for t in u],None,False)
    m.add(A_(r,l)+A_(r+.75,l),F_,C2,PIERRE,F,[(t,0) for t in u]+[(t,.75) for t in u],None,False)
    FO.tube(m,A_(r+.04,l+.06),.13,OR,NU,5,False);FO.tube(m,A_(r+.78,l+.02),.2,C2,PIERRE,6,False)
    for w in np.arange(.9,l-.6,1.3):FO.tube(m,A_(r-.06,w),.12,OR,NU,5,False)
    m.add([W(0,h,.12)]+A_(r,.12),F_,feu[0],LUEUR,[(0,i,i+1) for i in range(1,n)],None,None,False)      # la lumière du dedans
    for q,c,e in((2.35,feu[1],.14),(1.55,feu[2],.16)):m.add([W(0,h*.86,e)]+[W(math.cos(t)*q*r/3.1,h*.86+math.sin(t)*q*r/3.1,e) for t in np.linspace(0,2*PI,25)],F_,c,LUEUR,[(0,i,i+1) for i in range(1,25)],None,None,False)
    if escaliers:                                                               # deux escaliers, à contre-jour
        for s_ in(-1,1):t=np.linspace(0,1,8);H_=[W(s_*(1.0+1.75*q),.1+2.1*q**.8,.19) for q in t];m.add(H_+[p_-UP*.42 for p_ in H_],F_,'#7a4426',LUEUR,[(i,i+1,8+i+1) for i in range(7)]+[(i,8+i+1,8+i) for i in range(7)],None,None,False)
    m.add([W(-.74*r,.02,.2),W(.74*r,.02,.2),W(.48*r,.62,.2),W(-.48*r,.62,.2)],F_,'#6b3f28',LUEUR,[(0,1,2),(0,2,3)],None,None,False)
    if horloge:
        p=W(0,h+r+2.15,l-1.2);R=(p,X_,UP,F_);FO.tour(m,R,0,0,[(1.62,-1.),(1.7,-.1),(1.55,.12),(1.3,.14),(1.26,.04),(0,.04)],C2,PIERRE,20);m.add([FO.pt(R,0,0,.07)]+[FO.pt(R,math.cos(t)*1.24,math.sin(t)*1.24,.07) for t in np.linspace(0,2*PI,21)],F_,'#ffdca6',LUEUR,[(0,i,i+1) for i in range(1,21)],None,None,False)
        for t,q in((2.05,.7),(.62,1.0)):FO.tube(m,[FO.pt(R,-math.cos(t)*.15*-1*-1,-math.sin(t)*.15,.12),FO.pt(R,math.cos(t)*q,math.sin(t)*q,.12)],.06,'#2a3358',MAT,4)
    for s_ in(-1,1):FO.bloc(m,W(s_*(r+1.25),.55,l-.35),(X_,UP,F_),(.42,.75,.42),C2,PIERRE,.08);q=W(s_*(r+1.25),1.3,l-.35);FO.tour(m,H(q),0,0,[(0,0),(.34,.1),(.4,.42),(.26,.72),(0,.8)],FEU,LUEUR,8);FO.tour(m,H(q+UP*.75),0,0,[(.44,0),(.12,.2),(0,.5)],OR,NU,8)
def porche_solide(co,x,z,y,r=3.1,h=2.2,l=3.6,f=(0,-1)):
    import ville_meubles as VM
    F_=FO.unit(V(f[0],0,f[1]));X_=FO.unit(np.cross(F_,UP));o=V(x,y,z)+F_*(l/2)
    for s_ in(-1,1):VM.cube(co,o+X_*s_*(r-.15)+UP*3.,X_,F_,(.62,3.2,l/2))
    VM.cube(co,o+UP*(h+r+.6),X_,F_,(r+.3,.5,l/2));VM.cube(co,o-F_*(l/2+.3)+UP*3.,X_,F_,(r+.3,3.2,.3))
def gare(m,x,z,y,pres=False):
    """la gare : une grande coupole de verre et de pierre, douze arches rondes"""
    c=(x,z);n=36 if pres else 24;FO.tour(m,H((x,y-1.2,z)),0,0,[(31,0),(31,1.22),(30.2,1.26)],C3,PIERRE,n);FO.tour(m,H((x,y,z)),0,0,[(29,0),(28.6,9.4),(29.6,9.8),(29.6,10.4),(27,10.6)],C1,PIERRE,n)
    pr=[(27,10.5),(26,14.),(22.5,19.5),(16.5,24.),(9.5,26.6),(5.2,27.2)];FO.tour(m,H((x,y,z)),0,0,pr,T1,MAT,n)
    for k in range(12):
        a=PI/2+k*PI/6;d=V(math.cos(a),0,math.sin(a));p=V(x,y,z)+d*28.9+UP*4.7
        if k!=6:anneau(m,p,3.5,.42,C2,PIERRE,20,d);x_=FO.unit(np.cross(UP,d));m.add([p-d*.25+d*.4]+[p+d*.15+x_*math.cos(t)*3.3+UP*math.sin(t)*3.3 for t in np.linspace(0,2*PI,19)],d,'#d98f45' if k%3 else '#27406a',LUEUR if k%3 else MAT,[(0,i,i+1) for i in range(1,19)],None,None,False)
        for b in(a+PI/12,):
            q=[V(x+math.cos(b)*(r+.25),y+t,z+math.sin(b)*(r+.25)) for r,t in [(28.8,0)]+pr];FO.tube(m,q,[.95,.95,.8,.7,.6,.5,.42],C2,PIERRE,7)
        for j in range(4):                                                     # les verrières de la coupole
            r0,t0=pr[j];r1,t1=pr[j+1]
            for u0,u1 in((-.19,-.02),(.02,.19)):
                Q=[V(x+math.cos(a+w)*(r+.10),y+t+.12,z+math.sin(a+w)*(r+.10)) for r,t,w in((r0*.985+r1*.015,t0*.93+t1*.07,u0),(r0*.985+r1*.015,t0*.93+t1*.07,u1),(r0*.08+r1*.92,t0*.08+t1*.92,u1),(r0*.08+r1*.92,t0*.08+t1*.92,u0))];m.add(Q,d+UP*(.3+.4*j),'#c78844' if (k+j)%3 else '#3b6c86',LUEUR if (k+j)%3 else MAT,[(0,1,2),(0,2,3)],None,None,False)
    porche(m,x,z-28.9,y)
    fut(m,c,y+27,4.6,5.2,4.8,16,C2);coupole(m,c,y+31.6,5.2,6.,T2,16,8);FO.tour(m,H((x,y+45,z)),0,0,[(0,-1.4),(1.2,-.6),(1.2,.6),(0,1.4)],FEU,LUEUR,8)
TOUS=dict(cadran=cadran,palais=palais,memoire=memoire,conservatoire=conservatoire,archives=archives,marche=marche,grande_porte=grande_porte,nuees=nuees,gare=gare)
def poser(T,sauf=()):
    for n,f in TOUS.items():
        if n in sauf:continue
        x,z,_=VP.MONUMENTS[n];f(T('monument_'+n),x,z,float(VP.hauteur(x,z)));print(n,T['monument_'+n].t,end=' ')
    print()
