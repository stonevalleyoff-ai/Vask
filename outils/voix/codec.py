"""codec.py enc réf.wav… | codec.py dec latent.pt… : passe du son au code du modèle, et retour."""
import sys,torch,librosa,soundfile as sf
from vox import codec
v,c=codec();torch.set_grad_enabled(False);P=c['patch_size']
for f in sys.argv[2:]:
    if sys.argv[1]=='enc':
        a,_=librosa.load(f,sr=v.sample_rate,mono=True);a=torch.from_numpy(a)[None];n=P*v.chunk_size;a=torch.nn.functional.pad(a,(0,-a.size(1)%n));z=v.encode(a,v.sample_rate);torch.save(z.view(v.latent_dim,-1,P).permute(1,2,0).clone(),f[:-4]+'.pt')
    else:
        w=v.decode(torch.load(f).float()).squeeze().numpy();sf.write(f[:-3]+'.wav',w,getattr(v,'out_sample_rate',v.sample_rate))
print('fait',len(sys.argv)-2)
