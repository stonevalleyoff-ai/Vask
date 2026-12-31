"""Le plan des Profondeurs, partagé par la roche (profondeurs.py), les arbres (profondeurs_pieces.py) et la scène (profondeurs_scene.py)."""
import math,numpy as np
FX,FZ,FH=28.,25.,22.                                   # la forêt : demi-largeurs et hauteur
YE=15.                                                 # le balcon de l'entrée
PUI=np.array([0.,YE+2.,39.])                           # le puits de sable
MARCHES_PUITS=[(3.9,YE+3.4),(5.0,YE+5.8),(6.2,YE+8.2),(7.4,YE+10.6)]     # angle, hauteur : les marches qui remontent
# les arbres : x, z, rayon du pied, hauteur. Le premier est l'arbre-mère
ARBRES=[(0.,-2.,1.9,22.),(-13.,10.,1.25,18.),(13.,11.,1.25,18.),(-20.5,-10.4,1.35,16.),(17.,-6.,1.3,17.),(-9.,-15.5,1.2,14.),(11.,-19.,1.15,13.),(23.,6.,.9,11.),(-24.,-1.,.8,9.),(5.,9.,.8,12.),(-5.,14.,.7,12.),(-14.5,-1.,.6,8.),(8.5,2.,.55,7.),(20.,-14.,.8,9.),(-24.2,-13.,.6,8.),(-4.5,5.5,.5,6.)]
# les branches où l'on marche, et les plateaux autour des troncs (arbre, hauteur, rayon)
BRANCHES=dict(
 b1=[(-3.,15.0,18.4),(-6.6,14.5,16.4),(-10.4,13.2,12.8)],b2=[(-15.2,12.3,8.4),(-20.,11.4,4.4),(-21.6,10.4,-.6),(-21.2,9.6,-7.8)],b3=[(-18.2,9.1,-9.6),(-12.,8.9,-7.6),(-6.,8.6,-4.4),(-3.2,8.5,-3.)],
 b4=[(3.,15.0,18.4),(6.8,14.2,17.2),(10.6,12.6,13.6)],b5a=[(14.8,11.8,9.0),(18.,11.,6.4),(19.4,10.7,4.4)],b5b=[(20.0,10.1,1.2),(19.8,9.7,-2.),(18.4,9.4,-3.8)],b6=[(14.8,9.2,-5.6),(9.,8.9,-4.),(3.2,8.5,-2.6)],
 b7=[(-1.8,8.5,-5.),(-5.,7.9,-9.8),(-7.8,7.2,-13.4)],b8=[(1.8,8.5,-5.),(5.4,7.9,-10.6),(9.6,7.2,-16.8)],b9=[(-11.2,6.9,-16.2),(-15.4,4.4,-17.0),(-18.6,1.6,-13.6),(-19.4,.4,-11.4)],b10=[(13.2,6.9,-18.4),(16.8,4.4,-15.2),(18.6,1.4,-11.4),(18.8,.3,-9.8)])
PLATEAUX=[(0,8.5,3.8),(1,12.6,2.9),(2,12.0,2.9),(3,9.2,2.8),(4,9.3,2.8),(5,7.0,2.6),(6,7.0,2.6)]
COURONNE=(0.,17.6,-2.,2.7)                             # le plateau caché, tout en haut de l'arbre-mère
# la ligne de bulles, de la première au sceau ; EVENTS : les bouches d'où montent d'autres bulles, là où la ligne est coupée
LIGNE=[(-15.6,9.4,15.2),(-21.,8.2,8.),(-22.6,7.0,1.2),(-21.2,6.0,-6.4+3.6),(-15.4,5.4,-8.2),(-10.,5.1,-10.6),(-3.,5.0,-10.8),(4.,5.0,-9.6),(10.6,5.2,-7.6),(13.4,5.4,-1.6),(18.,5.5,.6),(22.2,5.4,-3.4),(20.8,5.2,-9.6),(14.6,5.0,-12.8),(7.6,4.9,-14.8),(3.2,4.7,-18.0),(1.2,4.5,-20.8)]
PAS_BULLE=4.2
SCEAU=np.array([0.,2.9,-24.4])
EVENTS=[(-22.6,-.2,1.2),(0.5,-.2,-10.2),(22.4,-.2,-3.2)]          # recalés sur la ligne par le calcul ci-dessous
GORGE_P=[(0,.0,-23.4),(0,.0,-27.),(-8.6,-1.,-31.),(-20.,-4.,-28.6),(-28.6,-8.6,-17.6),(-31.2,-13.4,-3.),(-28.,-18.2,11.),(-20.,-22.8,18.6),(-11.6,-25.6,18.4),(-7.,-26.,14.2)]
ABRIS_F=[(.17,1),(.31,-1),(.45,1),(.59,-1),(.73,1),(.86,-1)]
FOUR=np.array([5.,-26.,1.]);RF=18.5
NID=np.array([31.6,-26.,-2.]);CHE=np.array([25.6,0.,-11.4])
RACINES_P=[(3.0,-.45,-10.2),(4.6,-.75,-9.0),(6.2,-1.3,-7.8),(8.8,-3.9,-3.8),(9.2,-6.2,1.6),(9.2,-6.6,4.)]
ARB=np.array([9.2,-6.6,6.4]);ATE=np.array([-31.8,8.8,4.])
def _ligne():
    P=np.array(LIGNE);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.arange(24)/24:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    o=np.array(o+[P[-1]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];n=round(L[-1]/PAS_BULLE);s=np.linspace(0,L[-1],n+1);return np.stack([np.interp(s,L,o[:,k]) for k in range(3)],1)
BULLES_=_ligne();TROUS=[int(np.argmin(np.hypot(BULLES_[:,0]-e[0],BULLES_[:,2]-e[2]))) for e in EVENTS];EVENTS=[(float(BULLES_[i][0]),-.2,float(BULLES_[i][2])) for i in TROUS]
FIXES_=[i for i in range(len(BULLES_)) if i not in TROUS]
if __name__=='__main__':print(len(BULLES_),'bulles, trous',TROUS,[tuple(round(v,1) for v in e) for e in EVENTS],'écart',np.linalg.norm(np.diff(BULLES_,axis=0),axis=1).round(2))
