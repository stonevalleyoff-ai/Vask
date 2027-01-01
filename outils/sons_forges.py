"""Les sons des Forges du soir, calculés : le grondement de la fournaise (une boucle), un marteau très loin, et le souffle de la Couveuse. python3 outils/sons_forges.py"""
import wave,numpy as np
from scipy.signal import butter,sosfilt
S=32000;R=np.random.default_rng(8)
def ecrire(n,x,c=.6):
    x=x/np.abs(x).max()*c
    with wave.open(f'sons/{n}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((x*32767).astype('<i2').tobytes())
    print(n,round(len(x)/S,1),'s')
fi=lambda x,a,b=None:sosfilt(butter(2,a if b is None else [a,b],'low' if b is None else 'band',fs=S,output='sos'),x)
d=12.;f=2.;n=int((d+f)*S);t=np.arange(n)/S;b=R.normal(size=n)
# un fond très grave qui roule, un souffle d'air chaud par-dessus, et des bulles de roche fondue qui crèvent
x=fi(b,55)*9*(1+.35*np.sin(2*np.pi*t/6.))+fi(b,90,260)*1.5*(1+.5*np.sin(2*np.pi*t/4.+1))+fi(R.normal(size=n),500,1500)*.10*(1+.6*np.sin(2*np.pi*t/3.+2))
for _ in range(46):
    i=int(R.uniform(0,d+f-.5)*S);l=int(R.uniform(.05,.20)*S);u=np.arange(l)/S;f0=R.uniform(70,190);x[i:i+l]+=np.sin(2*np.pi*(f0*u+f0*2.2*u*u))*np.exp(-u/.045)*R.uniform(.2,.9)
for _ in range(70):
    i=int(R.uniform(0,d+f-.1)*S);l=int(.018*S);x[i:i+l]+=R.normal(size=l)*np.exp(-np.arange(l)/S/.003)*R.uniform(.05,.28)
k=int(f*S);r=np.linspace(0,1,k);x[:k]=x[:k]*np.sqrt(r)+x[-k:]*np.sqrt(1-r);ecrire('fournaise',x[:-k],.5)
# le marteau d'une forge qui tourne toute seule, de l'autre côté de la roche
t=np.arange(int(3.2*S))/S;x=np.sin(2*np.pi*(46*t+6*np.exp(-t/.05)))*np.exp(-t/.30)*1.4+fi(R.normal(size=len(t)),60,420)*np.exp(-t/.06)
for q,a,e in((311,.16,.7),(523,.10,.5),(838,.06,.35)):x+=a*np.sin(2*np.pi*q*t)*np.exp(-t/e)
for de,g,c in((.28,.45,500),(.66,.28,330),(1.2,.16,240)):k=int(de*S);y=np.zeros_like(x);y[k:]=x[:-k];x=x+g*fi(y,c)
ecrire('marteau_loin',x*np.clip((3.2-t)/.6,0,1),.6)
# la Couveuse : une inspiration qui racle, un temps, puis un long souffle grave
t=np.arange(int(5.6*S))/S;a=np.clip(t/1.7,0,1)*np.clip((2.0-t)/.3,0,1);z=np.clip((t-2.5)/.35,0,1)*np.exp(-np.maximum(t-2.8,0)/.95);n=R.normal(size=len(t))
g=np.abs(np.sin(np.pi*np.cumsum(17+5*np.sin(t*1.9))/S))**4
x=fi(n,110,330)*a*(.5+1.2*g)+fi(n,45,150)*z*3.4*(.7+.5*g)+fi(n,260,700)*z*.35;ecrire('couveuse',x*np.clip((5.6-t)/.8,0,1),.62)
# les braisins : un cri de pierre qui frotte, une boule qui roule, un choc, et la carapace qui éclate
t=np.arange(int(.55*S))/S;f=420-260*t+60*np.sin(2*np.pi*23*t);x=np.sign(np.sin(2*np.pi*np.cumsum(f)/S))*.35+fi(R.normal(size=len(t)),700,2600)*(.6+.6*np.sin(2*np.pi*31*t));ecrire('braisin_cri',fi(x,250,3200)*np.minimum(t/.03,1)*np.clip((.55-t)/.2,0,1)**1.3,.5)
n=int(1.2*S);t=np.arange(n)/S;x=fi(R.normal(size=n),70,500)
for i in range(30):k=int((i/30+.008*R.normal())%1*(n-900));x[k:k+900]+=fi(R.normal(size=900),150,1400)*np.exp(-np.arange(900)/S/.006)*R.uniform(1.,2.2)
b=int(.1*S);r=np.linspace(0,1,b);x[:b]=x[:b]*r+x[-b:]*(1-r);ecrire('braisin_roule',x[:-b],.5)
t=np.arange(int(.5*S))/S;ecrire('braisin_choc',fi(R.normal(size=len(t)),80,900)*np.exp(-t/.05)*1.5+np.sin(2*np.pi*(95*t+4*np.exp(-t/.03)))*np.exp(-t/.10),.65)
t=np.arange(int(.9*S))/S;x=fi(R.normal(size=len(t)),200,3800)*np.exp(-t/.07)*1.4+np.sin(2*np.pi*(60*t+8*np.exp(-t/.04)))*np.exp(-t/.16)
for i in range(16):k=int(R.uniform(.05,.7)*S);l=int(.03*S);x[k:k+l]+=fi(R.normal(size=l),900,4200)*np.exp(-np.arange(l)/S/.006)*R.uniform(.3,1.)*(1-k/S)
ecrire('braisin_eclate',x,.65)
# la Couveuse appelle, très grave, puis elle plonge
t=np.arange(int(4.2*S))/S;f=46+22*np.exp(-((t-1.3)/.6)**2)-5*t/4;ph=2*np.pi*np.cumsum(f)/S;x=sum(np.sin(k*ph+.4*k)/k**.75*(1+.5*np.sin(2*np.pi*(6+k*.3)*t)) for k in range(1,14))+fi(R.normal(size=len(t)),90,420)*2.2
for de,g_ in((.35,.4),(.9,.25)):k=int(de*S);y=np.zeros_like(x);y[k:]=x[:-k];x=x+g_*fi(y,420)
ecrire('couveuse_cri',x*np.minimum(t/.5,1)*np.clip((4.2-t)/1.6,0,1)**1.2,.78)
t=np.arange(int(3.6*S))/S;x=fi(R.normal(size=len(t)),120)*6*np.exp(-t/.7)+fi(R.normal(size=len(t)),150,900)*(np.exp(-((t-.5)/.45)**2)+.35*np.exp(-t/1.1))
for i in range(38):k=int(R.uniform(.4,3.2)*S);l=int(R.uniform(.05,.16)*S);u=np.arange(l)/S;f0=R.uniform(60,170);x[k:k+l]+=np.sin(2*np.pi*(f0*u+f0*2.5*u*u))*np.exp(-u/.05)*R.uniform(.2,.7)
ecrire('braise_plonge',x*np.clip((3.6-t)/1.2,0,1),.72)
# un gong : une note grave qui s'ouvre, et qui bat
t=np.arange(int(6.*S))/S;x=sum(a*np.sin(2*np.pi*f*t*(1+.004*np.exp(-t/.4)))*(1-np.exp(-t/at))*np.exp(-t/de) for f,a,at,de in((98,1.,.004,2.6),(147.5,.7,.03,2.1),(196.8,.45,.06,1.9),(263,.5,.12,1.5),(311,.35,.18,1.2),(409,.30,.22,.9),(552,.18,.25,.7)))*(1+.18*np.sin(2*np.pi*2.3*t))+fi(R.normal(size=len(t)),300,1800)*.35*np.exp(-t/.05);ecrire('gong',x*np.clip((6-t)/1.5,0,1),.7)
# elle referme la gueule : un souffle, puis la pierre contre la pierre
t=np.arange(int(1.6*S))/S;x=fi(R.normal(size=len(t)),80,500)*1.4*np.clip(t/.10,0,1)*np.exp(-((t-.10)/.07)**2);k=int(.14*S);u=t[:-k]
x[k:]+=np.sin(2*np.pi*(52*u+9*np.exp(-u/.03)))*np.exp(-u/.22)*1.5+fi(R.normal(size=len(u)),200,2600)*np.exp(-u/.035)*1.3
for i in range(9):q=int((.16+R.uniform(0,.5))*S);l=int(.05*S);x[q:q+l]+=fi(R.normal(size=l),400,2200)*np.exp(-np.arange(l)/S/.012)*R.uniform(.2,.6)
ecrire('couveuse_mord',x*np.clip((1.6-t)/.5,0,1),.78)
# la corne de brume : deux anches qui se battent ; elle boucle sans qu'on l'entende
n=int(2.*S);t=np.arange(n)/S;x=sum(a*np.sign(np.sin(2*np.pi*f*t+p))*.5+a*np.sin(2*np.pi*f*t+p) for f,a,p in((87,1.,0),(88,.8,1.),(130.5,.55,.4),(174,.35,2.)))
k=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/S);x=np.fft.irfft(k*np.exp(-(f/620.)**1.3)*(f>40),n);x*=1+.10*np.sin(2*np.pi*3*t);x+=.04*np.fft.irfft(np.fft.rfft(R.normal(size=n))*np.exp(-((f-900)/500)**2),n);ecrire('corne',x,.62)
# la Fusion : un crachat, puis ça grésille
t=np.arange(int(.5*S))/S;ecrire('fusion',(fi(R.normal(size=len(t)),500,3800)*np.clip(t/.02,0,1)*np.exp(-t/.09)+fi(R.normal(size=len(t)),2500,8000)*np.exp(-t/.16)*.35*(R.random(len(t))>.6)+np.sin(2*np.pi*(210-160*t)*t)*np.exp(-t/.07)*.6)*np.clip((.5-t)/.12,0,1),.5)
