"""La maçonnerie du temple oumé, salle par salle : le cellier, le sanctuaire du Frein, les presses, la salle du gardien, l'escalier,
le grand hall, les fresques et les miroirs. Mêmes repères que les Dunes et l'aqueduc : la porte du seuil est en x -118, la grande porte en x -120.
VIDES : l'air de chaque salle. PIERRE : ses murs et ses meubles de pierre. OR_ : filets d'or. NUIT : pierre bleu nuit."""
import numpy as np
from maconnerie import *
from caverne import Caverne
from aqueduc_relief import L,courbe
C=Caverne((-184,-80,-190),(-76,32,-82),graine=21)
PIERRE,OR_,NUIT,VIDES,COQUES={},{},{},{},{}
def coque(s,*m):COQUES.setdefault(s,[]).extend(m)
def met(s,*m):PIERRE.setdefault(s,[]).extend(m)
def dore(s,*m):OR_.setdefault(s,[]).extend(m)
def nuit(s,*m):NUIT.setdefault(s,[]).extend(m)
def vide(s,*m):VIDES.setdefault(s,[]).extend(m)
def AX(x0,x1,z,l,y0,ys,e=1.,n=14):return zy(ouv(z,l,y0,ys,n,e),x0,x1)
def AZ(z0,z1,x,l,y0,ys,e=1.,n=14):return xy(ouv(x,l,y0,ys,n,e),z0,z1)
def dome(x,y,z,r,h,n=40):return (M.sphere(1.,n).scale((r,h,r))^bo((-r,r),(0,h+1),(-r,r))).translate((x,y,z))
def cadre_x(x0,x1,z,l,y0,ys,ep,e=1.):return AX(x0,x1,z,l+ep,y0,ys,(l*e+ep)/(l+ep))-AX(x0-1,x1+1,z,l,y0-1,ys,e)
def cadre_z(z0,z1,x,l,y0,ys,ep,e=1.):return AZ(z0,z1,x,l+ep,y0,ys,(l*e+ep)/(l+ep))-AZ(z0-1,z1+1,x,l,y0-1,ys,e)
def tore(x,y,z,r,e,n=40,k=8):return CS.circle(e,k).translate((r,0)).revolve(n).rotate((-90,0,0)).translate((x,y,z))
def tour(x,z,prof,n=16):
    """solide tourné comme un pot : prof = (rayon, hauteur)"""
    p=[(0.,prof[0][1])]+[(max(r,.001),h) for r,h in prof]+[(0.,prof[-1][1])];return CS([np.array(p if aire(p)>0 else p[::-1],float)]).revolve(n).rotate((-90,0,0)).translate((x,0,z))
def fut(x,z,y0,y1,r,n=16):
    """colonne du temple : un fût galbé, une base et un chapiteau en gouttes, comme une plante taillée au compas"""
    h=y1-y0;return tour(x,z,[(r*1.62,y0),(r*1.62,y0+.35),(r*1.34,y0+.55),(r*1.34,y0+.8),(r*1.02,y0+1.1),(r*.98,y0+h*.35),(r*.86,y1-2.0),(r*.92,y1-1.7),(r*1.25,y1-1.05),(r*1.72,y1-.5),(r*1.78,y1-.3),(r*1.78,y1)],n)
def bague(x,z,y,r,e=.09,n=20):return cy(x,z,y-e,y+e,r+.05,n=n)-cy(x,z,y-1,y+1,r-.25,n=n)
# ================================================================ statue d'un Oumé, un mètre de haut, face vers -z. Toutes flatteuses
def ovo(p,r,n=20):return M.sphere(1.,n).scale(tuple(r)).translate(tuple(p))
def boudin(pts,rs,n=12):return somme([M.batch_hull([M.sphere(rs[i],n).translate(tuple(pts[i])),M.sphere(rs[i+1],n).translate(tuple(pts[i+1]))]) for i in range(len(pts)-1)])
def statue(pose):
    """rend (pierre, or). pose : astre (porte le soleil), doigt (montre le ciel), livre, bete (un pied sur un Caluline minuscule), bras (croisés)"""
    p=tour(0,0,[(.30,0),(.31,.04),(.27,.10),(.20,.34),(.165,.52),(.19,.62),(.175,.68),(.10,.73)],22)
    p+=ovo((0,.86,0),(.155,.165,.16))+ovo((0,.93,.01),(.13,.12,.13))+ovo((0,.825,-.12),(.066,.058,.12))+ovo((0,.80,-.05),(.10,.07,.10))
    for s in(-1,1):p+=M.sphere(1.,14).scale((.045,.125,.03)).rotate((0,0,-s*66)).translate((s*.20,.915,.02))+ovo((s*.062,.905,-.115),(.047,.026,.05),12)
    p+=somme([bo((-.006,.006),(.06,.50),(-.34,.34)).rotate((0,a,0)) for a in(20,70,110,160)])^tour(0,0,[(.325,0),(.33,.04),(.29,.10),(.215,.34),(.18,.52)],22)
    o=(cy(0,0,-.028,.028,.37,n=36)-cy(0,0,-1,1,.285,n=36)).rotate((80,0,0)).translate((0,.95,.17));o+=somme([M.batch_hull([bo((-.03,.03),(.36,.37),(-.02,.02)),bo((-.004,.004),(.52 if k%2==0 else .46,.525 if k%2==0 else .465),(-.01,.01))]).rotate((0,0,k*22.5-90)).translate((0,0,0)).rotate((-10,0,0)).translate((0,.95,.17)) for k in range(0,9)])
    o+=tour(0,0,[(.19,.565),(.205,.58),(.245,.70),(.225,.71),(.18,.60)],20)-ovo((0,.86,0),(.15,.16,.155))+bague(0,0,.075,.27,.012);o+=ovo((0,.985,-.105),(.026,.04,.02),10)
    m=lambda a,b,c:boudin((a,b,c),(.068,.06,.045))+ovo(c,(.052,.05,.052),12)
    if pose=='astre':p+=m((-.17,.62,0),(-.27,.80,-.12),(-.15,1.06,-.17))+m((.17,.62,0),(.27,.80,-.12),(.15,1.06,-.17));o+=ovo((0,1.24,-.17),(.17,.17,.17),24)
    elif pose=='doigt':p+=m((-.17,.62,0),(-.29,.52,-.05),(-.20,.42,-.16))+m((.17,.62,0),(.30,.78,-.06),(.33,1.06,-.12))+boudin(((.33,1.08,-.12),(.335,1.20,-.13)),(.02,.014),8)
    elif pose=='livre':
        p+=m((-.17,.62,0),(-.26,.48,-.12),(-.11,.47,-.26))+m((.17,.62,0),(.26,.48,-.12),(.11,.47,-.26));o+=bo((-.17,.17),(.485,.51),(-.40,-.18)).rotate((14,0,0)).translate((0,.055,.02))
    elif pose=='bete':
        p+=m((-.17,.62,0),(-.32,.55,0),(-.23,.40,-.06))+m((.17,.62,0),(.32,.55,0),(.23,.40,-.06));p+=boudin(((.05,.20,-.2),(.10,.17,-.33),(.10,.12,-.35)),(.07,.05,.05))
        p+=boudin(((.26,.05,-.36),(.05,.06,-.38),(-.10,.07,-.34)),(.045,.06,.05),10)+boudin(((-.10,.07,-.34),(-.2,.05,-.42)),(.045,.02),10)
    else:p+=m((-.17,.62,0),(-.27,.47,-.13),(.08,.50,-.23))+m((.17,.62,0),(.27,.49,-.13),(-.08,.55,-.23))
    return p,o
def dresser(s,pose,x,y,z,e,a,socle=1.):
    """pose une statue à l'échelle e, tournée de a (0 : elle regarde vers -z)"""
    p,o=statue(pose);f=lambda q:q.scale((e,)*3).rotate((0,np.degrees(a),0)).translate((x,y+socle,z));met(s,f(p));dore(s,f(o))
    if socle:
        r=e*.40;met(s,tour(x,z,[(r*1.12,y),(r*1.12,y+socle*.22),(r,y+socle*.36),(r*.94,y+socle*.80),(r*1.04,y+socle)],28));dore(s,bague(x,z,y+socle*.58,r*.97,.07 if e>3 else .03,28))
# ================================================================ le cellier (sous-sol) : trois nefs de voûtes d'arêtes
S='t5';Y5=-73.;XV=(-130.5,-139.5,-148.5,-157.5);ZV=((-115.5,4.6),(-104.,5.1),(-92.5,4.6))
vide(S,AX(-126.5,-116.5,-104,3.,Y5,-69.),*[AX(-162,-126,z,l,Y5,-67.6,1.) for z,l in ZV],*[AZ(-121,-87,x,3.6,Y5,-67.6,1.28) for x in XV],AZ(-132.5,-120.5,-139.5,2.3,Y5,-68.6,1.))
coque(S,bo((-164.6,-115.6),(-75.6,-61.),(-123.6,-84.4)))
# les piliers : un socle, un tailloir, un filet d'or
for x in(-135,-144,-153):
    for z in(-110.,-98.):
        for a,b,h in((1.45,Y5-.4,Y5+.7),(1.25,Y5+.7,Y5+1.),(1.2,-68.1,-67.7),(1.38,-67.75,-67.35)):met(S,bo((x-a,x+a),(b,h),(z-a,z+a)))
        dore(S,bo((x-.98,x+.98),(-68.45,-68.3),(z-.98,z+.98)))
for x in XV:
    for z,s in((-121,1),(-87,-1)):
        if x==-139.5 and z==-121:continue
        # une étagère de pierre dans chaque travée : trois rayons et des montants
        met(S,*[bo((x-3.,x+3.),(Y5+h,Y5+h+.18),(z,z+s*1.15)) for h in(1.25,2.6,3.95)],*[bo((x+d-.16,x+d+.16),(Y5-.2,Y5+4.1),(z,z+s*1.1)) for d in(-3.1,0,3.1)])
met(S,cadre_x(-126.9,-125.9,-104,3.,Y5-1,-69.,.5));dore(S,cadre_x(-126.98,-126.88,-104,3.12,Y5,-69.,.14))
# le grand foudre renversé, et deux tonneaux de pierre debout
def tonneau(r,h):return tour(0,0,[(r*.80,0),(r*.96,h*.22),(r,h*.5),(r*.96,h*.78),(r*.80,h),(r*.72,h),(r*.72,h-.12)],18)
for x,z,r,h in((-128.9,-91.,1.25,2.9),(-160.,-118.6,1.35,3.1),(-160.2,-106.6,1.1,2.5)):met(S,tonneau(r,h).translate((x,Y5,z)));dore(S,bague(x,z,Y5+h*.22,r*.97,.07),bague(x,z,Y5+h*.78,r*.97,.07))
met(S,tonneau(1.5,3.6).rotate((90,0,0)).rotate((0,28,0)).translate((-131.2,Y5+1.38,-117.4)))
# le trou des pirates, dans le mur du fond
BRECHE=somme([casse(-162.6,-70.4,-92.6,3.0,1),casse(-163.2,-71.4,-90.6,2.2,2),casse(-163,-71.2,-94.4,2.1,3),bo((-166,-161),(Y5,-70.2),(-94.4,-90.8))])
vide(S,BRECHE);ROC=[]
for i,(x,z) in enumerate(((-159.6,-95.4),(-158.4,-90.2),(-160.4,-88.6),(-157.6,-93.6))):met(S,moellon(x,Y5+.35,z,(1.3+.3*(i%2),.9,1.1),i))
# le couloir du sanctuaire monte en pente douce
met(S,zy([(-121,Y5-1),(-132.4,Y5-1),(-132.4,-70),(-129.6,-70),(-121.4,Y5+.02),(-121,Y5+.02)],-142.2,-136.8));coque(S,bo((-143,-136),(-75.6,-64.4),(-133.4,-120.6)))
# ================================================================ le sanctuaire
S='t4';X4,Z4,Y4,R4=-139.5,-143.,-70.,12.5
NICHES=[np.pi/4+k*np.pi/2 for k in range(4)]
vide(S,cy(X4,Z4,Y4,-60.9,R4,n=48),dome(X4,-61,Z4,R4,10.2,48),cy(X4,Z4,-52,-41,1.7,1.2,n=20),AX(-160.5,-150.5,Z4,2.,Y4,-66.8),AX(-128.5,-125.8,Z4,1.9,Y4,-66.8),AZ(-158.6,-154.,X4,2.6,Y4+.02,-64.6),AZ(-132.6,-129.8,X4,2.3,Y4,-68.6+1.6))
vide(S,*[tourne(AZ(-14.4,-10.5,0,2.0,Y4+.02,-64.4).translate((0,0,0)),0,0,a).translate((X4,0,Z4)) for a in NICHES])
coque(S,cy(X4,Z4,-73.4,-47.6,15.4,n=48),cy(X4,Z4,-48,-39.6,3.4,n=24),bo((-161,-153),(-72.4,-63.4),(-146.4,-139.6)),bo((-127,-124.4),(-72.4,-63.),(-146,-140)),bo((-143.6,-135.4),(-72.4,-60.6),(-160.2,-155)))
for k in range(8):
    a=np.pi/8+k*np.pi/4;x,z=X4+10.4*np.cos(a),Z4+10.4*np.sin(a);met(S,fut(x,z,Y4-.2,-61.4,.62,14));dore(S,bague(x,z,-63.6,.58),bague(x,z,Y4+1.25,.64))
    # les nervures de la coupole
    b=[(X4+np.cos(a)*R4*1.0*np.cos(t),-61+10.1*np.sin(t),Z4+np.sin(a)*R4*np.cos(t)) for t in np.linspace(.02,1.42,9)];met(S,boudin(b,[.42]*9,8));dore(S,boudin([(X4+(p[0]-X4)*.963,-61+(p[1]+61)*.963,Z4+(p[2]-Z4)*.963) for p in b],[.09]*9,6))
met(S,anneau(X4,Z4,-61.5,-60.6,9.5,R4+.6,48),anneau(X4,Z4,-51.9,-51.2,1.7,2.6,24));dore(S,anneau(X4,Z4,-61.15,-61.0,9.42,9.52,48),anneau(X4,Z4,-51.98,-51.86,1.75,2.5,24))
# le sol : un grand disque bleu nuit, trois cercles d'or, et les marches du terminal
nuit(S,cy(X4,Z4,Y4-.3,Y4+.02,8.6,n=48)-cy(X4,Z4,Y4-1,Y4+1,4.7,n=40));dore(S,*[anneau(X4,Z4,Y4-.2,Y4+.035,r,r+.12,48) for r in(8.5,7.1,5.3)],*[tourne(bo((5.4,7.1),(Y4-.2,Y4+.035),(-.05,.05)),0,0,k*np.pi/12).translate((X4,0,Z4)) for k in range(24)])
for r,h in((4.6,.25),(3.7,.5),(2.8,.75)):met(S,cy(X4,Z4,Y4-.4,Y4+h,r,n=40));dore(S,anneau(X4,Z4,Y4+h-.1,Y4+h+.02,r-.13,r+.03,40))
for a,p in zip(NICHES,('astre','doigt','livre','bete')):
    x,z=X4+12.1*np.cos(-a),Z4+12.1*np.sin(-a);dresser(S,p,x,Y4,z,3.3,np.arctan2(x-X4,z-Z4),.8)
# l'abside : la statue qui parle, et son arrière-boutique, où un petit serviteur faisait la voix du dieu
coque(S,bo((-143.6,-135.4),(-72.4,-60.6),(-166,-158.)));vide(S,bo((-142.6,-137),(Y4+.02,-66.4),(-164.2,-159.8)),bo((-138.5,-137.2),(Y4+.02,Y4+1.3),(-160.2,-156.4)))
dresser(S,'bras',-140.2,Y4,-156.2,4.4,np.pi,1.)
met(S,bo((-142.2,-141.),(Y4,Y4+.5),(-161.6,-160.4)),tour(0,0,[(.12,0),(.10,.5),(.16,1.1),(.55,1.7),(.50,1.74),(.08,1.1)],14).rotate((62,0,0)).translate((-140.2,Y4+1.0,-161.4)),bo((-140.7,-139.7),(Y4,Y4+1.05),(-161.6,-161.)))
# la porte à deux interrupteurs
met(S,cadre_x(-127.6,-126.9,Z4,1.9,Y4-1,-66.8,.45));dore(S,cadre_x(-127.7,-127.58,Z4,2.0,Y4,-66.8,.13))
met(S,cadre_x(-152.4,-151.6,Z4,2.,Y4-1,-66.8,.45));dore(S,cadre_x(-151.62,-151.5,Z4,2.1,Y4,-66.8,.13))
# ================================================================ l'ascenseur
S='t0';XA,ZA=-162.,-143.;R0=3.7
vide(S,cy(XA,ZA,-71.2,-9.6,R0,n=32),dome(XA,-9.7,ZA,R0,2.6,28),AX(XA,-157.4,ZA,2.,-16,-12.8))
coque(S,cy(XA,ZA,-73,-5.6,5.2,n=32),bo((-160,-156.4),(-18,-9.4),(-146,-140)))
for y in range(-64,-14,8):met(S,anneau(XA,ZA,y,y+.8,R0-.3,R0+.3,32));dore(S,anneau(XA,ZA,y+.33,y+.47,R0-.36,R0-.2,32))
for k in range(6):
    a=k*np.pi/3;met(S,bo((-.35,.35),(-71,-10),(R0-.25,R0+.4)).rotate((0,np.degrees(a),0)).translate((XA,0,ZA)))
# ================================================================ la salle des presses
S='t3';Y3=-16.;Z3=-143.;PRES=(-148.3,-142.5,-136.7,-130.9,-125.1);REPOS=-136.7
vide(S,AX(-157.6,-113,Z3,7.,-9.4,-9.2,.80,18),bo((-157.6,-113),(Y3,-9.3),(-150,-136)),bo((-151.5,-121.9),(-28,Y3+.1),(-149.4,-136.6)),AZ(-153.4,-149.5,-117.5,2.2,Y3,-12.6),AX(-113.5,-105.4,Z3,2.4,Y3,-12.4))
coque(S,bo((-159.4,-111.),(-30,-1.6),(-152,-134)))
for x in(-153.6,-145.4,-139.6,-133.8,-128,-119.8):
    met(S,(AX(x-.55,x+.55,Z3,7.3,-30,-9.2,.83,18)-AX(x-2,x+2,Z3,6.4,-31,-9.2,.76,18))-bo((x-2,x+2),(-16.4,-9.),(-150.4,-149.3)));dore(S,AX(x-.08,x+.08,Z3,6.5,-9.2,-9.2,.77,18)-AX(x-1,x+1,Z3,6.36,-10,-9.2,.765,18))
for x in PRES:
    r=2.0;met(S,tour(x,Z3,[(2.9,-28.4),(2.6,-27),(1.75,-23),(1.7,-19),(r,-17.2),(r,Y3)],20))
    nuit(S,cy(x,Z3,Y3-.2,Y3+.03,1.55,n=20)) if x!=REPOS else None
    dore(S,anneau(x,Z3,Y3-.1,Y3+.04,1.55,1.72,24),bague(x,Z3,-17.0,r,.10))
    if x!=REPOS:met(S,anneau(x,Z3,-6.6,-5.2,2.5,3.6,24),anneau(x,Z3,-8.2,-6.5,2.5,3.1,24));dore(S,anneau(x,Z3,-7.5,-7.3,3.05,3.16,24))
dore(S,bo((-151.75,-151.5),(Y3-.02,Y3+.05),(-149.8,-136.2)),bo((-121.9,-121.65),(Y3-.02,Y3+.05),(-149.8,-136.2)))
# le recoin sous le pilier de repos : une niche, et de quoi remonter
vide(S,AZ(-153.4,-149,-136.7,1.6,-20.4,-18.4));coque(S,bo((-139.4,-134),(-24,-16.4),(-154.4,-151)));met(S,xy([(-137.9,-20.42),(-147.8,-15.95),(-148.0,-17.0),(-137.9,-21.6)],-149.9,-147.9)-casse(-148.1,-16.2,-147.9,.7)-casse(-143.,-18.2,-147.8,.5));met(S,bo((-138.6,-134.8),(-21,-20.38),(-150.4,-148.6)))
met(S,cadre_z(-149.9,-149.3,-117.5,2.2,Y3-1,-12.6,.45),cadre_x(-113.7,-113.,Z3,2.4,Y3-1,-12.4,.45));dore(S,cadre_z(-149.4,-149.2,-117.5,2.3,Y3,-12.6,.13),cadre_x(-113.8,-113.65,Z3,2.5,Y3,-12.4,.13))
# ================================================================ la salle du gardien
S='t11';XG,ZG_,RG=-93.,-143.,14.
vide(S,cy(XG,ZG_,Y3,-7.9,RG,n=56),dome(XG,-8,ZG_,RG,9.6,56))
coque(S,cy(XG,ZG_,-19,3.6,16.6,n=56),bo((-111.6,-106),(-18.4,-8.2),(-146.6,-139.4)))
for k in range(12):
    a=np.pi/12+k*np.pi/6;x,z=XG+13.2*np.cos(a),ZG_+13.2*np.sin(a);met(S,fut(x,z,Y3-.3,-8.2,.72,14));dore(S,bague(x,z,Y3+1.4,.74),bague(x,z,-10.4,.66))
    b=[(XG+np.cos(a)*RG*np.cos(t),-8+9.5*np.sin(t),ZG_+np.sin(a)*RG*np.cos(t)) for t in np.linspace(.02,1.36,9)];met(S,boudin(b,[.40]*9,8));dore(S,boudin([(XG+(p[0]-XG)*.965,-8+(p[1]+8)*.965,ZG_+(p[2]-ZG_)*.965) for p in b],[.08]*9,6))
met(S,anneau(XG,ZG_,-8.5,-7.5,12.2,RG+.6,56));dore(S,anneau(XG,ZG_,-8.15,-7.98,12.1,12.22,56))
nuit(S,cy(XG,ZG_,Y3-.3,Y3+.02,10.4,n=56)-cy(XG,ZG_,Y3-1,Y3+1,2.6,n=40));dore(S,*[anneau(XG,ZG_,Y3-.2,Y3+.035,r,r+.14,56) for r in(10.3,6.4,2.5)],*[tourne(bo((6.5,10.3),(Y3-.2,Y3+.035),(-.06,.06)),0,0,k*np.pi/6).translate((XG,0,ZG_)) for k in range(12)])
dore(S,*[(cy(0,0,Y3-.2,Y3+.035,.9,n=20)-cy(0,0,Y3-1,Y3+1,.76,n=20)).translate((XG+8.35*np.cos(a),0,ZG_+8.35*np.sin(a))) for a in np.arange(12)*np.pi/6+np.pi/12])
# ================================================================ l'escalier : une rampe qui s'enroule
S='t12';XS,ZS=-117.5,-158.;RS=5.6;TOURS=1.75
vide(S,cy(XS,ZS,Y3,6.4,RS,n=40),dome(XS,6.3,ZS,RS,2.6,40),AX(-133.,-121.5,ZS,2.2,0,3.4),AZ(-160.2,-146.5,-130.8,2.2,0,3.4))
coque(S,cy(XS,ZS,-18,10.2,7.4,n=40),bo((-134.6,-122),(-1.4,7.4),(-161.6,-154.4)),bo((-134.4,-127.2),(-1.4,7.4),(-161.6,-149.4)))
met(S,fut(XS,ZS,Y3-.3,8.6,1.35,18))
def rampe(r0,r1,ep,sur=0.,pas=60):
    """hélice : part du sud (z+), tourne par l'est, et arrive à l'ouest, au niveau du grand hall"""
    o=[];n=int(pas*TOURS);b=.0
    for i in range(n):
        a0,a1=[np.pi/2-(2*np.pi*TOURS)*q/n for q in(i,i+1.04)];y0,y1=[Y3+16.*np.clip((q/n-.045)/.91,0,1) for q in(i,i+1.04)]
        P=[(XS+r*np.cos(a),y+d,ZS+r*np.sin(a)) for a,y in((a0,y0),(a1,y1)) for r in(r0,r1) for d in(sur-ep,sur)];o.append(M.hull_points(np.array(P)))
    return somme(o)
met(S,rampe(1.0,RS+.3,.55));dore(S,rampe(RS-.34,RS-.22,.1,.04));dore(S,rampe(1.62,1.74,.1,.04))
# ================================================================ le grand hall
S='t1';X1,Z1=-140.,-125.;YT=10.3                      # YT : la tribune
vide(S,AZ(-147,-103,X1,17.,0,15.,.72,28),bo((-124,-110),(0,12),(-118,-106)),AX(-164.5,-156.5,-112,2.4,0,3.4))
coque(S,bo((-160.4,-117.6),(-2.6,29.4),(-150.,-100.)),bo((-119,-108.6),(-2.6,13.8),(-120,-104)),bo((-165.4,-159),(-1.6,7.4),(-116,-108)))
COL=[(x,z) for x in(-149.6,-130.4) for z in(-141.,-131.5,-122.)]
for x,z in COL:met(S,fut(x,z,-.3,15.2,1.28,20));dore(S,bague(x,z,2.4,1.32,.1),bague(x,z,12.9,1.14,.1),bague(x,z,2.8,1.31,.05))
for s in(-1,1):
    x=X1+s*9.6;met(S,bo((x-1.5,x+1.5),(15.1,16.3),(-147.6,-102.4)));dore(S,bo((x-s*1.5-.05,x-s*1.5+.05),(15.6,15.85),(-147,-103)))
for z in(-141.,-131.5,-122.,-112.,-104.):
    met(S,AZ(z-.6,z+.6,X1,17.4,14.6,15.,.74,28)-AZ(z-2,z+2,X1,16.1,13,15.,.685,28));dore(S,AZ(z-.09,z+.09,X1,16.2,15.,15.,.69,28)-AZ(z-1,z+1,X1,16.05,14,15.,.68,28))
# la tribune, en fer à cheval, sur des consoles
for a,b,c,d in((-157.4,-148.6,-147.4,-119.),(-131.4,-122.6,-147.4,-119.),(-149,-131,-147.4,-141.4)):met(S,bo((a,b),(YT-.85,YT),(c,d)))
dore(S,bo((-148.62,-148.5),(YT-.55,YT-.35),(-141.4,-119)),bo((-131.5,-131.38),(YT-.55,YT-.35),(-141.4,-119)),bo((-148.6,-131.4),(YT-.55,YT-.35),(-141.42,-141.3)))
for x,s in((-148.6,1),(-131.4,-1)):
    for a,b in((-141.4,-132.6),(-130.4,-123.2)):met(S,bo((x-.34,x),(YT,YT+.85),(a,b)) if s>0 else bo((x,x+.34),(YT,YT+.85),(a,b)))
# l'escalier d'honneur, cassé en deux endroits
met(S,xy([(-129.6,-.2),(-142.2,6.0),(-142.2,4.6),(-139.4,-.2)],-107.4,-102.6)-casse(-142.4,5.6,-107,1.0)-casse(-142.6,5.4,-103.8,.9),bo((-157.4,-147.4),(6.4,7.3),(-108.2,-102.6))-casse(-147.4,7.2,-107.6,1.0)-casse(-147.2,7.,-104,.8))
met(S,bo((-157.4,-152.8),(6.4,7.3),(-110.2,-108.)),bo((-157.4,-152.8),(6.6,7.6),(-114.6,-110.)),zy([(-114.4,7.6),(-119.6,YT),(-119.6,YT-.85),(-114.4,6.6)],-157.4,-152.8)-casse(-152.6,7.8,-114.,.8))
met(S,*[bo((-157.4,-155.6),(-.2,6.6),(z-.7,z+.7)) for z in(-107.4,)],bo((-148.8,-147.6),(-.2,6.5),(-107.6,-106.4)))
# le sol : l'axe bleu nuit entre les deux portes, le grand soleil d'or au milieu
nuit(S,bo((-156.8,-120.4),(-.3,.02),(-114.4,-109.6)),cy(X1,-126.5,-.3,.02,7.2,n=48));dore(S,bo((-156.8,-120.4),(-.2,.035),(-114.6,-114.4)),bo((-156.8,-120.4),(-.2,.035),(-109.6,-109.4)),*[anneau(X1,-126.5,-.2,.035,r,r+.16,48) for r in(7.2,4.4)],*[tourne(M.batch_hull([bo((4.5,4.6),(-.2,.034),(-.34,.34)),bo((6.9,7.0),(-.2,.034),(-.03,.03))]),0,0,k*np.pi/8).translate((X1,0,-126.5)) for k in range(16)])
met(S,cadre_x(-158.,-157.,-112,2.4,-1,3.4,.7));dore(S,cadre_x(-157.1,-156.92,-112,2.5,0,3.4,.16))
met(S,bo((-124.2,-122.9),(-.3,13.4),(-119.6,-118)),bo((-124.2,-122.9),(-.3,13.4),(-106,-104.4)),bo((-124.4,-122.9),(12,14),(-119.8,-104.2)));dore(S,bo((-124.5,-124.38),(12.9,13.1),(-119.8,-104.2)))
# le plus grand des Oumé, et quatre autres presque aussi grands
dresser(S,'astre',X1,0,-136.4,6.6,np.pi,1.5)
for (x,z),p in zip(((-154.2,-136.2),(-154.2,-126.6),(-125.8,-136.2),(-125.8,-126.6)),('doigt','livre','bete','bras')):dresser(S,p,x,0,z,5.0,np.pi/2*(-1 if x<X1 else 1),1.)
met(S,cadre_z(-147.2,-146.6,-130.8,2.2,-1,3.4,.5),cadre_z(-147.2,-146.6,X1,2.1,YT-1,13.4,.45));dore(S,cadre_z(-146.7,-146.5,X1,2.2,YT,13.4,.14))
# ================================================================ la galerie des fresques, et le gouffre de la bibliothèque
S='t6';Y6=YT;Z6=-157.
vide(S,AX(-157,-123,Z6,6.,Y6,16.6,.8,18),AZ(-151.4,-146.4,X1,2.1,Y6,13.4),AZ(-166.6,-162.6,X1,3.,Y6,14.6),AX(-123.5,-119.5,Z6,1.7,Y6,13.0))
coque(S,bo((-159.,-121.),(Y6-1.5,23.2),(-165.2,-148.6)))
for x in(-156.6,-150,-144.4,-135.6,-130,-123.4):
    met(S,(AX(x-.4,x+.4,Z6,6.3,Y6-1,16.6,.83,18)-AX(x-1,x+1,Z6,5.45,Y6-2,16.6,.75,18)));dore(S,AX(x-.07,x+.07,Z6,5.52,16.6,16.6,.76,18)-AX(x-1,x+1,Z6,5.4,16,16.6,.745,18))
nuit(S,bo((-156.6,-123.4),(Y6-.3,Y6+.02),(-159,-155)));dore(S,bo((-156.6,-123.4),(Y6-.2,Y6+.035),(-159.14,-159)),bo((-156.6,-123.4),(Y6-.2,Y6+.035),(-155,-154.86)))
CADRES=[(-153.3,1),(-147.2,1),(-132.8,1),(-126.7,1),(-126.7,-1),(-132.8,-1)]                # (x, mur : 1 nord, -1 sud), dans l'ordre de l'histoire
for x,s in CADRES+[(-153.3,-1),(-147.2,-1)]:
    z=Z6-s*6.;f=lambda a,b:(min(z,z+s*.22),max(z,z+s*.22));met(S,(bo((x-2.75,x+2.75),(Y6+1.1,Y6+5.3),f(0,0))-bo((x-2.5,x+2.5),(Y6+1.35,Y6+5.05),(-170,-140))))
    dore(S,bo((x-2.56,x+2.56),(Y6+1.28,Y6+1.36),f(0,0)),bo((x-2.56,x+2.56),(Y6+5.04,Y6+5.12),f(0,0)))
vide(S,bo((-150,-130),(-8,25),(-184,-166.2)));coque(S,bo((-152,-128),(-10,27),(-186.4,-164.6)))
met(S,bo((-142.2,-137.8),(Y6-.9,Y6),(-169.4,-163))-casse(-141.8,Y6-.2,-169.4,1.2)-casse(-138.6,Y6-.4,-169.6,.9),bo((-142.2,-137.8),(Y6-.9,Y6),(-184.4,-181.2))-casse(-139,Y6-.3,-181,1.1))
met(S,*[bo((-142.6,-142.1),(Y6-.9,Y6+.8),(-168.2,-165)),bo((-137.9,-137.4),(Y6-.9,Y6+.8),(-167.4,-165))]);vide(S,AZ(-185.4,-183.5,X1,2.6,Y6,14.4))
met(S,cadre_z(-184.2,-183.5,X1,2.6,Y6-1,14.4,.8));dore(S,cadre_z(-183.6,-183.4,X1,2.7,Y6,14.4,.2),*[bo((-150,-130),(y,y+.2),(-184.1,-183.9)) for y in(19.,20.)])
for x in(-147.6,-132.4):met(S,fut(x,-183.2,-8,24.6,1.2,16));dore(S,bague(x,-183.2,18,1.05,.1),bague(x,-183.2,3,1.2,.1))
# ================================================================ la salle des miroirs
S='t7';X7,Z7=-111.,-157.
vide(S,AX(-120,-102,Z7,9.,Y6,15.4,.36,20),AX(-103,-98.6,Z7,1.5,Y6,12.7));coque(S,bo((-121.4,-97.4),(Y6-1.4,20.2),(-167.4,-146.6)))
nuit(S,bo((-119.8,-102.2),(Y6-.3,Y6+.02),(-165.8,-148.2)))
for s in(-1,1):dore(S,bo((X7+s*.35-.06,X7+s*.35+.06),(Y6-.2,Y6+.04),(-166,-148)),*[anneau(X7+s*4.6,z,Y6-.2,Y6+.035,2.5,2.6,32) for z in(-161.6,-152.4)])
for x in(-119.4,-102.6):
    for z in(-165.4,-148.6):met(S,fut(x,z,Y6-.2,16.2,.5,12));dore(S,bague(x,z,14.2,.46,.06))
# de son côté du miroir, le double n'a pas la même salle : un banc l'arrête
met(S,bo((-109.4,-103.2),(Y6-.2,Y6+1.7),(-155.6,-154.8)));dore(S,bo((-109.4,-103.2),(Y6+1.7,Y6+1.76),(-155.45,-154.95)))
# ================================================================ l'air de toutes les salles est retiré des coques, puis on pose les meubles de pierre
AIR=somme(sum(VIDES.values(),[]))
for s_,l_ in COQUES.items():PIERRE[s_]=[somme(l_)-AIR]+PIERRE.get(s_,[])
