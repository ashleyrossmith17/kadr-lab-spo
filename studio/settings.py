import os
from pathlib import Path
from dotenv import load_dotenv
import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    raise ImproperlyConfigured('Задайте DJANGO_SECRET_KEY в .env')
DEBUG = os.getenv('DJANGO_DEBUG','False').lower() == 'true'
ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS','127.0.0.1,localhost').split(',')
CSRF_TRUSTED_ORIGINS = list(filter(None,os.getenv('DJANGO_CSRF_TRUSTED_ORIGINS','').split(',')))
if os.getenv('RENDER_EXTERNAL_HOSTNAME'):
    host = os.environ['RENDER_EXTERNAL_HOSTNAME']
    ALLOWED_HOSTS.append(host)
    CSRF_TRUSTED_ORIGINS.append('https://'+host)
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO','https')
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    if not os.getenv('DATABASE_URL'):
        raise ImproperlyConfigured('Render requires DATABASE_URL')
INSTALLED_APPS = ['django.contrib.'+x for x in ('auth','contenttypes','sessions','messages','staticfiles')] + ['rest_framework','rental']
MIDDLEWARE = [
 'django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware',
 'django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware',
 'django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware',
 'django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'studio.urls'
TEMPLATES = [dict(BACKEND='django.template.backends.django.DjangoTemplates',APP_DIRS=True,
 OPTIONS={'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']})]
WSGI_APPLICATION = 'studio.wsgi.application'
DATABASES = {'default':dj_database_url.parse(os.environ['DATABASE_URL']) if os.getenv('DATABASE_URL') else {'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3','OPTIONS':{'transaction_mode':'IMMEDIATE'}}}
REST_FRAMEWORK = {'DEFAULT_AUTHENTICATION_CLASSES':['rest_framework.authentication.SessionAuthentication'],'DEFAULT_PERMISSION_CLASSES':['rest_framework.permissions.IsAuthenticated'],'DEFAULT_RENDERER_CLASSES':['rest_framework.renderers.JSONRenderer']}
LANGUAGE_CODE = 'ru'
TIME_ZONE = 'Europe/Moscow'
USE_TZ = True
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR/'staticfiles'
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = LOGIN_URL
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.'+v} for v in ['MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator']]
