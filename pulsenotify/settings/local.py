import os

from .base import *  # noqa: F401, F403

DEBUG = True

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'pulsenotify'),
        'USER': os.getenv('DB_USER', 'pulsenotify'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'pulsenotify'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}
