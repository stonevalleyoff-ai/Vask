import sys;sys.argv=['x'];exec(open('/home/claude/travail/betes/musique.py').read().split("# ==== A. la prime")[0])
import wave
SR2=32000
def ecrire(nom,x,crete=.9):
    x=x/np.abs(x).max()*crete;n=int(len(x)*SR2/SR);X=np.fft.rfft(x);y=np.fft.irfft(X[:n//2+1],n)*n/len(x);w=wave.open(f'/home/claude/vask/sons/{nom}.wav','wb');w.setparams((1,2,SR2,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close();print(nom,'%.2f s'%(n/SR2))
def boucle(x,k=.3):
    k=int(k*SR);u=np.linspace(0,1,k);y=x[:-k].copy();y[:k]=y[:k]*np.sqrt(u)+x[-k:]*np.sqrt(1-u);return y
T=lambda d:np.arange(int(d*SR))/SR
# respiration dans un masque : vrai enregistrement (Kodack, Freesound 256519, CC0), passé dans un casque
x,_=sf.read('/home/claude/travail/fsd/c/256519.wav');e=np.sqrt(filt(x**2,None,6).clip(0));on=np.flatnonzero((e[1:]>.02*1)&(e[:-1]<=.02));print('débuts',(on/SR).round(2)[:14])
a=0;b=int(12.95*SR);y=boucle(x[a:b+int(.3*SR)],.3);y=filt(y,140,5200);n=len(y);y=y+.35*np.r_[np.zeros(110),y[:-110]]+.22*np.r_[np.zeros(190),y[:-190]];ecrire('respire',y,.8)
# réacteur : deux moteurs désaccordés qui battent
t=T(4.3);y=np.tanh(filt(scie(55.,len(t),.1)+scie(55.5,len(t),.6)+.6*scie(82.75,len(t),.3),30,420)*1.4)+filt(R.normal(size=len(t)),500,1600)*.10*(1+.4*np.sin(2*np.pi*3*t));ecrire('reacteur',boucle(y),.7)
# rentrée dans l'air : grondement, souffle déchiré
t=T(5.4);m=filt(R.normal(size=len(t)),None,7);m/=np.abs(m).max();y=filt(R.normal(size=len(t)),40,320)*2.4*(1+.8*m)+filt(R.normal(size=len(t)),700,3800)*.55*(1+1.2*np.clip(m,0,1));ecrire('rentree',boucle(np.tanh(y*1.2),.4),.85)
# le temps se fige : un son retourné, un souffle de verre, presque plus rien
t=T(3.8);n=len(t);c=sum(a*np.sin(2*np.pi*f*t*(1-.02*np.exp(-t*3)))*np.exp(-t*k) for f,a,k in((146.8,.8,.55),(293.7,.6,.7),(415.3,.45,.8),(659.3,.3,1.),(1244,.16,1.4),(2489,.07,2)));z=np.exp(-((t-.10)/.05)**2)*np.sin(2*np.pi*(60-20*t)*t)*2;s=np.tanh(filt(R.normal(size=n),900,5000)*np.exp(-t*9)*.8);y=c*np.minimum(1,t/.02)+z+s;w=np.exp(-T(2.5)*2.2)*R.normal(size=len(T(2.5)));w/=np.sqrt((w*w).sum());y=y+.7*fftconvolve(y,w)[:n];y*=np.minimum(1,(3.8-t)/.8);ecrire('fige',y)
# choc sur la coque : tôle, cadre qui sonne, débris
t=T(1.1);n=len(t);y=np.sin(2*np.pi*np.cumsum(58+70*np.exp(-t*30))/SR)*np.exp(-t*7)*1.4+filt(R.normal(size=n),120,1800)*np.exp(-t*20)*1.4+sum(a*np.sin(2*np.pi*f*t+R.random()*6)*np.exp(-t*k) for f,a,k in((173,.5,7),(287,.4,9),(431,.28,11),(733,.2,15),(1187,.12,20)))
for q in R.uniform(.12,.7,9):i=int(q*SR);k=900;y[i:i+k]+=filt(R.normal(size=k),1500,6000)*np.exp(-np.arange(k)/160)*.35
ecrire('choc_coque',np.tanh(y*1.3))
# un obstacle qui frôle
t=T(.62);n=len(t);u=t/.62;b=np.exp(-((u-.42)/.17)**2);y=np.zeros(n);W=R.normal(size=n)
for i in range(0,n,1024):f=2600*(1-.72*u[i]);y[i:i+1024]=filt(W[max(0,i-1024):i+1024],f*.45,f)[-len(y[i:i+1024]):]
ecrire('passe',y*b+.5*b*np.sin(2*np.pi*np.cumsum(230-130*u)/SR),.85)
# alarme de bord
t=T(.5);y=(np.sin(2*np.pi*740*t)+.35*np.sin(2*np.pi*1480*t))*((t<.13)|((t>.2)&(t<.33)));k=int(.006*SR);y=np.convolve(y,np.ones(k)/k*1.,'same') if 0 else y*np.convolve((np.abs(y)>0).astype(float),np.ones(k)/k,'same');ecrire('bip',np.tanh(y*1.5),.6)
# le crash
t=T(3.4);n=len(t);y=np.sin(2*np.pi*np.cumsum(40+90*np.exp(-t*9))/SR)*np.exp(-t*2.2)*2+filt(R.normal(size=n),50,900)*np.exp(-t*3)*2+filt(R.normal(size=n),900,5200)*np.exp(-t*5)*.8
for q in np.sort(R.uniform(.05,1.9,46)):
    i=int(q*SR);k=int(R.uniform(.05,.22)*SR);u=np.arange(k)/SR;f=R.uniform(900,5200);g=(np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*2.76*u))*np.exp(-u*R.uniform(20,50))*R.uniform(.2,.6)*(1-q/2.4);y[i:i+k]+=g[:len(y[i:i+k])]
ecrire('crash',np.tanh(y*1.2)*np.minimum(1,(3.4-t)/1.2))
