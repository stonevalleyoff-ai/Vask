"""Où commence et finit chaque réplique d'une prise : silences + mots horodatés."""
import sys,torch,numpy as np,soundfile as sf,warnings,json;warnings.filterwarnings('ignore')
import torchaudio.functional as AF
from transformers import WhisperForConditionalGeneration,WhisperProcessor
P=WhisperProcessor.from_pretrained('whisper');W=WhisperForConditionalGeneration.from_pretrained('whisper',dtype=torch.bfloat16,attn_implementation='eager').eval();torch.set_num_threads(2)
from transformers import pipeline
pipe=pipeline('automatic-speech-recognition',model=W,tokenizer=P.tokenizer,feature_extractor=P.feature_extractor,dtype=torch.bfloat16)
def silences(x,sr,mini=.12,seuil=-38):
    h=int(.01*sr);e=np.sqrt(np.convolve((x**2),np.ones(2*h)/(2*h),'same')[::h]+1e-12);db=20*np.log10(e/np.percentile(e,98));v=db>seuil;o=[];i=0
    while i<len(v):
        if v[i]:
            j=i
            while j<len(v) and v[j:j+int(mini*100)].any():j+=1
            o.append((round(i*.01,2),round(min(j,len(v))*.01,2)));i=j
        i+=1
    return o
if __name__=='__main__':
    for f in sys.argv[1:]:
        x,sr=sf.read(f);y=AF.resample(torch.tensor(x,dtype=torch.float32),sr,16000).numpy()
        r=pipe({'raw':y,'sampling_rate':16000},return_timestamps='word',generate_kwargs=dict(language='fr',task='transcribe'),chunk_length_s=28)
        print(f,'silences',silences(x,sr));print('  ',' '.join('%s[%.2f]'%(c['text'].strip(),c['timestamp'][0]) for c in r['chunks']),flush=True)
