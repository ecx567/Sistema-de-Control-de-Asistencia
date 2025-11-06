"""
WSGI config for asistencia_opencv project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'asistencia_opencv.settings')

application = get_wsgi_application()
