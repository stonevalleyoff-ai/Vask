# ======== le canon-bras de Soren. L'axe va vers +Y (l'avant dans le jeu), Z en haut. Chaque pièce mobile a son os.
M['blanc']=mat('blanc',(.56,.57,.55),rough=.40,wear=.75,wcol=(.20,.19,.18),wmetal=.6,dirt=.55,coat=.25);M['jaune']=mat('jaune',(.78,.40,.018),rough=.42,wear=.7,wcol=(.22,.19,.16),wmetal=.7,dirt=.6,coat=.2)
M['nuit']=mat('nuit',(.030,.034,.042),metal=.35,rough=.38,wear=.85,wcol=(.36,.35,.33),dirt=.35,coat=.25);M['fonte']=mat('fonte',(.12,.125,.135),metal=.85,rough=.38,wear=.7,wcol=(.55,.53,.50),dirt=.6)
M['cuivre']=mat('cuivre',(.62,.24,.08),metal=1,rough=.28,wear=.3,wcol=(.9,.6,.4),dirt=.45);M['gomme']=mat('gomme',(.055,.057,.062),rough=.85,dirt=.2,bump=.25,bscale=160);M['core']=mat('core',(1,.72,.22),emit=1.);M['holo']=mat('holo',(1,.80,.40),emit=1.)
Y_=(0,1,0)
def os_(n,i0):
    for o in ROOT[i0:]:
        if 'bone' not in o:o['bone']=n
def anneau(y,r,e,l,mt,n=40,bev=.004,b='corps'):
    """bague : rayon extérieur r, épaisseur e, longueur l"""
    i=len(ROOT);lathe([(r-e,0),(r-.003,0),(r,.003),(r,l-.003),(r-.003,l),(r-e,l),(r-e,0)],mt,(0,y,0),Y_,n,bev);os_(b,i)
P_=lambda a,r,y:(r*cos(a),y,r*sin(a))
# --- avant-bras : coque nuit, manchette souple, sillons
i0=len(ROOT)
lathe([(.0,-.078),(.090,-.078),(.112,-.070),(.122,-.050),(.124,-.020),(.120,-.012),(0,-.012)],'gomme',(0,0,0),Y_,36,.004)
for k in range(3):anneau(-.066+.017*k,.129-.002*abs(k-1),.012,.010,'gomme',36,.003)
lathe([(.10,-.014),(.134,-.014),(.143,-.004),(.146,.012),(.146,.046),(.1415,.050),(.1415,.056),(.146,.060),(.145,.110),(.1405,.114),(.1405,.120),(.144,.124),(.139,.168),(.10,.172)],'nuit',(0,0,0),Y_,40,.003)
# rail du dessus, avec son témoin d'énergie
box((0,.070,.143),(.074,.172,.026),'blanc',bev=.008,taper=.86);box((0,.060,.1565),(.036,.118,.007),'nuit',bev=.002);box((0,.060,.1590),(.024,.104,.006),'holo',bev=.002)
for y in(-.002,.143):bolt((.026,y,.155),(0,0,1),.0065,'cuivre');bolt((-.026,y,.155),(0,0,1),.0065,'cuivre')
# flancs : plaques vissées, encoche, et la durite
for s in(1,-1):
    box((s*.143,.050,-.030),(.020,.128,.054),'blanc',(0,s*12,0),.006)
    for y in(.000,.050,.100):bolt((s*.1545,y,-.032),(s,0,-.2),.0085,'cuivre')
    hose([(s*.070,.135,-.120),(s*.092,.090,-.142),(s*.088,.020,-.150),(s*.060,-.045,-.108)],.0115,'gomme')
    cyl((s*.066,.128,-.112),(s*.073,.150,-.120),.016,'cuivre',n=16);cyl((s*.058,-.050,-.104),(s*.064,-.030,-.114),.016,'fonte',n=16)
box((0,.052,-.143),(.060,.120,.020),'fonte',bev=.005)
for k in range(5):box((0,.010+.021*k,-.1545),(.044,.009,.008),'nuit',bev=.002)
# sorties d'air : grille brillante sous un volet articulé
for s in(1,-1):
    a=rad(48) if s>0 else rad(132);n_=V((cos(a),0,sin(a)));t_=V((-sin(a),0,cos(a)))
    c=n_*.1435+V((0,.082,0));box(tuple(c),(.050,.064,.006),'nuit',d=tuple(n_),bev=.002)
    for k in range(4):box(tuple(n_*.1462+V((0,.060+.0145*k,0))),(.040,.0065,.005),'core',d=tuple(n_),bev=.001)
os_('corps',i0)
for s,b in((1,'voletD'),(-1,'voletG')):
    i=len(ROOT);a=rad(48) if s>0 else rad(132);n_=V((cos(a),0,sin(a)));box(tuple(n_*.1525+V((0,.082,0))),(.056,.074,.007),'blanc',d=tuple(n_),bev=.0025);box(tuple(n_*.1570+V((0,.082,0))),(.030,.040,.004),'jaune',d=tuple(n_),bev=.0015);cyl(tuple(n_*.150+V((0,.122,0))+V((-sin(a),0,cos(a)))*.026),tuple(n_*.150+V((0,.122,0))-V((-sin(a),0,cos(a)))*.026),.0052,'fonte',n=12,bev=0);os_(b,i)
# --- bague jaune crantée
i=len(ROOT);anneau(.170,.1505,.030,.046,'jaune',40,.005)
for k in range(10):a=2*pi*k/10+.31;box(P_(a,.1490,.193),(.022,.026,.010),'nuit',d=(cos(a),0,sin(a)),bev=.003)
# --- chambre : le tube d'énergie nu, ses longerons
lathe([(.0,.205),(.118,.205),(.126,.212),(.118,.222),(.050,.226),(0,.226)],'fonte',(0,0,0),Y_,36,.003);lathe([(0,.222),(.040,.222),(.045,.232),(.045,.352),(.040,.362),(0,.362)],'core',(0,0,0),Y_,24,0)
for k in range(3):
    a=rad(30+120*k);
    for d_ in(-.13,.13):cyl(P_(a+d_,.104,.206),P_(a+d_,.098,.372),.0072,'fonte',n=12,bev=0)
    box(P_(a,.112,.290),(.026,.060,.014),'blanc',d=(cos(a),0,sin(a)),bev=.004);bolt(P_(a,.1185,.290),(cos(a),0,sin(a)),.0065,'cuivre')
lathe([(.052,.356),(.100,.356),(.108,.363),(.108,.376),(.100,.382),(.052,.382),(.052,.356)],'fonte',(0,0,0),Y_,36,.003);os_('corps',i)
# --- bobines de cuivre : elles tournent pendant la charge
for k in range(3):
    i=len(ROOT);y=.247+.037*k;r=.071-.003*k;t=.0125;lathe([(r+t*cos(q*pi/5),t*sin(q*pi/5)) for q in range(11)],'cuivre',(0,y,0),Y_,32,0)
    for q in range(6):a=2*pi*q/6+k*.35;box(P_(a,r+.004,y),(.013,.030,.030),'fonte',d=(cos(a),0,sin(a)),bev=.003)
    os_(f'bobine{k+1}',i)
# --- fût : il recule au tir
i=len(ROOT);lathe([(.054,.372),(.086,.372),(.094,.380),(.0955,.412),(.092,.416),(.092,.421),(.0945,.425),(.090,.466),(.083,.476),(.066,.480),(.060,.474),(.058,.440),(.054,.372)],'blanc',(0,0,0),Y_,40,.003)
lathe([(.040,.474),(.066,.474),(.070,.480),(.066,.489),(.052,.491),(.045,.484),(.040,.474)],'cuivre',(0,0,0),Y_,36,.002);lathe([(.0,.436),(.058,.436),(.058,.470),(.050,.476),(.044,.462),(.030,.452),(0,.450)],'nuit',(0,0,0),Y_,32,.002);lathe([(0,.4515),(.026,.4525),(.027,.458),(.018,.463),(0,.465)],'core',(0,0,0),Y_,20,0)
for k in range(6):a=rad(60*k);box(P_(a,.0935,.446),(.018,.030,.006),'nuit',d=(cos(a),0,sin(a)),bev=.002)
os_('fut',i)
# --- pinces : trois doigts à deux phalanges, bouts ronds garnis de gomme. Repos : à demi fermées devant le fût
JJ=[('corps',-1,(0,.0,0)),('fut',0,(0,.374,0)),('bobine1',0,(0,.247,0)),('bobine2',0,(0,.284,0)),('bobine3',0,(0,.321,0)),('voletD',0,tuple(V((cos(rad(48)),0,sin(rad(48))))*.150+V((0,.122,0)))),('voletG',0,tuple(V((cos(rad(132)),0,sin(rad(132))))*.150+V((0,.122,0))))]
for k in range(3):
    a=rad(90+120*k);n_=V((cos(a),0,sin(a)));t_=V((-sin(a),0,cos(a)));q=lambda r,y,t=0:tuple(n_*r+V((0,y,0))+t_*t)
    i=len(ROOT)
    for s in(1,-1):box(q(.104,.414,s*.0165),(.008,.040,.034),'nuit',d=tuple(n_),bev=.003)
    os_('fut',i);i=len(ROOT)
    # phalange du fond
    cyl(q(.112,.420,-.0235),q(.112,.420,.0235),.0125,'cuivre',n=18,bev=.001);loft([(q(.110,.414),.0115,.0130),(q(.124,.440),.0125,.0150),(q(.132,.474),.0120,.0145),(q(.130,.502),.0105,.0125)],'doigt','blanc',14,1,3.2);box(q(.1405,.462),(.012,.034,.006),'jaune',d=(n_.x,-.10,n_.z),bev=.002);cyl(q(.118,.446),q(.100,.424),.0045,'fonte',n=10,bev=0)
    os_(f'pinceA{k+1}',i);i=len(ROOT)
    # phalange du bout : recourbée vers l'axe, coussinet à l'intérieur
    cyl(q(.130,.504,-.0205),q(.130,.504,.0205),.0112,'cuivre',n=18,bev=.001);loft([(q(.130,.502),.0105,.0120),(q(.126,.528),.0120,.0125),(q(.112,.552),.0125,.0115),(q(.094,.568),.0120,.0095),(q(.082,.574),.0085,.0065)],'doigt','fonte',14,1,3.)
    loft([(q(.112,.522),.0100,.0050),(q(.104,.543),.0135,.0075),(q(.090,.557),.0140,.0080),(q(.076,.566),.0115,.0070),(q(.070,.569),.0060,.0040)],'coussinet','gomme',14,1,3.);
    for u in range(3):
        c=V(q(.1035,.538)).lerp(V(q(.080,.561)),u/2);cyl(tuple(c-t_*.0125-n_*.005),tuple(c+t_*.0125-n_*.005),.0026,'gomme',n=8,bev=0)
    os_(f'pinceB{k+1}',i);b=len(JJ);JJ+=[(f'pinceA{k+1}',1,q(.112,.420)),(f'pinceB{k+1}',b,q(.130,.504))]
