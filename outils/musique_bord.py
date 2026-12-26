import sys;sys.argv=['x'];S_=open('/home/claude/travail/betes/musique.py').read();exec(S_.split("# ==== A. la prime")[0]);exec("def reverb"+S_.split("def reverb")[1].split("if __name__")[0])
import subprocess
V='/home/claude/vask/sons/'
def neuf(d):
    global N,mix,env_r;N=int(d*SR);mix=np.zeros((N,2));env_r=np.zeros((N,2))
def ogg(x,nom,q=4):sf.write('/tmp/m.wav',x,SR);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/m.wav','-c:a','libvorbis','-q:a',str(q),V+nom+'.ogg'],check=True);print(nom,'%.1f'%(len(x)/SR))
MOTIF=[(74,0),(81,.75),(80,1.5),(76,2.75)]
# ---- ouverture : l'espace, puis un tout petit vaisseau
neuf(15.);pose(nappe([26,38,45],10.,300,3.5,3.),0,.62,0,.5);pose(nappe([57,62,69],7.5,1500,4.,3.),2.2,.16,0,.8)
for m,t in MOTIF:pose(cloche(m,6,.45),2.6+t*1.35,.8,R.uniform(-.6,.6),1.)
pose(nappe([21,33],5.,170,1.4,2.),6.2,.8,0,.3);x=maitre(mix+reverb(env_r,4.5)*.9,.8);k=int(3*SR);x[-k:]*=np.linspace(1,0,k)[:,None];ogg(x,'bord_ouverture')
# ---- la radio de la cuisine : une valse usée, dans un petit haut-parleur
T=.60;neuf(16*3*T+1.);AC=[(38,[57,62,65]),(43,[58,62,64]),(45,[55,61,64]),(38,[57,62,65]),(34,[58,62,65]),(43,[58,62,67]),(45,[55,61,64]),(38,[57,62,65])]
def accordeon(m,d,v):
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m)*(1+.004*np.sin(2*np.pi*5.3*t));x=scie(f,n)*.5+scie(f*1.007,n)*.5+.3*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR));return filt(x,250,2600)*adsr(n,.05,.1,.8,.12)*v
def pince(m,d,v):
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+2.2*k))/k for k in(1,2,3,4,5))*v
ME=[[(74,2),(77,1)],[(76,1),(74,1),(70,1)],[(73,2),(76,1)],[(74,3)],[(77,2),(79,1)],[(82,1),(79,1),(77,1)],[(76,1.5),(73,1.5)],[(74,3)]]
M2=[[(81,1),(77,1),(74,1)],[(79,2),(76,1)],[(76,1),(79,1),(81,1)],[(77,3)],[(74,1),(77,1),(82,1)],[(81,1.5),(79,1.5)],[(76,1),(73,1),(69,1)],[(74,3)]]
for b in range(16):
    f,ac=AC[b%8];t=b*3*T;pose(pince(f,1.4,.8),t,.9)
    for q in(1,2):
        for m in ac:pose(pince(m,.5,.35),t+q*T+R.uniform(0,.012),.55)
        pose(filt(R.normal(size=1800),3000)*np.exp(-np.arange(1800)/400),t+q*T,.05)
    q=0
    for m,d in(ME if b<8 else M2)[b%8]:pose(accordeon(m,d*T*.96,.30),t+q*T+R.uniform(0,.02),.8);q+=d
n=int(16*3*T*SR);x=mix.sum(1);y=x[:n].copy();y[:len(x)-n]+=x[n:];y=np.tanh(y/np.abs(y).max()*2.4);y=filt(filt(y,330,3300),330,3300);t=np.arange(n)/SR;y=np.interp((np.arange(n)+90*np.sin(2*np.pi*t*8/(n/SR)))%n,np.arange(n),y)
cr=(R.random(n)>.99986)*R.normal(size=n)*2.;y=y+filt(cr,700,5000)*.8+filt(R.normal(size=n),900,4200)*.010;y=y/np.abs(y).max()*.7;ogg(np.stack([y,y],1),'radio_cuisine',3)
# ---- la dérive : après l'impact, plus de poids
neuf(17.);pose(nappe([26,27,38],13.,240,.3,3.),0,.55,0,.4);pose(nappe([74,75,81],12.,4200,3.,3.),.8,.07,0,.9);pose(cordes([50,51],11.,1300,.1),3.,.15,0,.5)
for t in np.arange(1.2,13.4,1.12):pose(tambour(42,1.1,.7,.1),t,.62,0,.3);pose(tambour(40,.9,.5,.08),t+.30,.58,0,.3)
for m,t in MOTIF:pose(cloche(m-12,6,.35),4.4+t*1.5,.6,R.uniform(-.6,.6),1.)
x=maitre(mix+reverb(env_r,4.)*.9,.8);k=int(2.5*SR);x[-k:]*=np.linspace(1,0,k)[:,None];ogg(x,'bord_derive')
# ---- la course dans le couloir : 120 à la noire, 32 temps, en boucle
neuf(24.);ACC=[(38,[50,57,62]),(38,[50,57,63]),(34,[50,58,65]),(33,[49,57,64])]
for rep in(0,1):
    for b in range(32):
        t=b*.5+rep*16.
        if t>19.5:break
        f,ac=ACC[b//8%4]
        for s in range(4):pose(basse(f+(12 if (b*4+s)%16 in(3,10,14) else 0),.115,1. if s==0 else .55,520+(b%8)*70+(260 if s==0 else 0)),t+s*.125,.30,0,.05)
        if b%2==0:pose(tambour(52,.8,1.),t,.70,0,.2)
        if b%4 in(1,3):pose(tambour(80,.45,.85),t,.46,.3,.25);pose(metal(.35,.6),t,.22,-.3,.3)
        if b%8 in(5,7):pose(tambour(92,.35,.8),t+.25,.40,-.4,.25);pose(tambour(70,.4,.8),t+.375,.36,.4,.25)
        for s in range(4):pose(filt(R.normal(size=2200),5200)*np.exp(-np.arange(2200)/330),t+s*.125,.05*(1 if s%2==0 else .5),.2,.1)
        if b%8==0:pose(cordes([ac[1]+12,ac[2]+12],4.,3000),t,.20,0,.4);pose(nappe(ac,4.,1300,.3,.6),t,.24,0,.3)
        if b%16==15:pose(montee(.5,900,7000),t,.2)
x=maitre(mix+reverb(env_r)*.6,.86);n=int(16*SR);y=x[n:n+n].copy() if len(x)>=2*n else np.r_[x[n:n+int(3*SR)],x[int(3*SR):n]];ogg(y,'bord_course')
# ======== bruitages
exec(open('bruits_intro.py').read().split("SR2=32000")[1].split("# respiration dans un masque")[0].join(["import wave\nSR2=32000",""]))
C='/home/claude/travail/fsd/c/'
def clip(i,a=0,b=None):
    x,sr=sf.read(C+str(i)+'.wav');x=x.mean(1) if x.ndim>1 else x;x=x[int(a*sr):None if b is None else int(b*sr)]
    if sr!=SR:x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    x=x/np.abs(x).max();k=int(.004*SR);x[:k]*=np.linspace(0,1,k);k=min(len(x)//3,int(.12*SR));x[-k:]*=np.linspace(1,0,k)**2;return x
def casque(y):y=filt(y,120,5600);return y+.35*np.r_[np.zeros(110),y[:-110]]+.22*np.r_[np.zeros(190),y[:-190]]
ecrire('baille',casque(clip(240139,.38,3.2)),.8);ecrire('cafe_bout',boucle(filt(clip(244797,2,8.5),90,6500),.4),.6);ecrire('cafe_verse',clip(432775,2.6,4.7),.7);ecrire('paille',casque(clip(420869,2.,3.7)),.6)
ecrire('tasse',clip(365519,.17,1.2),.7);ecrire('tasse_tombe',np.r_[clip(365519,.17,.75),np.zeros(1500),clip(389432,.25,.8)*.7],.8);ecrire('toc',filt(clip(427111,2.45,3.1),60,2600)+.0,.9);ecrire('boite',clip(126481),.85)
for i,h in enumerate((1.,.93,1.06)):x=clip(421134,.03,.36);ecrire('pas%d'%(i+1),filt(np.interp(np.arange(0,len(x)-1,h),np.arange(len(x)),x),70,5200),.6)
ecrire('claque',np.tanh((clip(406197,.28,2.2)[:int(1.8*SR)]*1.6)),.92);ecrire('verrou',clip(48980),.8);x=clip(172407);ecrire('grince',x[:int(4*SR)],.8);ecrire('outils',clip(265311,2.4,3.9),.6)
w=clip(424971,1,7.4);t=T_=np.arange(len(w))/SR;ecrire('fuite',boucle(filt(w,300,7000)*(1+.25*np.sin(2*np.pi*7*t)),.4),.75)
t=np.arange(int(6.4*SR))/SR;n=len(t);W=filt(R.normal(size=n),60,900)*2.2+filt(R.normal(size=n),1500,6000)*.5+.5*np.sin(2*np.pi*np.cumsum(180+30*np.sin(2*np.pi*.7*t))/SR)*filt(R.normal(size=n),None,9)*14;ecrire('aspire',boucle(np.tanh(W),.4),.9)
t=np.arange(int(3.2*SR))/SR;n=len(t);y=np.sin(2*np.pi*np.cumsum(34+120*np.exp(-t*11))/SR)*np.exp(-t*2.1)*2.4+filt(R.normal(size=n),40,700)*np.exp(-t*3.2)*2.4+filt(R.normal(size=n),700,5200)*np.exp(-t*9)*1.2+sum(a*np.sin(2*np.pi*f*t+R.random()*6)*np.exp(-t*k) for f,a,k in((97,.5,2.4),(151,.4,3),(233,.3,4),(377,.2,6)))
for q in R.uniform(.2,2.2,26):i=int(q*SR);k=int(R.uniform(.04,.16)*SR);u=np.arange(k)/SR;f=R.uniform(500,3800);z=np.sin(2*np.pi*f*u)*np.exp(-u*R.uniform(25,60))*R.uniform(.15,.5)*(1-q/2.6);y[i:i+k]+=z[:len(y[i:i+k])]
ecrire('impact_coque',np.tanh(y*1.3)*np.minimum(1,(3.2-t)/1.))
t=np.arange(int(1.6*SR))/SR;y=np.sin(2*np.pi*np.cumsum(220*np.exp(-t*2.6)+28)/SR)*np.exp(-t*1.2)+.4*filt(scie(110*np.exp(-t*2.6)+14,len(t)),None,900)*np.exp(-t*1.5);ecrire('coupure',y,.8)
t=np.arange(int(1.0*SR))/SR;y=np.sin(2*np.pi*np.cumsum(60+300*np.minimum(1,t/.7)**2)/SR)*np.minimum(1,t/.1)*np.minimum(1,(1.-t)/.15)+.3*filt(R.normal(size=len(t)),400,3000)*(t/1.)**2;ecrire('servo',y,.7)
t=np.arange(int(3.*SR))/SR;y=(np.sin(2*np.pi*(410+190*np.abs((t/1.5)%1*2-1))*t*0+2*np.pi*np.cumsum(430+200*(1-np.abs((t/1.5)%1*2-1)))/SR));y=np.tanh(filt(np.tanh(y*3),300,2400));ecrire('klaxon',y,.6)
x=clip(172407);t=np.arange(int(5.5*SR))/SR;y=filt(R.normal(size=len(t)),30,260)*(1-np.abs(t/2.75-1))**1.5*2.4+np.sin(2*np.pi*np.cumsum(52-10*t/5.5)/SR)*(1-np.abs(t/2.75-1))**1.4;ecrire('survol',np.tanh(y*1.3),.9)
# ---- le souffle et les efforts de Soren (vrais enregistrements CC0, passés dans le casque)
ecrire('halete',boucle(casque(clip(163383,.44,3.82+.06)),.06),.7);ecrire('inspire',casque(clip(344415,.09,.62)),.7)
for i,(a,b) in enumerate(((3.70,4.14),(6.08,6.52),(11.57,12.0))):ecrire('effort%d'%(i+1),casque(clip(319104,a,b)),.75)
ecrire('tousse',casque(clip(318079,.45,4.1)),.8)
