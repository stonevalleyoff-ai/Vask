"""Plantes, cristaux et décors des grottes, en maillages légers. Chaque fonction rend (points, normales, couleurs rgba, uv, faces).
couleur a : part qui brille. uv x : souplesse au vent et au passage de Soren ; uv y : 1 = se referme quand il approche."""
import numpy as np
cs=lambda a:(np.cos(a),np.sin(a))
class M:
    def __init__(s):s.v=[];s.c=[];s.u=[];s.f=[]
    def pt(s,p,c,a=0.,flex=0.,ferme=0.):s.v.append(p);s.c.append((*c,a));s.u.append((flex,ferme));return len(s.v)-1
    def tube(s,pts,r,n,cols,al,flex,bout=True,ferme=0.):
        k=len(pts);o=len(s.v);P=np.array(pts,float)
        for i in range(k):
            t=P[min(i+1,k-1)]-P[max(i-1,0)];t/=np.linalg.norm(t)+1e-9;x=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));x/=np.linalg.norm(x);y=np.cross(t,x)
            for j in range(n):c_,s_=cs(6.2832*j/n);s.pt(P[i]+(x*c_+y*s_)*r[i],cols[i],al[i],flex[i],ferme)
        for i in range(k-1):
            for j in range(n):a,b=o+i*n+j,o+i*n+(j+1)%n;s.f+=[(a,a+n,b),(b,a+n,b+n)]
        if bout:
            e=s.pt(P[-1]+(P[-1]-P[-2])*.12,cols[-1],al[-1],flex[-1],ferme)
            for j in range(n):s.f.append((o+(k-1)*n+j,e,o+(k-1)*n+(j+1)%n))
    def tour(s,prof,n,flex=0.,onde=0.,ferme=0.):
        """profil tourné : (rayon, hauteur, couleur, brillance)"""
        o=len(s.v)
        for r,h,c,a in prof:
            for j in range(n):c_,s_=cs(6.2832*j/n);w=1+onde*np.cos(6.2832*j/n*5)*min(1,r);s.pt((r*c_*w,h-onde*r*.3*np.cos(6.2832*j/n*5),r*s_*w),c,a,flex,ferme)
        for i in range(len(prof)-1):
            for j in range(n):a,b=o+i*n+j,o+i*n+(j+1)%n;s.f+=[(a,a+n,b),(b,a+n,b+n)]
    def lame(s,base,dirh,l,larg,courbe,c0,c1,a1,n=4,ferme=0.,double=True):
        d=np.array([dirh[0],0,dirh[1]]);q=np.array([-dirh[1],0,dirh[0]]);o=len(s.v)
        for i in range(n+1):
            t=i/n;p=np.array(base)+d*l*np.sin(t*courbe)/courbe*1.+np.array([0,l*(1-np.cos(t*courbe))/courbe*-0+l*np.cos(t*courbe*.55)*t,0]);w=larg*np.sin(np.pi*min(1,.18+t*.82))**.8;c=np.array(c0)*(1-t)+np.array(c1)*t
            s.pt(p-q*w,c*.8,a1*t**2,t*t,ferme);s.pt(p+np.array([0,-w*.25,0]),c*1.15,a1*t**2,t*t,ferme);s.pt(p+q*w,c*.8,a1*t**2,t*t,ferme)
        for i in range(n):
            for k in(0,1):a=o+i*3+k;s.f+=[(a,a+3,a+1),(a+1,a+3,a+4)]
    def fin(s):
        v=np.array(s.v,float);f=np.array(s.f,int);n=np.zeros_like(v);k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        for i in range(3):np.add.at(n,f[:,i],k)
        return v,-n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9),np.clip(np.array(s.c,float),0,1),np.array(s.u,float),f
VT,VC,BLEU=(.03,.16,.15),(.10,.46,.34),(.05,.20,.30)
def fougere():
    m=M();r=np.random.default_rng(2)
    for i in range(6):a=i*1.05+r.uniform(-.2,.2);m.lame((0,0,0),cs(a),r.uniform(.8,1.15),.095,r.uniform(1.2,1.8),VT,VC,.25,3)
    return m.fin()
def mousse():
    m=M();r=np.random.default_rng(3)
    for i in range(6):a=i*1.05+r.uniform(-.3,.3);m.lame((r.uniform(-.08,.08),0,r.uniform(-.08,.08)),cs(a),r.uniform(.2,.36),.035,1.2,VT,(.16,.52,.36),.3,2)
    return m.fin()
def corolle():
    """fleur qui se referme au passage"""
    m=M();m.tube([(0,0,0),(.03,.35,0),(0,.62,.02)],[.022,.016,.014],4,[VT,VC,VC],[0,0,.1],[0,.3,.6],False)
    for i in range(6):
        a=i*1.0472;o=len(m.v);d=np.array([np.cos(a),0,np.sin(a)]);q=np.array([-d[2],0,d[0]]);b=np.array([0,.62,.02])
        for t,w,h in((0,.03,0),(.45,.11,.10),(.8,.085,.13),(1,.004,.10)):
            c=np.array((.55,.16,.42))*(1-t)+np.array((1.,.62,.86))*t
            for s_ in(-1,1):m.pt(b+d*t*.36+q*w*s_+np.array([0,h,0]),c,.25+.45*t,.6,1)
        for k in range(3):a_=o+k*2;m.f+=[(a_,a_+2,a_+1),(a_+1,a_+2,a_+3)]
    m.tour([(.05,.62,(1,.85,.45),.9),(.035,.72,(1,.9,.55),1),(.002,.74,(1,.9,.55),1)],5,.6);return m.fin()
def roseau():
    m=M();r=np.random.default_rng(6)
    for i in range(4):
        x,z=r.uniform(-.28,.28,2);h=r.uniform(.9,1.7);dx,dz=r.uniform(-.18,.18,2);m.tube([(x,0,z),(x+dx*.4,h*.55,z+dz*.4),(x+dx,h,z+dz)],[.022,.018,.012],3,[BLEU,(.06,.26,.36),(.10,.55,.70)],[0,.04,.45],[0,.35,1.])
        m.tour([(.002,0,(0,0,0),0)],3);
        for k in range(3):m.v.pop();m.c.pop();m.u.pop()
        p=(x+dx,h,z+dz);o=len(m.v)
        for q,y,al in((.012,0,.8),(.05,.09,1),(.002,.24,1)):
            for j in range(4):c_,s_=cs(j*1.5708);m.pt((p[0]+q*c_,p[1]+y,p[2]+q*s_),(.06,.42,.60),al*.62,1.)
        for k in(0,1):
            for j in range(4):a,b=o+k*4+j,o+k*4+(j+1)%4;m.f+=[(a,a+4,b),(b,a+4,b+4)]
    return m.fin()
def lanterne():
    """pend du plafond : l'origine est en haut"""
    m=M();m.tube([(0,.3,0),(.05,-1.2,.02),(-.03,-2.6,0),(0,-3.6,0)],[.03,.018,.014,.012],3,[VT,VT,BLEU,(.2,.7,.6)],[0,0,.1,.4],[0,.12,.35,.6],False)
    m.tour([(.02,-3.55,(.2,.7,.6),.5),(.20,-3.70,(.16,.62,.56),.45),(.27,-3.88,(.26,.80,.70),.62),(.25,-3.99,(.40,.92,.80),.78),(.16,-4.13,(.58,.98,.88),.85),(.02,-4.2,(.66,1.,.92),.85)],8,.6)
    for i in range(4):a=i*1.57;m.tube([(np.cos(a)*.13,-4.1,np.sin(a)*.13),(np.cos(a)*.17,-4.75-.2*(i%2),np.sin(a)*.17)],[.012,.004],3,[(.3,.8,.7),(.5,1.,.9)],[.6,.9],[.65,.9],False)
    return m.fin()
def champi():
    """touffe de petits champignons"""
    m=M();r=np.random.default_rng(8)
    for i in range(5):
        x,z=r.uniform(-.3,.3,2);h=r.uniform(.12,.42);w=h*r.uniform(.42,.6);m.tube([(x,0,z),(x*1.1,h,z*1.1)],[.03,.022],4,[(.35,.36,.34),(.55,.56,.50)],[0,.1],[0,.1],False);o=len(m.v)
        for q,y,c,al in((.02,h-.01,(.35,.95,.8),.8),(w,h-.03,(.30,.90,.78),.8),(w*.85,h+.07,(.10,.30,.40),.05),(.01,h+.13,(.14,.38,.46),.05)):
            for j in range(6):c_,s_=cs(j*1.0472);m.pt((x*1.1+q*c_,y,z*1.1+q*s_),c,al,.1)
        for k in range(3):
            for j in range(6):a,b=o+k*6+j,o+k*6+(j+1)%6;m.f+=[(a,a+6,b),(b,a+6,b+6)]
    return m.fin()
def cristal(c0,c1,g,n=5,dur=True):
    """bouquet de prismes à facettes nettes"""
    m=M();r=np.random.default_rng(g)
    for i in range(n):
        a=r.random()*6.28;inc=0 if i==0 else r.uniform(.25,.7);l=1. if i==0 else r.uniform(.35,.75);w=.17*l**.6;ax=np.array([np.cos(a)*np.sin(inc),np.cos(inc),np.sin(a)*np.sin(inc)]);x=np.cross(ax,(0,0,1));x/=np.linalg.norm(x);y=np.cross(ax,x);b=np.array([np.cos(a),0,np.sin(a)])*(.0 if i==0 else .14)
        R=[[b+ax*h*l+(x*np.cos(q)+y*np.sin(q))*w*e for q in np.arange(6)*1.0472+.3*i] for h,e in((-.12,.8),(.78,1.),)];S=b+ax*l
        for j in range(6):
            p,q=j,(j+1)%6;k=.75+.45*r.random();cc=np.clip(np.array(c0)*k,0,1);ch=np.clip(np.array(c1)*k,0,1);o=len(m.v)
            m.pt(R[0][p],cc,.10);m.pt(R[0][q],cc,.10);m.pt(R[1][p],ch,.55);m.pt(R[1][q],ch,.55);m.f+=[(o,o+2,o+1),(o+1,o+2,o+3)];o=len(m.v);m.pt(R[1][p],ch,.6);m.pt(R[1][q],ch,.6);m.pt(S,np.clip(np.array(c1)*1.25,0,1),.95);m.f.append((o,o+2,o+1))
    return m.fin()
def chapeau(c):
    """chapeau de parasol, rayon 1, dessus à la hauteur 0 ; lamelles brillantes dessous"""
    c=np.array(c);fonce=c*.16+np.array((.03,.05,.09));m=M();n=20
    m.tour([(.001,.0,fonce*1.7,.05),(.30,-.015,fonce*1.5,.05),(.62,-.07,fonce*1.3,.04),(.85,-.19,fonce,.08),(.98,-.36,c*.55,.45),(1.,-.45,c,.9),(.93,-.47,c*.9,.9),(.60,-.31,c*.55,.65),(.30,-.27,c*.40,.5),(.12,-.40,c*.35,.35)],n,0.,.035)
    # taches claires sur le dessus
    r=np.random.default_rng(int(c.sum()*99))
    for i in range(11):
        a=r.random()*6.28;q=.18+.62*np.sqrt(r.random());w=r.uniform(.03,.075);h=-.07*(q/.62)**2+.012 if q<.62 else -.07-(q-.62)*.52+.02;o=len(m.v);m.pt((q*np.cos(a),h+.012,q*np.sin(a)),c*.9+.1,.75)
        for j in range(6):c_,s_=cs(-j*1.0472);m.pt((q*np.cos(a)+c_*w,h-.006,q*np.sin(a)+s_*w),c*.6,.55)
        m.f+=[(o,o+1+j,o+1+(j+1)%6) for j in range(6)]
    return m.fin()
def pied():
    """tige de parasol : rayon 1 en bas, hauteur 1"""
    m=M();n=9
    for h,q,dx,dz,c,al in((-.06,1.9,0,0,(.13,.11,.14),0),(.05,1.25,.05,.0,(.17,.15,.18),0),(.3,.86,.35,.15,(.22,.21,.22),0),(.62,.70,.3,-.2,(.30,.30,.29),.02),(.88,.72,.06,-.06,(.36,.40,.38),.08),(1.,1.05,0,0,(.32,.62,.60),.3)):
        for j in range(n):c_,s_=cs(6.2832*j/n);m.pt((dx+q*c_*(1+.12*np.cos(3*6.2832*j/n)),h,dz+q*s_*(1+.12*np.cos(3*6.2832*j/n))),c,al)
    for i in range(5):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;m.f+=[(a,b,a+n),(b,b+n,a+n)]
    return m.fin()
def oeuf():
    m=M();m.tour([(.001,0,(.3,.24,.2),0),(.5,.12,(.42,.33,.26),0),(.62,.5,(.55,.44,.34),.05),(.42,.95,(.68,.56,.42),.1),(.001,1.12,(.75,.62,.46),.15)],10);return m.fin()
def lampion():
    m=M();B=(.5,.9,.8);m.tour([(.002,.52,B,.10),(.20,.50,B,.10),(.38,.40,B,.12),(.50,.20,B,.14),(.54,.0,B,.45),(.46,-.03,B,.30),(.20,.10,B,.55),(.06,.05,(1,1,.9),1.)],12)
    for i in range(8):
        a=i*.785;q=.46 if i%2 else .30;l=1.5 if i%2 else 1.0;m.tube([(np.cos(a)*q,-.01,np.sin(a)*q),(np.cos(a)*q*.9,-l*.35,np.sin(a)*q*.9),(np.cos(a)*q*.7,-l*.7,np.sin(a)*q*.7),(np.cos(a)*q*.6,-l,np.sin(a)*q*.6)],[.016,.012,.010,.006],3,[B]*4,[.2,.25,.35,.7],[0,.35,.8,1.4],False)
    return m.fin()
def terrier():
    m=M();T,S=(.20,.12,.08),(.40,.27,.18);m.tour([(.95,-.10,S,0),(.72,.07,S,0),(.50,.17,(.46,.32,.22),0),(.38,.13,T,0),(.33,.07,(.05,.03,.02),0),(.001,.05,(.008,.006,.005),0)][::-1],14,0,.10);return m.fin()
def racine_basse():
    m=M();r=np.random.default_rng(3);m.tube([(-4.6+i*1.15,.18*np.sin(i*1.3),.22*np.cos(i*.9)) for i in range(9)],[.62,.52,.47,.5,.46,.52,.48,.55,.66],9,[(.30,.17,.12) if i%2 else (.40,.24,.16) for i in range(9)],[0]*9,[0]*9);return m.fin()
TOUT=lambda:dict(cristal_chant=cristal((.5,.5,.5),(1,1,1),12,6),lampion=lampion(),terrier=terrier(),racine_basse=racine_basse(),fougere=fougere(),mousse=mousse(),corolle=corolle(),roseau=roseau(),lanterne=lanterne(),champi=champi(),cristal_bleu=cristal((.05,.12,.30),(.35,.65,1.),1),cristal_mauve=cristal((.16,.07,.30),(.80,.55,1.),4),cristal_rose=cristal((.28,.06,.20),(1.,.45,.80),7),
    chapeau_cy=chapeau((.25,.88,1.)),chapeau_tu=chapeau((.22,1.,.70)),chapeau_ma=chapeau((1.,.34,.74)),pied=pied())
