# ce qu'on trouve dans les Hauts quartiers et les Jardins des toits
ce=lambda k,f=0:CENTRES[k][min(f,len(CENTRES[k])-1)];pres=lambda k,f,a,d=.0:P_(ce(k,f)[0]+RC.rond(a,max(.3,ce(k,f)[1]-.55-d))+UP*.05)
if 'ecole' in DED:BL.objet('CarnetEcoleHaute',*pres('ecole',0,1.),7,'Le cahier d\'une école de chant : « Aujourd\'hui, la phrase est : nous étions là avant. Demain, la phrase est : nous serons là après. » Le reste est blanc.')
if 'musicien' in DED:BL.objet('EclatChanteur',*pres('musicien',1,2.),6,'Éclat de mémoire oumé, au fond d\'une flûte. Quelqu\'un l\'avait caché là pour ne pas l\'oublier.')
if 'bureau' in DED:BL.objet('CarnetPlacier',*pres('bureau',1,.8),7,'Le registre du placier : « Réclamation numéro 212 : le rang six passe avant le rang cinq. Réponse : le rang six a de meilleurs manteaux. »')
if 'herboriste' in DED:BL.objet('MotHerboriste',*pres('herboriste',1,.5),4,'Un mot oumé, sur une étiquette : « dormir longtemps ». Le bocal est vide.')
if 'tablee' in DED:BL.objet('CarnetVoisins',*pres('tablee',0,2.2),7,'Un mot glissé sous une porte : « Vos plantes gouttent sur ma table depuis onze ans. Je pars sans vous dire au revoir. » Au dos : « Au revoir. »')
BL.objet('Impulsion',*P_(cS+UP*1.02),22,'La double impulsion. Des semelles de cueilleur, avec un ressort de verre : un second appui sur Saut, en l\'air, et tu repars vers le haut.')
BL.objet('CarnetJardinier',*P_(cS+V(math.cos(aS+.8),0,math.sin(aS+.8))*(rS-1.1)+UP*.05),7,'Le carnet de la jardinière : « J\'arrose une dernière fois. C\'est idiot, je sais. Les plantes ne savent pas qu\'on s\'en va, et je n\'ai pas envie de leur dire. »')
t_=lambda i:toit_pt(max((b for b in J_ if b['ilot']==i),key=lambda b:Polygon(b['dessus']).area),.9)+UP*.05
BL.objet('EclatJardinNord',*P_(t_(505)),6,'Éclat de mémoire oumé, planté dans un pot, avec une étiquette : « on verra bien ».');BL.objet('EclatJardinSud',*P_(t_(571)),6,'Éclat de mémoire oumé. Quelqu\'un regardait la porte du temple, d\'ici, tous les soirs.')
BL.objet('CarnetToits',*P_(t_(540)),7,'Un mot coincé sous un arrosoir : « Passer d\'un toit à l\'autre est interdit depuis l\'année dernière. Depuis l\'année dernière, tout le monde le fait. »');BL.objet('MotJardin',*P_(t_(536)),4,'Un mot oumé, peint sur un bac : « racine ». C\'est aussi leur mot pour dire : famille.')
BL.objet('ReserveGuetteur',*P_(pP+V(-.5,.05,.9)),0,'Réserve d\'énergie : 20 points de plus, pour toujours. Un plaid, une longue-vue, et sur le mur des petits traits : il comptait les étoiles filantes. Il s\'est arrêté à une.')
BL.objet('EclatNacelle',*P_(cN+X_*-.6+UP*.05),6,'Éclat de mémoire oumé, au fond d\'un seau. Le laveur de carreaux a laissé la moitié d\'une fenêtre sale. Il pensait finir demain.')
