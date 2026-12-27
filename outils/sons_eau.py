"""Sons de l'aqueduc, calculés : eau qui court, torrent, plongeon. python3 outils/sons_eau.py"""
import numpy as np,wave
S=32000;r=np.random.default_rng(3)
def ecrire(n,x,g=.7):
    x=x/np.abs(x).max()*g
    with wave.open(f'sons/{n}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((x*32767).astype('<i2').tobytes())
def bruit(n,f):fr=np.fft.rfftfreq(n,1/S);return np.fft.irfft(np.fft.rfft(r.normal(size=n))*f(fr),n)
cloche=lambda c,l:lambda f:np.exp(-((np.log(f+1)-np.log(c))/l)**2)
def bulles(n,nb,a,b,d,g):
    """chapelet de petites bulles : une note brève qui monte un peu, rangée en boucle"""
    x=np.zeros(n)
    for _ in range(nb):
        f=np.exp(r.uniform(np.log(a),np.log(b)));k=int(S*d*r.uniform(.5,1.6));u=np.arange(k)/S;s=np.sin(6.283*(f*u+f*2.4*u*u))*np.exp(-u*r.uniform(35,80)/max(d*8,.3))*np.minimum(1,u/.002)*r.uniform(.15,1)*g;i=r.integers(0,n);j=(i+np.arange(k))%n;np.add.at(x,j,s)
    return x
n=S*6;lent=bruit(n,lambda f:(f<1.6)*1.);lent/=np.abs(lent).max()
x=bruit(n,cloche(900,1.1));x/=x.std();x=x*(1+.3*lent)*.30+bulles(n,1500,420,2600,.03,.55);ecrire('eau_court',x,.5)
x=bruit(n,cloche(210,1.0));x/=x.std();y=bruit(n,cloche(1500,1.1));y/=y.std();v=bruit(n,lambda f:(f<5)*1.);v/=np.abs(v).max();ecrire('torrent',x*(1+.35*v)+y*.30*(1+.6*v)+bulles(n,700,160,900,.05,.6),.8)
n=int(S*1.3);u=np.arange(n)/S;x=bruit(n,cloche(700,1.2));x/=x.std();e=np.exp(-u*7)*np.minimum(1,u/.004)+.35*np.exp(-((u-.32)/.16)**2);g=np.sin(6.283*(120*u-38*u*u))*np.exp(-u*9);z=np.zeros(n)
for _ in range(70):f=np.exp(r.uniform(np.log(300),np.log(1700)));k=int(S*.05);w=np.arange(k)/S;i=int(r.beta(1.6,3)*1.1*S);s=np.sin(6.283*(f*w+f*3*w*w))*np.exp(-w*75)*r.uniform(.1,.7);z[i:i+k]+=s[:n-i]
ecrire('plouf',(x*e*.55+g*.9+z*.6)*np.minimum(1,(n-np.arange(n))/(S*.2)),.85)
