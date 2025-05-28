docker run -d --name name \
    -e DJANGO_SUPERUSER_USERNAME= \
    -e DJANGO_SUPERUSER_EMAIL= \
    -e DJANGO_SUPERUSER_PASSWORD= \
    -e DJANGO_SETTINGS_MODULE=AthanWebsite.settings.production \
    -e ALLOWED_HOSTS= \
    -p 8000:8000 \
    prayer-wagtail
