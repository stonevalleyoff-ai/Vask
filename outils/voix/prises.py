import json
c=lambda a,b,p=0.,f=0.:['creancier_0',a,b,'bord',dict(panne=p,fatigue=f)]
s=lambda a,b:['soren_2',a,b,'casque',{}]
m=lambda a,b,q:['maar_0',a,b,'radio',dict(sale=q)]
r=lambda a,b:['relais_0',a,b,'radio',dict(sale=.35)]
P=dict(in_relances=c(.2,3.14),in_non=s(.01,.53),in_creatives=c(3.72,5.17),in_cible=s(1.0,1.66),in_devant=c(5.87,9.2),in_planete=c(10.02,11.5),in_unefois=s(2.12,3.47),in_pardon=c(12.39,12.73),in_rien=s(3.86,5.26),in_tiens=s(5.92,6.52),in_onze=c(13.55,18.35,.9,.7),in_patience=c(18.91,23.17,.7,.3),in_cockpit=s(7.26,8.72),in_objectif=c(23.99,25.32,.5,.2),in_maar=m(.1,3.6,.75),in_connaissez=c(26.21,27.07,.3,.1),in_pilote=s(9.29,9.8),in_mort=c(28.21,32.43,.6,1.),in_trouver=s(10.24,11.01),in_temps=c(33.65,34.41,.3,1.),
 ra_delk=m(4.54,9.74,.3),ra_deux=r(.08,2.97),ra_neuf=m(10.51,12.39,.3),ra_quatre=r(3.68,6.12),ra_coeur=m(13.07,17.78,.3),ra_saura=r(6.95,8.43),ra_soren=['sorenvoix_0',.12,1.78,'casque',{}],
 ra_ration=['maigre_0',.01,1.69,'radio',dict(sale=.45)],ra_faim=['maigre_0',2.49,4.28,'radio',dict(sale=.45)],ra_laquelle=['maigre_0',4.61,5.12,'radio',dict(sale=.8)],
 ra_ferrailleur=['vieux_0',.04,1.87,'radio',dict(sale=.45)],ra_machine=['vieux_0',2.48,5.0,'radio',dict(sale=.8)],ra_creuse=['vieux_0',5.52,8.16,'radio',dict(sale=.8)])
json.dump(P,open('prises.json','w'))
