#!/usr/bin/env bash
# À exécuter SUR le serveur après le scp (voir le guide). Vérifie, installe, revérifie.
set -euo pipefail
SRC=~/migration/medias
DEST=/srv/softlink/fahimta/media/public
cd "$SRC"

echo "== 1. Intégrité de l'archive reçue"
sha256sum -c images_publiques_20261211.tar.gz.sha256

echo "== 2. Extraction dans un dossier temporaire et contrôle fichier par fichier"
rm -rf "$SRC/extrait" && mkdir "$SRC/extrait"
tar -xzf images_publiques_20261211.tar.gz -C "$SRC/extrait"
( cd "$SRC/extrait" && sha256sum -c "$SRC/manifeste_deploiement_images.sha256" --quiet ) && echo "   530 fichiers conformes avant installation"

echo "== 3. Installation (rien n'est supprimé dans la destination)"
sudo rsync -a --chown=1500:1500 --chmod=D2750,F640 "$SRC/extrait/images/" "$DEST/images/"

echo "== 4. Contrôle après installation"
( cd "$DEST" && sudo sha256sum -c "$SRC/manifeste_deploiement_images.sha256" --quiet ) && echo "   530 fichiers conformes dans $DEST/images"
echo "   fichiers : $(sudo find "$DEST/images" -type f | wc -l) (attendu 530)"
echo "   hors 1500:1500 : $(sudo find "$DEST" ! -user 1500 -o ! -group 1500 | wc -l) (attendu 0)"
