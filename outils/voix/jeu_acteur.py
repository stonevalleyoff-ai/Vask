"""Le jeu : pour chaque réplique, qui parle, dans quel état, et le texte dit (avec ses hésitations).
jeu_acteur.py PRISE_A PRISE_B [noms…] génère les prises ; codec.py dec les transforme en sons."""
C,S,M,R,A,B='creancier','soren','maar','relais','maigre','vieux'
J=dict(
 bo_six=(C,"soft silky sing-song voice, a butler waking someone up, amused","Il est six heures... quelque part."),
 bo_minutes=(S,"half asleep, mumbling, hoarse, groggy, very low","Mmh... Cinq minutes."),
 bo_hier=(C,"dry, pointed, offended, insisting on the last word","Vous me les devez depuis hier !"),
 bo_cafe=(C,"cheerful and proud, then suddenly doubtful","Le café est prêt ! Enfin... c'est un grand mot."),
 bo_buvez=(C,"curious, teasing, amused, playful intonation","Un jour, vous me direz comment vous buvez, avec ce casque ?"),
 bo_lentement=(S,"amused, teasing, low voice, smiling, taking his time","Très... lentement."),
 in_relances=(C,"theatrical, falsely solemn, enjoying himself","Trois relances de paiement ! Dois-je... les lire ?"),
 in_non=(S,"annoyed, curt, tired","Non !"),
 in_creatives=(C,"disappointed, then chuckling, delighted","Dommage. [laughing] Elles sont de plus en plus créatives !"),
 bo_matins=(C,"gentle, quiet, tender, almost whispering","Vous la regardez... tous les matins."),
 bo_clou=(S,"sad, evasive, quiet, embarrassed","Je... Je vérifie le clou."),
 bo_jamais=(C,"soft, curious, hesitant","Vous ne m'avez jamais dit... ce qu'il y avait, ici ?"),
 bo_carte=(S,"bitter, regretful, closing the subject","Une carte. Vendue."),
 bo_bras=(C,"brisk and upbeat, then falling flat, disappointed","Canon-bras, connecté ! Moral... introuvable."),
 bo_conserves=(C,"shocked, indignant, shouting","Hé ! Pas sur les conserves ! C'est le dîner !"),
 bo_etait=(C,"crushed, resigned, sighing","[sigh] C'était... le dîner."),
 bo_monsieur=(C,"worried whisper, suspicious, tense","Monsieur ? On vient... de frapper."),
 bo_porte=(S,"puzzled, surprised, rising question","À la porte ?"),
 bo_coque=(C,"terrified, very low voice, slow","Non... À la coque."),
 bo_gravite=(C,"panicking, shouting, voice rising, then heartbroken","Gravité perdue ! Éclairage perdu ! Oh non... Café perdu."),
 bo_qui=(S,"tense, low angry voice, short of breath, demanding","Qui c'est, ça ?"),
 bo_sonner=(C,"outraged, offended, high-pitched","La Main Noire ! Ils n'ont même pas sonné !"),
 bo_arrive=(S,"grunting with effort, out of breath, loud","J'arrive... J'arrive !"),
 bo_couloir=(C,"panicked, in a hurry, speaking very fast, shouting at the end","Le cockpit est au bout du couloir ! Le couloir est encore là ! Dépêchez-vous !"),
 bo_pont=(C,"shouting an alarm over loud noise, panicked","Décompression au pont deux ! Évitez le pont deux !"),
 bo_ysuis=(S,"running, gasping for air, panting, shouting","J'y suis ! J'y suis !"),
 bo_remarque=(C,"exasperated, sarcastic, high-pitched, losing his nerve","J'avais remarqué !"),
 bo_allez=(S,"panting hard, exhausted, gasping, talking to himself","Allez... Allez !"),
 bo_assis=(S,"out of breath, panting, exhausted, catching his breath","C'est bon... Je suis là."),
 bo_comptes=(C,"astonished, relieved, then vexed","Ils... ils repartent ? Ils ont dû lire nos comptes."),
 in_cible=(S,"out of breath, angry, determined","Donne-moi... la cible."),
 in_devant=(C,"excited, tense, fast, like a hunter spotting prey","Il est droit devant ! Vaisseau de la Main Noire... Une prime de douze mille !"),
 bo_diner=(S,"smirking, confident, hungry","De quoi dîner."),
 in_planete=(C,"puzzled, slow, intrigued","C'est curieux... Cette planète n'est pas répertoriée."),
 in_unefois=(S,"quiet, haunted, distant, regretful","Si. Une fois."),
 in_pardon=(C,"startled, astonished, high-pitched question","Pardon ?!"),
 in_rien=(S,"snapping, irritated, giving an order","Rien ! Rapproche-nous !"),
 bo_cimetiere=(C,"uneasy, hushed, nervous, frightened","Nous entrons dans un cimetière... Et ce n'est pas une image."),
 bo_dedans=(S,"sudden shout, adrenaline, commanding","Là ! On passe dedans !"),
 bo_quoi=(C,"alarmed, confused, voice rising to a scream","Dedans quoi ? Dedans quoi ?!"),
 in_tiens=(S,"clenched teeth, excited, straining, breathless","Je le tiens... Je le tiens !"),
 in_onze=(C,"dazed, trembling voice, frightened, slow","Réacteur... arrêté. L'horloge de bord... vient de perdre onze minutes."),
 in_patience=(C,"growing anger, louder and louder, exploding at the end","Je perds la soute ! Je perds l'aile ! Je perds patience !"),
 in_cockpit=(S,"shouting with great effort, straining, breathless","Garde le cockpit entier !"),
 in_objectif=(C,"nervous laugh, ironic, strained, terrified","[laughing] C'est un objectif... ambitieux !"),
 in_maar=(M,"cold contempt, calm threat, slow","Laissez-le tomber. Personne... ne repart d'ici."),
 in_connaissez=(C,"quiet, suspicious, intrigued","Vous... Vous connaissez cette voix ?"),
 in_pilote=(S,"shaken, angry, snapping, out of breath","Tais-toi... et pilote !"),
 bo_lumieres=(C,"hopeful, excited, then worried","Il y a des lumières, en bas !"),
 bo_combien=(S,"tense, breathless, urgent","Combien ?"),
 bo_trop=(C,"grim, scared, low voice","Beaucoup trop."),
 bo_honneur=(C,"moved, trembling voice, saying farewell, then dry","Ce fut un honneur, monsieur ! Enfin... relatif."),
 in_reveil=(S,"groaning in pain, coughing, waking up, weak","Ah... Aïe... Ma tête."),
 in_mort=(C,"exhausted, dying, weak broken voice, very slow","Réacteur... mort. Il me faudrait... beaucoup... d'énergie."),
 in_trouver=(S,"wounded, winded, weak but stubborn, panting","Je vais... en trouver."),
 in_temps=(C,"very weak, tender, fading whisper","Prenez... votre temps."),
 ra_soren=(S,"stunned, shocked whisper, breath caught","Cette voix... Maar ?"),
 ra_delk=(M,"impatient, tired, authoritative, sharp","Relais, ici Delk ! Il me faut sept hommes de plus, au forage."),
 ra_deux=(R,"bored, contemptuous, bureaucratic","Refusé. Tu en as déjà perdu deux."),
 ra_neuf=(M,"angry, holding back, pleading","Alors... laisse-moi neuf jours !"),
 ra_quatre=(R,"menacing, slow, lowering his voice","Tu en as quatre. Le chef... n'attend pas."),
 ra_coeur=(M,"passionate, feverish, proud, urgent","Dis-lui que le Cœur est là-dessous ! Dis-lui... que c'est moi qui l'ai trouvé !"),
 ra_saura=(R,"mocking, amused, cruel","Il le saura... si tu réussis."),
 ra_ration=(A,"furious, whining, yelling across a room","Bon ! Qui a encore mangé ma ration ?!"),
 ra_ferrailleur=(B,"grumbling, amused, gravelly","Demande au Ferrailleur, tiens !"),
 ra_faim=(A,"disgusted, voice shrinking, gulping","Ah... Non merci. J'ai plus faim."),
 ra_machine=(B,"frightened whisper, superstitious","La machine... a encore bougé, dans la cuvette."),
 ra_laquelle=(A,"scared, shaky voice","La... laquelle ?"),
 ra_creuse=(B,"grave, full of dread, very low","Celle qui creuse. On n'y va plus."),
)
# deux états extrêmes : les prises 2 et 3 repartent d'une prise déjà réussie dans cet état (ref/<état>.wav), pour aller plus loin
PEUR='bo_gravite bo_sonner bo_couloir bo_pont bo_remarque in_patience in_objectif bo_quoi in_devant bo_conserves in_pardon'.split()
SOUFFLE='bo_arrive bo_ysuis bo_allez bo_assis bo_qui in_cible in_cockpit in_tiens bo_dedans bo_combien in_pilote in_trouver in_rien'.split()
if __name__=='__main__':
    import sys,os,time,torch
    from vox import charger
    m=charger();T=0
    for k in range(int(sys.argv[1]),int(sys.argv[2])):
        for n,(r,d,x) in J.items():
            f=f'jeu/{n}_{k}.pt'
            if len(sys.argv)>3 and n not in sys.argv[3:] or os.path.exists(f):continue
            t=time.time();torch.manual_seed(900+k);ref=f'ref/{r}{"5" if k else ""}.wav'
            if k==2 and (n in PEUR or n in SOUFFLE):ref='ref/peur.wav' if n in PEUR else 'ref/souffle.wav'
            m.generate(text=f'({d}){x}',reference_wav_path=ref,cfg_value=(2.0,2.0,2.7,2.7)[k%4],inference_timesteps=10,max_len=int(14+len(x)*1.1),retry_badcase=False);torch.save(m.latent,f);print(n,k,tuple(m.latent.shape),'%.0fs'%(time.time()-t),flush=True)
