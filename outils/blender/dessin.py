# ======== style dessiné : remplace les matières et le poil de sculpt.py. Des aplats à bord net, deux tons par zone, aucun grain ;
# de grosses mèches et de gros éclats plutôt qu'une foule de petits. Chargé par atelier.py, entre sculpt.py et la bête.
_net=[False]                                            # vrai pendant qu'on peint : les dégradés deviennent des bords francs
_pas0,_bru0,_peindre0,_eclat0,_bruit0=pas_,bru,peindre,eclat,Champ.bruit
def pas_(a,b,x):
    if not _net[0]:return _pas0(a,b,x)
    m,d=(a+b)/2,(b-a)*.13;return _pas0(m-d,m+d,x)
def bru(P,e):
    return _bru0(P,e) if not _net[0] or e>=.075 else np.full(len(P),.5)
def peindre(o,fn):
    _net[0]=True
    try:_peindre0(o,fn)
    finally:_net[0]=False
def _franc(fn,*a):
    v=_net[0];_net[0]=True
    try:return fn(*a)
    finally:_net[0]=v
Champ.bruit=lambda s,amp,ech,graine=0:_bruit0(s,amp*1.25,ech*1.3,graine) if ech>=.075 else None      # de grosses bosses, pas de grain
OMBRE_=(.52,.46,.60)                                    # une ombre garde la couleur de l'objet et tire vers le bleu
def aplat(nom,base=None,rough=.7,spec=.3,coat=0,arete=None,facettes=False,emis=0,creux_=1.,rampe=False):
    """une couleur (fixe, ou peinte sur les points), un ton d'ombre dans les creux, un liseré clair sur les arêtes"""
    m=bpy.data.materials.new(nom);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF']
    def mr(v,a,b,c=0,d=1):n=N.new('ShaderNodeMapRange');L.new(v,n.inputs[0]);[setattr(n.inputs[i+1],'default_value',x) for i,x in enumerate((a,b,c,d))];return n.outputs[0]
    def mix(f,a,b,mode='MIX'):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=mode
        for i,v in((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            elif isinstance(v,tuple):n.inputs[i].default_value=(*v,1)
            else:L.new(v,n.inputs[i])
        return n.outputs[2]
    def point(v,w):n=N.new('ShaderNodeVectorMath');n.operation='DOT_PRODUCT';L.new(v,n.inputs[0]);n.inputs[1].default_value=w;return n.outputs['Value']
    geo=N.new('ShaderNodeNewGeometry')
    if base is None:
        a=N.new('ShaderNodeAttribute');a.attribute_name='teinte';c=a.outputs['Color']
        if rampe:
            s=N.new('ShaderNodeSeparateColor');L.new(c,s.inputs[0]);r=N.new('ShaderNodeValToRGB');r.name='rampe';e=r.color_ramp.elements;e[0].position=.33;e[1].position=.365
            for q in(.70,.735):e.new(q)
            L.new(s.outputs[0],r.inputs[0]);c=mix(1.,r.outputs[0],mix(1.,(1,1,1),(1,1,1)),'MULTIPLY')
    else:c=mix(0.,tuple(base),tuple(base))
    if facettes:
        # chaque facette a son ton, comme taillée au couteau
        for w,k in(((.55,-.30,.78),.62),((-.62,-.45,.64),.78),((.10,.86,.50),.80)):c=mix(mr(point(geo.outputs['True Normal'],w),.28,.32),mix(1.,c,(k,k,k*1.05),'MULTIPLY'),c)
        c=mix(1.,c,(1.45,1.45,1.42),'MULTIPLY')
    ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.11;ao.samples=8;c=mix(mr(ao.outputs['AO'],.56,.40,0,creux_),c,mix(1.,c,OMBRE_,'MULTIPLY'))
    if arete:
        b=N.new('ShaderNodeBevel');b.inputs[0].default_value=.012;b.samples=8;v=N.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';L.new(b.outputs[0],v.inputs[0]);L.new(geo.outputs['Normal'],v.inputs[1]);c=mix(mr(v.outputs['Value'],.985,.955),c,arete)
    L.new(c,p.inputs['Base Color']);L.new(c,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=emis;p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=spec;p.inputs['Coat Weight'].default_value=coat;return m
def matiere_peinte(nom,rough=.7,coat=0,bump=0,ech=60,dirt=.6,spec=.3,emis=0):return aplat(nom,rough=rough,spec=spec,emis=emis,creux_=0. if nom in('aile','holo') else 1.)      # ailes et voiles : deux peaux trop proches pour y chercher des creux
_mat0=mat
def mat(nom,base,emit=None,rough=.55,wear=0,wcol=(.62,.58,.52),**k):
    return _mat0(nom,base,emit=emit) if emit else aplat(nom,base,rough=rough,arete=tuple(wcol) if wear else None,facettes=bool(wear))
ARETE=(.62,.84,.88)
M['peau']=aplat('peau',rough=.75);M['poil']=aplat('poil',rough=.9,creux_=.8);M['cristal']=aplat('cristal',rough=.14,spec=.8,arete=ARETE,facettes=True,rampe=True)
M['noir']=aplat('noir',(.014,.012,.018),rough=.2);M['corne']=aplat('corne',(.52,.42,.28),rough=.45,arete=(.80,.70,.52),facettes=True)
V0,V1,V2=(.009,.018,.032),(.036,.078,.108),(.26,.50,.55)                                              # obsidienne ; chaque bête peut en changer
def teinte_verre(o,t0,clair=0):
    """t0(P) : 0 à la racine, 1 à la pointe ; trois tons francs"""
    e=M['cristal'].node_tree.nodes['rampe'].color_ramp.elements
    for q,c in zip(e,(V0,V1,V1,V2)):q.color=(*c,1)
    peindre(o,lambda P,N:np.repeat(np.clip(t0(P)+clair,0,1)[:,None],3,1))
def eclat(p,d,lon,larg,mt='verre',n=5,nom='eclat',enfonce=.18,plat=.72):
    k=1.75 if larg<.013 else 1.45 if larg<.030 else 1.15;return _eclat0(p,d,lon*(1.12 if larg<.02 else 1.),larg*k,mt,n,nom,enfonce,max(plat,.6))
_qm=random.Random(77);GARDE,GROS={'colosse':.95}.get(OUT_,.50),{'colosse':1.12}.get(OUT_,1.)
def _lame(p,nr,sens,lon,larg,cr,leve,racine,mt='poil'):
    """grosse mèche : lame charnue, sombre à la racine, claire au bout, bord franc entre les deux"""
    z=V(nr).normalized();s_=V(sens);s_=(s_-z*s_.dot(z)).normalized();x=s_.cross(z);p=V(p);v=[];f=[];cb=_qm.uniform(-.35,.35);R_=((-.10,.62,-.10),(.26,1.,leve*.42),(.50,.90,leve*.72),(.54,.87,leve*.76),(.80,.50,leve*.92))
    for t,w,h in R_:c=p+s_*lon*t+z*(lon*h)+x*(larg*cb*t*t*2);v+=[c-x*larg*w-z*larg*.18,c+z*larg*.55*w,c+x*larg*w-z*larg*.18]
    v.append(p+s_*lon*1.05+z*lon*leve*.85+x*larg*cb*2.2)
    for k in range(4):
        for i in range(2):a=k*3+i;f.append((a,a+1,a+4,a+3))
        f.append((k*3+2,k*3,k*3+3,k*3+5))
    f+=[(12,13,15),(13,14,15),(14,12,15)];o=add(mesh(v,f),'meche',mt);cr=np.array(cr)*_qm.uniform(.86,1.14);rc=np.asarray(_franc(racine,np.array([p]),np.array([V(nr)])))[0][:3] if racine else cr*.5;q=np.array(p);ax=np.array(s_)
    peindre(o,lambda P,N:np.where((((P-q)@ax)/lon)[:,None]<.52,rc,np.clip(cr*1.3,0,1)));return o
def meche(p,nr,sens,lon,larg,cr,mt='poil',nom='meche',leve=.35,racine=None):
    if _qm.random()>GARDE:return
    return _lame(p,nr,sens,lon*1.12*GROS**.5,larg*2.15*GROS,cr,leve,racine,mt if mt in M else 'poil')
def touffe(p,nr,sens,lon,larg,cr,leve=.2,racine=None):
    if _qm.random()>GARDE:return
    return _lame(p,nr,sens,lon*1.18,larg*1.75*GROS,cr,leve,racine)
