"""ASGI config for smart_parking project."""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_parking.settings')
application = get_asgi_application()
