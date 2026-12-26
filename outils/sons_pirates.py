"""Bruits de radio des pirates : un déclic, un grésillement qui module comme une phrase, un déclic. Aucune voix."""
import wave,numpy as np
from scipy.signal import butter,sosfilt
S=32000;r=np.random.default_rng(3)
def ecrire(n,x,g=.7):
    x=x/np.abs(x).max()*g
    with wave.open(f'sons/{n}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((x*32767).astype('<i2').tobytes())
def f(x,a,b):return sosfilt(butter(3,[a,b],'band',fs=S,output='sos'),x)
def radio(n,syl,h):
    d=.10+.085*syl+.09;N=int(S*d);t=np.arange(N)/S;b=r.normal(size=N)
    env=np.zeros(N);x=np.zeros(N)
    for k in range(syl):
        c=.10+.085*k+r.uniform(-.01,.01);w=.028+r.uniform(0,.014);e=np.exp(-((t-c)/w)**2);env+=e
        # un ton haché, brouillé : on sent une parole sans l'entendre
        p=h*(1+.25*np.sin(k*2.1+h))*(1-.12*(t-c)/.05);x+=e*np.sign(np.sin(2*np.pi*np.cumsum(p)/S))*.5
    y=f(x*(.6+.4*b*.4)+b*.35*env,420,2600);y=np.tanh(y*4);y+=f(b,900,5200)*.10
    for c in(.018,d-.05):
        i=int(S*c);m=int(S*.02);y[i:i+m]+=f(r.normal(size=m),1200,6000)*np.exp(-np.arange(m)/S*220)*1.6
    y*=np.clip(t/.006,0,1)*np.clip((d-t)/.02,0,1);ecrire(n,y)
radio('radio1',4,150);radio('radio2',6,128);radio('radio3',3,176)
