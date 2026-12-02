from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent
env = environ.Env(
    DJANGO_DEBUG=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("DJANGO_SECRET_KEY", default="")
DEBUG = env.bool("DJANGO_DEBUG", default=False)
if not SECRET_KEY and not DEBUG:
    raise RuntimeError("DJANGO_SECRET_KEY must be configured when DEBUG is false.")

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])

SUPABASE_URL = env("SUPABASE_URL", default="https://unygwjayhkutkuciethp.supabase.co").rstrip("/")
SUPABASE_JWKS_URL = env(
    "SUPABASE_JWKS_URL",
    default=f"{SUPABASE_URL}/auth/v1/.well-known/jwks.json",
)
SUPABASE_JWT_ISSUER = env(
    "SUPABASE_JWT_ISSUER",
    default=f"{SUPABASE_URL}/auth/v1",
)
SUPABASE_JWT_AUDIENCE = env("SUPABASE_JWT_AUDIENCE", default="authenticated")

# Supabase Auth Admin API: this key is server-only and must never reach browser code.
SUPABASE_SERVICE_ROLE_KEY = env("SUPABASE_SERVICE_ROLE_KEY", default="")
SUPABASE_INVITE_REDIRECT_URL = env("SUPABASE_INVITE_REDIRECT_URL", default="")

# Victor connects to the private HIF REST gateway. Never expose its bearer key to browsers.
VICTOR_HIF_URL = env("VICTOR_HIF_URL", default="")
VICTOR_HIF_API_KEY = env("VICTOR_HIF_API_KEY", default="")

# Explicit allow-list only. Do not use wildcard origins with bearer-token APIs.
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
CORS_ALLOW_CREDENTIALS = False

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "health",
    "authentication",
    "pilot",
]
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]
ROOT_URLCONF = "zirconai_backend.urls"
WSGI_APPLICATION = "zirconai_backend.wsgi.application"

# Existing Supabase schema is authoritative. Django connects server-side;
# do not run migrate against existing business tables until ownership is mapped.
DATABASES = {
    "default": env.db("DATABASE_URL", default="sqlite:///db.sqlite3"),
}
DATABASES["default"]["CONN_MAX_AGE"] = 60
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    DATABASES["default"]["ATOMIC_REQUESTS"] = True
    DATABASES["default"].setdefault("OPTIONS", {})
    DATABASES["default"]["OPTIONS"].setdefault("sslmode", "require")
elif not DEBUG:
    raise RuntimeError("Production requires PostgreSQL; SQLite is development-only.")

if not DEBUG and DATABASES["default"].get("USER", "") not in {
    "zirconai_backend_login",
    "zirconai_backend_login.unygwjayhkutkuciethp",
}:
    raise RuntimeError(
        "Production DATABASE_URL must use the dedicated zirconai_backend_login role."
    )

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "authentication.supabase.SupabaseJWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "UNAUTHENTICATED_USER": None,
}

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Europe/Paris"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SECURE_CONTENT_TYPE_NOSNIFF = True
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
