"""Settings shared by every environment (development, tests and production).

Values that change between environments are read from environment variables
with the helpers in config/env.py. Development-only defaults are clearly
marked; production (config/settings/prod.py) refuses to start without the
real values.
"""

from datetime import timedelta
from pathlib import Path

from config.env import read_bool, read_int, read_list, read_text

# News reading and social platform settings live in their own files.
# Django reads these names from this module, so they look unused.
from config.settings.jobs import CELERY_BEAT_SCHEDULE  # noqa: F401
from config.settings.news import (  # noqa: F401
    GITHUB_SEARCH_URL,
    HACKERNEWS_SEARCH_URL,
    NEWS_DAILY_REQUEST_CAPS,
    NEWS_USER_AGENT,
)
from config.settings.social import (  # noqa: F401
    FRONTEND_URL,
    LINKEDIN_API_VERSION,
    PUBLIC_API_URL,
    SOCIAL_API_URLS,
    SOCIAL_APPS,
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Development-only default. Production must set DJANGO_SECRET_KEY.
SECRET_KEY = read_text("DJANGO_SECRET_KEY", "dev-only-insecure-secret-key-change-me")
DEBUG = False
ALLOWED_HOSTS = read_list("DJANGO_ALLOWED_HOSTS", ["localhost", "127.0.0.1"])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "core",
    "accounts",
    "quotas",
    "notifications",
    "credentials",
    "social",
    "newsroom",
    "planning",
    "studio",
    "publishing",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# The database. Development defaults match docker-compose.yml (port 5433).
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": read_text("POSTGRES_DB", "ai_content_automator"),
        "USER": read_text("POSTGRES_USER", "automator"),
        "PASSWORD": read_text("POSTGRES_PASSWORD", "automator-dev-password"),
        "HOST": read_text("POSTGRES_HOST", "localhost"),
        "PORT": read_int("POSTGRES_PORT", 5433),
    }
}

# Users log in with their email address (see accounts/models.py).
AUTH_USER_MODEL = "accounts.User"

VALIDATORS_MODULE = "django.contrib.auth.password_validation."
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": VALIDATORS_MODULE + "UserAttributeSimilarityValidator"},
    {"NAME": VALIDATORS_MODULE + "MinimumLengthValidator"},
    {"NAME": VALIDATORS_MODULE + "CommonPasswordValidator"},
    {"NAME": VALIDATORS_MODULE + "NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Uploaded and generated files, such as poster images.
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Demo mode swaps every outside service (AI models, news sources and social
# media) for built-in fakes, so the whole pipeline runs with no API keys.
# Everything made in demo mode is labelled demo_mode: true (ADR-014).
DEMO_MODE = read_bool("DEMO_MODE", False)
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# The REST API. Every endpoint needs a logged-in user unless it says otherwise.
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "core.errors.problem_details_handler",
    "DEFAULT_THROTTLE_CLASSES": ["rest_framework.throttling.UserRateThrottle"],
    "DEFAULT_THROTTLE_RATES": {
        "user": "120/minute",
        "auth": "10/minute",
        # Every page load refreshes the login, and the refresh cookie cannot
        # be guessed, so this limit only stops runaway loops.
        "auth_refresh": "60/minute",
        # Testing a key calls the provider, which may cost the user money.
        "credential_test": "10/minute",
    },
}

SPECTACULAR_SETTINGS = {
    "TITLE": "AI Content Automator API",
    "DESCRIPTION": "Finds news, makes posters with AI, reviews them and posts them.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    # Several tables have a "status" field with different choices. These
    # give each set of choices its own clear name in the API description.
    "ENUM_NAME_OVERRIDES": {
        "PostStatusEnum": "studio.models.STATUS_CHOICES",
        "PublicationStatusEnum": "publishing.models.STATUS_CHOICES",
        "SocialAccountStatusEnum": "social.models.STATUS_CHOICES",
    },
}

# Login tokens. The short-lived access token travels in the Authorization
# header; the long-lived refresh token lives in an httpOnly cookie (ADR-009).
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
}
REFRESH_COOKIE_NAME = "refresh_token"
REFRESH_COOKIE_PATH = "/api/v1/auth/"
REFRESH_COOKIE_SECURE = read_bool("REFRESH_COOKIE_SECURE", True)
REFRESH_COOKIE_SAMESITE = "Lax"
# Requests that use the refresh cookie must also send this header. A plain
# form on another website cannot add custom headers, so this blocks
# cross-site request forgery against the cookie.
REQUIRED_AUTH_HEADER = "X-Requested-By"

# Which frontend websites may call this API with cookies.
CORS_ALLOWED_ORIGINS = read_list(
    "CORS_ALLOWED_ORIGINS", ["http://localhost:3000", "http://localhost:5173"]
)
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = [
    "accept",
    "authorization",
    "content-type",
    "idempotency-key",
    "x-requested-by",
]

# Who may create an account: "invite" (default), "open" or "closed".
REGISTRATION_MODE = read_text("REGISTRATION_MODE", "invite")

# Users can point a provider at their own address (base_url). To stop that
# being used to reach machines inside our network (SSRF), addresses that
# lead to private, loopback or link-local IPs are refused. Turn this on only
# to reach a model server on your own machine, such as Ollama.
ALLOW_PRIVATE_PROVIDER_URLS = read_bool("ALLOW_PRIVATE_PROVIDER_URLS", False)

# Key used to encrypt saved API keys and tokens. Development-only default;
# production must set ENCRYPTION_KEY to its own secret key.
ENCRYPTION_KEY = read_text(
    "ENCRYPTION_KEY", "Z6DcUdGvq7hahOLqQS_y74vpYJFRZ78viVdYOCJC9ZQ="
)

# Background jobs. Development default matches docker-compose.yml (port 6380).
CELERY_BROKER_URL = read_text("CELERY_BROKER_URL", "redis://localhost:6380/0")
# Publishing and token jobs get their own queue and worker
# (docker-compose.yml, worker-publish), so a burst of posts being made can
# never delay a post that is due to go out.
CELERY_TASK_ROUTES = {
    "publishing.tasks.*": {"queue": "publish"},
    "social.tasks.*": {"queue": "publish"},
}

# The shared cache: rate-limit counters and robots.txt rules. It lives in
# Redis so every web and worker process counts and remembers together.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": read_text("CACHE_URL", "redis://localhost:6380/1"),
    }
}
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TIMEZONE = "UTC"

# httpx writes every request's full address to the log at INFO level. Some
# platforms (Facebook's token exchange) put secrets in the address, so those
# lines must never be logged. Warnings and errors still are.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "loggers": {
        "httpx": {"level": "WARNING"},
        "httpcore": {"level": "WARNING"},
    },
}
