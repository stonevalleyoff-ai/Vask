"""Peint les six fresques du temple oumé, à plat, en quelques couleurs : le peuple le plus brillant de l'univers, par lui-même.
Usage : python3 outils/fresques.py   (écrit modeles/fresques/fresque_1..6.jpg)"""
import cairocffi as ca,numpy as np,math,os,cv2
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..');L,H=1200,888
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in(0,2,4))
CR,CR2,NU,NU2,OR,OR2,TE,TU,PO,RO=[hx(c) for c in('dcc59a','c9ae80','1d3558','2c4c74','d79a35','f0c060','a4523a','4fb7a6','8c6a58','c97b52')]
pi=math.pi
class P:
    def __init__(s,fond,graine):s.S=ca.ImageSurface(ca.FORMAT_RGB24,L,H);s.c=ca.Context(s.S);s.r=np.random.default_rng(graine);s.plein(fond)
    def plein(s,c):s.c.set_source_rgb(*c);s.c.paint()
    def poly(s,p,c,courbe=0):
        k=s.c;n=len(p)
        if not courbe:
            k.move_to(*p[0]);[k.line_to(*q) for q in p[1:]]
        else:
            k.move_to(*[(a+b)/2 for a,b in zip(p[-1],p[0])])
            for i in range(n):
                a,b=p[i],p[(i+1)%n];m=[(u+v)/2 for u,v in zip(a,b)];x,y=k.get_current_point();k.curve_to(x+(a[0]-x)*2/3,y+(a[1]-y)*2/3,m[0]+(a[0]-m[0])*2/3,m[1]+(a[1]-m[1])*2/3,*m)
        k.close_path();k.set_source_rgb(*c);k.fill()
    def rond(s,x,y,r,c,ry=None,rot=0,e=None):
        k=s.c;k.save();k.translate(x,y);k.rotate(rot);k.scale(1,(ry or r)/r);k.arc(0,0,r,0,2*pi);k.restore();k.set_source_rgb(*c)
        if e:k.set_line_width(e);k.stroke()
        else:k.fill()
    def trait(s,p,c,e,rondb=True):
        k=s.c;k.set_line_cap(ca.LINE_CAP_ROUND if rondb else ca.LINE_CAP_BUTT);k.set_line_join(ca.LINE_JOIN_ROUND);k.set_line_width(e);k.move_to(*p[0]);[k.line_to(*q) for q in p[1:]];k.set_source_rgb(*c);k.stroke()
    def rayons(s,x,y,r0,r1,n,c,l=.5,a0=0,dec=0):
        for i in range(n):
            a=a0+2*pi*i/n;w=pi/n*l;R=r1 if not dec or i%2 else r1-dec;s.poly([(x+r0*math.cos(a-w),y+r0*math.sin(a-w)),(x+R*math.cos(a),y+R*math.sin(a)),(x+r0*math.cos(a+w),y+r0*math.sin(a+w))],c)
    def oume(s,x,y,h,robe=NU,g=1,bras='fier',disque=True):
        """x : milieu, y : pieds, h : taille ; g : 1 regarde à droite"""
        u=h/100
        if disque:s.rond(x-4*g*u,y-80*u,25*u,OR,e=6*u);s.rayons(x-4*g*u,y-80*u,28*u,40*u,11,OR,.55,pi+.05,6*u)
        def b(p,c=robe,e=11):s.trait([(x+a*g*u,y-q*u) for a,q in p],c,e*u);s.rond(x+p[-1][0]*g*u,y-p[-1][1]*u,6*u,PO)
        if bras in('fier','doigt','laisse'):b([(-10,58),(-22,46),(-14,34)])
        if bras=='leve':b([(-10,58),(-24,72),(-20,96)])
        s.poly([(x-13*u,y-64*u),(x+13*u,y-64*u),(x+18*u,y-36*u),(x+29*u,y),(x-29*u,y),(x-18*u,y-36*u)],robe);s.poly([(x-28*u,y-7*u),(x+28*u,y-7*u),(x+29*u,y),(x-29*u,y)],OR);s.poly([(x-15*u,y-46*u),(x+15*u,y-46*u),(x+16*u,y-41*u),(x-16*u,y-41*u)],OR)
        for d in(-9,0,9):s.trait([(x+d*.7*u,y-38*u),(x+d*1.6*u,y-10*u)],tuple(q*1.25 for q in robe) if robe!=CR else CR2,1.6*u)
        s.poly([(x-22*u,y-70*u),(x+22*u,y-70*u),(x+12*u,y-58*u),(x-12*u,y-58*u)],OR)
        s.poly([(x-10*g*u,y-88*u),(x-34*g*u,y-80*u),(x-9*g*u,y-78*u)],PO,0);s.rond(x,y-84*u,15*u,PO,16*u);s.rond(x+11*g*u,y-81*u,11*u,CR,6.5*u,.12*g);s.rond(x+21*g*u,y-82*u,2.6*u,NU);s.poly([(x-1*g*u,y-91*u),(x+13*g*u,y-89*u),(x+10*g*u,y-85*u),(x+1*g*u,y-86*u)],CR);s.rond(x+6.5*g*u,y-87.4*u,2.2*u,TU);s.trait([(x-2*g*u,y-92*u),(x+13*g*u,y-90.4*u)],tuple(q*.6 for q in PO),2.4*u)
        if bras=='fier':b([(10,58),(24,48),(14,36)])
        if bras in('leve','doigt'):b([(10,58),(26,72),(31,98)]);s.trait([(x+31*g*u,y-100*u),(x+32*g*u,y-110*u)],PO,3.4*u)
        if bras=='laisse':b([(10,58),(28,56),(40,62)])
    def frise(s,c0,c1,bas=True):
        for y in((0,H-46) if bas else (0,)):
            s.poly([(0,y),(L,y),(L,y+46),(0,y+46)],c0)
            for i in range(31):
                x=i*40;s.rond(x+20,y+23,13,c1,e=5);s.rond(x+20,y+23,4,c1)
            s.trait([(0,y+(44 if y==0 else 2)),(L,y+(44 if y==0 else 2))],c1,4)
    def signes(s,x,y,n,c,e=26):
        """une ligne d'écriture oumée : arcs, points et barres"""
        r=s.r
        for i in range(n):
            u=x+i*e*1.35;k=r.integers(0,5);s.c.set_line_width(e*.16);s.c.set_source_rgb(*c)
            if k<3:s.c.new_sub_path();s.c.arc(u,y,e*.36,r.uniform(0,3),r.uniform(3.6,6));s.c.stroke()
            if k in(1,3):s.rond(u,y,e*.12,c)
            if k in(2,4):s.trait([(u,y-e*.42),(u,y+e*.42)],c,e*.15)
            if k==3:s.trait([(u-e*.4,y+e*.42),(u+e*.4,y+e*.42)],c,e*.15)
    def finir(s,n,manque=()):
        """le temps : de grands éclats d'enduit tombés, aux bords nets, et une lézarde ou deux"""
        r=s.r;pl=tuple(q*.80 for q in CR2)
        for x,y,q in [(r.uniform(0,L),r.choice([r.uniform(0,140),r.uniform(H-140,H)]),r.uniform(26,64)) for _ in range(5)]+list(manque):
            k=9;p=[(x+q*r.uniform(.6,1.25)*math.cos(2*pi*i/k),y+q*r.uniform(.6,1.25)*math.sin(2*pi*i/k)) for i in range(k)];s.poly([(a+3,b+5) for a,b in p],tuple(v*.62 for v in CR2));s.poly(p,pl)
        for _ in range(2):
            x,y=r.uniform(100,L-100),0.;pts=[(x,y)]
            while y<H*r.uniform(.4,.8):x+=r.uniform(-46,46);y+=r.uniform(40,90);pts.append((x,y))
            for i in range(len(pts)-1):s.trait(pts[i:i+2],tuple(v*.45 for v in CR2),max(1.5,6*(1-i/len(pts))))
        a=np.frombuffer(s.S.get_data(),np.uint8).reshape(H,s.S.get_stride()//4,4)[:,:L,:3].copy()
        # de grandes touches de pinceau : deux tons par couleur, sans grain
        b=cv2.GaussianBlur(cv2.resize(r.random((9,12)).astype('f4'),(L,H),interpolation=cv2.INTER_CUBIC),(0,0),6);m=cv2.GaussianBlur((b>.52).astype('f4'),(0,0),1.6)[...,None];a=np.clip(a*(.94+.10*m),0,255).astype(np.uint8);cv2.imwrite(f'modeles/fresques/fresque_{n}.jpg',cv2.resize(a,(1000,740),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,90])
# 1. le commencement
p=P(NU,1)
for r,c in((470,NU2),(330,tuple((a+b)/2 for a,b in zip(NU2,TU))),(200,OR)):p.rond(600,450,r,c)
p.rayons(600,450,196,300,28,OR2,.6,0,46)
for r,a,q,c in((400,.5,34,TE),(400,2.5,26,TU),(400,4.1,40,CR),(520,.05,30,RO),(520,3.35,36,OR),(265,5.5,20,CR),(520,5.6,22,TU)):
    p.rond(600,450,r,CR2,e=3);x,y=600+r*math.cos(a),450+r*math.sin(a);p.rond(x,y,q,c)
    # chaque monde a un petit visage ravi, tourné vers le centre
    d=math.atan2(450-y,600-x);p.rond(x+q*.4*math.cos(d-.5),y+q*.4*math.sin(d-.5),q*.11,NU);p.rond(x+q*.4*math.cos(d+.5),y+q*.4*math.sin(d+.5),q*.11,NU);p.c.set_line_width(q*.12);p.c.arc(x+q*.42*math.cos(d),y+q*.42*math.sin(d)+q*.12,q*.3,.3,pi-.3);p.c.set_source_rgb(*NU);p.c.stroke()
p.oume(600,640,330,TE,1,'leve');p.frise(NU,OR);p.finir(1)
# 2. l'invention de l'eau
p=P(CR,2);p.poly([(0,0),(L,0),(L,300),(0,300)],NU2)
for x,y,q in((170,210,90),(330,170,120),(520,220,100),(760,170,130),(960,210,100),(1100,190,90)):p.rond(x,y,q,NU,q*.62)
for i in range(44):
    x=60+i*25.5;y=300+(i*97)%230;p.poly([(x,y),(x+11,y+34),(x,y+46),(x-11,y+34)],TU,1)
p.poly([(0,690),(200,660),(420,700),(640,665),(860,700),(1060,668),(L,690),(L,H),(0,H)],TU,0);p.poly([(0,740),(260,716),(520,748),(800,718),(L,744),(L,H),(0,H)],NU2)
for x in(860,980,1100):p.poly([(x-52,690),(x-52,470),(x+52,470),(x+52,690)],CR2);p.rond(x,575,34,CR);p.poly([(x-34,575),(x+34,575),(x+34,692),(x-34,692)],CR)
p.poly([(790,440),(L,440),(L,482),(790,482)],OR);p.poly([(806,440),(L,440),(L,452),(806,452)],TU);p.oume(400,700,360,TE,1,'doigt')
for x,h,g in((140,150,1),(225,130,1),(690,140,-1)):p.oume(x,706,h,NU,g,'leve',False)
p.signes(300,802,17,OR2);p.frise(NU,OR);p.finir(2)
# 3. les bêtes
p=P(RO,3);p.rond(930,210,130,OR2);p.rayons(930,210,140,200,22,OR,.6,0,24);p.poly([(0,600),(300,540),(600,590),(900,530),(L,580),(L,H),(0,H)],CR2,0);p.poly([(0,700),(340,660),(700,700),(L,650),(L,H),(0,H)],CR)
def bete(x,y,e,c,g=1):
    f=lambda l:[(x+a*g*e,y-b*e) for a,b in l]
    p.poly(f([(-150,40),(-130,110),(-40,150),(60,130),(110,80),(150,40),(175,8),(150,-4),(110,18),(60,30),(-60,30)]),c,1);p.rond(x+118*g*e,y-52*e,6*e,OR2)
    for a in(-110,-64,20,58):p.poly(f([(a-13,46),(a+13,46),(a+10,-8),(a-14,-8)]),tuple(v*.82 for v in c))
    for i in range(7):p.poly(f([(-112+i*26,118+18*math.sin(i*.55)),(-98+i*26,160+22*math.sin(i*.55)),(-86+i*26,122+18*math.sin(i*.55))]),OR)
bete(250,700,1.15,NU,1);bete(400,790,.9,TE,1);bete(1010,760,1.05,NU2,-1)
p.poly([(560,730),(790,730),(770,560),(580,560)],OR);p.poly([(560,730),(790,730),(786,700),(564,700)],TE);p.oume(675,600,330,TU,1,'fier')
p.trait([(780,742),(830,730),(812,748)],PO,16);p.poly([(790,700),(880,716),(850,782),(780,770)],tuple(v*.80 for v in CR2),0)
p.frise(TE,OR2);p.finir(3)
# 4. le temps
p=P(NU2,4);p.rond(790,420,300,NU);p.rond(790,420,286,OR,e=14)
for i in range(24):a=i*pi/12;p.trait([(790+(232 if i%6 else 200)*math.cos(a),420+(232 if i%6 else 200)*math.sin(a)),(790+268*math.cos(a),420+268*math.sin(a))],OR2,10 if i%6==0 else 5)
sp=[(790+(26+a*15.5)*math.cos(a),420+(26+a*15.5)*math.sin(a)) for a in np.linspace(0,11.4,150)];p.trait(sp,TU,20);p.trait(sp,CR,5)
p.trait([sp[-1],(560,640),(460,560),(420,520)],OR,11);p.oume(300,770,420,TE,1,'laisse')
for x,y,c,k in((610,140,TU,0),(990,140,RO,1),(1060,680,hx('b9a2e8'),2),(700,744,hx('9fce7a'),3)):
    p.rond(x,y,62,CR);p.rond(x,y,62,OR,e=8)
    if k==0:p.trait([(x-24,y),(x+24,y)],c,14);p.rond(x,y,38,c,e=8)
    elif k==1:p.trait([(x,y-34),(x,y+26)],c,12);p.c.set_line_width(12);p.c.new_sub_path();p.c.arc(x,y+4,28,.2,pi-.2);p.c.set_source_rgb(*c);p.c.stroke()
    elif k==2:p.rond(x,y,34,c,20,e=10);p.rond(x,y,12,c)
    else:p.rond(x-15,y,24,c,e=9);p.rond(x+15,y,24,c,e=9)
p.frise(NU,OR);p.finir(4)
# 5. l'étoile
p=P(TE,5);p.rond(620,250,330,RO);p.rond(620,250,270,OR);p.rayons(620,250,262,400,36,OR2,.55,.05,60);p.rond(620,250,224,OR2);p.poly([(0,600),(L,600),(L,H),(0,H)],NU2);p.poly([(0,596),(L,596),(L,616),(0,616)],OR)
for i in range(13):x=30+i*96;p.trait([(x,130+40*abs(math.sin(i))),(x+48,190+40*abs(math.sin(i+.5))),(x+96,130+40*abs(math.sin(i+1)))],CR,4);[p.poly([(x+16+q*30,150+40*abs(math.sin(i+q*.3))),(x+40+q*30,156+40*abs(math.sin(i+q*.3))),(x+28+q*30,192+40*abs(math.sin(i+q*.3)))],(TU,NU,CR)[(i+q)%3]) for q in(0,1)]
p.poly([(140,790),(1010,790),(980,690),(170,690)],CR);p.poly([(140,790),(1010,790),(1004,764),(146,764)],OR)
for x,h,c,g,b in((210,270,NU,1,'leve'),(340,250,TU,-1,'fier'),(470,290,TE,1,'leve'),(610,260,NU,-1,'leve'),(740,280,TU,1,'fier'),(880,255,TE,-1,'leve')):p.oume(x,694,h,c,g,b)
for x in range(200,980,62):p.poly([(x-14,690),(x+14,690),(x+8,662),(x-8,662)],(OR,NU,TU)[x//62%3]);p.rond(x,656,12,(RO,TE,OR2)[x//62%3])
p.oume(1112,800,92,CR,-1,'doigt',False);p.frise(NU,OR);p.finir(5)
# 6. le grand départ, inachevé
p=P(CR,6);p.poly([(0,0),(780,0),(700,300),(760,520),(690,H),(0,H)],NU2);p.rond(380,300,205,OR);p.rayons(380,300,210,290,30,OR2,.55,0,34);p.poly([(230,680),(230,330),(300,220),(380,184),(460,220),(530,330),(530,680)],CR);p.poly([(262,680),(262,345),(318,252),(380,224),(442,252),(498,345),(498,680)],hx('0d1b30'))
for i in range(8):w=236-i*24;y=680-i*36;p.poly([(380-w/2,y),(380+w/2,y),(380+w/2-10,y-20),(380-w/2+10,y-20)],tuple((a*(8-i)+b*i)/8 for a,b in zip(TU,NU)))
for i,(x,y,h) in enumerate(((380,620,110),(330,664,140),(440,664,140))):p.oume(x,y,h,(TE,NU,TU)[i],1 if i%2 else -1,'fier',False)
q=0
for r_,(y,h,n) in enumerate(((760,190,7),(838,220,6))):
    for i in range(n):q+=1;p.oume(70+i*(100+12*r_)+30*r_,y,h,(TE,NU,TU,OR,RO)[q%5] if (q%5)!=3 else CR2,1 if i<3 else -1,'leve' if q%3==0 else 'fier',q%2==0)
p.signes(150,96,13,OR2,30)
# le trait de préparation, là où le peintre s'est arrêté
for x,h in((840,230),(960,220),(1080,235)):
    u=h/100;y=800
    for l in([(x-13*u,y-64*u),(x+13*u,y-64*u),(x+29*u,y),(x-29*u,y),(x-13*u,y-64*u)],):p.trait(l,tuple(v*.62 for v in CR2),4)
    p.rond(x,y-84*u,15*u,tuple(v*.62 for v in CR2),e=4);p.rond(x-4*u,y-80*u,26*u,tuple(v*.62 for v in CR2),e=4)
p.trait([(700,560),(L,560)],tuple(v*.7 for v in CR2),3);p.trait([(900,0),(900,500)],tuple(v*.7 for v in CR2),3);p.frise(NU,OR,False);p.poly([(720,0),(L,0),(L,52),(730,52)],CR);p.finir(6)
