"""Découpe les prises retenues, met chaque voix dans son décor (casque, haut-parleurs du vaisseau, radio) et les exporte dans le jeu."""
import numpy as np,soundfile as sf,subprocess,os,sys,json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from pedalboard import Pedalboard,HighpassFilter,LowpassFilter,PeakFilter,LowShelfFilter,HighShelfFilter,Compressor,Distortion,Reverb,Limiter,Gain
SR=48000;R=np.random.default_rng(3);OUT='/home/claude/vask/voix'
L=json.load(open('prises.json'))
def lire(f,a,b):
    x,sr=sf.read(f'cast/{f}.wav');i,j=max(0,int((a-.05)*sr)),int((b+.12)*sr);x=x[i:j].copy();n=int(.03*sr);x[:n]*=np.linspace(0,1,n);m=int(.09*sr);x[-m:]*=np.linspace(1,0,m)**1.5;return resample_poly(x,SR,sr).astype(np.float32)
def actif(x):
    h=480;e=np.sqrt(np.convolve(x*x,np.ones(h)/h,'same')[::h]+1e-12);return np.sqrt(np.mean(e[e>e.max()*.12]**2))
def niveau(x,db):
    x=x*(10**(db/20)/actif(x));return Pedalboard([Limiter(threshold_db=-1.2,release_ms=60)])(x.astype(np.float32),SR)
def fin(x,s):return np.r_[x,np.zeros(int(s*SR),np.float32)]
def casque(x):
    """dans le casque de Soren : tout près, un peu enfermé"""
    x=Pedalboard([HighpassFilter(70),LowShelfFilter(190,2.5),PeakFilter(480,2.2,1.1),PeakFilter(3100,2.0,.9),HighShelfFilter(8000,-4),Compressor(-20,2.0,6,110)])(fin(x,.12),SR)
    h=np.zeros(int(.045*SR));h[0]=1
    for ms,g in((1.9,.30),(3.1,-.22),(5.3,.17),(8.2,-.11),(12.7,.07),(19,.04)):h[int(ms/1000*SR)]+=g
    return fftconvolve(x,h)[:len(x)].astype(np.float32)
def bord(x,panne=0.,fatigue=0.):
    """les haut-parleurs du Créancier ; panne : coupures et accrocs ; fatigue : la tension du réseau baisse"""
    if panne or fatigue:
        n=len(x);t=np.arange(n)/SR;v=1-.045*fatigue*(t/t[-1])**1.6-.006*fatigue*np.sin(2*np.pi*5.1*t)
        for q in R.uniform(.1,max(.2,t[-1]-.2),int(round(panne*t[-1]*.8))):v-=.10*np.exp(-((t-q)/.045)**2)
        p=np.cumsum(v);p*=1;x=np.interp(np.arange(int(p[-1])),p,np.arange(n)) if 0 else np.interp(np.cumsum(v)[np.cumsum(v)<n-1],np.arange(n),x).astype(np.float32)
        t=np.arange(len(x))/SR
        for q in R.uniform(.15,max(.2,t[-1]-.25),int(round(panne*t[-1]*1.1))):
            i=int(q*SR);k=int(R.uniform(.025,.07)*SR);u=R.random()
            if u<.5:x[i:i+k]*=.12                                                           # coupure
            else:
                g=x[max(0,i-k):i].copy();x[i:i+len(g)]=g[:len(x[i:i+len(g)])]                  # hoquet
    x=Pedalboard([HighpassFilter(230),PeakFilter(1500,3.5,.8),PeakFilter(2900,2.5,1.4),LowpassFilter(6200),LowpassFilter(7500),Compressor(-20,2.0,5,100),Distortion(9+7*panne),Reverb(room_size=.16,damping=.6,wet_level=.13,dry_level=.87,width=0)])(fin(x,.35),SR)
    if panne or fatigue:
        b=R.normal(size=len(x));b=sosfilt(butter(2,[1200,5200],'bp',fs=SR,output='sos'),b)*(R.random(len(x)//480+1).repeat(480)[:len(x)]>.90)*.10*max(panne,.4);e=np.convolve(np.abs(x),np.ones(2400)/2400,'same');x=x+(b*(e>.01)).astype(np.float32)
        x=x+(.006*max(panne,fatigue)*np.sin(2*np.pi*100*np.arange(len(x))/SR)*(e>.004)).astype(np.float32)
    return x.astype(np.float32)
def radio(x,sale=.5):
    """une radio lointaine : bande étroite, souffle, déclic du micro"""
    a=int(.16*SR);b=int(.22*SR);x=np.r_[np.zeros(a),x*(.15/actif(x)),np.zeros(b)].astype(np.float32);n=len(x)
    x=Pedalboard([HighpassFilter(380),HighpassFilter(300),PeakFilter(1700,5,.8),LowpassFilter(3100),LowpassFilter(3600),Compressor(-22,5,2,60),Distortion(15+12*sale)])(x,SR)
    f=sosfilt(butter(2,[500,3400],'bp',fs=SR,output='sos'),R.normal(size=n));t=np.arange(n)/SR;w=1+.8*np.interp(t,np.arange(0,t[-1]+.2,.11),R.random(len(np.arange(0,t[-1]+.2,.11)))**3)
    e=np.minimum(1,np.minimum(t/.02,(t[-1]-t)/.03));c=np.interp(t,np.arange(0,t[-1]+.3,.19),1-.55*sale*(R.random(len(np.arange(0,t[-1]+.3,.19)))>.82))
    y=x*c*.30+f*.016*(1+1.6*sale)*w*e
    for q in(.03,t[-1]-.07):i=int(q*SR);k=int(.018*SR);y[i:i+k]+=f[:k]*.12*np.exp(-np.arange(k)/200)
    return y.astype(np.float32)
D={}
for nom,(f,a,b,eff,opt) in L.items():
    x=lire(f,a,b);y={'casque':casque,'bord':bord,'radio':radio}[eff](x,**opt);y=niveau(y,{'casque':-17,'bord':-17.5,'radio':-18}[eff])
    sf.write('/tmp/v.wav',y,SR);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ar','32000','-c:a','libvorbis','-q:a','5',f'{OUT}/{nom}.ogg'],check=True);sf.write(f'sortie/{nom}.wav',y,SR);D[nom]=round(len(y)/SR,2)
print(D)
