import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'taxi_fleet_management.settings')
application = get_wsgi_application()
