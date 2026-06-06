#!/usr/bin/env sh
set -e

python manage.py migrate --noinput
python manage.py seed_demo

exec gunicorn config.wsgi:application \
  --bind "${GUNICORN_BIND:-:8000}" \
  --workers "${GUNICORN_WORKERS:-2}" \
  --timeout "${GUNICORN_TIMEOUT:-60}"
