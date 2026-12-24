from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/

SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
LOGIN_PATH = os.environ["LOGIN_PATH"]
ADMIN_PATH = os.environ["ADMIN_PATH"]

ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]

PRODUCTION = os.getenv('PRODUCTION', 'False').lower() == 'true'

if PRODUCTION:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600

# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'main',
    'django_cleanup.apps.CleanupConfig',
]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'portofolio.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # additional template directory searched by render()
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.template.context_processors.debug',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'portofolio.wsgi.application'


# Database configuration
if PRODUCTION:
    database_url = os.getenv("DATABASE_URL", "").strip()
    schema = os.getenv("SCHEMA", "public").strip()

    if database_url:
        parsed_db = urlparse(database_url)
        query = parse_qs(parsed_db.query)
        db_options = {
            "sslmode": query.get("sslmode", ["require"])[0],
        }
        # Only pass search_path when using a custom schema (Neon poolers reject startup options for public)
        if schema and schema != "public":
            db_options["options"] = f"-c search_path={schema}"

        DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": parsed_db.path.lstrip("/"),
                "USER": unquote(parsed_db.username or ""),
                "PASSWORD": unquote(parsed_db.password or ""),
                "HOST": parsed_db.hostname or "",
                "PORT": str(parsed_db.port or 5432),
                "CONN_MAX_AGE": 0,
                "OPTIONS": db_options,
            }
        }
    else:
        db_options = {}
        if schema and schema != "public":
            db_options["options"] = f"-c search_path={schema}"
        DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": os.getenv("DB_NAME"),
                "USER": os.getenv("DB_USER"),
                "PASSWORD": os.getenv("DB_PASSWORD"),
                "HOST": os.getenv("DB_HOST"),
                "PORT": os.getenv("DB_PORT", "5432"),
                "CONN_MAX_AGE": 0,
                "OPTIONS": db_options,
            }
        }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Jakarta'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
WHITENOISE_USE_FINDERS = True

# Media storage (local filesystem in dev; S3-compatible storage in production)
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

if PRODUCTION:
    s3_endpoint = os.getenv("AWS_ENDPOINT_URL_S3", "").strip()
    s3_access_key = os.getenv("AWS_ACCESS_KEY_ID", "").strip()
    s3_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY", "").strip()
    s3_region = os.getenv("AWS_REGION", "").strip() or None
    s3_bucket = os.getenv("S3_BUCKET", "").strip()
    s3_custom_domain = os.getenv("AWS_S3_CUSTOM_DOMAIN", "").strip().removeprefix("https://").removeprefix("http://").rstrip("/")

    if s3_bucket and s3_access_key and s3_secret_key:
        INSTALLED_APPS.append("storages")

        s3_options = {
            "bucket_name": s3_bucket,
            "access_key": s3_access_key,
            "secret_key": s3_secret_key,
            "region_name": s3_region,
            "endpoint_url": s3_endpoint or None,
            "default_acl": None,
            "file_overwrite": False,
            "signature_version": "s3v4",
            "addressing_style": "path" if s3_endpoint else "virtual",
        }

        # Auto-derive Supabase public object URL domain so <img> tags work without expiring signatures
        parsed_endpoint = urlparse(s3_endpoint) if s3_endpoint else None
        endpoint_host = (parsed_endpoint.hostname or "") if parsed_endpoint else ""

        if s3_custom_domain:
            s3_options["custom_domain"] = s3_custom_domain
            s3_options["querystring_auth"] = False
            MEDIA_URL = f"https://{s3_custom_domain}/"
        elif endpoint_host.endswith(".supabase.co"):
            project_ref = endpoint_host.removesuffix(".storage.supabase.co").removesuffix(".supabase.co")
            supabase_public_domain = f"{project_ref}.supabase.co/storage/v1/object/public/{s3_bucket}"
            s3_options["custom_domain"] = supabase_public_domain
            s3_options["querystring_auth"] = False
            MEDIA_URL = f"https://{supabase_public_domain}/"
        else:
            # Generic S3 / R2 / Tigris without a custom public domain: use signed URLs so images still render
            s3_options["querystring_auth"] = True

        STORAGES["default"] = {
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": s3_options,
        }
