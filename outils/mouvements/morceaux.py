"""Recolle au sac ce qui dépasse dans le dos (fanion, crochet) et suivait la tête : ils flottaient quand le buste se penche.
Usage : python3 morceaux.py modele.glb"""
import json,struct,sys
import numpy as np
f=sys.argv[1];d=bytearray(open(f,'rb').read());n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);B=20+n+8
noms=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
def vue(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=B+v.get('byteOffset',0)+a.get('byteOffset',0);c={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    assert not v.get('byteStride') or v['byteStride']==np.dtype(t).itemsize*c
    return np.ndarray((a['count'],c),t,d,o)
for m in j['meshes']:
    P=[p for p in m['primitives']];pos=np.concatenate([vue(p['attributes']['POSITION']) for p in P]);off=np.cumsum([0]+[len(vue(p['attributes']['POSITION'])) for p in P])
    J=[vue(p['attributes']['JOINTS_0']) for p in P];W=[vue(p['attributes']['WEIGHTS_0']) for p in P]
    u,inv=np.unique(pos.round(4),axis=0,return_inverse=True);inv=inv.ravel();par=np.arange(len(u))
    def r(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for k,p in enumerate(P):
        for t in vue(p['indices']).reshape(-1,3):
            a,b,c=(r(inv[i+off[k]]) for i in t);par[b]=a;par[r(c)]=a
    comp=np.array([r(i) for i in range(len(u))])[inv];C,nb=np.unique(comp,return_counts=True)
    JJ=np.concatenate(J);WW=np.concatenate(W).astype(float);dom=JJ[np.arange(len(JJ)),WW.argmax(1)];g=C[nb.argmax()]
    print(f,len(C),'morceaux, le plus grand',nb.max())
    fait=0
    for c,k in sorted(zip(C,nb),key=lambda x:x[1]):
        s=comp==c;ce=pos[s].mean(0);x=noms[np.bincount(dom[s]).argmax()];y='buste'
        # ce qui dépasse dans le dos tient au sac, pas à la tête
        if ce[2]<-.14 and ce[1]>1.2 and (k<300 or ce[2]<-.3) and 'tete' in {noms[q] for q in dom[s]}:
            fait+=1
            for kk in range(len(P)):
                ss=s[off[kk]:off[kk+1]];J[kk][ss]=[noms.index(y),0,0,0];W[kk][ss]=[1 if W[kk].dtype.kind=='f' else np.iinfo(W[kk].dtype).max,0,0,0]
            print('  ',k,ce.round(2),x,'->',y)
open(f,'wb').write(d)
