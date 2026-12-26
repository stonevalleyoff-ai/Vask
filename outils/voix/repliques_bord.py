"""Nouvelles répliques de l'introduction, avec les mêmes voix : clonées sur les prises retenues."""
import time,soundfile as sf,os,sys

C="Trois relances de paiement. Dois-je les lire ?\nElles sont de plus en plus créatives.\nDroit devant. Vaisseau de la Main Noire, prime de douze mille.\nCette planète n'est pas répertoriée."
S="Non.\nLa cible.\nSi. Une fois.\nRien. Rapproche-nous.\nJe le tiens.\nGarde le cockpit entier.\nPilote.\nJe vais en trouver."
L=dict(creancier=dict(six="Il est six heures. Quelque part.",hier="Vous me les devez depuis hier.",cafe="Le café est prêt. C'est un grand mot.",buvez="Un jour, vous me direz comment vous buvez avec ce casque.",matins="Vous la regardez tous les matins.",jamais="Vous ne m'avez jamais dit ce qu'il y avait ici.",bras="Canon-bras connecté. Moral introuvable.",conserves="Pas sur les conserves. C'est le dîner.",etait="C'était le dîner.",monsieur="Monsieur. On vient de frapper.",coque="À la coque.",gravite="Gravité perdue. Éclairage perdu. Café perdu.",sonner="La Main Noire. Ils n'ont pas sonné.",couloir="Le cockpit est au bout du couloir. Le couloir est encore là. Dépêchez-vous.",pont="Décompression au pont deux. Évitez le pont deux.",remarque="J'avais remarqué.",comptes="Ils repartent. Ils ont dû lire nos comptes.",cimetiere="Nous entrons dans un cimetière. Ce n'est pas une image.",quoi="Dedans quoi ?",lumieres="Il y a des lumières, en bas.",trop="Trop.",honneur="Ce fut un honneur. Relatif."),
 soren=dict(minutes="Cinq minutes.",lentement="Lentement.",clou="Je vérifie le clou.",carte="Une carte. Vendue.",porte="À la porte ?",qui="Qui ?",arrive="J'arrive.",ysuis="J'y suis.",diner="De quoi dîner.",dedans="Dedans.",combien="Combien ?"))
if __name__=='__main__':
    import torch;torch.set_num_threads(2)
    from qwen_tts import Qwen3TTSModel
    x,sr=sf.read('cast/creancier_0.wav');sf.write('cast/ref_creancier.wav',x[:int(11.7*sr)],sr);x,sr=sf.read('cast/soren_2.wav');sf.write('cast/ref_soren.wav',x,sr)
    m=Qwen3TTSModel.from_pretrained('/home/claude/voix/base',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
    P={r:m.create_voice_clone_prompt(ref_audio=f'cast/ref_{r}.wav',ref_text=t) for r,t in(('creancier',C),('soren',S))};os.makedirs('bo',exist_ok=True)
    for k in range(int(sys.argv[1]),int(sys.argv[2])):
        for r in L:
            for n,t in L[r].items():
                if len(sys.argv)>3 and n not in sys.argv[3:]:continue
                f=f'bo/{n}_{k}.wav'
                if os.path.exists(f):continue
                q=time.time();torch.manual_seed(700+k);w,sr=m.generate_voice_clone(text=t,language='French',voice_clone_prompt=P[r],max_new_tokens=int(30+len(t)*1.6));sf.write(f,w[0],sr);print(n,k,'%.1fs en %.0fs'%(len(w[0])/sr,time.time()-q),flush=True)
