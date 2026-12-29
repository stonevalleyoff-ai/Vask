"""Les sons de la solitude, pour l'essai des grottes : un fond presque muet, des gouttes, des bruits lointains qu'on n'identifie pas,
les pas de Soren sur la pierre et quelques notes de piano très rares. Tout vient de vrais enregistrements (FSD50K / Freesound, CC0),
coupés, ralentis et noyés dans l'écho. Les originaux ne sont pas dans le dépôt : voir sons/CREDITS.md.   python3 outils/sons_solitude.py"""
import os,sys,wave,numpy as np
from scipy.signal import resample_poly
BASE=os.environ.get('VASK_TRAVAIL','/home/claude/travail')+'/fsd';sys.path.insert(0,BASE)
from sp import lire
from pedalboard import Pedalboard,Reverb,LowpassFilter,HighpassFilter
SR=44100;S=32000
def cl(i,a,b,h=1.):
    """du temps a au temps b ; h : hauteur (0,5 : une octave plus bas, deux fois plus long)"""
    x,sr=lire(f'{BASE}/c/{i}.wav');assert sr==SR;x=x[int(a*SR):int(b*SR)].copy();n=int(len(x)/h);return np.interp(np.arange(n)*h,np.arange(len(x)),x)
def pb(x,*p):return Pedalboard(list(p))(x.astype('f4')[None],SR)[0].astype(float)
bas=lambda x,f:pb(x,LowpassFilter(f));haut=lambda x,f:pb(x,HighpassFilter(f))
def echo(x,taille=.9,humide=.5,sec=.6,queue=4.,amorti=.45):
    return pb(np.r_[x,np.zeros(int(queue*SR))],Reverb(room_size=taille,damping=amorti,wet_level=humide,dry_level=sec,width=1.))
def bords(x,a=.01,b=.3):
    x=x.copy();i=int(a*SR);j=int(b*SR);x[:i]*=np.linspace(0,1,i)**2;x[-j:]*=np.linspace(1,0,j)**2;return x
nrm=lambda x:x/(np.abs(x).max()+1e-9)
def debut(x,s=.12,avance=.004):
    """coupe le silence avant le premier choc"""
    y=np.abs(x);return x[max(0,int(np.argmax(y>y.max()*s)-avance*SR)):]
def ecrire(n,x,crete=.5):
    x=resample_poly(nrm(x),320,441);x=nrm(x)*crete
    with wave.open(f'sons/sol_{n}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((x*32767).astype('<i2').tobytes())
    print(f'{n:10s} {len(x)/S:5.1f} s  moyenne {20*np.log10(np.sqrt((x**2).mean())+1e-9):4.0f} dB  crête {20*np.log10(np.abs(x).max()):4.0f}')
# --- le fond : la couleur de l'air d'une vraie grotte, sans aucun événement. Le spectre est le sien, les phases sont tirées au sort :
# il n'y reste ni goutte ni motif qu'on finirait par reconnaître, et la boucle se referme toute seule. Les gouttes tombent à part.
x=cl(392668,0,19.7);n=int(24*SR);r=np.random.default_rng(4);X=np.abs(np.fft.rfft(x));fx=np.fft.rfftfreq(len(x),1/SR);fy=np.fft.rfftfreq(n,1/SR)
k=np.ones(400)/400;X=np.convolve(X,k,'same');M=np.interp(fy,fx,X)*(fy>55)/(1+(fy/1300)**4);y=np.fft.irfft(M*np.exp(2j*np.pi*r.random(len(M))),n)
T=np.arange(n)/SR;y*=1+.22*np.sin(2*np.pi*T/24+1.)+.12*np.sin(2*np.pi*T/8+.3)                       # l'air respire, très lentement
ecrire('fond',y,.3)
# --- les gouttes : une à la fois, avec l'écho de la salle où on les a enregistrées --------------------------------------------
for k,(i,a,d) in enumerate(((419741,.3,1.5),(419741,5.3,1.6),(419741,13.4,1.9),(419741,18.8,1.1),(343741,9.1,1.0),(343741,17.8,1.6),(343741,22.1,.9),(369989,4.4,.5)),1):
    ecrire(f'goutte{k}',bords(echo(debut(cl(i,a,a+d),.2,.01),.7,.25,.8,1.6),.004,1.2),.5)
# --- le lointain : on ne doit pas reconnaître ce que c'est ------------------------------------------------------------------
ecrire('loin1',bords(bas(echo(debut(cl(381155,4.6,6.4,.8),.1,.02),.95,.6,.45,5.),1600),.01,2.5))                 # une pierre tombe, quelque part
ecrire('loin2',bords(bas(echo(debut(cl(354104,2.0,3.4,.45),.1,.02),.95,.65,.4,5.),1300),.01,2.5))                # la roche craque
ecrire('loin3',bords(bas(echo(bords(cl(273466,2.9,4.5,.26),.6,.8),.92,.55,.45,4.5),700),.3,2.5))                  # quelque chose de grand bouge
ecrire('loin4',bords(bas(echo(bords(cl(410369,0,5.6,.8),.8,1.5),.85,.4,.6,3.),1100),.5,2.))                       # un courant d'air dans une galerie
ecrire('loin5',bords(bas(echo(bords(cl(113173,1.,8.,.7),2.5,3.),.9,.45,.55,3.5),800),.5,2.5))                     # le vent, plus bas
x=bords(cl(26189,2.5,9.,1.),2.,2.5);x=np.tanh(nrm(haut(x,32))*3.);ecrire('loin6',bords(bas(echo(x,.9,.4,.6,3.),420),.5,2.5))   # un grondement qui enfle et retombe
ecrire('loin7',bords(bas(echo(debut(cl(381155,4.6,6.4,.5),.1,.02),.97,.7,.3,6.),900),.01,3.))                    # la même pierre, bien plus loin, bien plus grosse
# --- les pas de Soren sur la pierre ----------------------------------------------------------------------------------------
for k,(i,a,b) in enumerate(((422756,.0,.6),(422762,.0,.5),(422856,.1,.75),(422856,.82,1.5),(273117,1.33,1.66),(273117,2.27,2.6),(273117,3.15,3.48)),1):
    ecrire(f'pas{k}',bords(bas(debut(cl(i,a,b),.15,.006),5200)[:int(.32*SR)],.002,.12),.5)
# --- quelques notes : un piano enregistré de près, descendu d'une octave et noyé dans l'écho. Ré mineur, comme les cristaux ---
N={1:(.50,1.76,516.1),2:(1.78,3.06,651.0),3:(3.08,4.7,491.6)}
for nom,k,f in(('la3',1,220.),('do4',1,261.6),('re4',3,293.7),('mi4',2,329.6),('fa4',2,349.2),('la4',2,440.)):
    a,b,f0=N[k];x=bords(cl(389671,a,b,f/f0),.02,.25);ecrire('note_'+nom,bords(bas(echo(x,.97,.5,.5,6.5,.35),2600),.02,3.),.5)
