from django.core.management.utils import get_random_secret_key

from .base import *

SECRET_KEY = get_random_secret_key()
DEBUG = False

ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "127.0.0.1").split()
CSRF_TRUSTED_ORIGINS = os.environ.get("ALLOWED_HOSTS", "127.0.0.1").split()