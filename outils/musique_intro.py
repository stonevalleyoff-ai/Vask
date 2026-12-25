"""Musique et bruitages de l'introduction, entièrement calculés. Tempo 120 : un temps toutes les demi-secondes."""
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;R=np.random.default_rng(7);DUR=126.;N=int(DUR*SR);mix=np.zeros((N,2));env_r=np.zeros((N,2))   # mix sec, et envoi vers la réverbération
hz=lambda m:440*2**((m-69)/12)
def filt(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x,0)
    if hi:x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x,0)
    return x
def scie(f,n,ph=None):
    """dent de scie sans repliement (polyBLEP)"""
    d=f/SR if np.ndim(f) else np.full(n,f/SR);p=(np.cumsum(d)+(R.random() if ph is None else ph))%1;y=2*p-1
    a=p<d;t=p[a]/d[a];y[a]-=t+t-t*t-1;b=p>1-d;t=(p[b]-1)/d[b];y[b]-=t*t+t+t+1;return y
def adsr(n,a,d,s,r):
    e=np.full(n,float(s));A,D_,Q=int(a*SR),int(d*SR),int(r*SR);A=min(A,n);e[:A]=np.linspace(0,1,A);k=min(D_,n-A);e[A:A+k]=np.linspace(1,s,k) if k>0 else 0;Q=min(Q,n);e[n-Q:]*=np.linspace(1,0,Q);return e
def pose(x,t,g=1.,pan=0.,rev=.2):
    i=int(t*SR);m=min(len(x),N-i)
    if m<=0:return
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    mix[i:i+m]+=x[:m]*g;env_r[i:i+m]+=x[:m]*g*rev
# ---- instruments
def basse(m,d,v,ouv):
    n=int(d*SR);f=hz(m);x=scie(f,n)+scie(f*1.006,n)*.8+np.sign(np.sin(np.pi*2*f/2*np.arange(n)/SR))*.35;e=adsr(n,.004,.10,.45,.03);return np.tanh(filt(x,35,180+ouv*(1.)))*e*v
def nappe(ms,d,ouv,a=1.2,r=1.5):
    n=int((d+r)*SR);o=np.zeros((n,2));t=np.arange(n)/SR
    for m in ms:
        for k in range(5):
            f=hz(m)*(1+(k-2)*.0032+.0016*np.sin(2*np.pi*(.17+.05*k)*t+R.random()*6));x=scie(f,n);p=(k-2)/2.4;o[:,0]+=x*np.cos((p+1)*np.pi/4);o[:,1]+=x*np.sin((p+1)*np.pi/4)
    e=adsr(n,a,.1,1,r)[:,None];return filt(o/len(ms)/3,90,ouv)*e
def cordes(ms,d,ouv,v0=.4):
    """trémolo d'archets : la tension"""
    n=int(d*SR);t=np.arange(n)/SR;tr=.55+.45*np.abs(np.sin(np.pi*8*t+.3*np.sin(3*t)));return nappe(ms,d-.4,ouv,.6,.4)[:n]*tr[:,None]*np.linspace(v0,1,n)[:,None]
def tambour(f0=62,d=.9,v=1.,peau=.35):
    n=int(d*SR);t=np.arange(n)/SR;f=f0*(1+1.9*np.exp(-t*34));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*(3.4/d));b=filt(R.normal(size=n),180,2400)*np.exp(-t*38)*peau;return np.tanh((x+b)*1.5)*v
def metal(d=.5,v=1.):
    n=int(d*SR);t=np.arange(n)/SR;x=sum(np.sin(2*np.pi*f*t+R.random()*6)*np.exp(-t*k) for f,k in((317,9),(522,11),(811,14),(1290,18),(2110,24),(3370,30)));return (x/6+filt(R.normal(size=n),2000)*np.exp(-t*60)*.3)*v
def cloche(m,d=4.,v=1.):
    """cloche de verre : le timbre des Oumé"""
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m);x=sum(a*np.sin(2*np.pi*f*r*t+.4*np.sin(2*np.pi*f*r*.5*t)*np.exp(-t*6))*np.exp(-t*k) for r,a,k in((1,1,1.1),(2.01,.42,1.8),(2.98,.26,2.6),(5.43,.14,4.5),(8.2,.07,7)));return x*adsr(n,.003,.1,1,.3)*v*.5
def montee(d,lo=300,hi=7000):
    n=int(d*SR);x=R.normal(size=(n,2));o=np.zeros((n,2));B=2048;u=np.linspace(0,1,n)
    for i in range(0,n,B):
        c=lo*(hi/lo)**(i/n);y=filt(x[max(0,i-B):i+B],c*.6,c*1.5);o[i:i+B]=y[-len(o[i:i+B]):]
    return o*(u**2.2)[:,None]
def coup(t,v=1.):pose(tambour(44,2.2,1.,.5),t,v,0,.5);pose(tambour(66,1.2,.6,.6),t+.012,v,-.2,.5);pose(metal(1.4,.35),t,v,.3,.8)
# ==== A. la prime : presque rien, puis le cœur du réacteur
D2,A2=38,45
pose(nappe([26,38],19.,260,4.,2.),1.,.55,0,.4);pose(nappe([45,50,53],9.,700,4.,3.),9.5,.20,0,.6)
MOTIF=[(74,0),(81,.75),(80,1.5),(76,2.75)]                          # ré, la, sol dièse, mi : la question des Oumé
for m,t in MOTIF:pose(cloche(m,5,.30),5.2+t,1,R.uniform(-.5,.5),1.)
for t in np.arange(12.,19.5,1.):pose(tambour(48,.7,.5,.15),t,.35+.05*(t-12),0,.3);pose(tambour(44,.5,.35,.1),t+.22,.35+.04*(t-12),0,.3)
pose(montee(3.2),16.3,.10,0,.5)
# ==== B. la poursuite, 19,5 à 61
ACC=[(38,[50,57,62,65]),(34,[50,58,62,65]),(41,[53,57,60,65]),(36,[52,55,60,64]),(38,[50,57,62,65]),(34,[53,58,62,65]),(43,[50,55,58,62]),(45,[49,52,57,64])]
ARP=[0,2,1,3,2,1,3,2]
t0=19.5;coup(t0,.8)
for b in range(83):                                                  # un temps = 0,5 s
    t=t0+b*.5;k=b//8%8;f,ac=ACC[k];inten=min(1,b/70);fin=t>58.9
    for s in range(4):
        if t+s*.125>60.95:continue
        acc=1. if s==0 else .62 if s==2 else .48;m=f+(12 if (b*4+s)%16 in(6,11,14) else 0);pose(basse(m,.115,acc,250+900*inten+(260 if s==0 else 0)),t+s*.125,.30,0,.05)
    if b%2==0:pose(tambour(56,.7,1.),t,.62,0,.15)
    if b%8 in(3,6) or b>44 and b%8==5:pose(tambour(82,.45,.8),t+.25,.42,-.35,.2)
    if b>=24:
        if b%2==1:pose(metal(.35,.6),t,.20+.1*inten,.3,.3)
        a=ac[ARP[b%8]]+12;pose(cloche(a,1.2,.5),t,.13,-.3 if b%2 else .3,.6);pose(cloche(ac[ARP[(b+3)%8]]+12,1.,.4),t+.25,.10,.4,.6)
    if b>=48:
        for s in range(4):pose(filt(R.normal(size=2600),5000)*np.exp(-np.arange(2600)/420),t+s*.125,.045*(1 if s%2==0 else .6),.2,.1)
        if b%16 in(13,14,15):
            for s in range(2):pose(tambour(96-6*(b%16-13),.35,.8),t+s*.25,.40,.3-.3*s,.25)
    if b%8==0 and b>=24:pose(nappe(ac,4.,900+1500*inten,.5,.8),t,.20+.13*inten,0,.35)
    if b%8==0 and b>=48:pose(cordes([ac[2]+12,ac[3]+12],4.,3200),t,.16,0,.4)
pose(montee(3.),58.,.30,0,.4)
# ==== le temps se fige : tout s'arrête net à 61. Une seule note, très loin
pose(cloche(74,3.6,.5),61.15,.35,-.3,1.);pose(cloche(81,3.,.4),62.4,.25,.3,1.)
# ==== C. la panne
coup(64.6,1.2);pose(nappe([26,27,38],23.,300,.4,4.),64.7,.62,0,.4)
for t in np.arange(66.6,87,2.):pose(tambour(42,1.1,.7,.12),t,.5,0,.4);pose(tambour(40,.9,.5,.1),t+.32,.5,0,.4)
pose(cordes([50,51,57],13.,1500,.1),74.,.20,0,.5);pose(montee(2.2,200,4000),84.8,.2,0,.4)
# ==== D. la chute
t0=87.
for b in range(63):
    t=t0+b*.5;k=b//8%8;f,ac=ACC[k];mince=101.<=t<106.;u=b/63
    if not mince:
        if b%4==0:pose(tambour(50,1.,1.,.3),t,.72,0,.25)
        if b%4==2 and b>12:pose(tambour(74,.6,.9),t,.45,.3,.25)
        if b>38 and b%2==1:pose(tambour(88,.4,.8),t+.25,.36,-.3,.25)
        for s in range(2 if b<38 else 4):pose(basse(f-(0 if s%2==0 else -12),.22 if b<38 else .115,.8 if s==0 else .5,300+1100*u),t+s*(.25 if b<38 else .125),.28,0,.05)
    if b%8==0:
        g=.10 if mince else .24+.14*u;pose(nappe(ac,4.,800+2200*u,.5,1.),t,g,0,.4)
        if b>=8 and not mince:pose(cordes([ac[1]+12,ac[3]+12],4.,3600),t,.17+.1*u,0,.4)
        if b>=40:pose(nappe([ac[3]+12,ac[2]+24],4.,5200,.7,1.),t,.10+.06*u,0,.6)
for m,t in MOTIF:pose(cloche(m,5,.4),101.4+t*.9,.55,R.uniform(-.5,.5),1.)
pose(montee(3.2,250,9000),117.7,.42,0,.4)
n=int(3.*SR);u=np.linspace(0,1,n);pose(np.sin(2*np.pi*np.cumsum(60+500*u**2)/SR)*u**1.5*.5,118.,.35,0,.3)
# ---- mixage
def reverb(x,d=3.2,hf=5200):
    n=int(d*SR);t=np.arange(n)/SR;o=np.zeros_like(x)
    for c in(0,1):h=filt(R.normal(size=n)*np.exp(-t*(6.2/d)),160,hf);h[:int(.018*SR)]*=.2;h/=np.sqrt((h*h).sum());o[:,c]=fftconvolve(x[:,c],h)[:len(x)]
    return o
def maitre(x,cible=.89):
    x=filt(x,28);e=np.sqrt(sosfilt(butter(1,4,'lp',fs=SR,output='sos'),(x**2).mean(1)).clip(1e-9));g=np.minimum(1,(.16/e.clip(.16))**.45);x=np.tanh(x*g[:,None]*1.9);return x/np.abs(x).max()*cible
if __name__=='__main__':
    w=reverb(env_r)*.9
    porte=np.ones(N);i,j=int(61.*SR),int(61.05*SR);porte[i:j]=np.linspace(1,0,j-i);k=int(61.12*SR);porte[j:k]=0          # coupure nette
    s=mix*porte[:,None];z=w.copy();z[i:int(64.55*SR)]*=np.linspace(.55,.25,int(64.55*SR)-i)[:,None]
    x=maitre(s+z);a,b=int(121.*SR),int(121.25*SR);x[a:b]*=np.linspace(1,0,b-a)[:,None];x=x[:int(121.4*SR)];x[b:]=0
    sf.write('/tmp/intro.wav',x,SR)
    # ==== le titre
    N=int(9*SR);mix=np.zeros((N,2));env_r=np.zeros((N,2))
    coup(.35,1.);pose(nappe([38,45,50,57,62,66],4.4,2600,.25,3.2),.35,.62,0,.5);pose(nappe([74,78,81],4.,5200,.9,3.),.6,.18,0,.8)
    for m,t in((74,.35),(81,1.1),(80,1.85),(78,3.1),(86,3.1)):pose(cloche(m,5.5,.7),t,.7,R.uniform(-.5,.5),1.)
    x=maitre(mix+reverb(env_r,4.)*1.);k=int(2.5*SR);x[-k:]*=np.linspace(1,0,k)[:,None]**1.5;sf.write('/tmp/titre.wav',x,SR)
