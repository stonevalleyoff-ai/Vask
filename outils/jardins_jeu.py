# suite de jardins.py : les jardins des toits, la grande serre, la lumière, la ville autour, puis tout ce qui se joue, et la scène.
import shapely
top=lambda b:b['sol']+b['H'];rg=np.random.default_rng(41);libre=[]
def dedans(b,e):I=Polygon(b['dessus']).buffer(-e);return I
def toit_pt(b,e=1.):I=dedans(b,e);q=np.array((I if not I.is_empty else Polygon(b['dessus'])).representative_point().coords[0]);return V(q[0],top(b),q[1])
def mj(p,n='jardin'):c=S.coin(p,30);k=f'{n}_{c}';S.portee[k]=(0,62);return T(k)
# ------------------------------------------------------------------ d'un îlot à l'autre : des ponts de bois, et ailleurs il faut sauter
def planche(p,q,w=.62,mur=False):
    """un pont de bois, posé d'un garde-corps à l'autre"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;l=np.linalg.norm(d);D=d/l;x=FO.unit(np.cross(D,UP));n=np.cross(x,D);m=mj((p+q)/2);k=int(l/.30)
    for i in range(k):c=p+D*l*(i+.5)/k;FO.bloc(m,c-n*.05+x*.03*math.sin(i*7.),(x,n,D),(w,.05,l/k/2-.012),['#7a5a42','#6e4d3c','#85654a'][i%3],MAT,.01)
    for s in(-1,1):FO.tube(m,[p+x*s*w*.7-n*.14,q+x*s*w*.7-n*.14],.06,'#5a4034',MAT,5,False)
    if mur:
        for s in(-1,1):FO.tube(m,FO.pend(p+x*s*w+UP*.9,q+x*s*w+UP*.9,.25,8),.025,'#8a7348',MAT,4,False);[FO.tube(m,[r_-UP*.1,r_+UP*.95],.035,'#5a4034',MAT,5) for r_ in(p+x*s*w,q+x*s*w)]
    co.append([p-x*w,q-x*w,q+x*w,p+x*w])
def relier(i,j,mur=True,ilots=True):
    """le plus court entre deux îlots (ou deux maisons)"""
    Li=[b for b in J_ if b['ilot']==i];Lj=[b for b in J_ if b['ilot']==j];a,b=min(((a,b) for a in Li for b in Lj),key=lambda t:t[0]['p'].distance(t[1]['p'])+abs(top(t[0])-top(t[1]))*.8);A1,B1=Polygon(a['P']).buffer(-.9),Polygon(b['P']).buffer(-.9);p,q=[np.array(c.coords[0]) for c in shapely.ops.nearest_points(A1,B1)]
    p,q=V(p[0],top(a)+.52,p[1]),V(q[0],top(b)+.52,q[1]);planche(p,q,.62,mur);libre.extend([(p[0],p[2]),(q[0],q[2])]);return p,q
PONTS_=[relier(*k) for k in((469,506),(506,538),(537,568),(568,597),(507,539),(540,571),(571,600))]
# les traversées de la rue : deux arches de pierre, l'une debout, l'autre brisée au milieu
def arche(i,j,fin=1.):
    Li=[b for b in J_ if b['ilot']==i];Lj=[b for b in J_ if b['ilot']==j];a,b=min(((a,b) for a in Li for b in Lj),key=lambda t:t[0]['p'].distance(t[1]['p'])+abs(top(t[0])-top(t[1]))*.6);p,q=[np.array(c.coords[0]) for c in shapely.ops.nearest_points(Polygon(a['P']).buffer(-.4),Polygon(b['P']).buffer(-.4))];d=(q-p);l=np.hypot(*d);d/=l;x=np.array([-d[1],d[0]]);y0,y1=top(a)+.5,top(b)+.5;m=mj(V(*p[:1],0,p[1]));n=16;W=1.35
    f=lambda t:V(p[0]+d[0]*l*t,y0+(y1-y0)*t+.9*math.sin(PI*t),p[1]+d[1]*l*t);X_=V(x[0],0,x[1]);e=lambda t:.45+2.2*abs(2*t-1)**2.
    for k in range(n):
        t0_,t1_=k/n,(k+1)/n
        if fin<1 and fin/2<t0_+.03 and t1_-.03<1-fin/2:continue
        u,v=f(t0_),f(t1_);VB.quad(m,u-X_*W,u+X_*W,v+X_*W,v-X_*W,UP,'#7a819c',PIERRE);co.append([u-X_*W,u+X_*W,v+X_*W,v-X_*W]);VB.quad(m,u-X_*W-UP*e(t0_),u+X_*W-UP*e(t0_),v+X_*W-UP*e(t1_),v-X_*W-UP*e(t1_),-UP,'#434c70',PIERRE)
        for s in(-1,1):q_=[u+X_*s*W-UP*e(t0_),v+X_*s*W-UP*e(t1_),v+X_*s*W,u+X_*s*W];VB.quad(m,*q_,X_*s,'#5b6888',PIERRE);co.append(q_);FO.bloc(m,(u+v)/2+X_*s*(W-.1)+UP*.16,(FO.unit(v-u),UP,X_),(np.linalg.norm(v-u)/2,.2,.12),'#9a9cb0',PIERRE,.02);VM.cube(co,(u+v)/2+X_*s*(W-.1)+UP*.1,FO.unit(v-u),X_,(np.linalg.norm(v-u)/2,.25,.12))
    libre.extend([tuple(p),tuple(q)]);return f(0.),f(1.),l
AR1=arche(538,539);AR2=arche(570,569,.62);print('arches',round(AR1[2],1),round(AR2[2],1))
# ------------------------------------------------------------------ la grande serre : au bout des jardins, une coupole de verre
bs=max((b for b in J_ if b['ilot'] in(597,568,536,567)),key=lambda b:Polygon(b['dessus']).buffer(-3.6).area+(8 if b['ilot']==597 else 0));I=Polygon(bs['dessus']);r_=3.6
while I.buffer(-r_-.2).is_empty:r_-=.1
rS=min(4.6,r_);cS=np.array(I.buffer(-rS).representative_point().coords[0]);cS=V(cS[0],top(bs),cS[1]);print('serre :',bs['ilot'],P_(cS),'rayon',round(rS,1),'aire',round(I.area));m=mj(cS,'serre');aS=math.atan2(-cS[2]+0,(170-cS[0]))                       # sa porte regarde vers le sud-ouest
aS=math.atan2(*(np.array(Polygon(bs['P']).centroid.coords[0])-(cS[0],cS[2]))[::-1]) if np.hypot(*(np.array(Polygon(bs['P']).centroid.coords[0])-(cS[0],cS[2])))>1.2 else PI/2;NS=12;pr=[(rS,0),(rS,2.2),(rS*.93,3.2),(rS*.72,4.3),(rS*.38,5.1),(.35,5.35)]
kp=int(round(aS/(2*PI/NS)-.5))%NS
for k in range(NS):
    a,e=k*2*PI/NS,(k+1)*2*PI/NS;f=lambda t,q:cS+V(math.cos(t)*q[0],q[1],math.sin(t)*q[0]);FO.tube(m,[f(a,q) for q in pr],.075,'#8a7348',NU,5,False)
    for j in range(5):
        if k==kp and j==0:continue
        q=[f(a,pr[j]),f(e,pr[j]),f(e,pr[j+1]),f(a,pr[j+1])];w=(a+e)/2;n=V(math.cos(w),.2*j,math.sin(w));c_=['#2f6a6c','#3a7a5e','#2a5a72','#c98a3e'][(k*2+j*3)%4];VB.quad(m,*[p-n*.0 for p in q],n,c_,LUEUR if (k*2+j*3)%4==3 else MAT);VB.quad(m,*q,-n,FO.ton(c_,1.25),LUEUR if (k*2+j*3)%4==3 else MAT);co.append(q)
        FO.tube(m,[q[0],q[1]],.05,'#8a7348',NU,4,False)
FO.tour(m,H(cS+UP*5.3),0,0,[(.5,0),(.3,.3),(.12,.5),(.25,.8),(0,1.4)],OR,NU,9);FO.tour(m,H(cS),0,0,[(.8,0),(.8,.14),(.55,.24),(.38,.62),(.5,.88),(.62,.92),(0,.94)],'#8b8ea2',PIERRE,14);VM.cube(co,cS+UP*.45,X1,Z1,(.45,.46,.45))
g=np.random.default_rng(19)
for k in range(NS):
    if k in(kp,(kp+1)%NS,(kp-1)%NS):continue
    a=(k+.5)*2*PI/NS;p=cS+V(math.cos(a),0,math.sin(a))*(rS-.75);[VM.arbre,VM.potager,VM.jarres][k%3](m,co,p,-a-PI/2,g)
C.lampe(cS[0],cS[1]+2.6,cS[2],1.2,rS+5,True);libre.append((cS[0],cS[2]))
# ------------------------------------------------------------------ les plantes des toits : c'est ici que la ville jardinait
def treille(m,co_,p,l,g_):
    """quatre poteaux, des lattes, une vigne qui pend"""
    x,z=VM.axes(l)
    for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):FO.tube(m,[p+x*a*1.3+z*b*.95,p+x*a*1.3+z*b*.95+UP*2.3],.06,'#6e4d3c',MAT,5);VM.cube(co_,p+x*a*1.3+z*b*.95+UP*1.15,x,z,(.08,1.15,.08))
    for k in range(6):FO.bloc(m,p+x*(-1.3+.52*k)+UP*2.36,(x,UP,z),(.05,.05,1.15),'#8a6448',MAT,.0)
    for s in(-1,1):FO.bloc(m,p+z*s*.95+UP*2.28,(x,UP,z),(1.5,.05,.05),'#6e4d3c',MAT,.0)
    for k in range(26):
        q=p+x*g_.uniform(-1.4,1.4)+z*g_.uniform(-1.1,1.1)+UP*(2.42-.0*k);e=g_.uniform(.18,.34);a=g_.uniform(0,6.28);u=V(math.cos(a),g_.uniform(-.5,.1),math.sin(a));w=FO.unit(np.cross(UP,u));q=q-UP*(g_.uniform(0,.8) if k%4==0 else 0);m.add([q-w*e*.6,q+u*e,q+w*e*.6,q-u*e*.4],UP,['#3f7d62','#2f6a5c','#5a8a4e','#4a7a6a'][k%4],MAT,[(0,1,2),(0,2,3)],None,None,False)
        if k%7==0:FO.tour(m,H(q-UP*.18),0,0,[(0,0),(.05,.03),(.06,.09),(.02,.15),(0,.16)],['#8a5a9a','#c98a3e'][k%2],MAT,6)
def bac(m,co_,p,l,g_):
    """un long bac de plantes hautes, avec ses fleurs de nuit"""
    x,z=VM.axes(l);FO.bloc(m,p+UP*.24,(x,UP,z),(1.25,.24,.34),['#5b6888','#6e4d3c'][int(g_.integers(2))],PIERRE,.03);FO.plaque(m,(p,x,z,UP),0,0,1.16,.27,'#3a2c2a',MAT,.0,.49);VM.cube(co_,p+UP*.24,x,z,(1.25,.24,.34))
    for k in range(15):
        q=p+x*g_.uniform(-1.1,1.1)+z*g_.uniform(-.2,.2)+UP*.48;h=g_.uniform(.5,1.15);b_=V(g_.normal()*.22,0,g_.normal()*.22);a=g_.uniform(0,3.14);u=V(math.cos(a),0,math.sin(a))*.07;m.add([q-u,q+u,q+b_*.6+UP*h*.6+u*.7,q+b_+UP*h],V(-u[2],.3,u[0]),['#3f7d62','#2f6a5c','#4a7a6a','#5a8a4e'][k%4],MAT,[(0,1,2),(0,2,3)],None,None,False)
        if k%4==0:FO.tour(m,H(q+b_+UP*(h-.02)),0,0,[(0,0),(.05,.02),(.10,.10),(.04,.09),(0,.05)],['#58d8cc','#c78ad0','#ffd08a'][k//4%3],LUEUR if k%8==0 else MAT,6)
FJ=[bac,VM.potager,treille,VM.arbre,bac,VM.potager,VM.coussins,VM.citerne,treille,VM.verriere,VM.lunette,bac];nj=0
posees=list(libre)
for b in J_:
    if b['toit']!='terrasse' and b.get('etage') is None:pass
    I=dedans(b,1.15) if b.get('etage') is None else Polygon(b['etage'][0]).buffer(-.9);yt=top(b) if b.get('etage') is None else b['etage'][1]
    if I.is_empty or b.get('dessus') is None:continue
    x0,z0,x1,z1=I.bounds;mis=0;lim=max(2,int(I.area/7.5));k0=int(rg.integers(12))
    for _ in range(90):
        p=(rg.uniform(x0,x1),rg.uniform(z0,z1))
        if mis>=lim:break
        if not I.contains(Point(*p)) or any(d2(p,o)<2.7 for o in posees) or d2(p,(cS[0],cS[2]))<rS+1.6 or b is b0 and d2(p,pB)<3.2:continue
        i=int(np.argmin([np.linalg.norm((np.array(p)-b['P'][j])-b['ar'][1][j]*np.dot(np.array(p)-b['P'][j],b['ar'][1][j])) for j in range(len(b['P']))]));l=math.atan2(b['ar'][3][i][0],b['ar'][3][i][1]);posees.append(p);FJ[(k0+mis*5)%12](mj((p[0],0,p[1])),co,V(p[0],yt,p[1]),l,rg);mis+=1;nj+=1
    q=I.representative_point();S.essayer(V(q.x,yt+2.,q.y),6.) if False else None
print(nj,'choses dans les jardins')
for b in J_:                                                                                          # des lanternes basses, au bord des toits
    I=Polygon(b['dessus']).buffer(-.55)
    if I.is_empty:continue
    for t in(.12,.62):
        q=np.array(I.exterior.interpolate(t,normalized=True).coords[0])
        if any(d2(q,o)<1.4 for o in posees):continue
        p=V(q[0],top(b)+1.55,q[1]);k=S.coin(p);VZ.lanterne(T('presl_'+k),None,p,None,.8,top(b));VZ.lanterne(FO.M(),T('mil_'+k),p,None,.8,top(b));S.portee['presl_'+k]=(0,52);S.portee['mil_'+k]=(52,0);C.lampe(*p,.75,8.5,True)
# ------------------------------------------------------------------ deux recoins, pour qui a la double impulsion : un toit plus haut que les autres, et la nacelle du laveur de carreaux
print('toit perché :',round(top(bP)-top(aP),1),round(aP['p'].distance(bP['p']),1),P_(bP['c']));pP=toit_pt(bP,1.2);g=np.random.default_rng(31)
m=mj(pP);VM.coussins(m,co,pP+V(.2,0,.3),.4,g);VM.lunette(m,co,pP+V(1.1,0,-.9) if Polygon(bP['dessus']).buffer(-.6).contains(Point(pP[0]+1.1,pP[2]-.9)) else pP+V(-1.,0,-.8),1.,g);C.lampe(pP[0],pP[1]+1.6,pP[2],.8,8.,True)
NA_=[]
for b in J_:
    if 'ouverte' in b or top(b)<44 or b is bP:continue
    for i in range(len(b['P'])):
        q=(b['P'][i]+b['ar'][0][i])/2;n=b['ar'][3][i]
        if b['ar'][2][i]>6. and not S.bloc.intersects(Point(*(q+n*3.4)).buffer(2.6)) and S.aire.contains(Point(*(q+n*3))) and all(d2(q,o)>7 for o in libre) and d2(q,PLA)>20:NA_.append((-b['ar'][2][i],b,i,q,n))
NA_.sort(key=lambda c:c[0]);_,bN_,iN,qN,nN_=NA_[0];eN=b_e=bN_['ar'][1][iN];yN=top(bN_)-4.3;cN=V(qN[0]+nN_[0]*1.05,yN,qN[1]+nN_[1]*1.05);X_=V(eN[0],0,eN[1]);Z_=V(nN_[0],0,nN_[1]);m=mj(cN);print('nacelle :',P_(cN))
FO.bloc(m,cN-UP*.08,(X_,UP,Z_),(1.7,.08,.8),'#6e4d3c',MAT,.02);VM.cube(co,cN-UP*.08,X_,Z_,(1.7,.08,.8))
for s in(-1,1):
    FO.tube(m,[cN+X_*s*1.6+Z_*.75+UP*.85,cN+X_*s*1.6-Z_*.75+UP*.85],.04,OR,NU,5);[FO.tube(m,[cN+X_*s*1.6+Z_*z_,cN+X_*s*1.6+Z_*z_+UP*.85],.035,'#5a4034',MAT,5) for z_ in(-.75,.75)];FO.tube(m,[cN+X_*s*1.5+UP*.85,cN+X_*s*1.5+UP*4.3-Z_*.5],.022,'#8a7348',MAT,4);FO.tube(m,[V(qN[0],top(bN_)+.45,qN[1])+X_*s*1.5-Z_*.5,V(qN[0],top(bN_)+.62,qN[1])+X_*s*1.5+Z_*.6],.07,'#5a4034',MAT,5)
FO.tube(m,[cN+X_*1.6+Z_*.75+UP*.85,cN-X_*1.6+Z_*.75+UP*.85],.04,OR,NU,5);co.append([cN+X_*1.7+Z_*.78,cN-X_*1.7+Z_*.78,cN-X_*1.7+Z_*.78+UP*.7,cN+X_*1.7+Z_*.78+UP*.7]);VM.tour(m,cN+X_*1.1-Z_*.3,[(.18,0),(.24,.3),(.22,.32),(.16,.04)],'#5b6470',MAT,10);VM.tour(m,cN+X_*1.1-Z_*.3,[(.21,.24),(0,.25)],'#3f6f9a',MAT,10);VZ.lanterne(m,None,cN+X_*-1.3+UP*1.5,None,.7);C.lampe(*(cN+UP*1.5),.7,7.,True);S.libre=[]
# ------------------------------------------------------------------ la rue : ses meubles, ses lumières
S.mobilier(23,.62);S.eclairer(5)
for x,z in((XE-4.2,ZE-6.5),(XE+4.2,ZE-6.5),(117.6,96.),(126.4,96.),(231.,45.5),(241.,45.5),(63.,4.),(64.,14.)):y=sol1(x,z);S.lanternes.append((V(x,y+3.3,z),None,y,None))
S.poser_lanternes()
for k,b in DED.items():i,t=b['trou'];q=b['P'][i]+b['ar'][1][i]*t+b['ar'][3][i]*.8;C.lampe(q[0],b['sol']+1.6,q[1],.9,8.)
C.finir(f'scenes/region/{ZONE}');print('lumière',round(time.time()-t0,1))
DEH=S.autour(region=region)
# ------------------------------------------------------------------ le solide, les dedans
cd=[];PANS={}
for k,b in DED.items():PANS[k]=VD.dedans(b,cd,'m_'+k,np.random.default_rng(b['g']))
S.coll.append(VB.triangles(cd));S.solide()
CENTRES={};GARDE=dict(ha.MAILLES)
def extra(ch):
    ha.MAILLES.update(GARDE)
    for k,b in DED.items():
        for (Q,ra),f in zip(VD.meubler(k,b,PANS[k],'m_'+k,np.random.default_rng(b['g']+1)),range(9)):S.LAMPES.append((Q[0],PANS[k][f][1]-1.15,Q[2],1.15,max(6.,ra+4.)));CENTRES.setdefault(k,[]).append((Q,ra))
ha.habiller(ZONE,lambda x,z:sol1(x,z),{'':dict(genre='oume',propre=1,dens=0.)},extra)
# ------------------------------------------------------------------ les nœuds
O=BL.O;tr=BL.tr
def noeud(g,n,p,script,plus='',genre='Node3D',lacet=0.):O.append(f'[node name="{n}" type="{genre}" parent="{g}"]\ntransform = {tr(*P_(p),lacet)}\nscript = ExtResource("{script}")\n{plus}\n')
def repere(n,p,l):O.append(f'[node name="{n}" type="Marker3D" parent="."]\ntransform = {tr(*P_(p),l)}\nmetadata/lacet = {l:.3f}\n')
BL.groupe('Portes')
noeud('Portes','VersLesFaubourgs',(XE,10.6,ZE-1.9),'passage','taille = Vector3(4.6, 4.4, 1.8)\nvers = "faubourgs"\ncode = "fb5"\nentree = "jardins"');DEPART=P_((XE,sol1(XE,ZE-6.)+.1,ZE-6.));repere('Arrivee_faubourgs',DEPART,0.)
noeud('Portes','VersLeConservatoire',(CONS[0],yC+2.2,CONS[1]+17.7),'passage','taille = Vector3(5, 4.6, 1.6)\nvers = "conservatoire"\ncode = "cv1"\nentree = "jardins"');repere('Arrivee_conservatoire',(CONS[0],sol1(CONS[0],CONS[1]+22.)+.1,CONS[1]+22.),PI)
noeud('Portes','VersLeTemple',(MEM[0],yM+2.2,MEM[1]+20.7),'passage','taille = Vector3(5, 4.6, 1.6)\nvers = "memoire"\ncode = "tm1"\nentree = "jardins"');repere('Arrivee_memoire',(MEM[0],sol1(MEM[0],MEM[1]+26.)+.1,MEM[1]+26.),PI)
noeud('Portes','PorteDuTemple',(MEM[0],yM,MEM[1]+23.),'porte_parole')
pc,dc,nc,lc=out[0];lK=math.atan2(nc[0],nc[1]);lK=lK if np.dot(nc,np.array(PLA)-pc)>0 else lK+PI;m=T('murs_quartier');yk=sol1(*pc);N3,D3=V(math.sin(lK),0,math.cos(lK)),V(math.cos(lK),0,-math.sin(lK))
for s in(-1,1):w=(lc/2-2.2)/2+.2;c=V(pc[0],yk,pc[1])+D3*s*(2.2+w);FO.bloc(m,c+UP*3.4,(D3,UP,N3),(w,3.9,.9),'#5b6888',PIERRE,.08);VM.cube(co,c+UP*4.4,D3,N3,(w,4.6,.9))
FO.bloc(m,V(pc[0],yk+6.2,pc[1]),(D3,UP,N3),(lc/2,1.3,.95),'#6c7490',PIERRE,.08);VO.anneau(m,V(pc[0],yk+2.2,pc[1])+N3*.95,2.38,.26,'#9a9cb0',PIERRE,24,N3);[VB.quad(m,*[V(pc[0],yk,pc[1])+D3*x+UP*y+N3*.6 for x,y in q],N3,'#6c7490',PIERRE) for q in([(-2.4,4.3),(2.4,4.3),(2.4,5.),(-2.4,5.)],)]
noeud('Portes','PorteCadran',(pc[0],yk,pc[1]),'porte_pont','besoin = 1\nattend = "verrou_jardins"\nrefus = "La place du Cadran est derrière. Même verrou qu\'au marché : récent, et posé de l\'autre côté."',lacet=lK);noeud('Portes','VersLeCadran',(pc[0]-N3[0]*1.9,yk+2.2,pc[1]-N3[2]*1.9),'passage','taille = Vector3(3.6, 4.4, 3.6)\nvers = "cadran"\ncode = "cd2"\nentree = "jardins"');repere('Arrivee_cadran',(pc[0]+N3[0]*4.,sol1(pc[0]+N3[0]*4.,pc[1]+N3[2]*4.)+.1,pc[1]+N3[2]*4.),vers((pc[0]+N3[0]*4.,0,pc[1]+N3[2]*4.),(70,0,10)))
S.coll=[];co2=[];[VM.cube(co2,V(pc[0],yk,pc[1])+D3*s*(2.2+(lc/2-2.2)/2+.2)+UP*4.4,D3,N3,((lc/2-2.2)/2+.2,4.6,.9)) for s in(-1,1)];VM.cube(co2,V(pc[0],yk+6.2,pc[1]),D3,N3,(lc/2,1.3,.95));Q=VB.triangles(co2);T('solide').add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
BL.groupe('Passe');O.append('[node name="Escalier" type="StaticBody3D" parent="Passe"]\nscript = ExtResource("souvenir_ville")\ndessin = ExtResource("x_passe_escalier")\nchoc = ExtResource("x_passe_escalier_solide")\n')
noeud('Passe','LieuEscalier',(PLA[0],yP,PLA[1]),'lieu_memoire','rayon = 14.0\nduree = 18.0\nphrase = "La colonne se souvient d\'un escalier."')
noeud('.','PapillonsDeNuit',(0,0,0),'papillons','lanternes = PackedVector3Array('+', '.join(f'{p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f}' for p,_,_,il in S.lanternes if il is None or il[0]!='v')+')','MultiMeshInstance3D')
O.append('[node name="Salles" type="Node3D" parent="."]\n');FD=-30.;YS=(-6,43.6);YH=(43.6,90);se=lambda x,z:(x,sol1(x,z)+.1,z)
hs=lambda b:P_(toit_pt(b)+UP*.1);bN=b0;bS=min((b for b in J_ if b['ilot']==507),key=lambda b:b['c'][0])
recoin=lambda c,n,Q,r,h:BL.salle(c,n,(Q[0]-r,Q[0]+r),(Q[1]-.8,Q[1]+h),(Q[2]-r,Q[2]+r),P_(np.array(Q)+UP*.1),0.,43. if c=='jts1' else FD,secret=True)
recoin('jts1','Le toit du guetteur',pP,2.6,4.);recoin('jts2','La nacelle du laveur de carreaux',cN,1.9,2.6)
BL.salle('jt1','Le quai des chanteurs',(56,152),YS,(96,178),DEPART,0.,FD,'La ville haute commence ici. Le fil d\'or monte vers les grands tuyaux');BL.salle('jt2','Le parvis des voix',(76,152),YS,(38,96),se(122,95.5),0.,FD,'Le Conservatoire. Il n\'est pas fermé');BL.salle('jt3','La place des Syllabes',(36,102),YS,(-24,38),se(81,14),PI/2,FD,'Une colonne sans escalier, au milieu de la place');BL.salle('jt4','La rue du temple',(102,280),YS,(-30,64),se(225,43),-PI/2,FD,'Le temple de la Mémoire est au bout de la rue. Sa porte parle, mais pas à toi')
BL.salle('jt5','Les jardins du nord',(80,176),YH,(-60,14.5),hs(b0),-PI/2,43.,'Les toits se suivent vers l\'est. Une serre brille tout au bout');BL.salle('jt6','La grande serre',(176,262),YH,(-60,24),P_(cS+V(math.cos(aS),0,math.sin(aS))*(rS+1.)+UP*.1),0.,43.);BL.salle('jt7','Les jardins du sud',(60,262),YH,(14.5,76),hs(bS),0.,43.)
O.append('[node name="Reprises" type="Node3D" parent="."]\n')
def reprise(n,p,q,r=6.):O.append(f'[node name="{n}" type="Marker3D" parent="Reprises"]\ntransform = {tr(*P_(np.array(p,float)+UP*.1))}\nmetadata/lacet = {vers(p,q):.3f}\nmetadata/rayon = {r}\n')
ss=lambda x,z:(x,sol1(x,z),z);reprise('Pont',ss(XE,ZE-6),(XE,0,0),8.);reprise('Parvis',ss(122,95),(122,0,0),8.);reprise('Place',ss(81,14),(60,0,8),8.);reprise('Rue',ss(150,14),(236,0,30),8.);reprise('Temple',ss(228,43.5),(236,0,30),8.)
for i,b in enumerate(J_):
    if Polygon(b['dessus']).area>20:reprise(f'Toit{i}',toit_pt(b,1.4),cS,4.)
reprise('Jardins',toit_pt(b0),cS,5.);reprise('Serre',cS+V(math.cos(aS),0,math.sin(aS))*(rS+1.),cS,4.)
O.append('[node name="Pirates" type="Node3D" parent="."]\n[node name="Objets" type="Node3D" parent="."]\n');exec(open('outils/jardins_objets.py').read())
S_=''.join(f'[node name="Lampe{i+1}" type="OmniLight3D" parent="."]\ntransform = {tr(*P_((x,y,z)))}\nlight_color = Color(1, 0.76, 0.46, 1)\nlight_energy = {f:.2f}\nomni_range = {q:.1f}\nomni_attenuation = 1.1\ndistance_fade_enabled = true\ndistance_fade_begin = 34.0\ndistance_fade_length = 8.0\nlight_cull_mask = 4294967293\n\n' for i,(x,y,z,f,q) in enumerate(S.LAMPES))
D=T.ecrire(ZONE+'_ville');GX=''.join(f'[ext_resource type="ArrayMesh" path="res://scenes/region/{ZONE}/{n}.res" id="x_{n}"]\n' for n in D if n.startswith('passe_'))
for n_,(a_,b_) in list(S.portee.items()):
    if n_.startswith(('pres_','men_','mi_')) and n_ not in('pres_',):S.portee[n_]=(a_*.84,b_*.84)          # d'en haut, on voit beaucoup de maisons à la fois : elles se simplifient un peu plus tôt
VS.ecrire(ZONE,'Jardins',DEPART,[n for n in D if not n.startswith(('piece_','passe_'))]+list(DEH),C.cadre(),dict(porte_pont='porte_pont',porte_parole='porte_parole',papillons='papillons',solide='solide',souvenir_ville='souvenir_ville',lieu_memoire='lieu_memoire'),'\nvent = -31.0\nmines_attente = 9999.0\nniveau_eau = -90.0\nravin = false\nhaut_de_vue = -99.0',S_,S.portee,solides=('solide',),ailleurs=DEH,globals_x=GX)
json.dump(dict(PERCHE=[P_(toit_pt(aP)),P_(pP)],NACELLE=[P_(V(qN[0],top(bN_),qN[1])-Z_*1.6),P_(cN)],DEPART=DEPART,R1=R1,R2=R2,R3=R3,CONS=P_((CONS[0],yC,CONS[1]+17.7)),MEM=P_((MEM[0],yM,MEM[1]+20.7)),PLA=P_(cP),ESC=[P_(V(PLA[0]+3.4*math.cos(esc(k)[0]),esc(k)[1],PLA[1]+3.4*math.sin(esc(k)[0]))) for k in range(NM)],PASSERELLE=[P_(W_(1.,0,0)),P_(W_(lB+1.5,0,0))],TOITS=[[b['ilot'],P_(toit_pt(b)),[P_(V(x,top(b),z)) for x,z in b['P']]] for b in J_],SERRE=P_(cS),AS=aS,PORTES={k:[P_(V(*(b['P'][b['trou'][0]]+b['ar'][1][b['trou'][0]]*b['trou'][1]+b['ar'][3][b['trou'][0]]*s)[:1],b['sol'],(b['P'][b['trou'][0]]+b['ar'][1][b['trou'][0]]*b['trou'][1]+b['ar'][3][b['trou'][0]]*s)[1])) for s in(1.4,-1.2)] for k,b in DED.items()}),open(f'/tmp/{ZONE}_reperes.json','w'));print(round(time.time()-t0,1),'s')
