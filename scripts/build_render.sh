#!/usr/bin/env bash
set -euo pipefail

python -m pip install -r requirements-render.txt

python manage.py check --deploy

# Generar el CSS de Tailwind antes de recopilar estáticos.
python manage.py tailwind build

# Detener el build si no se generó el archivo esperado.
test -f theme/static/css/dist/styles.css

python manage.py collectstatic --noinput