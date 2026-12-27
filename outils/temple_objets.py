"""Petits objets oumés semés dans le temple. Même format que grottes_objets.py (uv y = -1 : matière dure, éclairée en deux tons)."""
import numpy as np
from grottes_flore import M as Maille
from grottes_objets import bloc,tige,A
CR,CR2,NU,OR_,TERRE=A(.64,.55,.42),A(.52,.45,.36),A(.12,.20,.36),A(.82,.58,.22),A(.58,.30,.20)
def tourne(m,prof,n=9,x=0,z=0):
    """solide tourné : prof = (rayon, hauteur, couleur, lueur)"""
    o=len(m.v)
    for r,h,c,a in prof:
        for j in range(n):t=6.2832*j/n;m.pt((x+r*np.cos(t),h,z+r*np.sin(t)),c,a,0,-1.)
    for i in range(len(prof)-1):
        for j in range(n):a,b=o+i*n+j,o+i*n+(j+1)%n;m.f+=[(a,b,a+n),(b,b+n,a+n)]
def lampe():
    """lampe sur pied : une coupe d'or où brûle une boule d'énergie"""
    m=Maille();T=A(.42,.98,.86);tourne(m,[(.0,0,CR2,0),(.36,0,CR2,0),(.33,.10,CR,0),(.12,.22,CR,0),(.075,.75,CR,0),(.075,1.45,CR,0),(.14,1.55,OR_,.1),(.36,1.72,OR_,.1),(.40,1.86,OR_*1.15,.15),(.34,1.86,OR_*.6,.1),(.05,1.74,OR_*.5,.1)],10)
    tourne(m,[(.001,1.76,T*.75,.45),(.15,1.83,T*.8,.45),(.20,1.95,T*.9,.5),(.15,2.08,A(.62,1,.92),.6),(.001,2.15,A(.75,1,.95),.6)],9);return m.fin()
def pot():
    m=Maille();tourne(m,[(.0,0,TERRE*.8,0),(.16,0,TERRE*.8,0),(.30,.20,TERRE,0),(.32,.36,TERRE*1.1,0),(.22,.55,TERRE,0),(.12,.62,OR_,0),(.17,.70,OR_*1.1,0),(.11,.70,TERRE*.35,0),(.0,.60,TERRE*.2,0)],9);return m.fin()
def pot_bleu():
    m=Maille();tourne(m,[(.0,0,NU*.8,0),(.22,0,NU*.8,0),(.27,.14,NU*1.1,0),(.27,.30,CR,0),(.26,.38,NU*1.2,0),(.27,.62,NU*1.2,0),(.16,.76,OR_,0),(.20,.84,OR_*1.1,0),(.13,.84,NU*.4,0),(.0,.70,NU*.3,0)],9);return m.fin()
def pile():
    """rouleaux et livres empilés"""
    m=Maille();r=np.random.default_rng(3)
    for i in range(5):h=.02+i*.13;a=r.uniform(-.3,.3);bloc(m,(r.uniform(-.05,.05),h,r.uniform(-.05,.05)),(.30-.02*i,.12,.24),(NU,TERRE,CR,OR_,NU)[i],4,prof=((0,1.),(1.,1.),(1.02,.0)),seed=i,clair=1.05)
    for i in range(3):tige(m,[(-.34+.10*i,.07,-.34),(-.30+.10*i,.07,.34)],[.06,.06],CR*1.1,CR*1.1,6)
    return m.fin()
def table():
    """à la taille d'un Oumé : elle arrive au genou de Soren"""
    m=Maille();tourne(m,[(.0,0,CR2,0),(.26,0,CR2,0),(.22,.06,CR2,0),(.08,.14,CR,0),(.08,.36,CR,0),(.30,.44,CR,0),(.62,.47,CR,0),(.64,.53,OR_,0),(.60,.55,CR*1.1,0),(.0,.55,CR*1.1,0)],12)
    for a in(.5,2.7,4.4):x,z=1.0*np.cos(a),1.0*np.sin(a);tourne(m,[(.0,0,CR2,0),(.16,0,CR2,0),(.12,.12,CR,0),(.19,.24,NU*1.3,0),(.0,.27,NU*1.4,0)],8,x,z)
    return m.fin()
def coffre():
    m=Maille();bloc(m,(0,0,0),(.52,.42,.34),CR2,4,prof=((0,1.),(1.,1.),(1.01,0)),clair=1.05,seed=2);bloc(m,(0,.42,0),(.55,.24,.36),NU*1.2,4,prof=((0,1.),(.5,.92),(.85,.62),(1.,0.)),seed=2);bloc(m,(0,.34,0),(.58,.09,.38),OR_,4,prof=((0,1.),(1.,1.),(1.01,0)),clair=1.1,seed=2);return m.fin()
def sable():
    """petit tas de sable poussé par le vent"""
    m=Maille();S=A(.62,.46,.30);bloc(m,(0,-.05,0),(1.,.30,.7),S,10,prof=((0,1.),(.35,.78),(.75,.42),(1.,0.)),clair=1.16,seed=5);bloc(m,(.8,-.05,.35),(.6,.18,.42),S,8,prof=((0,1.),(.4,.74),(.8,.38),(1.,0.)),clair=1.16,seed=6);return m.fin()
def dalle_cassee():
    m=Maille()
    for i,(x,z,e) in enumerate(((0,0,.55),(.62,.34,.32),(-.5,.42,.28),(.2,-.6,.24),(-.55,-.35,.2))):bloc(m,(x,-.04,z),(e,.16+.10*(i%2),e*.8),CR if i%2 else CR2,5,prof=((0,1.),(.7,.96),(1.,.80),(1.02,0.)),seed=i,clair=1.12)
    return m.fin()
TOUT=lambda:dict(lampe=lampe(),pot=pot(),pot_bleu=pot_bleu(),pile=pile(),table=table(),coffre=coffre(),sable=sable(),dalle_cassee=dalle_cassee())
