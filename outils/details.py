"""Les objets du décor : ce qu'on accroche aux murs, ce qui pend des plafonds, ce qui traîne au pied des parois.
Chaque pièce reçoit : m (maillage), R (repère du mur, origine au sol, n vers la pièce), H (hauteur libre), r (hasard), S (style du lieu)."""
from formes import *
from habillage import CREME,ORANGE,BLEUN,CUIR,ACIER,NOIR,CUIVRE,OR_,AMBRE,TURQ,VERT_,PAL,_BB,ondule
TOILE=['#7d3f34','#c8b48a','#3d4f68','#6e6a48']
SABLE='#8a6646'
def ch_(r,L):return L[int(r.integers(len(L)))]
# ------------------------------------------------------------------ au mur
def tuyaux_v(m,R,H,r,S):
    n=int(r.integers(2,5));x=-.17*n/2
    for i in range(n):
        q=r.uniform(.045,.095);c=ch_(r,[CREME,ORANGE,ACIER,CUIVRE,'#4f6078','#6a4a3a']);x+=q+.02;h=H if r.random()<.6 else H*r.uniform(.5,.8);p=[pt(R,x,.0,q+.03),pt(R,x,h,q+.03)]
        if h<H:p=coude([p[0],pt(R,x,h,q+.03),pt(R,x+r.uniform(.4,.9)*(1 if i>=n/2 else -1),h,q+.03)],.16)
        tube(m,p,q,c,PEINT if c not in(ACIER,CUIVRE) else NU,6)
        for y in np.arange(.5+r.uniform(0,.6),h-.2,r.uniform(1.5,2.2)):tube(m,[pt(R,x,y-.045,q+.03),pt(R,x,y+.045,q+.03)],q*1.32,ton(c,.72),NU,6)
        x+=q
    if r.random()<.6:y=min(1.3,H*.6);p=dep(R,x-.1,y,.16);roue(m,p,0,0,.15,6,.03,ORANGE,PEINT,0,0,False);tube(m,[pt(R,x-.1,y,.02),pt(R,x-.1,y,.17)],.025,ACIER,NU,5)
def tuyaux_h(m,R,H,r,S):
    y=r.uniform(.25,.5) if r.random()<.35 else min(H-.4,r.uniform(2.1,2.9));l=r.uniform(.9,1.5)
    for i in range(int(r.integers(2,4))):
        q=r.uniform(.05,.09);c=ch_(r,[CREME,ORANGE,'#4f6078',CUIVRE]);tube(m,coude([pt(R,-l,y-.1,.0),pt(R,-l+.12,y,q+.04),pt(R,l-.12,y,q+.04),pt(R,l,y-.1,0)],.1),q,c,PEINT if c!=CUIVRE else NU,6)
        for x in(-l*.5,l*.45):tube(m,[pt(R,x-.05,y,q+.04),pt(R,x+.05,y,q+.04)],q*1.3,ton(c,.7),NU,6)
        y+=.23
def cables(m,R,H,r,S):
    y=min(H-.25,r.uniform(2.2,3.2));l=r.uniform(.8,1.5)
    for s in(-1,1):pave(m,R,s*l,y,.07,.1,.1,ACIER,NU)
    for i in range(int(r.integers(2,5))):tube(m,pend(pt(R,-l,y+.03*i,.08),pt(R,l,y+.03*i,.08),r.uniform(.15,.65)),.022+.012*r.random(),ch_(r,[NOIR,NOIR,ORANGE,CREME,'#33506e']),MAT,4,False)
def coffret(m,R,H,r,S):
    y=min(1.45,H*.6);w,h=r.uniform(.26,.42),r.uniform(.32,.5);c=ch_(r,[CREME,'#6b7c8f','#a95c39','#565d69']);pave(m,R,0,y,w,h,.17,c,PEINT,.03);pave(m,R,-w*.12,y-.03,w*.72,h*.78,.02,ton(c,.86),PEINT,.012,.17);pave(m,R,w*.55,y,.025,.07,.05,NOIR,PEINT,.01,.18)
    pave(m,R,w*.5,y+h*.62,.05,.05,.04,ch_(r,[AMBRE,AMBRE,TURQ]),LUEUR,.015,.13);tube(m,[pt(R,-w*.4,y+h,.08),pt(R,-w*.4,H,.08)],.035,ACIER,NU,5,False)
    if r.random()<.5:tube(m,coude([pt(R,w*.3,y-h,.08),pt(R,w*.3,y-h-.35,.08),pt(R,w*1.7,y-h-.35,.05)],.12),.03,NOIR,MAT,5)
    if r.random()<.5:p=[(-.1,y-.12),(.02,y-.02),(-.04,y-.01),(.09,y+.13),(-.03,y+.02),(.03,y+.01)];plat(m,R,[(a*1.2,b) for a,b in p],NOIR,MAT,.196)
def ventilo(m,R,H,r,S):
    y=min(H-.6,r.uniform(1.8,2.7));q=r.uniform(.36,.5);c=ch_(r,['#565d69','#8c4a34','#5b6d86']);anneau(m,R,0,y,q*.8,q,.13,c,PEINT,14);disque(m,R,0,y,q*.84,'#14151a',MAT,12,.012);a=r.uniform(0,3)
    for i in range(5):p=dep(R,0,y,.05,a+i*1.2566);plat(m,p,[(.06,-.03),(q*.72,-.17),(q*.76,.05),(.06,.07)],ton(ACIER,.8+.08*i),NU,.0)
    tour(m,R,0,y,[(.09,.05),(.07,.11),(0,.12)],ORANGE,PEINT,8)
def hublot(m,R,H,r,S):
    y=min(H-.55,r.uniform(1.5,2.));q=r.uniform(.28,.4);anneau(m,R,0,y,q*.72,q,.09,ch_(r,[ACIER,CREME,'#8c4a34']),PEINT,14);vif=r.random()<S.get('eclaire',.25);disque(m,R,0,y,q*.75,AMBRE if vif else '#1b2a35',LUEUR if vif else VITRE,12,.02)
    for i in range(6):a=i*1.047;rivet(m,R,math.cos(a)*q*.87,y+math.sin(a)*q*.87,.028,ACIER,NU,.085)
    if not vif:p=dep(R,0,y,.024,r.uniform(0,3));plat(m,p,[(-.02,-q*.6),(.015,-.05),(-.03,.02),(.02,q*.55),(-.012,.05),(.0,-.04)],'#9fc3c9',MAT,0)
def rustine(m,R,H,r,S):
    for i in range(int(r.integers(1,4))):
        w,h=r.uniform(.3,.62),r.uniform(.22,.5);y=r.uniform(.6,max(.7,min(H-.5,2.6)));p=dep(R,r.uniform(-.5,.5),y,.0+.012*i,r.uniform(-.35,.35));c=ch_(r,[CREME,'#5b6d86','#a95c39','#6b7c55','#7f8793']);pave(m,p,0,0,w,h,.03,c,PEINT,.015)
        for a,b in _BB:rivet(m,p,a*(w-.07),b*(h-.07),.032,ton(c,.6),NU,.028)
def numero(m,R,H,r,S):
    t=r.uniform(.5,.9);y=min(H-.6,r.uniform(1.7,2.3));chiffre(m,R,0,y,t,str(r.integers(10,99)) if r.random()<.6 else str(r.integers(1,9)),ch_(r,[CREME,CREME,ORANGE]));pave(m,R,0,y-t*.8,t*.9,.03,.004,CREME,MAT,.002)
def cadrans(m,R,H,r,S):
    y=min(1.5,H*.6);n=int(r.integers(2,4));pave(m,R,0,y,.2*n+.05,.24,.07,'#3b414c',PEINT,.03)
    for i in range(n):
        x=(i-(n-1)/2)*.4;anneau(m,R,x,y,.12,.165,.05,CUIVRE,NU,12,.065);disque(m,R,x,y,.125,CREME,MAT,10,.075);p=dep(R,x,y,.08,r.uniform(-2,2));plat(m,p,[(-.012,-.02),(.012,-.02),(0,.105)],'#b8452f',MAT,0)
    tube(m,coude([pt(R,-.1,y-.24,.05),pt(R,-.1,y-.6,.05),pt(R,-.5,y-.6,.02)],.1),.028,CUIVRE,NU,5)
def ecran(m,R,H,r,S):
    y=min(1.6,H*.6);w,h=r.uniform(.4,.6),r.uniform(.26,.36);pave(m,R,0,y,w,h,.13,'#3b414c',PEINT,.04);vif=r.random()<.45;plat(m,R,[(a*(w-.08),y+b*(h-.08)) for a,b in _BB],'#2d6a66' if vif else '#12171d',LUEUR if vif else VITRE,.135)
    if vif:
        for i in range(4):l=r.uniform(.2,.9)*(w-.14);plat(m,R,[(-w+.14,y+h*.5-i*.12),(-w+.14+l,y+h*.5-i*.12),(-w+.14+l,y+h*.5-i*.12+.035),(-w+.14,y+h*.5-i*.12+.035)],'#8ff0dc',LUEUR,.14)
    pave(m,R,0,y-h-.12,w*.9,.05,.2,'#4c525d',PEINT,.02)
def affiche(m,R,H,r,S):
    p=dep(R,0,min(1.65,H*.62),.0,r.uniform(-.09,.09));w,h=r.uniform(.36,.5),r.uniform(.5,.66);c=ch_(r,[CREME,CREME,ORANGE,'#7d3f34']);b=[(-w,-h+r.uniform(0,.12)),(-w*.4,-h),(-w*.1,-h+.1),(w*.5,-h-.02),(w,-h+r.uniform(0,.2)),(w,h),(-w,h)];plat(m,p,b,c,MAT,.014);main_noire(m,p,0,.02,w*1.15,NOIR if c!='#7d3f34' else CREME,.019,r.uniform(-.1,.1))
    pave(m,p,0,-h*.72,w*.62,.035,.004,NOIR if c!='#7d3f34' else CREME,MAT,.002,.016)
    for a in(-1,1):rivet(m,p,a*(w-.05),h-.05,.03,ACIER,NU,.012)
def empreinte(m,R,H,r,S):
    c=ch_(r,[ORANGE,CREME,NOIR]);t=r.uniform(.5,.95);y=min(H-.7,r.uniform(1.4,2.));main_noire(m,R,0,y,t,c,.012,r.uniform(-.3,.3))
    for i in range(3):x=r.uniform(-.25,.25)*t;l=r.uniform(.2,.6)*t;plat(m,R,[(x-.03,y-t*.45),(x+.03,y-t*.45),(x+.018,y-t*.5-l),(x-.018,y-t*.5-l)],c,MAT,.012)
def etagere(m,R,H,r,S):
    w=r.uniform(.6,.95)
    for y in(.75,1.35,1.95):
        if y>H-.4:break
        pave(m,R,0,y,w,.03,.3,'#6b4a35',PEINT,.012);x=-w+.12
        for s in(-1,1):pave(m,R,s*w*.8,y-.1,.03,.09,.2,ACIER,NU,.01)
        while x<w-.12:
            q=r.random();l=r.uniform(.07,.16);h=r.uniform(.1,.36);c=ch_(r,[CREME,ORANGE,'#5b6d86','#6b7c55','#8c4a34',ACIER])
            if q<.4:pave(m,R,x+l,y+.03+h/2,l,h/2,.2,c,PEINT,.015,.04)
            elif q<.8:tour(m,(pt(R,x+l,y+.03,.15),R[1],-R[3],R[2]),0,0,[(l*.8,0),(l*.8,h*.7),(l*.4,h*.85),(l*.4,h),(0,h)],c,PEINT if q<.65 else NU,8)
            x+=2*l+r.uniform(.01,.1)
def armes(m,R,H,r,S):
    pave(m,R,0,1.0,.75,.05,.12,'#6b4a35',PEINT,.015);pave(m,R,0,1.75,.75,.05,.12,'#6b4a35',PEINT,.015)
    for i in range(4):
        x=-.54+i*.36
        if r.random()<.25:continue
        t=r.uniform(-.05,.05);p=dep(R,x,1.35,.16,t);tube(m,[pt(p,0,-.62,0),pt(p,0,-.1,0)],[.055,.04],CUIR,MAT,6);pave(m,p,0,.05,.055,.22,.09,ch_(r,['#3b414c','#5b6d86','#8c4a34']),PEINT,.02,-.05);tube(m,[pt(p,0,.2,0),pt(p,0,.72,0)],.028,ACIER,NU,6);pave(m,p,.06,-.02,.03,.1,.05,ORANGE,PEINT,.01,-.02)
def lanterne(m,R,H,r,S):
    y=min(H-.35,r.uniform(2.1,2.6));pave(m,R,0,y+.2,.05,.09,.06,ACIER,NU);tube(m,coude([pt(R,0,y+.22,.05),pt(R,0,y+.26,.3),pt(R,0,y+.14,.3)],.06),.02,ACIER,NU,5);q=(pt(R,0,y-.2,.3),R[1],-R[3],R[2]);tour(m,q,0,0,[(.0,0),(.1,.0),(.1,.05)],'#3b414c',PEINT,8);tour(m,q,0,0,[(.075,.05),(.09,.14),(.07,.24)],AMBRE,LUEUR,8);tour(m,q,0,0,[(.12,.24),(.09,.3),(.03,.34),(0,.34)],ORANGE,PEINT,8)
def outils(m,R,H,r,S):
    pave(m,R,0,1.5,.7,.42,.03,'#6b4a35',PEINT,.015)
    for i in range(5):
        x=-.5+i*.25;y=1.62;c=ch_(r,[ACIER,ORANGE,CREME]);q=r.random();tube(m,[pt(R,x,y-.42*r.uniform(.6,1),.06),pt(R,x,y,.06)],.018,CUIR if q<.5 else ACIER,NU,5)
        if q<.35:pave(m,R,x,y+.05,.09,.045,.07,ACIER,NU,.015,.03)
        elif q<.7:anneau(m,R,x,y+.07,.035,.075,.03,c,NU,8,.04)
        else:pave(m,R,x,y+.02,.03,.1,.05,c,PEINT,.01,.03)
def toile(m,R,H,r,S):
    """bâche accrochée, à plis"""
    y=min(H-.1,2.7);l=r.uniform(.6,1.);c=ch_(r,TOILE);n=9;P=[];U=[]
    for i in range(n):
        x=-l+2*l*i/(n-1);z=.05+.07*(i%2);b=.25+.18*math.sin(i*1.9)+(.3 if i%3==0 else 0)
        P+=[pt(R,x,y-.12*math.sin(math.pi*(i%4)/3),z*.6),pt(R,x*1.05,b,z)]
    for i in range(n-1):
        a,b,d,e=P[2*i],P[2*i+1],P[2*i+3],P[2*i+2];no=np.cross(b-a,e-a);no=no if no.dot(R[3])>0 else -no;m.add([a,b,d,e],no,ton(c,1.05 if i%2 else .9),MAT,[(0,1,2),(0,2,3)])
    tube(m,[pt(R,-l-.1,y,.06),pt(R,l+.1,y,.06)],.03,'#6b4a35',MAT,5)
    if r.random()<.5:main_noire(m,dep(R,0,1.55,.13),0,0,.6,NOIR if c!='#3d4f68' else CREME,.0)
# ------------------------------------------------------------------ au pied des murs
def planches(m,R,H,r,S):
    for i in range(int(r.integers(2,5))):
        l=min(H*.95,r.uniform(1.3,2.7));x=r.uniform(-.5,.5);a=r.uniform(-.14,.14);p=pt(R,x,0,.30);q=pt(R,x+a*l,l*.985,.05);w=r.uniform(.07,.15);d=unit(q-p);bloc(m,(p+q)/2,(d,R[1],np.cross(d,R[1])),(l/2,w,.022),ch_(r,['#7a5a3a','#6b4a35','#8c6a48',CREME,'#5b6d86']),MAT,.01)
def tole_adossee(m,R,H,r,S):
    l=min(H*.9,r.uniform(1.1,1.9));w=r.uniform(.5,.85);t=.2;v=unit(R[2]*l-R[3]*(l*t));n=unit(np.cross(R[1],v));n=n if n.dot(R[3])>0 else -n;p=dep((pt(R,0,l/2,.03+l*t/2+.05),R[1],v,n),0,0,0,r.uniform(-.1,.1));c=ch_(r,['#a95c39','#5b6d86',CREME,'#6b7c55'])
    if r.random()<.5:ondule(m,p,0,0,w,l/2,c,r)
    else:pave(m,p,0,0,w,l/2,.03,c,PEINT,.012);chiffre(m,p,0,.1,.5,str(r.integers(1,9)),NOIR if c==CREME else CREME,.036)
def engrenages(m,R,H,r,S):
    q=r.uniform(.3,.5);t=.16;v=unit(R[2]-R[3]*t);n=unit(R[3]+R[2]*t);roue(m,(pt(R,-.2,q*.98,.05+q*t),R[1],v,n),0,0,q,9,.08,ch_(r,['#8c4a34',ACIER,'#6a4a3a']),PEINT)
    q2=q*.6;roue(m,(pt(R,.35,q2*.98,.12+q2*t),R[1],v,n),0,0,q2,7,.07,ch_(r,[ORANGE,ACIER]),PEINT);roue(m,(pt(R,.1,.02,.32),R[1],-R[3],R[2]),0,0,.18,7,.05,ACIER,NU)
def bidons(m,R,H,r,S):
    x=-.45
    for i in range(int(r.integers(2,4))):
        q=r.uniform(.15,.2);h=r.uniform(.4,.7);c=ch_(r,[ORANGE,'#4f6078',CREME,'#6b7c55']);tour(m,(pt(R,x,0,q+.02),R[1],-R[3],R[2]),0,0,[(q,0),(q,h*.3),(q*1.06,h*.33),(q,h*.36),(q,h*.64),(q*1.06,h*.67),(q,h*.7),(q,h*.97),(q*.9,h),(0,h*.98)],c,PEINT,10);x+=2*q+r.uniform(.02,.12)
def caissettes(m,R,H,r,S):
    x=-.55
    for i in range(int(r.integers(2,4))):
        w,h=r.uniform(.16,.28),r.uniform(.14,.24);c=ch_(r,['#7a5a3a','#6b7c55','#5b6d86','#a95c39']);y=0
        for k in range(int(r.integers(1,4))):
            pave(m,R,x+w,y+h,w,h,.3-.03*k,c,PEINT,.02);pave(m,R,x+w,y+h,w*.7,.03,.01,ton(c,.6),PEINT,.005,.3-.03*k);y+=2*h
            if r.random()<.5:break
        x+=2*w+.05
def ferraille(m,R,H,r,S):
    """tas de rebuts : plaques, tubes, ressorts"""
    for i in range(int(r.integers(6,10))):
        x,z=r.normal(0,.38),abs(r.normal(.1,.13))+.03;q=r.random();c=ch_(r,['#8c4a34','#5b6d86',CREME,ACIER,'#a95c39','#3b414c']);p=pt(R,x,.02,min(z,.38));ax=unit(R[1]*r.normal()+R[3]*r.normal()*.6+R[2]*r.uniform(.1,.9))
        if q<.45:l=r.uniform(.1,.3);y_=unit(np.cross(ax,R[3]+R[2]*.3));bloc(m,p+R[2]*l*.4,(ax,y_,np.cross(ax,y_)),(l,l*r.uniform(.3,.8),.018),c,PEINT,.008)
        elif q<.8:l=r.uniform(.25,.8);tube(m,[p,p+ax*l],r.uniform(.02,.05),c,NU,5)
        else:roue(m,(p+R[2]*.05,R[1],-R[3],R[2]),0,0,r.uniform(.08,.16),7,.04,c,NU)
def amphores(m,R,H,r,S):
    x=-.4
    for i in range(int(r.integers(2,4))):
        q=r.uniform(.13,.22);h=q*r.uniform(2.,2.8);c=ch_(r,['#a8794c','#cdb092','#7f9a94','#8c6a48']);T=(pt(R,x,0,q+.03),R[1],-R[3],R[2]);tour(m,T,0,0,[(q*.5,0),(q,h*.35),(q*.9,h*.6),(q*.45,h*.82),(q*.6,h),(q*.4,h),(0,h*.8)],c,PIERRE,10);tour(m,T,0,0,[(q*1.0,h*.36),(q*1.03,h*.42),(q*.99,h*.5)],OR_,PIERRE,10);x+=2*q+.08
def niche(m,R,H,r,S):
    """niche oumée : arche, petite figure ronde, filet d'or"""
    y=.95;w,h=.3,.42;a=np.linspace(0,math.pi,8);arc=[(math.cos(t)*w,y+h+math.sin(t)*w) for t in a];p=[(-w,y-h*.6),(w,y-h*.6)]+arc;feuille(m,R,[(q*1.5,y+(c-y)*1.22) for q,c in p],'#c8ab8b',PIERRE,.09);plat(m,R,[(q*1.16,y+(c-y)*1.08) for q,c in p],OR_,PIERRE,.095);plat(m,R,p,'#3a3038',MAT,.10)
    T=(pt(R,0,y-h*.6,.14),R[1],-R[3],R[2]);tour(m,T,0,0,[(.12,0),(.14,.1),(.1,.24),(.05,.28),(.13,.36),(.14,.44),(.08,.55),(0,.57)],'#dac2a6',PIERRE,10);pave(m,R,0,y-h*.68,w*1.6,.05,.24,'#c0a183',PIERRE,.03)
def frise(m,R,H,r,S):
    """gravures oumées : cercles emboîtés et traits"""
    y=min(H-.5,r.uniform(1.3,2.));x=-.8
    for i in range(int(r.integers(3,5))):
        q=r.uniform(.14,.24);c=OR_ if r.random()<.35 else '#8f7a55';anneau(m,R,x,y,q*.72,q,.018,c,PIERRE,12)
        if r.random()<.6:disque(m,R,x+r.uniform(-.3,.3)*q,y,q*.3,c,PIERRE,8,.016)
        if r.random()<.6:pave(m,R,x,y-q*1.6,.02,q*.45,.014,c,PIERRE,.006)
        x+=q*2+.1
# ------------------------------------------------------------------ au plafond : R a sa normale vers le bas, H = hauteur libre
def suspension(m,R,H,r,S):
    l=min(r.uniform(.3,1.),H-2.7);l=max(l,.12);d=R[3];tube(m,[pt(R,0,0,0),pt(R,0,0,l)],.016,NOIR,MAT,4,False);T=dep(R,0,0,l);c=ch_(r,[ORANGE,CREME,'#4f6078']);tour(m,T,0,0,[(.03,-.06),(.08,0),(.26,.17),(.24,.17),(.05,.05)],c,PEINT,10);tour(m,T,0,0,[(.07,.05),(.1,.13),(.05,.2),(0,.21)],AMBRE,LUEUR,8)
def poutrelle(m,R,H,r,S):
    l=S['_l'];c=ch_(r,['#5b6470','#8c4a34','#4c5a70']);w=.13
    pave(m,R,0,0,l,w,.05,c,PEINT,.015,.18);pave(m,R,0,0,l,.035,.18,ton(c,.8),PEINT,.01)
    for x in np.arange(-l+.4,l,1.3):rivet(m,R,x,.08,.03,ACIER,NU,.23)
def chaine(m,R,H,r,S):
    l=min(H-2.6,r.uniform(.5,1.8));l=max(.25,l);n=max(2,int(l/.19));p=[pt(R,0,0,i*l/n) for i in range(n+1)]
    for i in range(n):e=R[1] if i%2 else R[2];tube(m,[p[i],p[i]*.5+p[i+1]*.5+e*.05,p[i+1],p[i]*.5+p[i+1]*.5-e*.05,p[i]],.016,ACIER,NU,3,False)
    q=p[-1];d=R[3];tube(m,[q,q+d*.12,q+d*.22+R[1]*.07,q+d*.2+R[1]*.15,q+d*.1+R[1]*.16],[.03,.03,.028,.022,.008],ORANGE,PEINT,6)
def cables_plafond(m,R,H,r,S):
    l=S['_l']*.8
    for i in range(int(r.integers(2,4))):y=r.uniform(-.3,.3);tube(m,pend(pt(R,-l,y,.02),pt(R,l,y+r.uniform(-.4,.4),.02),min(r.uniform(.12,.5),max(.1,H-2.8))),.025,ch_(r,[NOIR,NOIR,ORANGE,'#33506e']),MAT,4,False)
def gaine(m,R,H,r,S):
    l=S['_l'];q=r.uniform(.14,.2);c=ch_(r,[ACIER,CREME,'#8c4a34']);tube(m,[pt(R,-l,0,q+.03),pt(R,l,0,q+.03)],q,c,NU if c==ACIER else PEINT,8)
    for x in np.arange(-l+.3,l,1.3):tube(m,[pt(R,x-.04,0,q+.03),pt(R,x+.04,0,q+.03)],q*1.15,ton(c,.75),NU,8)
# ------------------------------------------------------------------ dehors
def congere(m,R,L,h,p,r):
    """le sable s'est entassé contre le mur"""
    n=max(4,int(L/.8));g=5;P=[];N=[];F=[];e=np.sin(np.linspace(0,math.pi,n+1))**.7*(1+.35*np.sin(np.linspace(0,1,n+1)*r.uniform(5,11)+r.uniform(0,6)))
    for i in range(n+1):
        x=-L/2+L*i/n
        for j in range(g+1):
            t=j/g;y=h*e[i]*(1-t)**1.7-.05*(j==g);z=p*(.35+.65*e[i])*t;P.append(pt(R,x,y,z));N.append(R[2]*1.+R[3]*(h/p)*1.6*(1-t)+R[1]*.0)
    for i in range(n):
        for j in range(g):a=i*(g+1)+j;b=a+g+1;F+=[(a,b,b+1),(a,b+1,a+1)]
    m.add(P,N,SABLE,MAT,F)
def lambeaux(m,R,L,r,c):
    """bord supérieur déchiré : des lames tordues dépassent"""
    x=-L/2+r.uniform(.2,1.5)
    while x<L/2-.3:
        w=r.uniform(.18,.5);h=r.uniform(.25,1.05);a=r.uniform(-.35,.35);p=(pt(R,x,-.05,0),R[1],unit(R[2]+R[3]*r.uniform(-.5,.5)),R[3]);feuille(m,p,[(-w,0),(w,0),(w*.6+a*h,h*r.uniform(.45,.8)),(a*h+w*.1,h),(-w*.5+a*h*.6,h*r.uniform(.4,.75))],ton(c,r.uniform(.75,1.1)),PEINT,.04,-.02);x+=w*2+(r.uniform(.05,.5) if r.random()<.6 else r.uniform(1.5,4.5))
MURS=dict(
 epave=[(tuyaux_v,3),(tuyaux_h,2),(cables,3),(coffret,2),(ventilo,1.5),(hublot,2),(rustine,2.5),(numero,1),(cadrans,1.5),(ecran,1.2)],
 camp=[(tuyaux_v,1.2),(cables,2),(coffret,1.6),(ventilo,1),(affiche,2.4),(empreinte,1.4),(etagere,1.6),(armes,1.1),(lanterne,1.6),(outils,1.2),(toile,1.3),(rustine,1.6),(cadrans,.8),(numero,.8)],
 dehors=[(rustine,3),(numero,1.3),(cables,1.4),(ventilo,1),(tuyaux_v,1.),(coffret,.8),(hublot,1.2)],
 dehors_camp=[(affiche,1.6),(empreinte,1.6),(toile,2),(lanterne,2.2),(rustine,2),(cables,1.4),(coffret,1),(numero,1)],
 oume=[(niche,1.6),(frise,3)])
PIEDS=dict(epave=[(ferraille,3),(tole_adossee,1.6),(planches,1),(engrenages,2),(bidons,1.2),(caissettes,1)],camp=[(ferraille,1.6),(planches,1.8),(tole_adossee,1.6),(engrenages,1.4),(bidons,2),(caissettes,2.4)],dehors=[(ferraille,3),(tole_adossee,2),(planches,1),(engrenages,1)],dehors_camp=[(caissettes,2),(bidons,2),(planches,2),(tole_adossee,1.6),(ferraille,1.6),(engrenages,1)],oume=[(amphores,1)])
HAUTS=dict(epave=[(cables_plafond,2),(chaine,1.5),(poutrelle,2),(gaine,2)],camp=[(suspension,2),(cables_plafond,2),(chaine,1),(poutrelle,1.6),(gaine,1.4)],oume=[])
LIBRES=(tuyaux_h,cables,coffret,ventilo,hublot,rustine,numero,cadrans)      # ceux qu'on peut accrocher en hauteur
def tire(r,L):p=np.array([a[1] for a in L],float);return L[int(r.choice(len(L),p=p/p.sum()))][0]
