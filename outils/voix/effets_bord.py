"""Répliques de la première partie : on coupe les silences, on met chaque voix dans son décor, on exporte."""
import numpy as np,soundfile as sf,subprocess,sys
exec(open('effets.py').read().split("L=json.load")[0]+"def actif"+open('effets.py').read().split("def actif")[1].split("D={}")[0])
from repliques_bord import L as T
CH=dict(arrive=3,ysuis=2,qui=2,trop=3);CASS=dict(gravite=(.45,.35),sonner=(0,.15),couloir=(.35,.2),pont=(.5,.15),remarque=(.3,.1),comptes=(.15,0),cimetiere=(.12,0),quoi=(.1,0),lumieres=(.35,.2),trop=(.25,.2),honneur=(.35,.35))
PAUSE=dict(honneur=(.45,.80,.38),cafe=(.3,.7,.22),conserves=(.35,.7,.15),sonner=(.3,.6,.15))
def bornes(x,sr):
    h=int(.01*sr);e=np.sqrt(np.convolve(x*x,np.ones(2*h)/(2*h),'same')[::h]+1e-12);v=np.flatnonzero(e>e.max()*.02);return v[0]*h,min(len(x),(v[-1]+1)*h)
def f0(x,sr):
    n=int(.04*sr);o=[]
    for i in range(0,len(x)-n,int(.01*sr)):
        s=x[i:i+n]*np.hanning(n)
        if (s*s).mean()<2e-5:continue
        a=np.fft.irfft(np.abs(np.fft.rfft(s,2*n))**2)[:n];a/=a[0]+1e-9;l,h=int(sr/260),int(sr/65);k=l+np.argmax(a[l:h])
        if a[k]>.3:o.append(sr/k)
    return round(float(np.median(o))) if o else 0
if 'f0' in sys.argv:
    for n in('arrive','trop'):
        for k in range(4):x,sr=sf.read(f'bo/{n}_{k}.wav');print(n,k,f0(x,sr),'crête %.2f'%np.abs(x).max())
    sys.exit()
D={}
for r in T:
    for n in T[r]:
        x,sr=sf.read(f'bo/{n}_{CH.get(n,0)}.wav');i,j=bornes(x,sr);i=max(0,i-int(.04*sr));j=min(len(x),j+int(.10*sr));x=x[i:j].copy();q=int(.02*sr);x[:q]*=np.linspace(0,1,q);q=int(.06*sr);x[-q:]*=np.linspace(1,0,q);x=resample_poly(x,SR,sr).astype(np.float32)
        if n in PAUSE:                                                                    # un temps avant la chute
            h=int(.01*SR);e=np.convolve(x*x,np.ones(6*h)/(6*h),'same')[::h];a,b_=int(len(e)*PAUSE[n][0]),int(len(e)*PAUSE[n][1]);c=(a+int(np.argmin(e[a:b_])))*h;m=int(.02*SR);g_,d_=x[:c].copy(),x[c:].copy();g_[-m:]*=np.linspace(1,0,m);d_[:m]*=np.linspace(0,1,m);x=np.r_[g_,np.zeros(int(PAUSE[n][2]*SR),np.float32),d_].astype(np.float32)
        p,f=CASS.get(n,(0,0));y=niveau(casque(x) if r=='soren' else bord(x,p,f),-17 if r=='soren' else -17.5)
        sf.write('/tmp/v.wav',y,SR);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ar','32000','-c:a','libvorbis','-q:a','5',f'{OUT}/bo_{n}.ogg'],check=True);sf.write(f'sortie/bo_{n}.wav',y,SR);D[n]=round(len(y)/SR,2)
print(D)
