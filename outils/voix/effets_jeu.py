"""Exporte les prises choisies (choix.json) : silences coupés, souffles ajoutés, décor de chaque voix, et une force qui dépend du jeu."""
import numpy as np,soundfile as sf,subprocess,sys,json,os
exec(open('effets.py').read().split("L=json.load")[0]+"def actif"+open('effets.py').read().split("def actif")[1].split("D={}")[0])
from pedalboard import Pedalboard
from jeu_acteur import J,SOUFFLE
CH=json.load(open('choix.json'))
# force : un cri est vraiment plus fort qu'un murmure
FORT={**{n:2.2 for n in 'bo_conserves bo_sonner bo_couloir bo_pont bo_ysuis bo_arrive bo_qui bo_quoi bo_dedans in_patience in_cockpit bo_remarque in_tiens bo_gravite in_objectif ra_ration'.split()},**{n:-3.2 for n in 'bo_minutes bo_matins bo_clou bo_monsieur bo_coque in_unefois bo_trop in_mort in_temps ra_soren in_trouver bo_etait bo_carte'.split()},**{n:-1.5 for n in 'bo_six bo_lentement bo_jamais in_connaissez bo_cimetiere in_reveil bo_allez'.split()}}
PANNE=dict(bo_gravite=.3,bo_sonner=0,bo_couloir=.15,bo_pont=.25,bo_remarque=.2,bo_comptes=.1,bo_cimetiere=.1,in_onze=.7,in_patience=.45,in_objectif=.3,in_connaissez=.2,bo_lumieres=.25,bo_trop=.2,bo_honneur=.3,in_mort=.5,in_temps=.3)
FATIGUE=dict(in_onze=.6,in_patience=.2,in_mort=1.,in_temps=1.,bo_honneur=.3)
SALE=dict(in_maar=.7,ra_machine=.6,ra_laquelle=.6,ra_creuse=.6)
# souffles de Soren : (avant, au milieu, après) en morceaux d'inspiration et d'expiration
AIR=dict(bo_arrive=('i','ei','e'),bo_ysuis=('i','ei','ei'),bo_allez=('ei','ei','ei'),bo_assis=('ei','ei','e'),in_cible=('i','i','e'),in_cockpit=('i','','ei'),in_tiens=('i','','e'),bo_combien=('','','e'),bo_qui=('i','','e'),in_pilote=('i','','e'),in_trouver=('i','ei','e'),in_reveil=('','e','ei'),bo_dedans=('i','','e'),ra_soren=('i','','e'))
_r,_sr=sf.read('/home/claude/travail/fsd/c/163383.wav');_r=_r.mean(1) if _r.ndim>1 else _r
def air(q,force=1.):
    a,b=dict(i=(.84,1.26),e=(1.27,1.72))[q];x=_r[int(a*_sr):int(b*_sr)].copy();k=int(.05*_sr);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);x=resample_poly(x,SR,_sr) if _sr!=SR else x;h=float(R.uniform(.94,1.07));x=np.interp(np.arange(0,len(x)-1,h),np.arange(len(x)),x);return (x/np.sqrt((x**2).mean())*.10*force).astype(np.float32)
def bornes(x,sr,s=.018):
    h=int(.01*sr);e=np.sqrt(np.convolve(x*x,np.ones(2*h)/(2*h),'same')[::h]+1e-12);v=np.flatnonzero(e>e.max()*s);return v[0]*h,min(len(x),(v[-1]+1)*h)
def trou(x):
    """le plus long silence au milieu de la réplique"""
    h=int(.01*SR);e=np.sqrt(np.convolve(x*x,np.ones(3*h)/(3*h),'same')[::h]);b=e<e.max()*.05;m=(0,0,0);i=0;n=len(b)
    while i<n:
        if b[i]:
            j=i
            while j<n and b[j]:j+=1
            if i>n*.12 and j<n*.92 and j-i>m[0]:m=(j-i,i*h,j*h)
            i=j
        i+=1
    return m
def doux(ch,ratio=2.):
    return ch
D={}
for n in (sys.argv[1:] or J):
    r,d,t=J[n];x,sr=sf.read(f'jeu/{n}_{CH[n]}.wav');i,j=bornes(x,sr);i=max(0,i-int(.03*sr));j=min(len(x),j+int(.09*sr));x=x[i:j].copy();q=int(.015*sr);x[:q]*=np.linspace(0,1,q);q=int(.06*sr);x[-q:]*=np.linspace(1,0,q)
    if sr!=SR:x=resample_poly(x,SR,sr)
    x=(x/actif(x.astype(np.float32))*.12).astype(np.float32)
    # un long blanc involontaire est raccourci
    g,a,b=trou(x)
    if g>75 and n not in('bo_honneur','in_mort','in_temps'):x=np.r_[x[:a+int(.3*SR)],x[b-int(.3*SR):]] if b-a>.65*SR else x;g,a,b=trou(x)
    if n in AIR:
        av,mi,ap=AIR[n];F=.9 if n in SOUFFLE else .6
        if mi and g>5:x=np.r_[x[:a+int(.02*SR)],*[air(q,F) for q in mi],x[b-int(.02*SR):]]
        x=np.r_[*[air(q,F) for q in av],x,*[air(q,F*.8) for q in ap]] if av or ap else x
    x=x.astype(np.float32);eff='casque' if r=='soren' else 'bord' if r=='creancier' else 'radio'
    y=casque(x) if eff=='casque' else bord(x,PANNE.get(n,0),FATIGUE.get(n,0)) if eff=='bord' else radio(x,SALE.get(n,.3))
    y=niveau(y,{'casque':-17.,'bord':-17.5,'radio':-18.}[eff]+FORT.get(n,0))
    sf.write('/tmp/v.wav',y,SR);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ar','32000','-c:a','libvorbis','-q:a','5',f'{OUT}/{n}.ogg'],check=True);sf.write(f'sortie/{n}.wav',y,SR);D[n]=round(len(y)/SR,2)
json.dump({**(json.load(open('durees.json')) if os.path.exists('durees.json') else {}),**D},open('durees.json','w'));print(D)
