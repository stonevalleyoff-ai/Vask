"""Images accrochées dans la cabine : photo pliée, avis de recherche, emplacement de la carte vendue, factures."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
import numpy as np,random,sys
random.seed(2);np.random.seed(2);D='/home/claude/vask/modeles/bord/'
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';O='/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
F=lambda t,p=P:ImageFont.truetype(p,t)
def papier(w,h,c,b=9):
    a=np.ones((h,w,3))*np.array(c);n=np.random.normal(0,b,(h//8+1,w//8+1));n=np.array(Image.fromarray(n.astype('f4')).resize((w,h),3));a+=n[...,None]+np.random.normal(0,3,(h,w,1));y,x=np.mgrid[0:h,0:w];e=np.minimum(np.minimum(x,w-x)/w,np.minimum(y,h-y)/h);a*=(.80+.20*np.clip(e*9,0,1))[...,None];return Image.fromarray(np.clip(a,0,255).astype('u1'))
def centre(d,y,t,f,c,w):b=d.textbbox((0,0),t,font=f);d.text(((w-b[2]+b[0])/2-b[0],y),t,font=f,fill=c)
def ajuste(t,taille,w,p=P):
    while F(taille,p).getlength(t)>w:taille-=1
    return F(taille,p)
# photo : Soren, et quelqu'un que le pli cache
im=Image.open('/tmp/photo.png').convert('RGB');a=np.array(im).astype(float);fond=np.abs(a-np.array(a[5,5])).sum(2)<14
bg=Image.new('RGB',im.size,(92,60,38));d=ImageDraw.Draw(bg)
for k in range(70):x,y=random.randrange(720),random.randrange(560);r=random.randrange(6,30);c=random.choice([(255,190,110),(255,150,80),(150,210,200),(255,225,170)]);d.ellipse((x-r,y-r,x+r,y+r),fill=tuple(int(q*random.uniform(.35,.85)) for q in c))
for k in range(9):x=random.randrange(720);d.rectangle((x,random.randrange(200,420),x+random.randrange(30,90),900),fill=(60,38,26))
bg=np.array(bg.filter(ImageFilter.GaussianBlur(11))).astype(float);m=np.array(Image.fromarray((fond*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.2)))[...,None]/255;im=Image.fromarray((a*(1-m)+bg*m).astype('u1')).crop((112,150,470,650)).resize((430,600))
g_=ImageOps.colorize(ImageOps.grayscale(im),(38,22,14),(255,232,196));im=Image.blend(im,g_,.45);ph=papier(512,670,(236,226,204));ph.paste(im,(30,30));d=ImageDraw.Draw(ph)
d.rectangle((460,0,512,670),fill=(226,216,196));b=np.array(ph).astype(float);y,x=np.mgrid[0:670,0:512];b*=(1-.45*np.exp(-((x-456)/7.)**2)-.25*np.clip((x-462)/50.,0,1)*(x>462))[...,None];b*=(1-.22*np.exp(-((y-338)/3.)**2))[...,None];ph=Image.fromarray(np.clip(b,0,255).astype('u1'));d=ImageDraw.Draw(ph);d.ellipse((238,8,262,32),fill=(60,55,50));d.text((40,628),"Péninsule, dernier convoi",font=F(22,O),fill=(70,50,40));ph.save(D+'photo.jpg',quality=90)
# avis
main=Image.open('/home/claude/blender/hand.png').convert('L')
def avis(nom,titre,prix,img,c,bas,ech=1.0,barre=None):
    w,h=512,690;p=papier(w,h,c);d=ImageDraw.Draw(p);d.rectangle((18,18,w-18,h-18),outline=(60,40,30),width=5);centre(d,34,titre,ajuste(titre,58,430),(60,36,26),w)
    d.rectangle((48,120,w-48,470),fill=(70,52,42));i=img.convert('RGBA');bb=i.getbbox();i=i.crop(bb);k=min(400/i.width,340/i.height)*ech;i=i.resize((int(i.width*k),int(i.height*k)));z=Image.new('RGBA',(416,350));z.paste(i,((416-i.width)//2,(350-i.height)//2 if ech<=1 else 10),i);gr=ImageOps.colorize(ImageOps.grayscale(z.convert('RGB')),(45,28,20),(250,226,184));p.paste(gr,(48,120),z.split()[3])
    centre(d,484,prix,ajuste(prix,74,420),(170,40,20),w);centre(d,590,bas,ajuste(bas,30,420,O),(60,40,30),w)
    if barre:s=Image.new('RGBA',(460,130));q=ImageDraw.Draw(s);q.rounded_rectangle((5,5,455,125),14,outline=(180,30,20,230),width=9);centre(q,14,barre,F(72),(180,30,20,230),460);s=s.rotate(17,expand=True);p.paste(s,(18,250),s)
    p.save(D+nom+'.jpg',quality=88)
R=lambda n:Image.open(f'/tmp/r_{n}.png')
avis('avis1','RECHERCHÉ','12 000',R('raider'),(214,186,140),'Éclaireur de la Main Noire',1);avis('avis2','RECHERCHÉ','4 500',R('chef'),(205,174,130),'Récupère tout. Rend peu.',1);avis('avis3','PERDU','30',R('guetteur'),(222,200,160),'Répond au nom de Biscuit',1,'PAYÉ')
# le même avis, à l'écran
e=Image.new('RGB',(512,330),(6,24,29));d=ImageDraw.Draw(e);d.rectangle((0,0,512,46),fill=(13,48,56));d.text((20,6),"PRIME DU JOUR",font=F(24),fill=(143,233,255));i=R('raider');i=i.crop(i.getbbox());k=min(300/i.width,190/i.height);i=i.resize((int(i.width*k),int(i.height*k)));t=ImageOps.colorize(ImageOps.grayscale(i.convert('RGB')),(6,30,36),(244,226,106));e.paste(t,(14,80),i.split()[3])
lg=main.resize((110,110));e.paste(Image.new('RGB',(110,110),(255,122,89)),(366,66),lg);d.text((330,186),"12 000",font=F(44),fill=(255,122,89));d.text((332,240),"Main Noire",font=F(20),fill=(253,248,220));d.text((20,292),"Signalé dans ce secteur",font=F(20,O),fill=(143,233,255));e.save(D+'avis_ecran.jpg',quality=92)
# l'emplacement de la carte vendue : un mur moins sale, quatre clous, un coin déchiré
w,h=860,600;a=np.array(papier(w,h,(176,168,146),7)).astype(float);y,x=np.mgrid[0:h,0:w];dedans=(x>46)&(x<w-46)&(y>46)&(y<h-46);a*=np.where(dedans,1.12,.80)[...,None];c=Image.fromarray(np.clip(a,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(1.4));d=ImageDraw.Draw(c)
for q in((62,62),(w-62,62),(62,h-62),(w-62,h-62)):d.ellipse((q[0]-8,q[1]-8,q[0]+8,q[1]+8),fill=(60,55,52));d.ellipse((q[0]-5,q[1]-6,q[0]+2,q[1]+1),fill=(190,185,175))
co=papier(250,210,(222,196,146),6);q=ImageDraw.Draw(co)
for k in range(8):q.arc((-150-k*22,-120-k*20,130+k*22,110+k*20),0,90,fill=(120,70,40),width=2)
q.text((22,150),"OU",font=F(40),fill=(110,40,24));ms=Image.new('L',(250,210),0);pts=[(0,0),(238,0)]+[(238-k*20+random.randrange(-9,9),k*17+random.randrange(-8,8)) for k in range(1,12)]+[(0,205)];ImageDraw.Draw(ms).polygon(pts,fill=255);ms=ms.transpose(0);co=papier(250,210,(222,196,146),6)
q=ImageDraw.Draw(co)
for k in range(8):q.arc((60-k*24,60-k*22,420+k*24,380+k*22),180,270,fill=(120,70,40),width=3)
q.text((150,10),"OU",font=F(44),fill=(110,40,24));c.paste(co,(w-46-250,48),ms);d=ImageDraw.Draw(c);d.ellipse((w-70,54,w-54,70),fill=(60,55,52));c.save(D+'carte.jpg',quality=90)
# factures
for k,(t,s) in enumerate((("DERNIER AVIS","8 200"),("DERNIER AVIS (BIS)","19 400"),("ULTIME DERNIER AVIS","13 600"))):
    w,h=256,352;p=papier(w,h,(238,228,202),5);d=ImageDraw.Draw(p);d.text((18,14),("Port de la Péninsule","Carburants Oldo","Assurances du Large")[k],font=F(18),fill=(50,60,66))
    for i in range(8):d.rectangle((18,92+i*17,18+random.randrange(90,190),96+i*17),fill=(150,140,120))
    d.line((18,250,w-18,250),fill=(90,80,70),width=2);d.text((120,256),s,font=F(34),fill=(150,30,20));q=Image.new('RGBA',(240,60));z=ImageDraw.Draw(q);z.rounded_rectangle((3,3,237,57),8,outline=(200,40,24,220),width=4);centre(z,12,t,ajuste(t,28,210),(200,40,24,220),240);q=q.rotate(14,expand=True);p.paste(q,(6,120),q);p.save(D+f'facture{k+1}.jpg',quality=88)
