#!/usr/bin/env bash
# À exécuter SUR softlink-cloud-01 en tant que softlinkadmin (sudo requis).
# Crée l'UID/GID 1500 et l'arborescence des médias. Aucune donnée existante n'est modifiée.
set -euo pipefail
BASE=/srv/softlink/fahimta/media

echo "== 1. Disponibilité de l'UID/GID 1500"
if getent group 1500 >/dev/null && [ "$(getent group 1500 | cut -d: -f1)" != "fahimta-media" ]; then
  echo "ERREUR : le GID 1500 est déjà pris par '$(getent group 1500 | cut -d: -f1)'. Choisir un autre GID (ex. 1600) et adapter Dockerfile + compose."; exit 1; fi
if getent passwd 1500 >/dev/null && [ "$(getent passwd 1500 | cut -d: -f1)" != "fahimta-media" ]; then
  echo "ERREUR : l'UID 1500 est déjà pris par '$(getent passwd 1500 | cut -d: -f1)'."; exit 1; fi
echo "   UID/GID 1500 libres (ou déjà fahimta-media)."

echo "== 2. Compatibilité conteneurs : utilisateurs déjà utilisés par les conteneurs en cours"
docker ps -q | xargs -r docker inspect --format '{{.Name}} user={{if .Config.User}}{{.Config.User}}{{else}}(défaut/root){{end}}' || true

echo "== 3. Groupe et utilisateur système"
getent group fahimta-media >/dev/null || sudo groupadd -g 1500 fahimta-media
getent passwd fahimta-media >/dev/null || sudo useradd -u 1500 -g 1500 -M -s /usr/sbin/nologin fahimta-media
sudo usermod -aG fahimta-media softlinkadmin     # dépôt de fichiers par scp (reconnexion SSH nécessaire)

echo "== 4. Arborescence"
sudo mkdir -p "$BASE"/public/{images,illustrations,schemas,documents,profiles} "$BASE"/private/{documents,uploads,profiles}
sudo chown -R 1500:1500 /srv/softlink/fahimta
sudo find "$BASE" -type d -exec chmod 2750 {} +
sudo chmod 0755 /srv/softlink/fahimta /srv/softlink/fahimta/media   # traversée seulement
echo "== 5. Résultat"
ls -ld /srv/softlink/fahimta "$BASE" "$BASE"/public "$BASE"/private "$BASE"/public/images
df -h /srv | tail -1
