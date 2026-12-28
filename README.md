# Ulysse et les douze haches

Rendu « argile blanche » sous Blender 5.3 (Cycles) : Ulysse bande son arc devant douze paires de haches croisées, dans un temple dorique, avec le film de 40 secondes qui va avec.

| Dossier | Contenu |
|---|---|
| `perso/scene.blend` | la scène complète (Git LFS, environ 1 Go) |
| `perso/film.py`, `perso/geste.py`, `perso/doigts.py` | le film, le geste du tir (buste, épaule, coude, collision avec l'armure) et la main qui s'ouvre |
| `perso/film.sh`, `perso/montage.sh`, `perso/son.py` | calcul de toutes les images, montage, bande-son provisoire |
| `perso/chaine.sh` et les scripts `c*.py`, `temple.py`, `exterieur.py`, `paysage.py`… | construction de la scène, étape par étape |
| `perso/essais/` | contrôles du geste et des contacts bras/armure |
| `hunyuan/`, `mains_scan/`, `references/` | modèles de départ, scan de main, images de référence |

## Lancer le film

```bash
git lfs pull
cd perso
python3 nuages.py 7200 25 ciel_b.npy      # ciel, absent du dépôt (numpy requis)
bash film.sh $PWD/film/brouillon 576 4 2  # dossier, largeur, échantillons, une image sur deux
bash montage.sh $PWD/film/brouillon $PWD/film/ulysse.mp4
```

Les scripts contiennent le chemin absolu `/home/user/scene-blender-d-ulysse-aux-haches`. Ailleurs, le remplacer :

```bash
grep -rlI /home/user/scene-blender-d-ulysse-aux-haches --include=*.py --include=*.sh . | xargs sed -i "s#/home/user/scene-blender-d-ulysse-aux-haches#$PWD#g"
```

Les `.blend` intermédiaires ne sont pas dans le dépôt : `chaine.sh` ne peut donc pas repartir de zéro, mais `scene.blend` suffit pour les images et le film.

## Crédits

Main : scan Artec 3D, licence CC BY 3.0 (`mains_scan/LICENCE_main_Artec_CC-BY-3.0.txt`), modifié (squelette et pose). Volumes de départ du personnage : Hunyuan3D.

## Matières réelles

`perso/film.py` pose par défaut de vraies matières (pierre, herbe, bois, cuir, laine, métal, ciel) grâce à `perso/matieres.py`. Pour la version blanche sans texture : `ARGILE=1 blender -b scene.blend -P film.py -- …`. `scene.blend` n'est jamais modifiée.
Les photos de `perso/textures/` et le ciel viennent de [Poly Haven](https://polyhaven.com), licence CC0. Images d'exemple dans `perso/rendus_reels/`.
