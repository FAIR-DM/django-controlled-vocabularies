"""Tests for the demo project's settings and URLs."""

import os
import subprocess
import sys

from demo import settings as demo_settings

# Runs in a fresh interpreter because django.setup() runs once per process, and the
# script forces DJANGO_SETTINGS_MODULE because pytest-django exports tests.settings to
# subprocesses.
BOOT_SCRIPT = """
import os
os.environ["DJANGO_SETTINGS_MODULE"] = "demo.settings"
import django
django.setup()

from django.conf import settings
from django.core.checks import run_checks
from django.urls import resolve, reverse

# run_checks(), not call_command("check"): the command exits zero on warnings, and a
# demo that warns is a worked example of the mistake.
messages = run_checks()
assert not messages, "the demo must start silently: " + "; ".join(str(m) for m in messages)

assert settings.DEBUG is True, "the demo must be recognisable as a demo, not a deployment"
assert settings.DATABASES["default"]["ENGINE"] == "django.db.backends.sqlite3"
assert settings.DATABASES["default"]["NAME"] != ":memory:", "the demo's database must be a local file"

reverse("controlled_vocabularies_ui:vocabulary-list")

root_match = resolve("/")
assert root_match.url_name == "home", root_match.url_name
assert root_match.func.view_class.__name__ == "RedirectView", root_match.func.view_class
assert root_match.func.view_initkwargs["pattern_name"] == "docs:front_page", root_match.func.view_initkwargs

print("DEMO_BOOT_OK")
"""


class TestDemoProject:
    def test_demo_boots_checks_clean_and_the_root_redirects_to_the_docs(self):
        result = subprocess.run(  # noqa: S603 — fixed interpreter, literal script, no user input
            [sys.executable, "-c", BOOT_SCRIPT],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert "DEMO_BOOT_OK" in result.stdout


# CONTROLLED_VOCABULARIES_BASE_URI must match where demo/urls.py mounts the browsing
# routes, or the demo is the misconfiguration controlled_vocabularies.ui.W001 reports.
# It runs against a temp database, never the repo's own demo/db.sqlite3.
BASE_ADDRESS_BOOT_SCRIPT = """
import os
os.environ["DJANGO_SETTINGS_MODULE"] = "demo.settings"
import django
django.setup()

from django.core.management import call_command
from django.conf import settings

call_command("migrate", run_syncdb=True, verbosity=0)

from demo.management.commands.seed_demo import Command
from controlled_vocabularies.models import ConceptScheme

call_command(Command())

authored = ConceptScheme.objects.get(pref_label="Data Collection Methods")
imported = ConceptScheme.objects.get(pref_label="DCMI Type Vocabulary")

assert authored.uri.startswith(settings.CONTROLLED_VOCABULARIES_BASE_URI), authored.uri
assert not imported.uri.startswith(settings.CONTROLLED_VOCABULARIES_BASE_URI), imported.uri

print("DEMO_BASE_ADDRESS_OK")
"""


class TestDemoBaseAddress:
    def test_the_vocabulary_created_in_code_sits_under_the_base_address_and_the_imported_one_does_not(
        self, tmp_path
    ):
        env = dict(os.environ, DEMO_DB_PATH=str(tmp_path / "demo.sqlite3"))
        result = subprocess.run(  # noqa: S603 — fixed interpreter, literal script, no user input
            [sys.executable, "-c", BASE_ADDRESS_BOOT_SCRIPT],
            capture_output=True,
            text=True,
            check=False,
            env=env,
        )
        assert result.returncode == 0, result.stderr
        assert "DEMO_BASE_ADDRESS_OK" in result.stdout


# A fresh interpreter in which the front end's package cannot be imported, as on an
# install without the ``ui`` extra.
MISSING_UI_EXTRA_SCRIPT = """
import sys
sys.modules["mvp"] = None
import demo.settings
"""


class TestDemoIsRecognisableAsAnExample:
    def test_the_secret_key_is_the_committed_throwaway_value(self):
        assert demo_settings.SECRET_KEY.startswith("django-insecure-")

    def test_the_demo_stops_and_names_the_extra_when_the_front_end_is_missing(self):
        result = subprocess.run(  # noqa: S603 — fixed interpreter, literal script, no user input
            [sys.executable, "-c", MISSING_UI_EXTRA_SCRIPT],
            capture_output=True,
            text=True,
            check=False,
        )

        assert result.returncode == 1
        assert "django-controlled-vocabularies[ui]" in result.stderr
