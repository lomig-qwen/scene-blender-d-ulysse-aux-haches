#!/bin/bash
# voir.sh <blend> <sortie> <colonnes> zone:angle ... : vues neutres 600 px + planche
G=/tmp; b=$1; s=$2; c=$3; shift 3; rm -f $G/n/v_*; mkdir -p $G/n/v; blender -b /home/user/scene-blender-d-ulysse-aux-haches/perso/$b.blend -P /home/user/scene-blender-d-ulysse-aux-haches/perso/neutre.py -- $G/n/v ${PX:-640} ${EC:-10} "$@" 2>&1 | grep -E "Error|error"
cd $G; k313/bin/python pl.py n/v n/$s.png $c $(echo "$@" | tr ':' '_')
