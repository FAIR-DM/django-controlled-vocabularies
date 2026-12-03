"""Prototype: seed the demo with datasets for the search-box-per-vocabulary field."""

from django.core.management import call_command
from django.core.management.base import BaseCommand

from controlled_vocabularies.models import Record
from demo.models import Dataset

D = "http://example.org/earth-science-disciplines/"
M = "http://example.org/research-methods/"
R = "http://example.org/study-regions/"
T = "http://purl.org/dc/dcmitype/"

DATASETS = [
    {
        "name": "North Sea heat flow survey",
        # DCMI "Dataset" is from a vocabulary the keywords form does not list. Saving the form
        # must keep it.
        "keywords": [
            D + "geothermics",
            D + "geophysics",
            M + "fieldwork",
            R + "north-sea",
            T + "Dataset",
        ],
        "methods": [M + "fieldwork", M + "survey"],
    },
    {
        "name": "Alpine fault zone structure",
        "keywords": [
            D + "structural-geology",
            D + "seismology",
            M + "remote-sensing",
            R + "alps",
        ],
        "methods": [M + "remote-sensing"],
    },
    {
        "name": "Rhine Graben groundwater chemistry",
        "keywords": [
            D + "hydrogeology",
            D + "isotope-geochemistry",
            M + "laboratory-experiment",
            R + "rhine-graben",
        ],
        "methods": [M + "laboratory-experiment"],
    },
    {"name": "Unsorted field notes", "keywords": [], "methods": []},
]


class Command(BaseCommand):
    """Reload the demo, then add the prototype's datasets."""

    help = "Run seed_demo, then add datasets whose keywords come from several vocabularies."

    def handle(self, *args, **options):
        Dataset.objects.all().delete()
        call_command("seed_demo", stdout=self.stdout, stderr=self.stderr)
        for spec in DATASETS:
            dataset = Dataset.objects.create(name=spec["name"])
            dataset.keywords.set(Record.objects.filter(uri__in=spec["keywords"]))
            dataset.methods.set(Record.objects.filter(uri__in=spec["methods"]))
        self.stdout.write(self.style.SUCCESS(f"Added {len(DATASETS)} datasets"))
