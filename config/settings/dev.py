from .base import *  # noqa: F401,F403
from .base import env_bool, env_list, os


SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
    "django-insecure-d=ndo4lbxj1$16%x#l-%w^gl*q7i^eu^zm+3*055(zqjck0m8=",
)
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", ["127.0.0.1", "localhost"])

SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

