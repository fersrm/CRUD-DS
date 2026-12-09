#!/usr/bin/env bash
set -euo pipefail
# Laboratorio de una instancia. Revisar compatibilidad y respaldo antes de cambiar esquema.
python manage.py migrate --noinput
python scripts/bootstrap_admin.py
exec gunicorn core.wsgi:application --bind "0.0.0.0:${PORT:-10000}" --workers 1 --timeout 90
