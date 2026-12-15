# FAHIMTA backend (Django + gunicorn) — image pour Coolify / Softlink Cloud.
# Le même image sert le web et, plus tard, les workers (commande différente).
FROM python:3.14-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# curl : requis par la sonde de disponibilité de Coolify (GET /api/sante/, qui vérifie aussi PostgreSQL).
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

# UID/GID 1500 = propriétaire du volume média (/srv/softlink/fahimta/media).
RUN groupadd --gid 1500 fahimta \
 && useradd --uid 1500 --gid 1500 --no-create-home --shell /usr/sbin/nologin fahimta

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# collectstatic au build : valeurs factices, uniquement pour importer les
# réglages (aucune connexion base de données, aucun secret réel dans l'image).
RUN SECRET_KEY=build-only DATABASE_URL=sqlite:////tmp/build.sqlite3 \
    python manage.py collectstatic --noinput \
 && rm -f /tmp/build.sqlite3 \
 && mkdir -p /media/public /media/private \
 && chown -R 1500:1500 /media /app/staticfiles

ENV MEDIA_ROOT=/media/public \
    MEDIA_PRIVATE_ROOT=/media/private \
    MEDIA_URL=/media/ \
    PORT=8000

USER 1500:1500
EXPOSE 8000
VOLUME ["/media"]

# Équivalent de la ligne `web:` du Procfile. `migrate` n'est PAS lancé ici :
# il est exécuté à part avec le compte fahimta_migration (voir le guide).
# COMMANDE_PROCESSUS (optionnelle) remplace le serveur web : une seconde application Coolify construite avec ce même Dockerfile
# y met par ex. `python manage.py traiter_taches_ia` pour en faire un worker. Absente (cas du backend) : gunicorn, comme avant.
CMD ["sh", "-c", "if [ -n \"$COMMANDE_PROCESSUS\" ]; then exec $COMMANDE_PROCESSUS; fi; exec gunicorn config.wsgi --bind 0.0.0.0:${PORT} --workers ${WEB_CONCURRENCY:-2} --worker-class gthread --threads 4 --timeout 55 --graceful-timeout 25 --max-requests 1000 --max-requests-jitter 100 --access-logfile -"]
