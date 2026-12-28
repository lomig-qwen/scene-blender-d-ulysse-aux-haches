import sys,os,torch,time,numpy as np
R='/tmp/'; sys.path.insert(0,R+'hy_repo/hy3dshape'); os.chdir(R+'hy_repo')
N=int(sys.argv[1]); JOBS=[a.split(':') for a in sys.argv[2:]]
exec(open(R+'patch_dino.py').read())
from hy3dshape import pipelines as P
from hy3dshape.models.autoencoders.volume_decoders import HierarchicalVolumeDecoding
_l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,'mmap':True})
_i=P.instantiate_from_config
def inst(c,**k):
    torch.set_default_dtype(torch.bfloat16 if 'denoisers' in c['target'] else torch.float32)
    try: return _i(c,**k)
    finally: torch.set_default_dtype(torch.float32)
P.instantiate_from_config=inst
from PIL import Image
p=P.Hunyuan3DDiTFlowMatchingPipeline.from_single_file(R+'hy_poids/model.fp16.ckpt',R+'hy21/config.yaml',device='cpu',dtype=torch.bfloat16)
torch.load=_l
p.vae.float(); p.conditioner.float(); p.model.eval()
def maille(x,octree,hier,out):
    p.vae.volume_decoder=HierarchicalVolumeDecoding() if hier else V0
    t=time.time(); p.set_surface_extractor('mc')
    m=p._export(x.float(),'trimesh',1.01,0.0,20000,octree,'mc',False)[0]
    print('  maillage',octree,None if m is None else len(m.faces),round(time.time()-t),'s',flush=True)
    if m is not None: m.export(out)
V0=p.vae.volume_decoder
print('MODELE CHARGE',flush=True)
with torch.inference_mode():
  for n,s in JOBS:
    s=int(s); out=R+f'gen/{n}_{s}_{N}'
    c=p.prepare_image(Image.open(R+f'gen/{n}.png')); im=c.pop('image'); p.dtype=torch.bfloat16
    cond=p.encode_cond(image=im,additional_cond_inputs=c,do_classifier_free_guidance=True,dual_guidance=False)
    x=torch.randn((1,*p.vae.latent_shape),generator=torch.manual_seed(s)); sg=torch.linspace(0,1,N+1); t0=time.time(); ck=out+'_etape.pt'; d=0
    if os.path.exists(out+'.pt'): continue
    if os.path.exists(ck): d,x=torch.load(ck); print('reprise',n,s,d,flush=True)
    for i in range(d,N):
        v=p.model(torch.cat([x,x]).bfloat16(),sg[i].expand(2),cond,guidance=None).float(); a,b=v.chunk(2); v=b+5.0*(a-b)
        x0=x+(1-sg[i])*v; x=x+(sg[i+1]-sg[i])*v; torch.save((i+1,x),ck+'t'); os.replace(ck+'t',ck); torch.save(x0,out+'_x0.pt'); print('std',round(v.std().item(),3),round(x0.std().item(),3),n,s,'pas',i+1,'/',N,round(time.time()-t0),'s',flush=True)
    torch.save(x,out+'.pt'); print('OK',n,s,flush=True)
