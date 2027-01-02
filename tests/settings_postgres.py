"""The full test settings on PostgreSQL, for tests whose outcome depends on the database.

SQLite does not enforce a ``CharField``'s length, so a value too long for its column only
fails on PostgreSQL. Select this module with ``--ds tests.settings_postgres``; the
connection comes from the ``PGDATABASE``, ``PGHOST``, ``PGPORT``, ``PGUSER`` and
``PGPASSWORD`` environment variables, which psycopg reads itself, and ``psycopg`` must be
installed.
"""

import os

from tests.settings import *

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["PGDATABASE"],
    }
}
