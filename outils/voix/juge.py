import sys,torch,numpy as np,soundfile as sf,warnings,re,glob;warnings.filterwarnings('ignore')
sys.path.insert(0,'mos/sm');torch.set_num_threads(2)
from transformers import WhisperForConditionalGeneration,WhisperProcessor
import torchaudio.functional as AF
from speechmos.utmos22.strong.model import UTMOS22Strong
mos=UTMOS22Strong();mos.load_state_dict(torch.load('mos/utmos.pt',map_location='cpu'));mos.eval()
P=WhisperProcessor.from_pretrained('whisper');W=WhisperForConditionalGeneration.from_pretrained('whisper',dtype=torch.bfloat16).eval()
def f0(x,sr):
    n=int(.04*sr);o=[]
    for i in range(0,len(x)-n,int(.02*sr)):
        s=x[i:i+n]*np.hanning(n);e=(s*s).mean()
        if e<1e-5:continue
        a=np.fft.irfft(np.abs(np.fft.rfft(s,2*n))**2)[:n];a/=a[0]+1e-9;l,h=int(sr/350),int(sr/60);k=l+np.argmax(a[l:h])
        if a[k]>.5:o.append(sr/k)
    return np.percentile(o,[10,50,90]).round() if o else [0,0,0]
def juger(x,sr):
    y=AF.resample(torch.tensor(x,dtype=torch.float32)[None],sr,16000)
    with torch.no_grad():
        m=float(mos(y,16000)[0]);i=P(y[0].numpy(),sampling_rate=16000,return_tensors='pt').input_features.to(torch.bfloat16)
        l=W.model.encoder(i).last_hidden_state;d=W(encoder_outputs=(l,),decoder_input_ids=torch.tensor([[50258]])).logits[0,-1].float();ids=[P.tokenizer.convert_tokens_to_ids(f'<|{c}|>') for c in('fr','en','de','es','it','pt','zh','nl','ru')];fr=float(torch.softmax(d[ids],0)[0])
        t=W.generate(i,language='fr',task='transcribe',max_new_tokens=300);t=P.batch_decode(t,skip_special_tokens=True)[0].strip()
    return m,fr,t
if __name__=='__main__':
    for f in sys.argv[1:]:
        x,sr=sf.read(f);m,fr,t=juger(x,sr);print(f.split('/')[-1],'%.1fs naturel %.2f français %.2f hauteur %s'%(len(x)/sr,m,fr,f0(x,sr)),'|',t,flush=True)
