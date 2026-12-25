import torch,time,soundfile as sf,gc
torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
S=["Non.","La cible.","Si. Une fois.","Rien. Rapproche-nous.","Je le tiens.","Garde le cockpit entier.","Pilote.","Je vais en trouver."]
A="Male voice, mid-twenties, a scrawny nervous space pirate, slightly nasal, whining and disgusted, talking with his mouth half full. Casual native French accent. Radio microphone."
B="Male voice, late fifties, a big old space pirate, hoarse smoker's voice, slow, gloomy and superstitious, talking low. Native French accent. Radio microphone."
m=Qwen3TTSModel.from_pretrained('/home/claude/voix/qwen',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
for k in(0,1):
    for n,i,l in(('maigre',A,"...qui a encore mangé ma ration ?\n...non merci. J'ai plus faim.\nLaquelle ?"),('vieux',B,"Demande au Ferrailleur.\nLa machine a encore bougé dans la cuvette.\nCelle qui creuse. On n'y va plus.")):
        t=time.time();torch.manual_seed(300+k);w,sr=m.generate_voice_design(text=l,language='French',instruct=i,max_new_tokens=170);sf.write(f'cast/{n}_{k}.wav',w[0],sr);print(n,k,'%.1fs en %.0fs'%(len(w[0])/sr,time.time()-t),flush=True)
del m;gc.collect()
m=Qwen3TTSModel.from_pretrained('/home/claude/voix/base',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
p=m.create_voice_clone_prompt(ref_audio='cast/soren_2.wav',ref_text='\n'.join(S))
for k in range(4):
    t=time.time();torch.manual_seed(500+k);w,sr=m.generate_voice_clone(text="Cette voix... Maar.",language='French',voice_clone_prompt=p,max_new_tokens=60);sf.write(f'cast/sorenvoix_{k}.wav',w[0],sr);print('sorenvoix',k,'%.1fs en %.0fs'%(len(w[0])/sr,time.time()-t),flush=True)
