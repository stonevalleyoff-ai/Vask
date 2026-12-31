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
