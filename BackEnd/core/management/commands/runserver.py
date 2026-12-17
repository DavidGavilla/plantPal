"""
Our own `runserver`: the same as Django's, but the default port is 8999
instead of 8000, so plantPal doesn't clash with other projects on 8000.

`python manage.py runserver`       -> http://127.0.0.1:8999/
`python manage.py runserver 8001`  -> you can still pick another port.

It extends the staticfiles version (not the core one) so static files
keep being served in development, exactly like before.
"""

from django.contrib.staticfiles.management.commands.runserver import Command as StaticfilesRunserverCommand


class Command(StaticfilesRunserverCommand):
    default_port = '8999'
