#!/usr/bin/env bash
# Contrôle HTTP + SHA-256 de TOUTES les images, via l'adresse publique (ou un test local).
# Usage : ./03_verifier_http.sh https://myfahimta.com ~/migration/medias/manifeste_deploiement_images.sha256
set -uo pipefail
BASE="${1:?URL de base}"; MAN="${2:?manifeste}"; ok=0; ko=0; T=$(mktemp)
while read -r h f; do
  f=${f#\*}; u=$(printf '%s' "$f" | sed 's/ /%20/g; s/(/%28/g; s/)/%29/g')
  code=$(curl -s -o "$T" -w '%{http_code}' "$BASE/$u"); s=$(sha256sum "$T" | cut -d' ' -f1)
  if [ "$code" = 200 ] && [ "$s" = "$h" ]; then ok=$((ok+1)); else ko=$((ko+1)); echo "ECART $f http=$code"; fi
done < "$MAN"; rm -f "$T"
echo "conformes=$ok ecarts=$ko"; [ "$ko" = 0 ]
