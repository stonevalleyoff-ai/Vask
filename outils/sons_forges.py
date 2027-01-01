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
