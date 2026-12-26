"""Écoute automatique des prises : texte compris, naturel, ressemblance avec la voix d'origine, et surtout variété du jeu
(étendue de la mélodie, étendue du volume, débit). juge_jeu.py [prises…]"""
import sys,re,json,os,glob,warnings;warnings.filterwarnings('ignore')
import numpy as np,torch,librosa,difflib,unicodedata
torch.set_num_threads(2);import soundfile as sf
from resemblyzer import VoiceEncoder,preprocess_wav
from transformers import WhisperForConditionalGeneration,WhisperProcessor
from jeu_acteur import J
_l=torch.load;torch.load=lambda *a,**k:_l(*a,**{**k,'weights_only':False})       # vieux format, fichier livré dans le paquet resemblyzer lui-même
V=VoiceEncoder('cpu',verbose=False);torch.load=_l;P=WhisperProcessor.from_pretrained('whisper');W=WhisperForConditionalGeneration.from_pretrained('whisper',dtype=torch.bfloat16).eval()
def net(t):
    t=re.sub(r'\[.*?\]','',t).lower();t=''.join(c for c in unicodedata.normalize('NFD',t) if unicodedata.category(c)!='Mn');return re.sub(r'[^a-z0-9]+',' ',t.replace('douze mille','12 000')).strip()
def mesure(y,sr):
    f,_,p=librosa.pyin(y,fmin=60,fmax=520,sr=sr,frame_length=1024,hop_length=160);v=f[~np.isnan(f)];r=librosa.feature.rms(y=y,frame_length=640,hop_length=160)[0];a=r>r.max()*.06;db=20*np.log10(r[a]+1e-6)
    if len(v)<4:v=np.array([100.]*4)
    s=12*np.log2(v/np.median(v));return dict(fin=round(float(np.median(s[-max(2,len(s)//5):])),1),f0=round(float(np.median(v))),mel=round(float(np.percentile(s,95)-np.percentile(s,5)),1),vol=round(float(np.percentile(db,95)-np.percentile(db,10)),1),dur=round(float(a.sum()*.01),2),voise=round(float(len(v)/max(1,a.sum())),2))
R={}
def emb(f):return V.embed_utterance(preprocess_wav(f))
def juger(f,n):
    r,d,x=J[n]
    if r not in R:R[r]=emb(f'ref/{r}.wav')
    y,sr=librosa.load(f,sr=16000);m=mesure(y,sr);q=P(y,sampling_rate=16000,return_tensors='pt')
    with torch.no_grad():i=W.generate(q.input_features.to(torch.bfloat16),language='fr',task='transcribe',max_new_tokens=60)
    t=P.batch_decode(i,skip_special_tokens=True)[0].strip();m['ok']=round(difflib.SequenceMatcher(None,net(t),net(x)).ratio(),2)
    try:m['voix']=round(float(np.dot(R[r],emb(f))),2)
    except Exception:m['voix']=0
    m['txt']=t;return m
if __name__=='__main__':
    B=json.load(open('jeu.json')) if os.path.exists('jeu.json') else {}
    for f in sys.argv[1:]:
        n=os.path.basename(f)[:-4]
        if n in B:continue
        B[n]=juger(f,n.rsplit('_',1)[0]);b=B[n];print('%-15s f0 %3d mélodie %4.1f volume %4.1f fin %5.1f %4.1fs voix %.2f ok %.2f | %s'%(n,b['f0'],b['mel'],b['vol'],b['fin'],b['dur'],b['voix'],b['ok'],b['txt'][:80]),flush=True)
    json.dump(B,open('jeu.json','w'),ensure_ascii=False)
