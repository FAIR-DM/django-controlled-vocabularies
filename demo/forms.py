"""The demo's dataset forms."""

from django import forms

from controlled_vocabularies.forms import (
    ConceptChoiceField,
    ConceptsByVocabularyField,
    MultiConceptChoiceField,
)
from demo.models import DISCIPLINES, METHODS, REGIONS, Dataset


class DatasetForm(forms.ModelForm):
    """Keywords chosen from a separate box for each of three vocabularies."""

    keywords = ConceptsByVocabularyField(
        [DISCIPLINES, METHODS, REGIONS],
        fields={
            METHODS: ConceptChoiceField(label="Main method"),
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


def methods_form_class():
    """Build a form with a deliberate mistake: a box for a vocabulary the model field refuses.

    ``Dataset.methods`` accepts only the data collection methods, so the disciplines box
    offers nothing and ``manage.py check`` warns about it. The class is built when the
    methods page asks for it rather than at import, so the demo itself starts without a
    warning and the page shows the one a project with this form would get.

    Returns:
        The form class.
    """

    class DatasetMethodsForm(forms.ModelForm):
        """Boxes for the methods vocabulary and for one the field does not accept."""

        methods = ConceptsByVocabularyField([METHODS, DISCIPLINES], label="Methods")

        class Meta:
            model = Dataset
            fields = ["methods"]

    return DatasetMethodsForm
