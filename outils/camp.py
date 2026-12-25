"""Le camp de la Main Noire. Importé par region_dunes.py."""
import blocs
from blocs import *
def noeud(p,n,genre,x,y,z,script,props,yaw=0):O.append(f'[node name="{nom(n,p)}" type="{genre}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\nscript = ExtResource("{script}")\n'+props+'\n')
def pont():
    """pont de ravitaillement : le raccourci entre la cour du camp et la cale"""
    g=groupe('PontDuCamp');B(g,'Tablier',(231.5,238.5),(-.7,.02),(-132,-94),COQUE);B(g,'Tablier',(231.5,238.5),(-.7,.02),(-94,-82),ROUILLE);B(g,'Tablier',(231.5,238.5),(-.7,.02),(-66,-42),COQUE)
    B(g,'MurDore',(238.7,239.5),(-3,7),(-88,-61),DORE)
    for z in(-98,-84,-64,-50):
        B(g,'Arceau',(230.7,231.5),(-1,6),(z-.6,z+.6),ROUILLE);B(g,'Arceau',(238.5,239.3),(-1,6),(z-.6,z+.6),ROUILLE);B(g,'Arceau',(230.7,239.3),(6,6.7),(z-.6,z+.6),ROUILLE)
        B(g,'Pylone',(234.2,235.8),(-15,-.7),(z-.8,z+.8),SOMBRE)
    B(g,'Parapet',(231.5,232),(0,1.1),(-82,-94),SOMBRE) if False else None
    noeud(g,'Raccourci','Marker3D',235,.6,-44.6,'raccourci','bloc = "C7_Cale/Grille"\nrayon = 3.4\ntexte = "La grille du camp est ouverte. Raccourci vers la cale."')
def construire():
    pont()
    g=groupe('PalissadeProvisoire')
    B(g,'Mur',(246,247),(-2,8),(-172,-122),ROUILLE);B(g,'Mur',(205,247),(-2,8),(-173,-172),ROUILLE);B(g,'Porte',(245.9,246),(0,5),(-153,-146),FERME);panneau(g,244,.6,-149.5,'Le camp de la Main Noire. Cette zone est en chantier. Le pont, au sud, ramène vers la cale.',7)
