#!/bin/bash
# montage.sh <dossier d'images> <sortie.mp4> : une image manquante est remplacee par la precedente
cd "$1"; python3 - <<'P'
import glob,os
F=sorted(int(f[:4]) for f in glob.glob('????.png')); G=F+[924]; L=[]
for f,g in zip(F,G[1:]): L+=[f]*(g-(f if L else 0))
open('/tmp/liste.txt','w').write(''.join(f"file '{os.getcwd()}/{f:04d}.png'\nduration 0.0416667\n" for f in L)); print('images',len(F),'trous',[(a,b) for a,b in zip(F,G[1:]) if b-a>2],'total',len(L))
P
ffmpeg -v error -y -f concat -safe 0 -i /tmp/liste.txt -i /home/user/scene-blender-d-ulysse-aux-haches/perso/film/son.wav -vf "fps=24,${LARG:+scale=$LARG:-2:flags=lanczos,}fade=in:0:18,fade=out:894:28,format=yuv420p" -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 192k -movflags +faststart -t 38.5 "$2" && ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv "$2"
