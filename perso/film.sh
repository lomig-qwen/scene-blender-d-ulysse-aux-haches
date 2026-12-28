#!/bin/bash
# film.sh <dossier> <largeur> <ech.> <pas> : tout le film, partie par partie ; relancer reprend ou il s'est arrete. L'instant du tir (820-880) est toujours a 24 images/s
cd /home/user/scene-blender-d-ulysse-aux-haches/perso; P=${4:-1}
for q in "366-820:$P,820-840" "840-880,880-960:$P" "0-220:$P" "$((P==1?220:220))-366:$P"; do for k in 1 2 3; do blender -b scene.blend -P film.py -- $1 $2 $3 $q > /tmp/film_$$.log 2>&1; r=$?; grep -E "^FILM|rror" /tmp/film_$$.log; [ $r = 0 ] && break; echo "FILM reprise $q"; done; done; rm -f /tmp/film_$$.log; echo FILM FINI
