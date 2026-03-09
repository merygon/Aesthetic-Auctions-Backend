"""
WSGI config for aestheticProject project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/wsgi/
"""

# import os

# from django.core.wsgi import get_wsgi_application

# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aestheticProject.settings')

# application = get_wsgi_application()
import os
import django
from django.core.wsgi import get_wsgi_application
from django.core.management import call_command

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aestheticProject.settings')

django.setup()

# Ejecutar migraciones de forma automática (solo para desarrollo)
try:
    call_command('migrate', interactive=False, verbosity=0)
except Exception as e:
    # Registra el error o imprímelo, pero no dejes de cargar la app
    print("Error al ejecutar migraciones:", e)

application = get_wsgi_application()
