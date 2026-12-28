#!/bin/bash
# film.sh <dossier> <largeur> <ech.> <pas> : tout le film, partie par partie ; relancer reprend ou il s'est arrete. L'instant du tir (820-880) est toujours a 24 images/s
# l'entree (220-366) est la partie la plus lourde (14 Go) et sa memoire gonfle d'image en image : un processus neuf toutes les 8 images
cd /home/user/scene-blender-d-ulysse-aux-haches/perso; P=${4:-1}; L="366-820:$P,820-840 840-880,880-960:$P 0-220:$P"; for((i=220;i<366;i+=8*P)); do j=$((i+8*P)); L="$L $i-$((j<366?j:366)):$P"; done
manque(){ python3 - "$1" "$2" <<'Q'
import sys,os
F=[f for s in sys.argv[2].split(',') for r,_,p in [s.partition(':')] for f in range(*map(int,r.split('-')),int(p or 1))]; print(sum(not os.path.exists(f'{sys.argv[1]}/{f:04d}.png') for f in F))
Q
}
T=0; for q in $L; do for k in 1 2 3; do [ "$(manque $1 $q)" = 0 ] && break; [ $k -gt 1 ] && echo "FILM reprise $q"; blender -b scene.blend -P film.py -- $1 $2 $3 $q > /tmp/film_$$.log 2>&1; grep -E "^FILM|rror" /tmp/film_$$.log; done; T=$((T+$(manque $1 $q))); done; rm -f /tmp/film_$$.log; echo "FILM FINI, images manquantes : $T"; [ $T = 0 ]
