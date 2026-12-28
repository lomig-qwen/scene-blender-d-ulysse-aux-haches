# essai.sh <dossier> <largeur> <ech.> lots...
python3 - "$@" <<'P'
import subprocess,sys,resource
for l in sys.argv[4:]:
    p=subprocess.run(['timeout','400','blender','-b','/home/user/scene-blender-d-ulysse-aux-haches/perso/scene.blend','-P','/home/user/scene-blender-d-ulysse-aux-haches/perso/film.py','--',*sys.argv[1:4],l],capture_output=True,text=True)
    print('\n'.join(x for x in (p.stdout+p.stderr).splitlines() if x.startswith('FILM') and 's ' in x or 'rror' in x or 'line' in x),'code',p.returncode,'pic Go',round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1e6,1),flush=True)
P
