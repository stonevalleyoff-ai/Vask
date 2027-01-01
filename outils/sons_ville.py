"""Les sons de la Cité muette, calculés : la grosse cloche d'une horloge, le tic d'un rouage, une lanterne qui prend. python3 outils/sons_ville.py"""
import wave,numpy as np
from scipy.signal import butter,sosfilt
S=32000;R=np.random.default_rng(3)
def ecrire(n,x,c=.6):
    x=x/np.abs(x).max()*c
    with wave.open(f'sons/{n}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((x*32767).astype('<i2').tobytes())
    print(n,round(len(x)/S,1),'s')
def cloche(f,d):
    """les partiels d'une vraie cloche : bourdon, fondamentale, tierce mineure, quinte, nominale ; chacun est double, d'où le battement"""
    t=np.arange(int(d*S))/S;x=0*t
    for r,a,q in((.5,.55,1.),(1.,1.,.62),(1.19,.7,.50),(1.5,.35,.40),(2.,.8,.33),(2.52,.28,.22),(2.67,.25,.2),(3.01,.3,.15),(4.1,.22,.09),(5.4,.15,.05)):
        for e in(-.0011,.0013):x+=a*np.sin(2*np.pi*f*r*(1+e)*t+R.uniform(0,6))*np.exp(-t/(d*.42*q))
    n=R.normal(size=len(t))*np.exp(-t/.012);x+=sosfilt(butter(2,[900,5200],'band',fs=S,output='sos'),n)*1.1
    # la ville répond : trois échos, de plus en plus sourds
    for de,g,c in((.31,.30,1500),(.74,.20,1000),(1.35,.13,700)):k=int(de*S);y=np.zeros_like(x);y[k:]=x[:-k];x=x+g*sosfilt(butter(1,c,fs=S,output='sos'),y)
    x[:int(.002*S)]*=np.linspace(0,1,int(.002*S));x[-S:]*=np.linspace(1,0,S)**2;return x
ecrire('cloche',cloche(147.,8.),.72)
t=np.arange(int(.12*S))/S;x=sosfilt(butter(2,[1800,6500],'band',fs=S,output='sos'),R.normal(size=len(t)))*np.exp(-t/.006)+.5*np.sin(2*np.pi*2350*t)*np.exp(-t/.014);ecrire('tic',x,.35)
t=np.arange(int(.9*S))/S;x=sosfilt(butter(2,[120,1400],'band',fs=S,output='sos'),R.normal(size=len(t)))*(t/.05)*np.exp(-t/.13);x+=.02*np.sin(2*np.pi*587*t)*np.exp(-t/.4);ecrire('allume',x,.4)

# ------------------------------------------------------------------ la langue des Oumé : une syllabe chantée, à mi-chemin entre un hautbois et une voix ; et une note des grands tuyaux du Conservatoire
def syllabe(f0,F,d=.26):
    t=np.arange(int(d*S))/S;f=f0*(1+.10*np.exp(-t/.03)-.05*t/d+.012*np.sin(2*np.pi*6.1*t));ph=2*np.pi*np.cumsum(f)/S;x=np.zeros_like(t)
    for k in range(1,26):
        h=k*f0;a=sum(g*np.exp(-((h-c)/w)**2) for c,w,g in F)+.03/k;x+=a*np.sin(k*ph+.3*k)
    e=np.minimum(t/.018,1)*np.clip((d-t)/.09,0,1)**1.4;n=sosfilt(butter(2,[1500,5200],'band',fs=S,output='sos'),R.normal(size=len(t)))*np.exp(-t/.012)*.35;return x*e+n
ecrire('syllabe',syllabe(262.,((640,190,1.),(1180,220,.62),(2500,300,.20))),.42)
def tuyau(f0,d=2.2):
    t=np.arange(int(d*S))/S;x=np.zeros_like(t)
    for k,a in((1,1.),(2,.42),(3,.30),(4,.10),(5,.12),(6,.04),(8,.03)):
        for e in(-.0009,.0011):x+=a*np.sin(2*np.pi*f0*k*(1+e)*t+R.uniform(0,6))*np.minimum(t/(.05+.03/k),1)
    b=sosfilt(butter(2,[f0*1.5,f0*7],'band',fs=S,output='sos'),R.normal(size=len(t)))*(.10+.5*np.exp(-t/.05));x=(x+b)*np.clip((d-t)/.5,0,1)**1.5
    for de,g in((.09,.25),(.21,.18),(.38,.12)):k=int(de*S);y=np.zeros_like(x);y[k:]=x[:-k];x=x+g*sosfilt(butter(1,1800,fs=S,output='sos'),y)
    return x
ecrire('tuyau',tuyau(196.),.55)
def souvenir(d,ouvre):
    """un souffle qui monte, et des verres qui s'accordent"""
    t=np.arange(int(d*S))/S;x=np.zeros_like(t)
    for k,f in enumerate((392.,523.25,587.3,783.99,1046.5,1174.7)):r=t-.09*k if ouvre else t-.05*(5-k);x+=np.where(r>0,np.sin(2*np.pi*f*r)*np.exp(-np.maximum(r,0)/(.9 if ouvre else .35))*np.minimum(np.maximum(r,0)/.02,1),0)*(.7-.07*k)
    n=R.normal(size=len(t));e=(t/d)**2*np.clip((d-t)/.4,0,1) if ouvre else np.exp(-t/.16);x+=sosfilt(butter(2,[300,2600],'band',fs=S,output='sos'),n)*e*1.5;x*=np.clip((d-t)/.4,0,1);return x
ecrire('souvenir',souvenir(2.4,True),.5);ecrire('souvenir_fin',souvenir(1.1,False),.4)
