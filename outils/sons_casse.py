"""Bruits de casse : de vrais vases, planches et boîtes (FSD50K / Freesound, licence CC0), coupés, mêlés, à peine transposés.
Les enregistrements d'origine ne sont pas dans le dépôt : voir sons/CREDITS.md pour les numéros."""
import os,sys,wave,numpy as np
BASE=os.environ.get('VASK_TRAVAIL','/home/claude/travail')+'/fsd';sys.path.insert(0,BASE)
from sp import lire
from pedalboard import Pedalboard,HighpassFilter,LowpassFilter,Compressor,PeakFilter
SR=44100
def cl(i,a,b,h=1.):
    """du temps a au temps b ; h : hauteur"""
    x,sr=lire(f'{BASE}/c/{i}.wav');assert sr==SR;x=x[int(a*SR):int(b*SR)].copy();n=int(len(x)/h);x=np.interp(np.arange(n)*h,np.arange(len(x)),x);k=int(.002*SR);x[:k]*=np.linspace(0,1,k);return x
def eq(x,*p):return Pedalboard(list(p))(x.astype('f4')[None],SR)[0].astype(float)
nrm=lambda x:x/(np.abs(x).max()+1e-9)
def fin(x,t0,d):
    """s'éteint à partir de t0, en d secondes"""
    t=np.arange(len(x))/SR;return x*np.clip(1-(t-t0)/d,0,1)**1.6
def mele(*v):
    o=np.zeros(max(int(t*SR)+len(x) for x,t,g in v))
    for x,t,g in v:o[int(t*SR):int(t*SR)+len(x)]+=nrm(x)*g
    return o
def ecrire(n,x,niveau=.89):
    x=eq(nrm(x),HighpassFilter(70),Compressor(-16,2.2,2,90));x=np.tanh(nrm(x)*1.25);x=nrm(x)*niveau;k=int(.01*SR);x[-k:]*=np.linspace(1,0,k)
    with wave.open(f'sons/{n}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
    e=np.sqrt((x**2).mean());print(n,f'{len(x)/SR:.2f}s rms={20*np.log10(e):.0f}')
def attaque(i,a,b,s=.12):
    """l'instant exact du premier choc entre a et b"""
    x,_=lire(f'{BASE}/c/{i}.wav');y=np.abs(x[int(a*SR):int(b*SR)]);return a+np.argmax(y>y.max()*s)/SR-.002
sourd=lambda h=1.:eq(cl(149899,attaque(149899,.2,.6),.75,h),LowpassFilter(900))            # le coup, sous la casse
a=attaque(194683,0,.6);ecrire('casse_pot1',fin(mele((cl(194683,a,a+1.25,.88),0,1.),(sourd(1.),0,.55)),.35,.85))
a=attaque(194685,.2,.8);ecrire('casse_pot2',fin(mele((cl(194685,a,a+1.2,.90),0,1.),(sourd(1.1),0,.5)),.35,.85))
a=attaque(194684,.1,.7);ecrire('casse_pot3',fin(mele((cl(194684,a,a+1.15,.85),0,1.),(sourd(.95),0,.55)),.3,.8))
a=attaque(214336,0,.3);ecrire('casse_pot4',fin(mele((cl(214336,a,a+1.2,.86),0,1.),(sourd(1.05),0,.5)),.3,.8))
b=attaque(149899,.2,.6);c1=attaque(183453,0,.4);c2=attaque(183453,.9,1.2);c3=attaque(109359,.95,1.15);c4=attaque(183450,0,.3)
ecrire('casse_bois1',fin(mele((cl(183453,c1,c1+.75,.92),0,1.),(cl(149899,b,b+.7),0,.75)),.25,.55))
ecrire('casse_bois2',fin(mele((cl(109359,c3,c3+.8,.9),0,1.),(cl(183450,c4,c4+.3,.95),.03,.6),(cl(149899,b,b+.6,1.1),0,.7)),.25,.6))
ecrire('casse_bois3',fin(mele((cl(183453,c2,1.6,.88),0,1.),(cl(183450,c4,c4+.5,.9),.05,.5),(cl(149899,b,b+.6,.92),0,.75)),.2,.5))
m1=attaque(392070,0,.6);tap=lambda h:cl(392070,m1,m1+.32,h);can=cl(398984,0,.75,.55)
ecrire('casse_tole1',fin(mele((cl(149899,b,b+.7,1.15),0,.7),(can,0,.9),(tap(.62),0,.8),(tap(.8),.22,.4)),.3,.7))
ecrire('casse_tole2',fin(mele((cl(149899,b,b+.7,.95),0,.7),(cl(398984,0,.75,.48),0,.9),(tap(.55),.01,.8),(tap(.7),.3,.35)),.3,.8))
v=attaque(194682,.2,.6);ecrire('casse_verre1',fin(mele((cl(194682,v,v+.75,1.12),0,1.)),.15,.5),.75)
# ce que font les morceaux en retombant
for n,(i,a,b,h) in dict(tesson1=(194683,.82,1.02,1.),tesson2=(194684,.95,1.15,1.05),tesson3=(194682,1.22,1.42,1.),eclisse1=(149899,.78,.98,1.2),eclisse2=(183450,.33,.52,.9),ferraille1=(392070,m1,m1+.25,.95)).items():
    a=attaque(i,a,b,.5);ecrire(n,fin(cl(i,a,a+.22,h),.03,.18),.7)
