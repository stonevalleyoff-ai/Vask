"""Sons des grottes, calculés : cristal, plante élastique, rideau de sable, ambiance, petit cri. python3 outils/sons_grottes.py"""
import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
S=32000;r=np.random.default_rng(7);t_=lambda d:np.arange(int(S*d))/S
def ecrire(n,x,g=.8):
    x=x/np.abs(x).max()*g
    with wave.open(f'sons/{n}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((x*32767).astype('<i2').tobytes())
filt=lambda x,a,b=None,k='bandpass':sosfilt(butter(2,[a,b] if b else a,k,fs=S,output='sos'),x)
def salle(x,d,m):n=int(S*d);i=r.normal(size=n)*np.exp(-np.arange(n)/S*6.5/d);i=filt(i,250,5200);y=fftconvolve(x,i/np.sqrt((i**2).sum()));return np.r_[x,np.zeros(len(y)-len(x))]+y*m
# cristal : partiels de verre frotté, attaque douce
t=t_(2.2);f=294.;x=sum(a*np.sin(6.283*f*k*t+p)*np.exp(-t*d) for k,a,d,p in((1,1,1.5,0),(2.003,.42,2.1,1),(2.76,.30,3.4,.4),(4.07,.14,4.5,2),(5.43,.12,6.5,.7),(8.21,.05,10,1.1)))*np.minimum(1,t/.006);x+=filt(r.normal(size=len(t)),2500,9000)*np.exp(-t*70)*.10;x=salle(x,1.6,.34)[:int(S*2.6)];x*=np.minimum(1,(len(x)-np.arange(len(x)))/(S*.4));ecrire('chant',x,.75)
# plante élastique : une membrane qui se tend
t=t_(.55);f=95+230*np.exp(-t*5.5)*(1-np.exp(-t*40))+18*np.sin(t*70)*np.exp(-t*7);x=np.sin(6.283*np.cumsum(f)/S)*np.exp(-t*6.5)+.35*np.sin(6.283*np.cumsum(f*2.01)/S)*np.exp(-t*10);x+=filt(r.normal(size=len(t)),300,1400)*np.exp(-t*28)*.5;ecrire('boing',salle(x,.7,.16)[:int(S*.9)],.8)
# rideau de sable : souffle grenu, boucle sans couture
n=int(S*4);x=np.fft.irfft(np.fft.rfft(r.normal(size=n))*(lambda f:np.exp(-((np.log(f+1)-np.log(1700))/1.15)**2)+.5*np.exp(-((np.log(f+1)-np.log(180))/.7)**2))(np.fft.rfftfreq(n,1/S)),n);m=np.fft.irfft(np.fft.rfft(r.normal(size=n))*(np.fft.rfftfreq(n,1/S)<5),n);x*=1+.35*m/np.abs(m).max();ecrire('sable',x,.6)
# ambiance : grave lointain, gouttes, tintements ; la queue est rabattue sur le début
n=int(S*22);q=int(S*5);x=np.zeros(n+q);fr=np.fft.rfftfreq(n,1/S);b=np.fft.irfft(np.fft.rfft(r.normal(size=n))*np.exp(-((np.log(fr+1)-np.log(120))/.8)**2),n);b/=np.abs(b).max();T=np.arange(n)/S
b=b*.30*(1+.4*np.sin(6.283*T/11))+sum(.05*np.sin(6.283*round(f*22)/22*T+p)*(1+np.sin(6.283*T*k/22)) for f,p,k in((73.4,0,1),(110.,1,2),(146.8,2,3),(220.2,.5,2)))
def pose(s,a):i=int(r.uniform(0,n));x[i:i+len(s)]+=s[:n+q-i]*a
for _ in range(17):f0=r.uniform(700,1900);u=t_(.12);g=np.sin(6.283*(f0*u+f0*2.2*u*u))*np.exp(-u*46);pose(salle(g,2.2,.75),r.uniform(.05,.16))
for _ in range(7):f0=r.choice([587,698,880,1046,1318]);u=t_(1.6);g=sum(np.sin(6.283*f0*k*u)*np.exp(-u*d)*a for k,d,a in((1,2.4,1),(2.76,5,.3)))*np.minimum(1,u/.03);pose(salle(g,2.4,.6),r.uniform(.012,.035))
x[:q]+=x[n:];ecrire('grotte',x[:n]+b,.55)
# petit cri du drefenain
t=t_(.17);f=1500+900*np.sin(np.pi*t/.17)+60*np.sin(t*400);x=np.sin(6.283*np.cumsum(f)/S)*np.sin(np.pi*t/.17)**.7;x+=.3*np.sin(12.566*np.cumsum(f)/S)*np.sin(np.pi*t/.17);y=np.r_[x,np.zeros(int(.03*S)),x[:int(.09*S)]*np.linspace(1,0,int(.09*S))];ecrire('petit_cri',salle(y,.5,.14)[:int(S*.6)],.7)
# roche qui cède
t=t_(2.6);x=np.zeros(len(t))
for _ in range(130):i=int(r.beta(1.4,2.6)*2.1*S);u=t_(r.uniform(.04,.28));g=filt(r.normal(size=len(u)),r.uniform(60,260),r.uniform(600,3200))*np.exp(-u*r.uniform(14,60));x[i:i+len(g)]+=g[:len(x)-i]*r.uniform(.2,1)
x+=filt(r.normal(size=len(t)),28,130)*np.exp(-((t-.7)/.7)**2)*1.6;ecrire('eboule',salle(x,1.4,.25)[:int(S*3.2)],.9)
