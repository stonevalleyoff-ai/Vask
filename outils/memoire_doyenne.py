# la Doyenne : le visage de la plus vieille des Oumé, en pierre pâle, cassé en sept. Repère du visage : x à droite, y en haut, il regarde vers -z.
from shapely import voronoi_polygons,MultiPoint,constrained_delaunay_triangles
def largeur(y):return 2.35*max(0.,1-(abs(y-.4)/2.75)**2.5)**(1/2.5) if y>.4 else 2.35-1.42*((.4-y)/3.5)**1.15
ys=np.concatenate([np.linspace(-3.0,.4,14),np.linspace(.6,3.14,16)]);VIS=Polygon([(largeur(y),y) for y in ys]+[(-largeur(y),y) for y in ys[::-1]]).buffer(.12).buffer(-.12)
ga=lambda x,y,cx,cy,sx,sy:np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
def relief(x,y):
    """à quel point la pierre avance, en ce point du visage"""
    w=np.array([largeur(v) for v in np.atleast_1d(y)])+.25;r=np.clip(np.atleast_1d(x)/w,-1,1);z=1.25*np.sqrt(np.maximum(1-r*r,0))*(1-.10*np.clip(-np.atleast_1d(y)-1.5,0,2));ax=np.abs(np.atleast_1d(x));y=np.atleast_1d(y)
    return z+1.05*ga(ax,y,0,-1.05,.62,.95)+.55*ga(ax,y,0,-1.75,.80,.55)+.30*ga(ax,y,1.0,.92,.75,.26)-.42*ga(ax,y,1.02,.22,.62,.40)+.20*ga(ax,y,1.35,-.75,.45,.5)+.20*ga(ax,y,0,1.9,.6,.5)-.30*ga(ax,y,0,-2.28,.42,.09)
oeil=lambda s:Polygon([(s*(1.02+.60*math.cos(t)),.22+(.10 if math.sin(t)>0 else .30)*math.sin(t)) for t in np.linspace(0,2*PI,20,False)]);pau=lambda s:Polygon([(s*(1.02+.72*math.cos(t)),.24+(.52 if math.sin(t)>0 else .07)*math.sin(t)) for t in np.linspace(0,2*PI,22,False)])
FRONT=Point(0,1.95).buffer(.46,quad_segs=8);YEUX=unary_union([oeil(1),oeil(-1)]);PAUP=unary_union([pau(1),pau(-1)]).difference(YEUX)
ORS=unary_union([Point(0,1.95).buffer(.60).difference(Point(0,1.95).buffer(.50)),box(-.05,-.5,.05,1.35),LineString([(-2.1,1.25),(-1.0,1.48),(-.55,1.75)]).buffer(.05),LineString([(2.1,1.25),(1.0,1.48),(.55,1.75)]).buffer(.05)]+[LineString([(s*.9,-.55-.28*k),(s*1.75,-.25-.30*k)]).buffer(.045) for s in(-1,1) for k in range(3)]+[LineString([(-.38,-2.30),(0,-2.36),(.38,-2.30)]).buffer(.045)]+[box(-.04,2.55,.04,3.2)]+[Point(s*.34,2.72).buffer(.07) for s in(-1,1)]).intersection(VIS)
GERMES=[(0.05,2.05),(-1.55,1.55),(1.50,1.35),(-1.25,-.25),(1.30,-.35),(.05,-.75),(-.10,-2.25)];VO_=voronoi_polygons(MultiPoint(GERMES),extend_to=box(-6,-6,6,6));ECL=[next(p for p in VO_.geoms if p.contains(Point(*q))) for q in GERMES];PLACES_D=[]
def cellule(m,poly,col,k,c0,pas=.20):
    """un morceau du visage, posé sur le relief, par petits carreaux"""
    if poly.is_empty:return
    x0,y0,x1,y1=poly.bounds
    for i in range(int(math.floor(x0/pas)),int(math.ceil(x1/pas))):
        for j in range(int(math.floor(y0/pas)),int(math.ceil(y1/pas))):
            q=poly.intersection(box(i*pas,j*pas,(i+1)*pas,(j+1)*pas))
            for p in getattr(q,'geoms',[q]):
                if p.geom_type!='Polygon' or p.area<1e-5:continue
                for t in constrained_delaunay_triangles(p).geoms:
                    a=np.array(t.exterior.coords)[:3];z=relief(a[:,0],a[:,1]);e=.02;nx=-(relief(a[:,0]+e,a[:,1])-z)/e;ny=-(relief(a[:,0],a[:,1]+e)-z)/e;N=np.c_[-nx*-1,ny,-np.ones(3)];P=np.c_[a[:,0],a[:,1],-z-(.03 if k==NU else .0)+(.06 if k==LUEUR else 0)]-c0
                    c=FO.ton(col,1.+.05*math.sin(i*12.9+j*78.2)) if k==PIERRE or k==MAT and col!='#22384e' else col;m.add(P,N,c,k,[(0,1,2)],None,None,False)
for i,e in enumerate(ECL):
    p=e.intersection(VIS).buffer(-.035,join_style=2);p=max(getattr(p,'geoms',[p]),key=lambda q:q.area);c=np.array(p.centroid.coords[0]);zc=float(relief(c[0],c[1])[0]);c0=V(c[0],c[1],-zc*.55);PLACES_D.append(c0);m=T(f'piece_eclat{i}')
    trous_=unary_union([ORS,YEUX,PAUP]+([FRONT] if i==0 else []));cellule(m,p.difference(trous_),'#cbc6b8',MAT,c0);cellule(m,p.intersection(ORS),OR,NU,c0);cellule(m,p.intersection(PAUP),'#a9a79c',MAT,c0);cellule(m,p.intersection(YEUX),'#7ff0e0',LUEUR,c0);i==0 and cellule(m,p.intersection(FRONT.buffer(.01)),'#1c2c40',MAT,c0)
    q=np.array(p.exterior.coords)[:-1];q=q if p.exterior.is_ccw else q[::-1];z=-relief(q[:,0],q[:,1]);zb=-zc*.55+.55                                                        # la tranche, et le dos, brut, avec une veine d'or
    for a in range(len(q)):b=(a+1)%len(q);d=q[b]-q[a];n=V(d[1],-d[0],0);VB.quad(m,V(*q[a],z[a])-c0,V(*q[b],z[b])-c0,V(*(c+(q[b]-c)*.86),zb)-c0,V(*(c+(q[a]-c)*.86),zb)-c0,n+V(0,0,.2),'#8d8a86',MAT)
    for t in constrained_delaunay_triangles(Polygon(c+(q-c)*.86)).geoms:a=np.array(t.exterior.coords)[:3];m.add(np.c_[a,np.full(3,zb)]-c0,Z1,'#77757a',MAT,[(0,1,2)],None,None,False)
    FO.disque(m,(V(c[0],c[1],zb)-c0,X1,UP,Z1),0,0,.34,'#ffcf7a',LUEUR,14,.04);FO.anneau(m,(V(c[0],c[1],zb)-c0,X1,UP,Z1),0,0,.34,.46,.08,OR,NU,16)
m=T('piece_coeur');FO.tour(m,(p0_:=V(0,0,0),-X1,UP,-Z1),0,0,[(.44,-.12),(.44,.04),(.36,.16),(.20,.26),(0,.30)],'#ffdf9a',LUEUR,16)
for s in(-1,1):                                                                                          # deux paupières d'or sur le front
    m=T('piece_volet'+('G' if s<0 else 'D'));cs_=[(s*.0,-.44)]+[(s*.44*math.cos(t),.44*math.sin(t)) for t in np.linspace(-PI/2,PI/2,9)]+[(s*.0,.44)];FO.plat(m,(V(0,0,-.28),-X1,UP,-Z1),[(-x,y) for x,y in cs_],'#d0a24c',NU,.0);FO.plat(m,(V(0,0,-.28),X1,UP,Z1),cs_,'#8a7348',NU,.0);FO.tube(m,[V(x,y,-.28) for x,y in cs_],.05,OR,NU,5)
m=T('piece_halo');FO.anneau(m,(V(0,0,0),X1,UP,Z1),0,0,4.0,4.35,.16,OR,NU,48);FO.anneau(m,(V(0,0,0),-X1,UP,-Z1),0,0,4.0,4.35,.16,OR,NU,48);[FO.bloc(m,V(math.cos(a),math.sin(a),0)*4.75,(V(math.cos(a),math.sin(a),0),V(-math.sin(a),math.cos(a),0),Z1),(.34 if k%2 else .5,.10,.08),OR,NU,.03) for k,a in enumerate(np.arange(20)*PI/10)]
print('la Doyenne :',[round(T[f'piece_eclat{i}'].t) for i in range(7)],'triangles')
