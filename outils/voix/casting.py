import torch,time,soundfile as sf,sys,os
torch.set_num_threads(2)
from qwen_tts import Qwen3TTSModel
from roles import ROLES
os.makedirs('cast',exist_ok=True)
m=Qwen3TTSModel.from_pretrained('/home/claude/voix/qwen',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
for k in range(int(sys.argv[1]),int(sys.argv[2])):
    for r,d in ROLES.items():
        if len(sys.argv)>3 and r not in sys.argv[3:] or os.path.exists(f"cast/{r}_{k}.wav"):continue
        t=time.time();torch.manual_seed(100+k);w,sr=m.generate_voice_design(text='\n'.join(d['l']),language='French',instruct=d['instruct'],max_new_tokens=dict(creancier=560,soren=230,maar=290,relais=170)[r]);sf.write(f'cast/{r}_{k}.wav',w[0],sr);print(r,k,'%.1fs en %.0fs'%(len(w[0])/sr,time.time()-t),flush=True)
