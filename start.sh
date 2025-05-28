#!/bin/bash
set -e

# Set defaults (can override via -e)
: "${DJANGO_SETTINGS_MODULE:=AthanWebsite.settings.production}"

export DJANGO_SETTINGS_MODULE
export ALLOWED_HOSTS

echo "Collecting static files..."
python manage.py collectstatic --noinput --clear

echo "Applying database migrations..."
python manage.py migrate --noinput

echo "Running custom site initialization..."
python manage.py init_site

echo "Creating superuser if env vars set..."
python manage.py createsuperuser --noinput || true

echo "Starting Gunicorn..."
gunicorn AthanWebsite.wsgi:application --bind 0.0.0.0:8000
