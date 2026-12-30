"""Le rocher taillé à grands coups, partagé par vide_pieces.py, vide_scene.py et le Géant."""
import numpy as np
from formes import PIERRE
from scipy.spatial import ConvexHull
def caillou(m,p,e,r,c,n=11):
    """un rocher taillé à grands coups : l'enveloppe de quelques points, une facette par face"""
    P=r.normal(size=(n,3));P/=np.linalg.norm(P,axis=1,keepdims=True);P*=r.uniform(.75,1.1,(n,1))*np.array([1.,.8,.9]);H=ConvexHull(P);v=[];nr=[];f=[]
    for t,q in zip(H.simplices,H.equations):
        t=list(t)
        if np.dot(np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]),q[:3])<0:t=t[::-1]
        o=len(v);v+=[P[i]*e+np.array(p,float) for i in t];nr+=[q[:3]]*3;f.append((o,o+1,o+2))
    m.add(np.array(v),np.array(nr),c,PIERRE,f)
