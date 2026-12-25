# ---------------- main gauche et tasse. Repère du modèle : l'œil en (0,0,0), regard vers -Y (Blender), donc +z dans Godot
GR='main'
i0=len(ROOT);gu=V((.0,.06,1)).normalized();G_=V((-.10,-.42,-.22));el={1:V((-.42,.02,-.46))};wr={1:V((-.165,-.335,-.275))}
g_=V((.35,-1,0));g_=(g_-gu*g_.dot(gu)).normalized();grip(1,G_,g_,gu,-1,'leather',k=1.0)
a,b_=wr[1],el[1];loft([(a,.040,.040),(a.lerp(b_,.15),.047,.048),(a.lerp(b_,.5),.058,.060),(b_,.066,.068)],'bras','suit');lathe([(.050,0),(.062,.004),(.062,.028),(.050,.032)],'graph',a.lerp(b_,.10),b_-a,n=24,bev=.003)
d_=(b_-a).normalized();up_=V((0,0,1));up_=(up_-d_*up_.dot(d_)).normalized();sd_=d_.cross(up_);v=[];fa=[]
for z,r,w in((.09,.062,.7),(.14,.074,1.15),(.30,.080,1.15),(.36,.074,.8)):
    for j in range(9):an=(j/8-.5)*2*w;v.append(a+d_*z+(up_*cos(an)+sd_*sin(an))*r)
for i in range(3):
    for j in range(8):q=i*9+j;fa.append((q,q+1,q+10,q+9))
add(mesh(v,fa),'plaque','hull',solid=.010,bev=.003);tag(i0)
GR='tasse';i0=len(ROOT)
lathe([(0,-.058),(.040,-.058),(.043,-.052),(.043,.056),(.0445,.060),(.040,.060),(.0385,.054),(.0385,-.045),(0,-.047)],'rouge' if 0 else 'hull',G_+gu*.012,gu,n=28,bev=.001);lathe([(.0432,-.02),(.0440,-.018),(.0440,.012),(.0432,.014)],'or',G_+gu*.012,gu,n=28,bev=0)
loft([(p,.0055,.0055) for p in spline([G_+gu*.045+g_*.042,G_+gu*.045+g_*.075,G_+gu*.012+g_*.082,G_-gu*.022+g_*.070,G_-gu*.025+g_*.042],5)],'anse','hull',n=8,sub=0);tag(i0)
GR='cafe';i0=len(ROOT);lathe([(0,.0),(.0385,0),(0,.001)],'cafe_',G_+gu*.050,gu,n=24,bev=0);tag(i0)
GR='boite';l([(0,0),(.050,0),(.052,.003),(.052,.007),(.049,.010),(.049,.112),(.052,.115),(.052,.121),(.049,.124),(.047,.119),(0,.118)],'steel',(1,0,0),n=20,bev=0);l([(.0495,.018),(.0502,.019),(.0502,.103),(.0495,.104)],'rouge',(1,0,0),n=20,bev=0);l([(.0504,.045),(.0508,.046),(.0508,.075),(.0504,.076)],'drap',(1,0,0),n=20,bev=0)
GR='ecrou';l([(.016,-.006),(.030,-.006),(.030,.006),(.016,.006)],'or',(2,0,0),(0,0,1),n=6,bev=.002)
sc.world=sc.world or bpy.data.worlds.new('w');GLOB=True
o=G_;C0=(o.x,o.z,-o.y)
lampe((0,0,0),2.6,(1,1,1),typ='SUN',vers=(.4,-1,.2))
