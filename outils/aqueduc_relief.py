"""Forme de la roche de l'aqueduc oumé : ce qui est creusé. La maçonnerie est dans aqueduc_pierre.py. Repères communs avec les Dunes et les grottes :
la porte est celle du monte-charge des grottes (x -2.5, z 5), le puits sort dans la dune du temple (x -35.5, z -55)."""
import numpy as np
from caverne import Caverne
C=Caverne((-140,-98,-136),(8,-1,44),graine=8)
def L(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def b2(x,z,e,k):return C.bruit(np.asarray(x,'f4'),np.full(np.shape(x),k*7.7,'f4'),np.asarray(z,'f4'),e,2)
# --- les hauteurs qui comptent
Y_VEST,Y_BAS,Y_LIT,Y_STA=-65.,-64.,-50.,-50.        # vestibule, tablier bas du pont, lit du canal en haut, station
Y_PAR,Y_CIT,Y_BALC=-70.,-86.,-72.5                  # partiteur, fond de la citerne, balcon de la citerne
EAU_BASSE,EAU_HAUTE=-84.4,-73.6
# le grand canal : milieu du lit, de la station au partiteur
CANAL=np.array([(-105,-50,-13),(-105.6,-52.2,-23),(-109.5,-55.6,-35),(-105,-59.4,-47),(-92.5,-63.4,-54.5),(-79,-67.,-58.5),(-69,-69.6,-61.2)],float)
def courbe(p,n=10):
    """Catmull-Rom qui passe par tous les points"""
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(p)):
        for t in np.arange(n)/n:a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
LIT=courbe(CANAL)
def creuser():
    # --- vestibule et logement du gardien
    C.boite_vide((-27,5),(-65.4,-58.4),(1.4,8.8),.1);C.boite_vide((-19.4,-11.6),(-65,-62.2),(12.4,18.6),.12);C.boite_vide((-16.4,-14.),(-65,-63.75),(8,13),0,.3)
    # --- la grande arche
    C.salle((-58,-56,8),(34.5,28,25),-83.,1.9,12,2.6)
    for x,z,r,l in((-44,24,2.2,9),(-70,27,2.8,12),(-60,-10,2.4,10),(-38,-8,1.8,7),(-76,-6,2.,8),(-52,29,1.6,6)):C.pendentif(x,z,-31,l,r)
    # --- la station de pompage
    C.salle((-112,-47,7),(20.5,13.5,21.),-50,1.3,11,3.2);C.boite_vide((-95.4,-86),(-50,-44.2),(5,11),.15)
    C.boite_vide((-113.2,-109.8),(-50,-31),(26.4,30.4),.05);C.boite_vide((-115.4,-106),(-33.6,-29.4),(28.4,35.6),.15)
    # --- le grand canal
    C.galerie([tuple(p-np.array([0,1.2,0])) for p in LIT[::3]]+[tuple(LIT[-1]-np.array([0,1.2,0]))],[4.7]*len(LIT[::3])+[4.7],.9,2.4)
    # --- le partiteur
    C.salle((-60,-67,-62),(11.6,11.5,11.6),-71.2,.5,9,2.3)
    # --- la citerne
    C.salle((-78,-75.5,-101),(24.5,14.,24.),Y_CIT,1.,10,4.5);C.galerie([(-60,-71.6,-70),(-60,-73.6,-80)],4.2)
    C.boite_vide((-84.4,-79.4),(Y_CIT,-82.8),(-131.5,-122),.1);C.boite_vide((-76.2,-71.3),(-69.7,-66.4),(-130.5,-121),.12)
    # --- la grande roue
    C.salle((-34,-61.5,-86),(13.4,14.6,14.),-74.2,.8,10,2.8);C.galerie([(-52,-70.2,-68),(-46.4,-71.2,-73),(-40,-73.6,-79)],3.2);C.boite_vide((-52,-44.6),(-64.1,-60.6),(-88.4,-83.6),.1)
    # --- la galerie haute, la chambre de la gourde, le retour vers le pont
    C.galerie([(-25,-58.2,-86),(-18.5,-57.2,-79.5),(-15.6,-55,-68),(-15.5,-54,-59)],2.9);C.salle((-15.5,-53,-46),(8.6,8.8,15.),-61,.7,8,3.)
    C.galerie([(-16,-54,-32),(-17,-52.6,-24),(-20,-50.4,-10),(-20.6,-50,2),(-27,-50,8)],2.9)
    # --- le puits
    C.boite_vide((-38.6,-32.4),(-70.6,-3),(-58.6,-51.4),.1);C.galerie([(-50,-70.2,-60.4),(-44,-70.2,-57.2),(-36,-70.2,-55)],2.8);C.boite_vide((-33,-27.6),(-39.2,-35.9),(-57,-53),.1)
    # --- le seuil du temple
    C.boite_vide((-118.4,-100),(-72.9,-65.8),(-108.4,-99.6),.12)
    paver()
# --- la roche en grosses pierres rondes, comme dans les grottes. Elle ne fait que se creuser entre les pierres : la maçonnerie garde sa place
import grottes_relief as GR
pierres=GR.pierres
RECOINS=(((-20,-11),(-65.4,-62),(7.5,19)),((-114,-105),(-51,-29),(26,36)),((-85,-79),(-87,-82),(-132,-121.5)),((-77,-70.6),(-70,-66),(-131,-120.5)),((-53,-44),(-64.4,-60),(-89,-83)),((-39.2,-31.8),(-72,-3),(-59.2,-50.8)),((-34,-27),(-39.6,-35.4),(-57.4,-52.6)),((-119,-99.5),(-73.2,-65.4),(-109,-99)))
def paver():
    d=C.d.reshape(-1);i=np.flatnonzero(np.abs(d)<3.5);k=np.stack(np.unravel_index(i,C.d.shape),1);p=C.lo+k*1.;n=C.pente(p,1.6);b,_=pierres(p);x,y,z=p.T;w=1-L(.30,.68,n[:,1])
    for q in RECOINS:
        e=np.sqrt(sum(np.maximum(0,np.maximum(a[0]-c,c-a[1]))**2 for a,c in zip(q,(x,y,z))));w=w*L(1.4,3.4,e)
    # le vestibule, le canal et les galeries sont étroits : des creux moins profonds
    et=np.maximum(((x>-28)&(z>0)&(z<11)&(y<-57))*1.,((z<-13)&(z>-60)&(x<-70))*.6);w=w*(1-.45*et);d[i]+=w*(1.55*(1-np.exp(-(b/1.1)**1.3))-1.30);C.d=d.reshape(C.d.shape)
# ---------------------------------------------------------------- lampes : place, couleur, portée, force, douceur
OR,JO,TQ,BL,VE=(1.,.70,.32),(1.,.90,.70),(.30,.92,.86),(.38,.56,1.),(.42,1.,.62)
LAMPES=[((-6,-60.4,5.1),OR,17,2.6,.6),((-18,-60,5.1),OR,16,2.2,.6),((-15.4,-62.9,15.5),OR,9,1.5,.7),
 ((-50,-34,14),JO,56,8.4,.4),((-74,-36,2),JO,50,6.4,.4),((-58,-76,8),TQ,40,3.6,.6),((-34,-70,18),BL,30,2.4,.6),((-82,-68,-4),TQ,28,2.2,.6),((-88,-47,8),OR,13,1.5,.6),((-40,-60.4,8),OR,15,2.,.6),((-76,-60.4,8),OR,15,2.,.6),((-88,-58,2),OR,15,2.,.6),((-28,-47.4,8),OR,13,1.4,.6),
 ((-104,-38,8),JO,36,4.4,.5),((-124,-41,6),TQ,26,3.,.6),((-100,-46,22),OR,16,1.7,.6),((-99,-46,-9),OR,14,1.5,.6),((-111.5,-46,28.4),BL,12,1.2,.6),((-111,-31,32),OR,11,1.5,.7),
 ((-105.3,-48.4,-20),OR,15,2.2,.6),((-108,-50.6,-30),TQ,20,3.6,.6),((-107.4,-53.6,-41),OR,19,3.,.6),((-98.6,-58,-51),TQ,20,3.6,.6),((-85,-61.6,-57),OR,19,3.,.6),((-75,-64.6,-59.4),TQ,16,2.4,.6),
 ((-60,-58.4,-62),JO,26,4.6,.5),((-67,-67,-55.5),TQ,12,1.3,.6),((-53,-67,-69),TQ,12,1.2,.6),
 ((-66,-65,-92),JO,34,4.2,.45),((-90,-65,-110),JO,36,4.4,.45),((-78,-80,-101),TQ,34,2.6,.7),((-97,-79,-90),VE,24,1.8,.7),((-59,-79,-116),VE,24,1.8,.7),((-82,-84,-128),OR,9,1.4,.7),((-103,-69,-104),OR,16,2.1,.6),((-114,-69,-104),OR,13,1.9,.6),
 ((-34,-50.6,-80),JO,34,6.6,.5),((-43,-70,-76),OR,13,1.6,.6),((-26,-70,-93),TQ,20,3.,.6),((-44,-66,-94),OR,17,2.4,.6),((-49.4,-61.8,-86),OR,9,1.5,.7),((-21,-55.6,-83),OR,12,1.4,.6),((-73.8,-67.4,-127.5),OR,9,1.5,.7),
 ((-16.4,-51.6,-68),TQ,13,1.4,.6),((-15.5,-47,-46),JO,26,5.6,.55),((-15.5,-59,-46),TQ,20,3.2,.6),((-16.5,-51,-28),OR,12,1.5,.6),((-19.5,-48.6,-10),TQ,13,1.4,.6),((-22,-47.4,4),OR,12,1.4,.6),
 ((-35.5,-6,-55),JO,40,7.,.5),((-35.5,-67.6,-55),TQ,15,1.8,.6),((-35.5,-38,-55),TQ,15,1.2,.6),((-29,-37,-55),OR,8,1.4,.7),((-46,-67.6,-58),OR,12,1.3,.6)]
