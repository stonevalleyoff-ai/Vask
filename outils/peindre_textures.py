"""Passe une texture dans le style dessiné : plus de poussière ni de mouchetures, de grandes zones unies à bord net, deux tons par zone.
Usage : python3 outils/peindre_textures.py taille texture_c.jpg ...   (taille 0 : inchangée ; remplace le fichier, à refaire si le modèle est refabriqué)
import sys,cv2,numpy as np
def peindre(f,taille=0,force=1.):
    a=cv2.imread(f);h=a.shape[0];t=int(taille) or h
    if t<h:a=cv2.resize(a,(t,t),interpolation=cv2.INTER_AREA)
    k=t/1024
    impair=lambda x:max(3,int(x)|1)
    b=cv2.medianBlur(a,impair(2.4*k*force))                                                             # les mouchetures s'en vont, les bords restent
    for _ in range(4):b=cv2.bilateralFilter(b,impair(6*k),26*force,3.2*k)                                # aplats : le grain se fond, les arêtes claires et les joints restent nets
    # deux tons par zone, à bord net, d'après les larges nuances de la peinture d'origine
    l=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).astype('f4');m=cv2.GaussianBlur(l,(0,0),20*k);d=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype('f4'),(0,0),3.4*k)-m;s=np.clip((d-.6)/1.0,0,1)*(np.abs(d)<9);g=1+(s-.5)*.09;p=b
    o=np.clip(p.astype('f4')*g[...,None],0,255).astype('uint8');cv2.imwrite(f,o,[cv2.IMWRITE_JPEG_QUALITY,88]);print(f,h,'->',t)
if __name__=='__main__':
    for f in sys.argv[2:]:peindre(f,sys.argv[1])
