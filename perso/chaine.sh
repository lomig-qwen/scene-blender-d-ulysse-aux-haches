#!/bin/bash
# refait les etapes c$1..c5
cd /home/user/scene-blender-d-ulysse-aux-haches/perso; for i in $(seq $1 5); do p=$((i-1)); in=s$p; [ $p = 0 ] && in=pose; out=; blender -b --python-exit-code 1 $in.blend -P c$i.py 2>&1 | grep -E "Error|error|line [0-9]|TROUS|PAUP|MENTON|MOUST|FRONT|LIBRE|LISERE|ENCOLURE"; done
blender -b --python-exit-code 1 scene.blend -P c6.py 2>&1 | grep -E 'PAIRE|Error'
blender -b --python-exit-code 1 scene.blend -P temple.py 2>&1 | grep -E 'TEMPLE|Error'
blender -b --python-exit-code 1 scene.blend -P exterieur.py 2>&1 | grep -E 'EXT|Error'
blender -b --python-exit-code 1 scene.blend -P neutralise.py 2>&1 | grep -E 'NEUTRE|Error'
blender -b --python-exit-code 1 scene.blend -P paysage.py 2>&1 | grep -E 'PAYS|Error'
for z in "-60 a" "25 b"; do set -- $z; [ -e ciel_$2.npy ] || ${PYTHON:-python3} nuages.py 7200 $1 ciel_$2.npy; done
blender -b scene.blend -P arc_droite.py
