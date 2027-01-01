"""Les Hauts quartiers et les Jardins des toits : du pont de l'est au Conservatoire des voix, la place des Syllabes, la rue du temple ; et au-dessus, tout un quartier de toits plantés.
Usage : G=<godot> bash outils/ville.sh jardins  (après faubourgs)"""
import sys,time,math,json,numpy as np;t0=time.time();sys.path.insert(0,'outils')
from ville_rue import *
import ville_rue as VR,ville_scene as VS,blocs as BL,habillage as ha,recoins as RC
ZONE='jardins';P_=lambda p:tuple(round(float(v),3) for v in p);vers=lambda p,q:math.atan2(-(q[0]-p[0]),-(q[2]-p[2]))
XE=100.;ZE=float(VP.ravin(XE))-VP.RL                                                                # le bout nord du pont de l'est
ANNEAU=[(66,176),(79,142),(95,110),(88,82),(97,73),(87,50),(70,33),(48,18),(56,-8),(91,-14),(126,-10),(157,-15),(184,-13),(214,-12),(254,-12),(264,18),(254,48),(213,46),(186,46),(159,41),(131,42),(149,70),(147,104),(138,150),(140,176)]
JD=lambda b:VP.JARDINS.contains(Point(*b['c']))
S=Quartier(ZONE,ANNEAU,JD,(36,-72,290,176));T,A,C,co=S.T,S.A,S.C,S.co;IL={};C.ech=(0.,64.,-4.,84.)
for b in S.BA:IL.setdefault(b['ilot'],[]).append(b)
toits={};G=np.random.default_rng(4)
CONS=(122.,72.);MEM=(236.,18.);PLA=(70.,10.);yC,yM,yP=sol1(*CONS),sol1(*MEM),sol1(*PLA);print('sols',yC,yM,yP)
# ------------------------------------------------------------------ les maisons où l'on entre
OUVERTES=[('ecole',108,132,1,0),('musicien',98,96,2,0),('bureau',84,40,2,0),('herboriste',150,12,2,0),('tablee',176,20,2,0)];DED={}
for genre,x,z,et,es in OUVERTES:
    L=sorted([b for b in S.maisons if 'ouverte' not in b and VD.ouvrable(b,bool(es)) and A.porte_de(b)>=0 and b['p'].area<230 and S.aire.contains(Point(*((b['P'][A.porte_de(b)]+b['ar'][0][A.porte_de(b)])/2+b['ar'][3][A.porte_de(b)]*1.5)))],key=lambda b:d2(b['c'],(x,z)))
    for b in L[:10]:
        b['iporte']=A.porte_de(b)
        try:VD.preparer(b,et,bool(es));DED[genre]=b;break
        except Exception as e:b.pop('ouverte',None)
    if genre not in DED:print('pas de maison pour',genre,len(L))
print({k:P_(b['c']) for k,b in DED.items()})
bP=min((b for b in S.maisons if JD(b) and b['ilot'] in(536,505) and 'ouverte' not in b),key=lambda b:d2(b['c'],(140,-38)));aP=min((b for b in S.maisons if JD(b) and b is not bP),key=lambda b:b['p'].distance(bP['p'])+abs(b['ilot']-bP['ilot'])*.001);bP['H']=aP['sol']+aP['H']+4.3-bP['sol'];bP['n']=max(2,round(bP['H']/3.05));bP['toit']='terrasse'      # le toit du guetteur : trop haut pour un seul saut
S.batir()
interdit=lambda p:d2(p,CONS)<27 or d2(p,PLA)<15 or d2(p,MEM)<28 or abs(p[0]-XE)<9 and p[1]>ZE-12
S.passages(11,9,70,interdit=interdit)
# ------------------------------------------------------------------ le Conservatoire et le temple, vus de tout près
for n,(x,z),y in(('conservatoire',CONS,yC),('memoire',MEM,yM)):getattr(VO,n)(T('monument_'+n),x,z,y)
def rond_solide(c,r,y,h,n=40):co.extend([[V(c[0]+r*math.cos(a),y-1,c[1]+r*math.sin(a)),V(c[0]+r*math.cos(e),y-1,c[1]+r*math.sin(e)),V(c[0]+r*math.cos(e),y+h,c[1]+r*math.sin(e)),V(c[0]+r*math.cos(a),y+h,c[1]+r*math.sin(a))] for a,e in((k*2*PI/n,(k+1)*2*PI/n) for k in range(n))]);C.bati(VO.rond(r,24,c),y+h)
rond_solide((CONS[0],CONS[1]+2),15.,yC,10.5);rond_solide(MEM,19.8,yM,15.);VO.porche_solide(co,CONS[0],CONS[1]+16.8,yC,2.7,2.,3.2,(0,1));VO.porche_solide(co,MEM[0],MEM[1]+19.8,yM,2.9,2.1,3.6,(0,1))
for k in range(17):a=PI+k*PI/16;VM.cube(co,V(CONS[0]+math.cos(a)*17.5,yC+4,CONS[1]+math.sin(a)*14+4),X1,Z1,(1.5,6,1.5))
for x,z,y,c in((CONS[0],CONS[1]+21.,yC,1.),(MEM[0],MEM[1]+24.5,yM,1.)):C.lampe(x,y+3.,z,1.2,12.,True)
m=T('parvis')
for k in range(9):                                                                                    # le parvis du Conservatoire : des bancs de pierre en arc, tournés vers la porte, et des conques pour parler de loin
    a=.35+k*.305;r=21.6;p=V(CONS[0]+math.cos(a)*r,yC,CONS[1]+2+math.sin(a)*r)
    if abs(a-PI/2)<.25 or S.bloc.distance(Point(p[0],p[2]))<.7:continue
    VM.banc(m,co,V(p[0],sol1(p[0],p[2]),p[2]),math.atan2(-math.cos(a),-math.sin(a)),G)
def conque(m,p,l,e=1.):
    """une conque de pierre : on y parle, et quelqu'un entend à l'autre bout de la place"""
    x,z=VM.axes(l);R=(p+UP*1.55*e,x,UP,z);FO.tour(m,H(p),0,0,[(.34*e,0),(.34*e,.14*e),(.16*e,.3*e),(.12*e,1.*e)],'#8b8ea2',PIERRE,10);FO.tour(m,R,0,0,[(.12*e,-.42*e),(.42*e,-.30*e),(.70*e,.02*e),(.74*e,.10*e),(.66*e,.08*e),(.36*e,-.18*e),(.0,-.26*e)],'#a7a9bc',PIERRE,18);FO.anneau(m,R,0,0,.68*e,.76*e,.12*e,OR,NU,20);FO.disque(m,R,0,0,.10*e,OR,NU,10,-.12*e);VM.cube(co,p+UP*1.1*e,x,z,(.6*e,1.1*e,.35*e))
for x,z,l in((110.,96.6,2.6),(134.5,96.2,-2.6)):conque(m,V(x,sol1(x,z),z),l,1.25)
# ------------------------------------------------------------------ la place des Syllabes : la colonne qui portait un escalier, et ce qui en reste
J_=[b for b in S.maisons if JD(b)]
b0=min((b for b in J_ if b['c'][1]<0),key=lambda b:b['p'].distance(Point(*PLA)));YJ=b0['sol']+b0['H']+.50;import shapely.ops as SO;pB=np.array(SO.nearest_points(b0['p'],Point(*PLA))[0].coords[0]);print('premier toit :',b0['ilot'],P_(b0['c']),YJ,'à',round(b0['p'].distance(Point(*PLA)),1))
m=T('colonne');cP=V(PLA[0],yP,PLA[1]);RC_=1.5;RE_=5.2                                          # l'escalier montait en tournant jusqu'aux toits (YJ)
FO.tour(m,H(cP),0,0,[(3.1,0),(3.1,.35),(2.7,.5),(2.2,.62),(1.75,1.1),(RC_,1.5),(RC_,YJ-yP-1.),(2.,YJ-yP-.4),(2.3,YJ-yP),(2.3,YJ-yP+.3),(0,YJ-yP+.3)],'#6b7596',PIERRE,18);co.append(('m',VO.rond(RC_+.05,14,PLA),yP,YJ-yP+.3,((1,0),(1,.99),(0,1))));co.append(('m',VO.rond(2.9,14,PLA),yP,.5,((1,0),(.9,.9),(0,1))))
for k in range(9):FO.tour(m,H(cP+UP*(2.2+k*2.05)),0,0,[(RC_+.02,0),(RC_+.09,.05),(RC_+.09,.16),(RC_+.02,.2)],OR,NU,18)
VO.coupole(m,PLA,YJ+.3,1.6,2.6,'#2c5f6a',14,7)
NM=44;TOURS_=1.75;A0=math.atan2(pB[1]-PLA[1],pB[0]-PLA[0])-TOURS_*2*PI*(NM-1)/NM;esc=lambda k:(A0+k/NM*TOURS_*2*PI,yP+.45+(YJ-yP-.45)*(k+1)/NM)                   # la marche k : son angle, sa hauteur
def marche_(m,k,co_=None,c1='#9a9cb0',c2='#5b6888',kk=PIERRE):
    a,y=esc(k);da=TOURS_*2*PI/NM/2*1.04;q=lambda r,t,h:V(PLA[0]+r*math.cos(t),h,PLA[1]+r*math.sin(t));P=[q(RC_-.05,a-da,y),q(RE_,a-da,y),q(RE_,a+da,y),q(RC_-.05,a+da,y)];B=[p-UP*(.55 if i in(0,3) else .22) for i,p in enumerate(P)];VB.quad(m,*P,UP,c1,kk);VB.quad(m,*B,-UP,FO.ton(c2,.7),kk);VB.quad(m,P[1],P[2],B[2],B[1],q(1,a,0)-q(0,a,0),c2,kk);w=V(-math.sin(a),0,math.cos(a));VB.quad(m,P[0],P[1],B[1],B[0],-w,c1,kk);VB.quad(m,P[2],P[3],B[3],B[2],w,c2,kk)
    if co_ is not None:co_+=[P,B]
for k in(0,1,2):marche_(m,k,co)                                                                       # trois marches tiennent encore
for k in(5,9,16,17,25,33,38):a,y=esc(k);q=V(PLA[0]+(RC_+.35)*math.cos(a),y-.25,PLA[1]+(RC_+.35)*math.sin(a));FO.bloc(m,q,(V(math.cos(a),0,math.sin(a)),UP,V(-math.sin(a),0,math.cos(a))),(.55,.22,.28),'#7a819c',PIERRE,.06)   # les autres sont cassées au ras de la colonne
g=np.random.default_rng(12)
for k in range(15):a=g.uniform(0,6.28);r=g.uniform(3.6,8.6);x,z=PLA[0]+r*math.cos(a),PLA[1]+r*math.sin(a);e=g.uniform(.25,.62);FO.bloc(m,V(x,sol1(x,z)+e*.35,z),(FO.unit(V(1,g.normal()*.25,g.normal())),FO.unit(V(g.normal()*.2,1,g.normal()*.2)),FO.unit(V(g.normal(),0,1))),(e,e*.55,e*.8),['#7a819c','#6c7490','#5b6888'][k%3],PIERRE,.08);e>.42 and VM.cube(co,V(x,sol1(x,z)+e*.35,z),X1,Z1,(e*.8,e*.5,e*.7))
mp=T('passe_escalier')                                                                                # le même escalier, entier : il n'existe que dans la Mémoire
cp=[];[marche_(mp,k,cp,'#ffffff','#d8d8d8',MAT) for k in range(3,NM)]
for k in range(3,NM-1):
    p,q=[V(PLA[0]+(RE_-.12)*math.cos(esc(i)[0]),esc(i)[1]+.95,PLA[1]+(RE_-.12)*math.sin(esc(i)[0])) for i in(k,k+1)];FO.tube(mp,[p,q],.06,'#ffffff',MAT,5,False);FO.tube(mp,[p,p-UP*.95],.035,'#ffffff',MAT,4,False);cp.append([p-UP*.9,q-UP*.9,q+UP*.1,p+UP*.1])
aF,yF=esc(NM-1);print('escalier : angle du haut',round(math.degrees(aF)%360),'hauteur',yF)
S.C.bati(VO.rond(1.6,12,PLA),YJ)
dB=np.array([math.cos(aF),math.sin(aF)]);qB=np.array(PLA)+dB*(RE_-1.2);lB=np.hypot(*(pB-qB))+.5;xB=np.array([-dB[1],dB[0]]);W_=lambda t,u,y:V(qB[0]+dB[0]*t+xB[0]*u,yF+y,qB[1]+dB[1]*t+xB[1]*u)     # la passerelle, jusqu'au premier toit
FO.bloc(mp,W_(lB/2,0,-.2),(V(dB[0],0,dB[1]),UP,V(xB[0],0,xB[1])),(lB/2,.2,1.3),'#ffffff',MAT,.04);VM.cube(cp,W_(lB/2,0,-.2),V(dB[0],0,dB[1]),V(xB[0],0,xB[1]),(lB/2,.2,1.3))
for s_ in(-1,1):
    u0=1.6 if s_*1>0 else 1.6;FO.tube(mp,[W_(u0,s_*1.2,.95),W_(lB,s_*1.2,.95)],.07,'#ffffff',MAT,5,False);[FO.tour(mp,H(W_(t,s_*1.2,0)),0,0,[(.10,0),(.14,.35),(.06,.7),(.10,.95)],'#ffffff',MAT,6) for t in np.linspace(u0,lB,9)];cp.append([W_(u0,s_*1.2,0),W_(lB,s_*1.2,0),W_(lB,s_*1.2,1.),W_(u0,s_*1.2,1.)])
mq=T('passe_escalier_solide');Q=VB.triangles(cp);mq.add(Q,UP,'#ffffff',0,np.arange(len(Q)).reshape(-1,3),None,None,False)
# ------------------------------------------------------------------ le quai, le garde-corps du ravin
m=T('quai');r=[(x,float(VP.ravin(x))-VP.RL+.35) for x in np.linspace(58,150,40)]
for a,b in zip(r[:-1],r[1:]):
    if min(abs(a[0]-XE),abs(b[0]-XE))<4.4:continue
    S.garde(m,V(a[0],sol1(a[0],a[1]-1.),a[1]),V(b[0],sol1(b[0],b[1]-1.),b[1]))
for s in(-1,1):S.garde(m,V(XE+s*4.6,9.,ZE+.35),V(XE+s*4.6,9.,ZE-1.2))
for s in(-1,1):VM.cube(co,V(XE+s*3.35,12.1,ZE-2.4),X1,Z1,(1.35,3.3,1.5))
VM.cube(co,V(XE,14.5,ZE-2.4),X1,Z1,(2.1,.95,1.2));VM.cube(co,V(XE,12.,ZE-.4),X1,Z1,(3.,3.2,.2))
# ------------------------------------------------------------------ les murs du quartier, la porte du Cadran
PC=(56.5,1.5);BAR=S.fermer(5.4,[(PC[0],PC[1],14.)]);out=[b for b in BAR if d2(b[0],PC)<14];print('passage du Cadran :',[(P_(b[0]),round(b[3],1)) for b in out])
import shapely
# ------------------------------------------------------------------ le sol
ruelles=S.aire.buffer(13.,join_style=2);qn=Polygon([(x,float(VP.ravin(x))-VP.RL) for x in np.linspace(-20,300,80)]+[(300,-90),(-20,-90)]);region=ruelles.intersection(qn);percees=unary_union([Polygon(b['I']) for b in DED.values()]) if DED else None;S.paver(region,percees=percees)
S.rosace(PLA[0],PLA[1],12.);S.rosace(CONS[0],CONS[1]+0.,24.) if False else None
OB=[(PLA[0],PLA[1],4.4),(CONS[0],CONS[1]+2,16.5)]+[(CONS[0]+math.cos(PI+k*PI/16)*17.5,CONS[1]+math.sin(PI+k*PI/16)*14+4,2.8) for k in range(17)]+[(MEM[0],MEM[1],21.)]
R1=S.route([(XE,ZE-5),(CONS[0],CONS[1]+22.6)],obst=OB);R2=S.route([(CONS[0]-3,CONS[1]+22.4),(PLA[0]+5,PLA[1]+5)],obst=OB);R3=S.route([(PLA[0]+6,PLA[1]+1),(MEM[0],MEM[1]+26.)],obst=OB);S.libre=[(tuple(p),2.4) for r in(R1,R2,R3) for p in r[::2]];[S.ligne(r) for r in(R1,R2,R3)];print('routes',[round(LineString(r).length) for r in(R1,R2,R3)])
exec(open('outils/jardins_jeu.py').read())
