# suite de temple.py : ce qui bouge. Chaque pièce est dessinée autour de son axe. Couleur, et troisième valeur : ce qu'elle éclaire toute seule
TURQ=np.array((.40,1.,.88))
O_=lambda x,z,prof,n=24:tour(x,z,prof,n)
# le pilon d'une presse : sa face du bas est à la hauteur 0
assemblage('pilon',[(O_(0,0,[(1.55,0),(1.95,.35),(1.95,1.5),(1.72,1.75),(1.72,11.)],28),CREME),(anneau(0,0,.55,.85,1.9,2.03,28)+anneau(0,0,1.12,1.26,1.9,2.02,28)+somme([anneau(0,0,y,y+.16,1.68,1.80,28) for y in(3.2,4.4,5.6,6.8)]),OR_C),(anneau(0,0,-.04,.05,.55,1.30,28)+cy(0,0,-.05,.05,.28,n=16),NUIT_C)],1.6)
assemblage('plateau',[(cy(0,0,-.5,0,3.25,3.4,40),CREME),(cy(0,0,-.2,.03,2.7,n=40)-cy(0,0,-1,1,1.0,n=32),NUIT_C),(anneau(0,0,-.2,.05,2.7,2.86,40)+anneau(0,0,-.2,.05,.86,1.0,32)+somme([bo((1.0,2.7),(-.2,.045),(-.05,.05)).rotate((0,a,0)) for a in range(0,360,45)]),OR_C)],1.8)
# un battant de la grande porte : charnière en z=0, il va jusqu'à z=6 ; un demi-soleil et des rayons
def battant(s):
    f=lambda m:m if s>0 else m.scale((1,1,-1))
    p=bo((-.35,.35),(0,12),(.03,6));cl=somme([(cy(0,0,-.47,.47,r+.16,n=48)-cy(0,0,-2,2,r,n=48)).rotate((0,0,90)).translate((0,6.2,6)) for r in(1.6,2.5,4.6)])
    ra=somme([M.batch_hull([bo((-.44,.44),(2.8,2.9),(-.22,.22)),bo((-.44,.44),(4.4,4.5),(-.03,.03))]).rotate((a,0,0)).translate((0,6.2,6)) for a in range(-180,1,18)]);bords=bo((-.45,.45),(0,.35),(.03,6))+bo((-.45,.45),(11.65,12),(.03,6))+bo((-.45,.45),(0,12),(.03,.4))
    dis=cy(0,0,-.5,.5,1.35,n=40).rotate((0,0,90)).translate((0,6.2,6));cl=(cl+ra+dis)^bo((-1,1),(.3,11.7),(.03,5.97));return [(f(p),np.array((.56,.38,.16))),(f(cl),OR_C*1.05),(f(bords),np.array((.68,.46,.18)))]
assemblage('battant_g',battant(1),2.4);assemblage('battant_d',battant(-1),2.4)
# ---------------------------------------------------------------- le gardien : la plus grande statue d'un Oumé jamais faite, en morceaux
g_p,g_o=statue('bras')
E4=4.6
def tranche(m,a,b):return m^bo((-3,3),(a,b),(-3,3))
corps_p=tour(0,0,[(.30,0),(.31,.04),(.27,.10),(.20,.34),(.165,.52),(.19,.62),(.175,.68),(.10,.73)],30)
stries=somme([bo((-.006,.006),(.06,.30),(-.34,.34)).rotate((0,a,0)) for a in range(0,180,20)])^tour(0,0,[(.322,.04),(.285,.10),(.232,.30)],30)
ech=lambda m:m.scale((E4,)*3)
rob=ech(tranche(corps_p,0,.27)-cy(0,0,.20,.4,.15,n=20)).translate((0,0,0));assemblage('g_robe',[(rob,CREME),(ech(stries^bo((-3,3),(0,.27),(-3,3))),CREME2),(ech(bague(0,0,.075,.27,.016,30)+anneau(0,0,.245,.28,.19,.235,30)),OR_C),(cy(0,0,.5,1.24,.55,n=20),TURQ*.8,.8)],.7)
tet=[m for m in (ovo((0,.86,0),(.155,.165,.16),26),ovo((0,.93,.01),(.13,.12,.13),24),ovo((0,.80,-.05),(.10,.07,.10),20))];mus=ovo((0,.825,-.12),(.066,.058,.12),18)
ore=somme([M.sphere(1.,14).scale((.045,.125,.03)).rotate((0,0,-s*66)).translate((s*.20,.915,.02)) for s in(-1,1)]);pau=somme([ovo((s*.062,.925,-.112),(.052,.022,.05),14) for s in(-1,1)]);oei=somme([ovo((s*.062,.900,-.118),(.044,.024,.045),14) for s in(-1,1)])
pi_=lambda m:ech(m.translate((0,-.80,0)))
assemblage('g_tete',[(pi_(somme(tet)+ore+pau),CREME),(pi_(mus),CREME*1.08),(pi_(ovo((0,.838,-.235),(.022,.016,.02),10)),NUIT_C),(pi_(oei),TURQ,1.),(pi_(ovo((0,.985,-.105),(.026,.04,.02),12)),OR_C)],.6)
dq=(cy(0,0,-.028,.028,.37,n=44)-cy(0,0,-1,1,.285,n=44)).rotate((90,0,0))+somme([M.batch_hull([bo((-.03,.03),(.36,.37),(-.02,.02)),bo((-.004,.004),(.52 if k%2==0 else .46,.525 if k%2==0 else .465),(-.01,.01))]).rotate((0,0,k*22.5)) for k in range(16)])
assemblage('g_disque',[(ech(dq),OR_C),(ech((cy(0,0,-.034,.034,.335,n=44)-cy(0,0,-1,1,.318,n=44)).rotate((90,0,0))),TURQ,.9)],.7)
assemblage('g_buste',[(ech(tranche(corps_p,.52,.80).translate((0,-.52,0))),CREME),(ech((tour(0,0,[(.19,.565),(.205,.58),(.245,.70),(.225,.71),(.18,.60)],28)-ovo((0,.86,0),(.15,.16,.155))).translate((0,-.52,0))),OR_C),(ech(cy(0,0,-.03,.03,.10,n=20)),TURQ*.8,.8)],.6)
# une plaque de son armure : un tiers de tonneau, qui tourne autour du cœur
def plaque_():
    r=[(1.32,-1.25),(1.72,-1.05),(1.98,-.4),(2.02,.2),(1.82,.95),(1.40,1.25)];ex=tour(0,0,r,48);ing=tour(0,0,[(a-.24,b) for a,b in r],48).scale((1,1.02,1));sec=M.batch_hull([bo((0,.01),(-2,2),(-.01,.01)),bo((3.2,3.3),(-2,2),(-4.4,-4.39)),bo((3.2,3.3),(-2,2),(4.39,4.4))])
    p=(ex-ing)^sec;cad=(ex.scale((1.02,1.,1.02))-ing)^sec-(M.batch_hull([bo((.0,.01),(-.92,.92),(-.01,.01)),bo((3.2,3.3),(-.92,.92),(-3.7,-3.69)),bo((3.2,3.3),(-.92,.92),(3.69,3.7))]))
    ce=somme([(cy(0,0,1.85,2.09,q+.07,n=28)-cy(0,0,1,3,q,n=28)).rotate((0,0,-90)) for q in(.30,.55)]);return p,cad,ce
a_,b_,c_=plaque_();assemblage('g_plaque',[(a_-b_,CREME),(b_,OR_C),(c_,NUIT_C)],.7)
assemblage('g_coeur',[(M.sphere(.86,28),TURQ,1.),(tore(0,0,0,.98,.07,36,8)+tore(0,0,0,.98,.07,36,8).rotate((90,0,0))+tore(0,0,0,.98,.07,36,8).rotate((0,0,90)),OR_C)],.5)
def main_(s):
    """une main ouverte, paume vers le bas, doigts vers -z. Taille : deux mètres"""
    p=M.batch_hull([ovo((0,.10,.15),(.62,.34,.55),18),ovo((0,.05,-.35),(.66,.26,.30),18)]);d=[]
    for k,(x,l) in enumerate(((-.48,.72),(-.16,.92),(.17,.95),(.48,.78))):d.append(boudin([(x,.12,-.45),(x*1.12,.20,-.45-l*.62),(x*1.14,-.02,-.45-l),(x*1.12,-.24,-.50-l*1.10)],[.20,.185,.165,.13],12))
    pou=boudin([(s*.50,-.02,.20),(s*.92,-.06,-.10),(s*.98,-.20,-.48)],[.23,.20,.15],12);man=tour(0,0,[(.50,0),(.56,.16),(.62,.62),(.52,.66)],22).rotate((90,0,0)).translate((0,.10,.60));o=(cy(0,0,.10,.26,.66,n=24)+cy(0,0,.52,.62,.68,n=24)).rotate((90,0,0)).translate((0,.10,.60))
    ba=somme([tore(0,0,0,.20,.045,16,6).rotate((78,0,0)).translate((x*1.06,.17,-.80)) for x in(-.48,-.16,.17,.48)]);ce=(cy(0,0,.38,.46,.34,n=24)-cy(0,0,0,1,.25,n=24)).translate((0,0,0));return [(p+somme(d)+pou,CREME),(man,NUIT_C),(o+ba,OR_C),(ce,TURQ,.9)]
assemblage('g_main_g',main_(1),.6);assemblage('g_main_d',main_(-1),.6)
# ---------------------------------------------------------------- la sphère du grand hall : tout tourne autour d'un Oumé
assemblage('astre_tige',[(cy(0,0,0,9.5,.07,n=8),OR_C),(tour(0,0,[(.1,9.0),(1.1,9.4),(1.2,9.6)],20),OR_C)],2.)
_a,_b=statue('astre');assemblage('astre_centre',[(ech(_a).scale((.36,)*3).translate((0,-.9,0)),OR_C),(ech(_b).scale((.36,)*3).translate((0,-.9,0)),OR_C*1.15),(cy(0,0,-1.05,-.88,.62,n=24),NUIT_C)],.6)
for i,(r,q,c) in enumerate(((2.3,.30,(.76,.42,.24)),(3.3,.46,(.30,.56,.66)),(4.4,.62,(.80,.66,.40)),(5.4,.36,(.52,.36,.60)))):
    assemblage(f'astre_{i+1}',[(tore(0,0,0,r,.055,64,6)+cy(0,0,-.2,.2,.05,n=6).translate((r,0,0)),OR_C),(M.sphere(q,18).translate((r,0,0)),np.array(c)),(tore(0,0,0,q*1.35,.04,24,6).rotate((18,0,0)).translate((r,0,0)) if i in(1,2) else cy(0,0,-q-.12,q+.12,.05,n=6).translate((r,0,0)),OR_C)],1.2)
# bannières du grand hall : une étoffe bleu nuit, un soleil d'or, l'ourlet déchiré par le temps
def banniere_(l,h,graine):
    q=np.random.default_rng(graine);V,K,F=[],[],[];zf=lambda x,y:.10*np.sin(x*3.1-y/h*2)*(.3-y/h)
    def poly(pts,c,dz):
        """éventail autour du premier point, posé sur l'étoffe"""
        o=len(V);V.extend([(x,y,zf(x,y)+dz) for x,y in pts]);K.extend([(*c,0)]*len(pts));F.extend([(o,o+i+1,o+i) for i in range(1,len(pts)-1)])
    def bande(P,Q,c,dz):
        o=len(V);V.extend([(x,y,zf(x,y)+dz) for a in zip(P,Q) for x,y in a]);K.extend([(*c,0)]*(2*len(P)))
        for i in range(len(P)-1):F.extend([(o+2*i,o+2*i+1,o+2*i+2),(o+2*i+1,o+2*i+3,o+2*i+2)])
    m=12;ys=np.linspace(0,-h,m);bas=[-h+q.uniform(0,.55) for _ in range(9)]
    for a,b,c in((-.5,-.42,OR_C),(-.42,0,NUIT_C*1.15),(0,.42,NUIT_C*1.05),(.42,.5,OR_C)):bande([(a*l,max(y,bas[int(4+a*8)])) for y in ys],[(b*l,max(y,bas[int(4+b*8)])) for y in ys],c,0)
    cy_=-h*.40;an=np.linspace(0,2*np.pi,25);r=l*.36;C_=lambda u:[(u*np.cos(a),cy_+u*np.sin(a)) for a in an]
    poly([(0,cy_)]+C_(r*.42)[::-1],OR_C*1.1,.03);bande(C_(r*.66),C_(r*.54),OR_C*1.1,.03)
    for k in range(12):a=k*np.pi/6;w=.17;e=1.12 if k%2==0 else .94;poly([(r*.72*np.cos(a-w),cy_+r*.72*np.sin(a-w)),(r*e*np.cos(a),cy_+r*e*np.sin(a)),(r*.72*np.cos(a+w),cy_+r*.72*np.sin(a+w))][::-1],OR_C*1.1,.03)
    V=np.array(V);MA_['banniere_%d'%graine]=(V,np.tile((0,.35,.93),(len(V),1)),np.array(K),np.c_[np.array([-v[1]/h*.25 for v in V]),-np.ones(len(V))],np.array(F))
banniere_(1.9,6.2,1);banniere_(1.9,5.4,2)
