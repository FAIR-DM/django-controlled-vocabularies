"""Prototype forms for the search-box-per-vocabulary field."""

from django import forms

from controlled_vocabularies.forms import (
    ConceptChoiceField,
    ConceptsByVocabularyField,
    MultiConceptChoiceField,
)
from demo.models import DISCIPLINES, METHODS, REGIONS, Dataset


class DatasetForm(forms.ModelForm):
    """Keywords chosen from a separate box for each of three vocabularies.

    The disciplines box is left to the vocabulary: its name and definition. The methods
    box takes one method under a label of its own. The regions box keeps the vocabulary's
    name and has help text of its own.
    """

    keywords = ConceptsByVocabularyField(
        [DISCIPLINES, METHODS, REGIONS],
        fields={
            METHODS: ConceptChoiceField(label="Main method", required=False),
            REGIONS: MultiConceptChoiceField(
                required=False, help_text="Where the data was collected."
            ),
        },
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
