from django.core.management.utils import get_random_secret_key

from .base import *

SECRET_KEY = get_random_secret_key()
DEBUG = False

env_hosts = [host.strip() for host in os.environ.get("ALLOWED_HOSTS", "").split(",")]
local_hosts = ["127.0.0.1", "localhost"]
ALLOWED_HOSTS = local_hosts + env_hosts
CSRF_TRUSTED_ORIGINS = ["http://" + h for h in local_hosts] + ["https://" + h for h in env_hosts]
