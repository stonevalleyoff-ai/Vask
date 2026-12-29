"""Les meubles de pierre des Oumé, pour les lieux faits pour plusieurs et restés vides : siège, table basse, bol, gobelet.
Petits (les Oumé le sont), ronds et précis à la fois, pierre claire, filet d'or, cercles gravés en bleu nuit.
python3 outils/halte.py , puis  godot --headless -s outils/casse_range.gd -- halte   -> modeles/halte.res (scripts/halte.gd)"""
import json,numpy as np
exec(open('outils/casse.py').read().split('MAILLES={}')[0])                       # la classe P et ses formes tournées
CR,CR2,NU_,TERRE,ORT=A([.64,.55,.42]),A([.52,.45,.36]),A([.12,.20,.36]),A([.58,.30,.20]),A([.82,.58,.22])
M={}
def range_(nom,p):v,n,c,u,f=p.fini();M[nom]=(v,n,c,u,f)
# le siège : un tambour resserré à la taille, l'assise creusée, un cercle gravé dessus
p=P(True);p.tour([(.165,0,CR2*.8),(.20,.03,CR2),(.17,.09,CR),(.115,.16,CR*.92),(.115,.185,ORT),(.125,.20,ORT*1.1),(.20,.27,CR),(.225,.30,CR*1.08),(.215,.318,CR*1.12),(.17,.312,CR),(.165,.312,NU_),(.135,.308,NU_),(.13,.308,CR*.95),(.01,.302,CR*.9)],CR,0,12);range_('siege',p)
# la table basse : un pied, un plateau épais, trois cercles gravés
p=P(True);p.tour([(.27,0,CR2*.8),(.31,.04,CR2),(.20,.11,CR2*1.05),(.16,.28,CR*.9),(.52,.36,CR*.85),(.62,.385,CR),(.63,.40,ORT),(.63,.425,ORT*1.1),(.61,.445,CR*1.1),(.50,.448,CR*1.05),(.495,.448,NU_),(.455,.448,NU_),(.45,.448,CR),(.27,.448,CR*1.02),(.265,.448,NU_),(.24,.448,NU_),(.235,.448,CR),(.07,.448,CR),(.065,.448,ORT),(.01,.448,ORT)],CR,0,18);range_('table',p)
# le bol et le gobelet : terre cuite, l'intérieur plus sombre
p=P(True);p.tour([(.035,0,TERRE*.8),(.045,.008,TERRE),(.085,.04,TERRE*1.05),(.095,.062,ORT),(.088,.066,TERRE*1.1)],TERRE,0,10);p.tour([(.088,.066,TERRE*.7),(.075,.04,TERRE*.5),(.03,.014,TERRE*.4),(.005,.012,TERRE*.4)],TERRE*.5,0,10,True);range_('bol',p)
p=P(True);p.tour([(.028,0,NU_*1.3),(.034,.01,NU_*1.5),(.030,.05,CR),(.040,.085,CR*1.1),(.036,.088,CR)],CR,0,8);p.tour([(.036,.088,CR*.6),(.028,.05,CR*.4),(.005,.02,CR*.35)],CR*.4,0,8,True);range_('gobelet',p)
b=b'';D={}
for n,(v,no,c,u,f) in M.items():
    e=dict(n=len(v),nf=len(f),flore=True)
    for q,x,t in(('v',v,'f4'),('n_',no,'f4'),('c',c,'f4'),('u',u,'f4'),('f',f,'i4')):e[q]=len(b);b+=np.ascontiguousarray(x).astype(t).tobytes()
    D[n]=e
open('/tmp/halte.bin','wb').write(b);json.dump(dict(mailles=D,genres={}),open('/tmp/halte.json','w'),default=float);print({n:len(m[4]) for n,m in M.items()})
