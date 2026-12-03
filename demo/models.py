"""The demo's models: the user, which carries django-mvp's per-person preferences, and a dataset."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from mvp.models import PreferencesMixin

from controlled_vocabularies.fields import MultiConceptField


class User(PreferencesMixin, AbstractUser):
    """A user with django-mvp's preferences field, which django-mvp requires."""


DISCIPLINES = "http://example.org/earth-science-disciplines/"
METHODS = "http://localhost:8000/browse/data-collection-methods"
REGIONS = "http://example.org/study-regions/"


class Dataset(models.Model):
    """A dataset described by keywords from several vocabularies."""

    name = models.CharField(
        "name", max_length=200, help_text="What the dataset is called."
    )
    keywords = MultiConceptField(
        blank=True,
        related_name="+",
        verbose_name="keywords",
        help_text="Keywords from any vocabulary, so the dataset can be found.",
    )
    methods = MultiConceptField(
        vocabulary=METHODS,
        blank=True,
        related_name="+",
        verbose_name="methods",
        help_text="How the data was collected.",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "dataset"
        verbose_name_plural = "datasets"

    def __str__(self):
        """Return the name."""
        return self.name

    def get_absolute_url(self):
        """Return the address of the dataset's page."""
        return reverse("dataset-detail", args=[self.pk])
