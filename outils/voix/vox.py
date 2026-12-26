"""VoxCPM2 dans 8 Go : le codec audio et le modèle tournent dans deux programmes séparés, les poids sont lus un par un."""
import torch,torch.nn as nn,warnings,os,json,struct,gc,ctypes
warnings.filterwarnings('ignore');torch.set_num_threads(2)
D='/home/claude/voix/voxcpm2/'
def codec():
    from voxcpm.modules.audiovae import AudioVAEV2,AudioVAEConfigV2
    c=json.load(open(D+'config.json'));k=c.get('audio_vae_config');v=AudioVAEV2(config=AudioVAEConfigV2(**k)) if k else AudioVAEV2();s=torch.load(D+'audiovae.pth',map_location='cpu',weights_only=True);v.load_state_dict(s.get('state_dict',s));return v.float().eval(),c
def lire(mod):
    P=dict(mod.named_modules());f=open(D+'model.safetensors','rb',buffering=0);n=struct.unpack('<Q',f.read(8))[0];H=json.loads(f.read(n));base=8+n;T=dict(BF16=torch.bfloat16,F32=torch.float32);H={a:b for a,b in H.items() if a!='__metadata__'}
    for nom in H:
        q,c=nom.rsplit('.',1);(P[q]._parameters if c in P[q]._parameters else P[q]._buffers)[c]=None
    gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0)
    for nom,i in sorted(H.items(),key=lambda z:z[1]['data_offsets'][0]):
        a,b=i['data_offsets'];t=torch.empty(i['shape'],dtype=T[i['dtype']]);v=memoryview(t.view(-1).view(torch.uint8).numpy());f.seek(base+a);p=0
        while p<len(v):p+=f.readinto(v[p:])
        os.posix_fadvise(f.fileno(),base+a,b-a,os.POSIX_FADV_DONTNEED);q,c=nom.rsplit('.',1)
        if c in P[q]._parameters:P[q]._parameters[c]=nn.Parameter(t,requires_grad=False)
        else:P[q]._buffers[c]=t
def charger(rapide=True):
    li,em,ls,tl=nn.Linear.__init__,nn.Embedding.__init__,nn.Module.load_state_dict,torch.load
    def l2(self,*a,**k):k.setdefault('dtype',torch.bfloat16);li(self,*a,**k)
    def e2(self,*a,**k):k.setdefault('dtype',torch.bfloat16);em(self,*a,**k)
    for n in('kaiming_uniform_','normal_','uniform_','trunc_normal_','kaiming_normal_'):setattr(nn.init,n,lambda t,*a,**k:t)
    nn.Linear.__init__=l2;nn.Embedding.__init__=e2
    def ls2(s,d,strict=True,assign=False):
        # le codec n'est pas utile ici : on jette ses poids
        for m in s.audio_vae.modules():
            for c in list(m._parameters):m._parameters[c]=None
            for c in [c for c,v in vars(m).items() if torch.is_tensor(v)]:setattr(m,c,None)
        lire(s)
    nn.Module.load_state_dict=ls2;torch.load=lambda *a,**k:{}
    import voxcpm.model.voxcpm2 as v2;v2.load_file=lambda *a,**k:{}
    from voxcpm import VoxCPM
    m=VoxCPM.from_pretrained(D,load_denoiser=False,optimize=False,device='cpu')
    nn.Linear.__init__=li;nn.Embedding.__init__=em;nn.Module.load_state_dict=ls;torch.load=tl;tm=m.tts_model
    if rapide:
        # poids rangés d'avance pour l'unité de calcul matriciel du processeur
        R=torch.ops.mkldnn._reorder_linear_weight;L=torch.ops.mkldnn._linear_pointwise
        for mod in tm.feat_decoder.estimator.modules():
            if isinstance(mod,nn.Linear):
                w=R(mod.weight.data.contiguous(),22);b=mod.bias.data if mod.bias is not None else None
                mod.forward=(lambda x,w=w,b=b:L(x,w,b,'none',[],''));mod._parameters['weight']=nn.Parameter(torch.empty(0,dtype=torch.bfloat16),requires_grad=False)
    m.latent=None
    def dec(z,*a,**k):m.latent=z.clone();return torch.zeros(1,1,z.shape[-1]*tm._decode_chunk_size)
    tm.audio_vae.decode=dec;tm._encode_wav=lambda w,*a,**k:torch.load(w[:-4]+'.pt');return m
