from django.core.management.utils import get_random_secret_key

from .base import *

# A stable key keeps admin sessions valid across container restarts. If none is
# provided we fall back to a random one (sessions then reset on every restart).
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or get_random_secret_key()
DEBUG = False

env_hosts = [host.strip() for host in os.environ.get("ALLOWED_HOSTS", "").split(",") if host.strip()]
local_hosts = ["127.0.0.1", "localhost"]
ALLOWED_HOSTS = local_hosts + env_hosts
CSRF_TRUSTED_ORIGINS = ["http://" + h for h in local_hosts] + ["https://" + h for h in env_hosts]

# TLS is terminated by nginx in front of the container.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
