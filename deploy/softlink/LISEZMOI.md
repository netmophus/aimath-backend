# Déploiement Softlink Cloud (Coolify)

- `serveur_fichiers/` : nginx en lecture seule pour `/images/` et `/media/` (dossier public du volume média), avec repli vers le frontend.
- `docker-compose.fichiers.yml` : à utiliser dans Coolify (application Docker Compose). Monte uniquement `/srv/softlink/fahimta/media/public`.
- `scripts_serveur/` : préparation du serveur (UID/GID 1500, dossiers), installation et contrôle SHA-256 des images.

Le `Dockerfile` du backend est à la racine du dépôt backend, celui du frontend à la racine du dépôt frontend. Aucun secret ici : les variables se définissent dans Coolify.
