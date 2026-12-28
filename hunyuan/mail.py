# latents -> maillage fin, par raffinement autour de la surface
import sys,os,yaml,torch,time,numpy as np,trimesh
from skimage import measure
R='/tmp/'; sys.path.insert(0,R+'hy_repo/hy3dshape'); os.chdir(R+'hy_repo')
from hy3dshape.utils import instantiate_from_config
torch.set_num_threads(int(os.environ.get('TH','4')))
v=instantiate_from_config(yaml.safe_load(open(R+'hy21/config.yaml'))['vae']); k=torch.load(R+'hy_poids/vae.ckpt',map_location='cpu',weights_only=True); k=k.get('model',k); k=k.get('vae',k); v.load_state_dict(k); v=v.float().eval()
def maille(x,niveaux=(48,96,192,384),B=1.01):
    t=time.time()
    with torch.inference_mode():
        d=v(x.float()/v.scale_factor); f=lambda P:torch.cat([v.geo_decoder(queries=P[None,i:i+20000],latents=d)[0,:,0] for i in range(0,len(P),20000)])
        n=niveaux[0]; g=torch.linspace(-B,B,n+1); V=f(torch.stack(torch.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3)).reshape(n+1,n+1,n+1)
        for m in niveaux[1:]:
            mp=torch.nn.functional.max_pool3d; s=(V>0).float()[None,None]; w=2 if m<niveaux[-1] else 1
            pr=(mp(s,2*w+1,1,w)-(-mp(-s,2*w+1,1,w)))[0,0]>0
            U=torch.nn.functional.interpolate(V[None,None],size=(m+1,)*3,mode='trilinear',align_corners=True)[0,0]
            q=torch.nn.functional.interpolate(pr.float()[None,None],size=(m+1,)*3,mode='trilinear',align_corners=True)[0,0]>0
            I=q.nonzero(); U[q]=f(I.float()/m*2*B-B); V=U; print('niveau',m,len(I),round(time.time()-t),'s',flush=True)
    a,b,_,_=measure.marching_cubes(V.numpy(),0.0); o=trimesh.Trimesh(a/niveaux[-1]*2*B-B,b[:,::-1]); print('volume',o.volume,'faces',len(o.faces),'etanche',o.is_watertight,flush=True); return o
if __name__=='__main__':
    maille(torch.load(sys.argv[1]),tuple(int(a) for a in sys.argv[3].split(",")) if len(sys.argv)>3 else (48,96,192,384)).export(sys.argv[2]); print('ECRIT',sys.argv[2])
