"""Voix des bêtes : de vrais animaux (FSD50K / Freesound, licence CC0), ralentis ou mêlés, sans rien de synthétique.
Les enregistrements d'origine ne sont pas dans le dépôt : voir sons/CREDITS.md pour les numéros."""
import sys,os;BASE=os.environ.get('VASK_TRAVAIL','/home/claude/travail')
src=open(f'{BASE}/betes/voix.py').read();exec(src[:src.index('# ---- jappements')])
from pedalboard import Reverb
r=lambda x,h:lit(x,np.full(int(len(x)/h),h))
def s(i,a,b,h,fi=.12,at=.012,propre=0):
    x=cl(i,a,b);x=debruite(x,force=propre) if propre else x;return env(nrm(r(x,h)),at,fi)
def sc(d,*v):
    o=np.zeros(int(d*SR))
    for x,t,g in v:pose(o,x,t,g)
    return o
def antre(x,g=.16,t=1.1,taille=.62):
    """un peu de roche autour"""
    y=np.r_[nrm(x),np.zeros(int(t*SR))];m=Pedalboard([Reverb(room_size=taille,damping=.65,wet_level=1.,dry_level=0.)])(y.astype('f4')[None],SR)[0].astype(float);m=eq(m,HighpassFilter(160),LowpassFilter(3800));return env(y+m/(np.abs(m).max()+1e-9)*g,.002,.35)
bas=lambda x,f:eq(x,LowpassFilter(f));haut=lambda x,f:eq(x,HighpassFilter(f))
corps=lambda x,f=140,g=5:eq(x,PeakFilter(f,g,.8),Compressor(-20,2.5,8,120))
def gorge(x,g=.8):
    """le grain d'une gorge : des harmoniques entre 400 et 3500 Hz, pour que ça s'entende aussi sur un haut-parleur de téléphone"""
    x=nrm(x);h=eq(np.tanh(5*eq(x,HighpassFilter(110))),HighpassFilter(420),HighpassFilter(420),LowpassFilter(3600));e=np.convolve(np.abs(x),np.ones(882)/882,'same');h*=np.minimum(1,e/(e.max()*.35+1e-9));return nrm(eq(x,HighpassFilter(70),PeakFilter(170,-4,.8))+h/(np.abs(h).max()+1e-9)*g)
F={}
# --- ouramble : des vaches graves, calmes ; une fois inquiet, un vrai beuglement
F['mugit1']=antre(corps(s(233146,.47,1.72,.78,.25,.08)))
F['mugit2']=antre(corps(s(233145,.75,2.15,.58,.35,.10)))
F['mugit3']=antre(corps(s(233141,.38,.99,.55,.25,.06)))
F['mugit_peur']=antre(corps(s(233145,3.25,4.85,.72,.3,.05)),.2)
F['ebroue']=antre(bas(s(397236,.42,.92,.62,.2,.02),5200),.10,.6)
# --- drefenain : un petit cri de rat, ralenti, deux ou trois notes
PC=[haut(s(143125,a,b,h,.03,.004,1.2),500) for a,b,h in((5.72,5.88,.62),(6.38,6.56,.60),(6.90,7.10,.58),(7.36,7.56,.62),(9.36,9.58,.60),(9.82,10.04,.60))]
F['petit1']=antre(sc(.75,(PC[1],0,1.),(PC[0],.34,.55)),.12,.7)
F['petit2']=antre(sc(.55,(PC[4],0,1.)),.12,.7)
F['petit3']=antre(sc(.95,(PC[2],0,.9),(PC[3],.36,1.),(PC[5],.64,.5)),.12,.7)
# --- filambule : un beuglement très étiré, qui roule sous les voûtes ; de l'air dans une longue trompe ; un pied dans l'eau
F['longue1']=antre(gorge(bas(s(233133,.64,1.95,.40,.7,.35),2600),.35),.45,2.2,.92)
F['longue2']=antre(gorge(bas(s(233145,.8,2.1,.38,.8,.4),2600),.35),.45,2.2,.92)
F['trompe']=antre(bas(s(275388,1.20,1.66,.42,.4,.15),2600),.14,.9)
F['pas_eau1']=env(bas(s(316584,.55,1.24,.72,.25,.01),4200),.004,.3);F['pas_eau2']=env(bas(s(316580,.04,.95,.75,.35,.01),4200),.004,.3)
F['pas_lourd']=env(bas(s(336487,.0,.55,.80,.35,.002),1500),.002,.3)
# --- raie du verre : un cri rauque de forêt, ralenti, et dessous la vrille d'un kéa
K=[(0.,.86),(1.18,2.28),(2.58,3.6),(4.74,5.68),(6.02,6.86)]
rk=lambda i,h:bas(s(66524,*K[i],h,.25,.04,1.1),3000)
rq=lambda a,b,h:haut(s(332726,a,b,h,.35,.02,1.5),260)
F['raie1']=dunes(sc(2.4,(rq(3.98,4.75,.52),0,1.),(rk(1,.56),.12,.30)),.20)
F['raie2']=dunes(sc(2.2,(rq(.12,.85,.48),0,1.),(rk(3,.50),.10,.28)),.20)
F['raie_pique']=dunes(sc(1.9,(rq(3.98,4.75,.70),0,1.),(rq(3.36,3.7,.6),.55,.6)),.18)
F['raie_mal']=sc(.8,(rq(3.36,3.7,.72),0,1.))
F['raie_meurt']=dunes(sc(3.8,(rq(3.98,4.75,.42),0,1.),(rk(2,.40),.2,.30),(rq(.12,.85,.32),1.4,.55)),.25)
# --- colosse : un lion, plus lourd
L=lambda a,b,h,f=.3:gorge(s(223978,a,b,h,f,.03))
F['colosse1']=dunes(sc(4.0,(L(7.1,9.0,.72,.5),0,1.),(gorge(s(69571,7.5,8.7,.60,.4,.05)),.15,.35)),.16)
F['colosse2']=dunes(L(19.6,20.6,.78),.14);F['colosse3']=dunes(L(22.3,23.4,.80),.14)
F['colosse_mal']=L(16.95,17.75,.95,.2)
# --- fouisseuse : un porc qui hurle, descendu d'une octave et demie, sur la gorge d'un lion
P=lambda a,b,h:bas(s(233151,a,b,h,.35,.04,1.1),3000)
F['fouisseuse1']=dunes(sc(4.2,(corps(P(.18,1.66,.42),90,6),0,1.),(L(3.2,5.6,.60,.6),.1,.8)),.20)
F['fouisseuse2']=dunes(sc(2.6,(corps(P(.95,1.66,.40),90,6),.0,1.),(L(13.4,15.3,.80,.4),0,.8)),.18)
# --- Tympane : une gorge de fauve et de porc, toute proche, dans la roche
D=lambda a,b,h,f=.2:gorge(s(341178,a,b,h,f,.03),.6)
F['tym_alerte']=antre(sc(1.0,(gorge(s(233173,.76,1.62,.85,.25,.01),.5),0,1.)),.16)
F['tym_grogne']=antre(D(2.45,3.5,.62,.4),.14);F['tym_souffle']=antre(bas(s(275388,2.10,2.72,.48,.25,.5),3200),.12)
F['tym_mal']=antre(gorge(s(233153,.18,.80,.70,.2,.01,1.2),.6),.18)
F['tym_attaque']=antre(sc(1.5,(D(7.25,8.25,.85,.1),0,.7),(L(19.7,20.6,.82),.35,1.)),.16)
F['tym_rage']=antre(sc(3.8,(L(10.4,12.35,.58,.5),0,1.),(P(.18,1.66,.50),.15,.8)),.26,1.6,.8)
F['tym_cri']=antre(sc(3.0,(s(233155,.45,2.30,.72,.35,.03,1.3),0,1.),(P(.20,1.66,.62),.1,.7)),.30,1.6,.85)
F['tym_meurt']=antre(sc(5.2,(P(.18,1.66,.40),0,.9),(L(16.95,18.7,.48,.9),1.5,1.)),.26,1.8,.8)
for n,x in F.items():ecrire(n,x,.88)
