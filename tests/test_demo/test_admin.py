"""Tests for the demo project's admin."""

import subprocess
import sys

# Runs in a fresh interpreter because django.setup() runs once per process. Submits the
# admin form end to end, so a registration that is present but refuses the form fails.
ADMIN_SCRIPT = """
import json, os, tempfile
os.environ["DJANGO_SETTINGS_MODULE"] = "demo.settings"
os.environ["DEMO_DB_PATH"] = os.path.join(tempfile.mkdtemp(), "db.sqlite3")
import django
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client
from django.test.utils import setup_test_environment
from django.urls import reverse

from controlled_vocabularies.models import ConceptScheme

setup_test_environment()
call_command("migrate", verbosity=0)

client = Client()
client.force_login(get_user_model().objects.create_superuser("demo", "demo@example.com", "pw"))

document = {"skos:prefLabel": [{"@value": "Added By Hand", "@language": "en"}]}
add_url = reverse("admin:controlled_vocabularies_conceptscheme_add")
assert client.get(add_url).status_code == 200, "the admin serves no form for adding a vocabulary"

client.post(add_url, {"default_language": "en", "data": json.dumps(document)})
assert ConceptScheme.objects.filter(pref_label="Added By Hand").exists(), (
    "the submitted form stored nothing"
)

listing = client.get(reverse("controlled_vocabularies_ui:vocabulary-list")).content.decode()
assert "Added By Hand" in listing, "the hand-added vocabulary is absent from the list"

print("DEMO_ADMIN_OK")
"""

# Seeds the demo, then asks for the pages of the record admin, so a registration that is
# present but fails to draw its pages fails.
RECORD_ADMIN_SCRIPT = """
import os, tempfile
os.environ["DJANGO_SETTINGS_MODULE"] = "demo.settings"
os.environ["DEMO_DB_PATH"] = os.path.join(tempfile.mkdtemp(), "db.sqlite3")
import django
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client
from django.test.utils import setup_test_environment
from django.urls import reverse

from controlled_vocabularies.models import Record
from demo.management.commands.seed_demo import Command

setup_test_environment()
call_command("migrate", verbosity=0)
call_command(Command())

client = Client()
client.force_login(get_user_model().objects.get(username="super.user"))

record = Record.objects.order_by("pk").first()
changelist = client.get(reverse("admin:controlled_vocabularies_record_changelist"))
assert changelist.status_code == 200, "the admin serves no list of records"
change = client.get(
    reverse("admin:controlled_vocabularies_record_change", args=[record.pk])
)
assert change.status_code == 200, "the admin serves no page for a record"

print("DEMO_RECORD_ADMIN_OK")
"""


class TestDemoAdmin:
    def test_a_vocabulary_added_through_the_admin_appears_on_the_list(self):
        result = subprocess.run(  # noqa: S603 — fixed interpreter, literal script, no user input
            [sys.executable, "-c", ADMIN_SCRIPT],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert "DEMO_ADMIN_OK" in result.stdout

    def test_the_admin_draws_the_list_and_a_page_of_records(self):
        result = subprocess.run(  # noqa: S603 — fixed interpreter, literal script, no user input
            [sys.executable, "-c", RECORD_ADMIN_SCRIPT],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert "DEMO_RECORD_ADMIN_OK" in result.stdout
