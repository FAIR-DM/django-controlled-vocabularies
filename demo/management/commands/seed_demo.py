"""Management command that reloads the demo's seed vocabularies and sign-in accounts."""

from pathlib import Path

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand

from controlled_vocabularies.exchange.skos import import_skos
from controlled_vocabularies.models import ConceptScheme, Record

SEED_DIR = Path(__file__).resolve().parents[2] / "seed"

#: The seed files of the vocabularies the dataset pages draw keyword boxes for.
KEYWORD_VOCABULARY_FILES = ("earth_science_disciplines.ttl", "study_regions.ttl")

DISCIPLINES = "http://example.org/earth-science-disciplines/"
METHODS = "http://example.org/research-methods/"
REGIONS = "http://example.org/study-regions/"
DCMI = "http://purl.org/dc/dcmitype/"

#: The datasets to create. A concept of a vocabulary the dataset form does not list is
#: kept when the form is saved, so the first dataset holds one (DCMI's "Dataset").
DATASETS = [
    {
        "name": "North Sea heat flow survey",
        "keywords": [
            DISCIPLINES + "geothermics",
            DISCIPLINES + "geophysics",
            METHODS + "fieldwork",
            REGIONS + "north-sea",
            DCMI + "Dataset",
        ],
        "methods": [METHODS + "fieldwork", METHODS + "survey"],
    },
    {
        "name": "Alpine fault zone structure",
        "keywords": [
            DISCIPLINES + "structural-geology",
            DISCIPLINES + "seismology",
            METHODS + "remote-sensing",
            REGIONS + "alps",
        ],
        "methods": [METHODS + "remote-sensing"],
    },
    {
        "name": "Rhine Graben groundwater chemistry",
        "keywords": [
            DISCIPLINES + "hydrogeology",
            DISCIPLINES + "isotope-geochemistry",
            METHODS + "laboratory-experiment",
            REGIONS + "rhine-graben",
        ],
        "methods": [METHODS + "laboratory-experiment"],
    },
    {"name": "Unsorted field notes", "keywords": [], "methods": []},
]

#: The slug ``CONTROLLED_VOCABULARIES`` declares the authored vocabulary under. Its file,
#: ``seed/research_methods.ttl``, declares no vocabulary of its own, so the sync loads it
#: into the one created here.
AUTHORED_SLUG = "data-collection-methods"

AUTHORED_NAME = "Data Collection Methods"
AUTHORED_DESCRIPTION = (
    "Categories of method by which a research dataset was produced — authored for this "
    "demo rather than imported from a publisher."
)


class Command(BaseCommand):
    """Delete every vocabulary and reload the demo's seed vocabularies and accounts."""

    help = (
        "Delete every vocabulary, then reload the demo's four seed vocabularies, its "
        "datasets and the sign-in accounts. Destructive: anything entered through the "
        "admin is lost."
    )

    def handle(self, *args, **options):
        """Delete every vocabulary, then load the seed vocabularies and accounts."""
        ConceptScheme.objects.all().delete()

        self.create_scheme(AUTHORED_SLUG, AUTHORED_NAME, AUTHORED_DESCRIPTION)
        call_command("sync_vocabularies", stdout=self.stdout, stderr=self.stderr)
        for name in KEYWORD_VOCABULARY_FILES:
            import_skos(SEED_DIR / name)

        seed_accounts()
        datasets = seed_datasets()

        self.stdout.write(
            self.style.SUCCESS(
                "seed_demo loaded 4 vocabularies, "
                f"{datasets} datasets and the sign-in accounts"
            )
        )

    @staticmethod
    def create_scheme(slug, name, description):
        """Create a vocabulary for a seed file that declares none of its own.

        Args:
            slug: The slug ``CONTROLLED_VOCABULARIES`` declares it under.
            name: The vocabulary's name, in English.
            description: What it covers, in English.

        Returns:
            The saved vocabulary.
        """
        return ConceptScheme.objects.create(
            slug=slug,
            default_language="en",
            data={
                "skos:prefLabel": [{"@value": name, "@language": "en"}],
                "dcterms:description": [{"@value": description, "@language": "en"}],
            },
        )


#: The standard sign-in accounts, all with the password "password".
ACCOUNTS = {
    "regular.user": {},
    "staff.user": {"is_staff": True},
    "super.user": {"is_staff": True, "is_superuser": True},
}


def seed_accounts():
    """Create or reset the standard sign-in accounts."""
    for username, spec in ACCOUNTS.items():
        user, _ = get_user_model().objects.get_or_create(username=username)
        user.email = f"{username}@example.com"
        user.is_staff = spec.get("is_staff", False)
        user.is_superuser = spec.get("is_superuser", False)
        user.set_password("password")
        user.save()


def seed_datasets():
    """Replace the demo's datasets with the seeded ones.

    Skipped where the demo app is not installed, as in the package's own test project,
    which has no table for them.

    Returns:
        How many datasets were created.
    """
    if not apps.is_installed("demo"):
        return 0
    from demo.models import Dataset

    Dataset.objects.all().delete()
    for spec in DATASETS:
        dataset = Dataset.objects.create(name=spec["name"])
        dataset.keywords.set(Record.objects.filter(uri__in=spec["keywords"]))
        dataset.methods.set(Record.objects.filter(uri__in=spec["methods"]))
    return len(DATASETS)
