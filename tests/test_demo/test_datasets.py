"""Tests for the demo project's dataset pages."""

import subprocess
import sys

# Runs in a fresh interpreter under the demo's own settings, because django.setup() runs
# once per process and the dataset pages need the demo's apps, URLs and templates.
# Prints one line per check.
DATASET_SCRIPT = """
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
from demo.models import Dataset

setup_test_environment()
call_command("migrate", verbosity=0)
call_command("seed_demo", verbosity=0)

DISCIPLINES = "http://example.org/earth-science-disciplines/"
REGIONS = "http://example.org/study-regions/"
OTHER = "http://purl.org/dc/dcmitype/Dataset"

client = Client()
admin = get_user_model().objects.create_superuser("demo", "demo@example.com", "pw")
client.force_login(admin)
failures = []


def check(name, condition):
    print(("ok   " if condition else "FAIL ") + name)
    if not condition:
        failures.append(name)


dataset = Dataset.objects.get(name="North Sea heat flow survey")
check("seed_demo creates its four datasets", Dataset.objects.count() == 4)

pages = {
    "list": reverse("dataset-list"),
    "detail": reverse("dataset-detail", args=[dataset.pk]),
    "create": reverse("dataset-create"),
    "edit": reverse("dataset-update", args=[dataset.pk]),
    "methods": reverse("dataset-methods", args=[dataset.pk]),
}
responses = {name: client.get(url) for name, url in pages.items()}
for name, response in responses.items():
    check(f"{name} page renders", response.status_code == 200)

check("list names the dataset", dataset.name in responses["list"].content.decode())
detail_html = responses["detail"].content.decode()
edit_html = responses["edit"].content.decode()
check("detail groups keywords by vocabulary", "Geothermics" in detail_html)
check("edit page draws a box per vocabulary", edit_html.count("data-vocabulary=") == 3)
check(
    "methods page shows W006",
    "controlled_vocabularies.W006" in responses["methods"].content.decode(),
)

# FS-009 US-13: saving the edit page keeps a concept from a vocabulary the form does
# not list.
before = set(dataset.keywords.values_list("uri", flat=True))
check("the dataset holds a concept the form does not list", OTHER in before)
kept = sorted(uri for uri in before if uri.startswith(DISCIPLINES))
kept_regions = sorted(uri for uri in before if uri.startswith(REGIONS))
methods_box = sorted(
    uri for uri in before if uri.startswith("http://example.org/research-methods/")
)
response = client.post(
    pages["edit"],
    {
        "name": "Renamed survey",
        "keywords_0": kept,
        "keywords_1": methods_box[0],
        "keywords_2": kept_regions,
    },
)
dataset.refresh_from_db()
after = set(dataset.keywords.values_list("uri", flat=True))
saved = response.status_code == 302 and dataset.name == "Renamed survey"
check("the edit page saves and redirects", saved)
check("the save keeps the concept the form does not list", OTHER in after)
check("the save keeps the chosen concepts", set(kept) | set(kept_regions) <= after)

if failures:
    raise SystemExit("FAILED: " + "; ".join(failures))
print("DATASETS_OK")
"""


class TestDemoDatasets:
    def test_every_page_renders_and_the_edit_page_saves(self):
        # Fixed interpreter and a literal script, with no user input.
        result = subprocess.run(  # noqa: S603
            [sys.executable, "-c", DATASET_SCRIPT],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert "DATASETS_OK" in result.stdout
