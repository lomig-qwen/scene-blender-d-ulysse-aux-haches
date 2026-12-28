#!/bin/bash
# essai rapide sur une paire : modele + 4 vues
cd /home/user/scene-blender-d-ulysse-aux-haches/perso; G=/tmp
TEST=1 blender -b --python-exit-code 1 scene_haches_doubles.blend -P c6.py 2>&1 | grep -E "PAIRE|Error|line [0-9]"
rm -f $G/n/o/*; blender -b test.blend -P seulevue.py -- $G/n/o ${T:-800} 12 $@ 2>&1 | grep -i error; $G/k313/bin/python $G/m.py
