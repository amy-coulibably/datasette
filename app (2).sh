#!/usr/bin/env bash
# Datasette dans une Domino App : publie base.db en lecture seule (interface web + API JSON).
# Fichiers attendus à la racine du projet : app.sh, base.db (metadata.yml facultatif)
set -e
cd "$(dirname "$0")"

DB="${SQLITE_PATH:-base.db}"
if [ ! -f "$DB" ]; then
  echo "ERREUR : base de données introuvable : $DB" >&2
  exit 1
fi

# Installation : adaptez à votre voie habituelle (miroir PyPI ou dossier wheels/)
python -c "import datasette" 2>/dev/null || pip install --user -q "datasette==0.65.6"

# Préfixe d'URL Domino : Datasette exige qu'il commence et finisse par "/"
BASE_URL="/${DOMINO_RUN_HOST_PATH#/}"
BASE_URL="${BASE_URL%/}/"

ARGS=(serve -i "$DB" --host 0.0.0.0 --port 8888
  --setting base_url "$BASE_URL"
  --setting sql_time_limit_ms 10000      # durée maximale d'une requête (ms)
  --setting max_returned_rows 1000       # lignes renvoyées au maximum
  --setting allow_download off)          # pas de téléchargement du fichier .db entier
[ -f metadata.yml ] && ARGS+=(--metadata metadata.yml)

echo "Datasette : $DB servi sous $BASE_URL"
exec python -m datasette "${ARGS[@]}"
