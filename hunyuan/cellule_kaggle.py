import subprocess, sys
CODE = r'''
import sys, os, glob, time, traceback
sys.path.insert(0, '/tmp/hy/hy3dshape'); os.chdir('/tmp/hy')
import numpy, torch, pillow_avif
from PIL import Image
print('numpy', numpy.__version__, 'torch', torch.__version__, torch.cuda.get_device_name(0), flush=True)
from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
from hy3dshape.rembg import BackgroundRemover
W = '/kaggle/working/'
F = {os.path.basename(f)[:-5]: f for f in glob.glob('/kaggle/input/**/*.avif', recursive=True)}
print('images :', list(F), flush=True)
rb = BackgroundRemover(); IM = {}
for n in ('portrait', 'cuirasse', 'jambiere'):
    if n not in F: print('IMAGE ABSENTE', n); continue
    im = Image.open(F[n]).convert('RGB'); k = 1024 / max(im.size)
    IM[n] = rb(im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)); IM[n].save(W + n + '_detoure.png')
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2.1')
print('MODELE CHARGE', flush=True)
for n, seed in (('portrait',1234), ('portrait',7), ('cuirasse',1234), ('jambiere',1234), ('portrait',42), ('cuirasse',7)):
    out = W + f'{n}_{seed}.glb'
    if n not in IM or os.path.exists(out): continue
    try:
        t = time.time()
        m = pipe(image=IM[n], num_inference_steps=50, guidance_scale=5.0, octree_resolution=384, num_chunks=20000, generator=torch.manual_seed(seed), enable_pbar=False)[0]
        m.export(out); print('OK', n, seed, len(m.faces), 'faces', round(time.time()-t), 's', flush=True)
    except Exception: traceback.print_exc()
print('FINI', flush=True)
'''
open('/tmp/hunyuan.py', 'w').write(CODE)
subprocess.run('[ -d /tmp/hy ] || git clone -q --depth 1 https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1 /tmp/hy', shell=True)
subprocess.run('pip install -q trimesh pymeshlab einops omegaconf rembg onnxruntime torchdiffeq timm pytorch-lightning configargparse pillow-avif-plugin scikit-image pygltflib', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
p = subprocess.Popen([sys.executable, '-u', '/tmp/hunyuan.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for l in p.stdout:
    if 'Plugin' not in l and 'Cannot load' not in l and l.strip(): print(l, end='')
print('code de sortie', p.wait())
