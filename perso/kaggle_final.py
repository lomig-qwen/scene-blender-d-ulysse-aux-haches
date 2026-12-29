"""Rendu final du film d'Ulysse : essai, choix de la qualite selon la vitesse, calcul sur deux cartes, montage. Reprend les images d'un passage precedent s'il est branche en entree."""
import subprocess,os,time,threading,glob,shutil
T0=time.time(); W=1920; BUDGET=float(os.environ.get('BUDGET',7*3600)); LIMITE=float(os.environ.get('LIMITE',8.6*3600)); OUT=os.environ.get('OUT','/kaggle/working'); SEC=os.environ.get('SEC'); D=OUT+'/images'
R='/home/user/scene-blender-d-ulysse-aux-haches'; dit=lambda *a:print(round(time.time()-T0),'s',*a,flush=True)
def sh(c,n=1500):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); dit('$',c[:110],'->',r.returncode,'\n'+(r.stdout+r.stderr)[-n:]); return r.returncode
os.makedirs(D,exist_ok=True)
if not SEC:
    sh('nvidia-smi -L; nproc; free -g | head -2; df -h /home /kaggle/working | cat')
    sh('mkdir -p /home/user && cd /home/user && (git lfs version || (apt-get update -qq; apt-get install -y -qq git-lfs)); git lfs install; git clone --depth 1 https://github.com/lomig-qwen/scene-blender-d-ulysse-aux-haches.git; ls -l '+R+'/perso/scene.blend')
    assert os.path.getsize(R+'/perso/scene.blend')>5e8,'scene non telechargee'
    sh('cd /opt && wget -q https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xf blender-5.3.1-linux-x64.tar.xz && ln -sf /opt/blender-5.3.1-linux-x64/blender /usr/local/bin/blender; (apt-get update; apt-get install -y libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libgl1 libegl1) > /dev/null 2>&1; blender --version | head -1')
    for f in glob.glob('/kaggle/input/**/images/????.png',recursive=True): shutil.copy(f,D)
dit('images deja la',len(os.listdir(D)))
def rendu(g,spp,ims,mode,d=D,fin=None):
    """un processus Blender ; rend les durees par image"""
    env=dict(os.environ,CUDA_VISIBLE_DEVICES=str(g),GPU=mode); q=','.join(map(str,ims)); log=[]
    p=subprocess.Popen(['blender','-b','scene.blend','-P','film.py','--',d,str(W),str(spp),q],cwd=R+'/perso',env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); t=threading.Timer(max(1,(fin or T0+LIMITE)-time.time()),p.kill); t.start(); du=[]
    for l in p.stdout:
        log.append(l)
        if l.startswith('FILM ') and l.split()[1].isdigit(): du.append(float(l.split()[-1]))
    p.wait(); t.cancel(); ok=all(os.path.exists(f'{d}/{f:04d}.png') for f in ims)
    if not ok: dit('ECHEC carte',g,q[:60],'code',p.returncode,''.join(x for x in log if 'rror' in x or 'emory' in x or 'FILM' in x)[-700:])
    return ok,du
MODE=None; E=OUT+'/essai'; os.makedirs(E,exist_ok=True)
for m in('OPTIX','CUDA'):
    ok,du=rendu(0,64,[470,471,585],m,E+'/'+m)
    ok1,du1=rendu(0,64,[240,241],m,E+'/'+m); dit('essai',m,ok,du,ok1,du1)
    if ok and ok1: MODE=m; break
assert MODE,'aucun mode de carte ne marche'
v=max(sum(du[1:])/len(du[1:]),du1[-1])      # secondes par image a 64 echantillons
reste=[f for f in range(924) if not os.path.exists(f'{D}/{f:04d}.png')]; spp=int(max(32,min(160,64*BUDGET*2/(len(reste)*v*1.25)))); 
if os.path.exists(OUT+'/spp'): spp=int(open(OUT+'/spp').read())
open(OUT+'/spp','w').write(str(spp)); dit('vitesse',round(v,1),'s/image a 64 ech. ; qualite retenue :',spp,'echantillons ; images a faire',len(reste))
# l'entree (220-366) prend 14 Go de memoire : une seule carte s'en occupe
L1=[list(range(i,min(i+3,366))) for i in range(220,366,3)]; L2=[list(range(i,min(i+20,b))) for a,b in((366,840),(840,924),(0,220)) for i in range(a,b,20)]; V=threading.Lock()
def travail(g):
    while time.time()-T0<LIMITE:
        with V:
            q=L1 if g==0 and L1 else L2
            if not q: return
            lot=q.pop(0)
        lot=[f for f in lot if not os.path.exists(f'{D}/{f:04d}.png')]
        if not lot: continue
        ok,du=rendu(g,spp,lot,MODE)
        if not ok:
            for f in lot:
                if time.time()-T0<LIMITE and not os.path.exists(f'{D}/{f:04d}.png'): rendu(g,spp,[f],MODE)
        dit('carte',g,lot[0],'-',lot[-1],'moy',round(sum(du)/max(1,len(du)),1),'total',len(os.listdir(D)))
H=[threading.Thread(target=travail,args=(g,)) for g in(0,1)]; [h.start() for h in H]; [h.join() for h in H]
for f in range(924):      # dernier rattrapage, seul sur la machine
    if not os.path.exists(f'{D}/{f:04d}.png') and time.time()-T0<LIMITE: rendu(0,spp,[f],MODE)
m=[f for f in range(924) if not os.path.exists(f'{D}/{f:04d}.png')]; dit('IMAGES MANQUANTES',len(m),m[:30])
if not SEC: sh(f'bash {R}/perso/montage.sh {D} {OUT}/ulysse_final.mp4'); sh(f'ls -l {OUT}; du -sh {D}')
