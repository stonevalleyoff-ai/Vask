"""Fabrique modeles/facettes.png : les éclats de l'obsidienne, en une image qui se répète.
rouge, vert : pente de la surface ; bleu : distance à l'arête la plus proche ; alpha : un nombre propre à l'éclat."""
import numpy as np
from PIL import Image
N=1024;r=np.random.default_rng(5)
def eclats(k,n):
    """n x n germes, déplacés au hasard ; distances sur un tore"""
    p=(np.stack(np.meshgrid(np.arange(n),np.arange(n),indexing='ij'),-1).reshape(-1,2)+r.uniform(.05,.95,(n*n,2)))/n
    y,x=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij');d1=np.full((N,N),9.);d2=d1.copy();i1=np.zeros((N,N),int);i2=i1.copy();V=np.zeros((N,N,2))
    # bords légèrement courbes
    w=lambda a,b:.018*k*(np.sin(6.283*(2*a+b)+1.3)+np.sin(6.283*(3*b-a)+.4));xx,yy=x+w(x,y),y+w(y,x)
    for i,(a,b) in enumerate(p):
        dx=(xx-a+.5)%1-.5;dy=(yy-b+.5)%1-.5;d=np.hypot(dx,dy);m=d<d1;m2=~m&(d<d2);d2=np.where(m,d1,np.where(m2,d,d2));i2=np.where(m,i1,np.where(m2,i,i2));V[m]=np.stack([dx,dy],-1)[m];d1=np.where(m,d,d1);i1=np.where(m,i,i1)
    return d1,d2,i1,V,n
d1,d2,i1,V,n=eclats(1.,7)
a=r.random(n*n)*6.283;f=r.uniform(.25,1.,n*n);pente=np.stack([np.cos(a)*f,np.sin(a)*f],-1)*.34
# chaque éclat est un peu creux, avec des ondes en arc parties d'un bord : la cassure du verre
o=np.stack([np.cos(a+2.6),np.sin(a+2.6)],-1)*.11;q=V-o[i1];l=np.hypot(q[...,0],q[...,1])+1e-6;onde=np.sin(l*260.)*np.exp(-l*9.)*(r.random(n*n)>.35)[i1]
P=pente[i1]+V*1.5+q/l[...,None]*onde[...,None]*.16
b=np.clip((d2-d1)*n*1.6,0,1)
im=np.dstack([np.clip(P[...,0]*.5+.5,0,1),np.clip(P[...,1]*.5+.5,0,1),b,r.random(n*n)[i1]*.94+.03])
Image.fromarray((im*255+.5).astype('u1'),'RGBA').save('modeles/facettes.png');print('facettes',P.min().round(2),P.max().round(2))
