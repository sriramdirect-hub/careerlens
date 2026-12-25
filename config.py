import os
import secrets
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _flag(name):
    return os.getenv(name, "").strip().lower() in ("1", "true", "yes")


_db_config = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "careerlens"),
}

# Cloud databases such as TiDB Cloud need an encrypted connection.
# Set DB_SSL=true to turn it on (leave it off on your own computer).
if _flag("DB_SSL"):
    _db_config.update({
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
        "ssl_ca": os.getenv("DB_SSL_CA", "/etc/ssl/certs/ca-certificates.crt"),
        "use_pure": True,
    })


_secret = os.getenv("SECRET_KEY", "").strip()
if _secret in ("", "dev-key"):
    if _flag("PRODUCTION"):
        raise RuntimeError("Set SECRET_KEY before running in production.")
    _secret = secrets.token_hex(32)  # local use: logins reset when the app restarts
if _flag("PRODUCTION") and not os.getenv("APP_BASE_URL", "").strip():
    raise RuntimeError("Set APP_BASE_URL to your site's address before running in production.")


class Config:
    SECRET_KEY = _secret
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    ALLOWED_EXTENSIONS = {"pdf"}
    DB_CONFIG = _db_config