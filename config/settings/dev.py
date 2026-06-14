"""
VocabVault – Development Settings
----------------------------------
Local overrides. Never commit real secrets.
"""
from .base import *
from urllib.parse import urlparse, parse_qsl
import os

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

_db_url = os.getenv("DATABASE_URL")

if _db_url:
    _parsed = urlparse(_db_url)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": _parsed.path.lstrip("/"),
            "USER": _parsed.username,
            "PASSWORD": _parsed.password,
            "HOST": _parsed.hostname,
            "PORT": _parsed.port or 5432,
            "OPTIONS": dict(parse_qsl(_parsed.query)),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }