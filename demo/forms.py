"""Prototype forms for the search-box-per-vocabulary field."""

from django import forms

from controlled_vocabularies.forms import ConceptsByVocabularyField, ConceptWidget
from demo.models import DISCIPLINES, METHODS, REGIONS, Dataset


class DatasetForm(forms.ModelForm):
    """Keywords chosen from a separate box for each of three vocabularies.

    The methods box takes one method; the other two take several.
    """

    keywords = ConceptsByVocabularyField(
        [DISCIPLINES, METHODS, REGIONS],
        widgets={METHODS: ConceptWidget},
        label="Keywords",
        help_text="Keywords from every vocabulary are saved together.",
    )

    class Meta:
        model = Dataset
        fields = ["name", "keywords"]


class DatasetMethodsForm(forms.ModelForm):
    """A deliberate mistake: a box for a vocabulary the model field does not accept.

    ``Dataset.methods`` accepts only the data collection methods, so the disciplines box
    offers nothing, and ``manage.py check`` warns about it (controlled_vocabularies.W006).
    """

    methods = ConceptsByVocabularyField([METHODS, DISCIPLINES], label="Methods")

    class Meta:
        model = Dataset
        fields = ["methods"]
