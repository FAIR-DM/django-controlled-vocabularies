# Choose concepts from several vocabularies in one field

`ConceptsByVocabularyField` is a form field that fills one `MultiConceptField` from a separate
search box per vocabulary. A generic `keywords` field can then take concepts from a disciplines
vocabulary, a methods vocabulary and a regions vocabulary, each searched in its own box, and
save them all together.

The search box itself needs the same setup as any concept control: see
[Choose a concept](choose-a-concept.md).

## Declare the field on a form

The field is never built from a model field. Declare it on the form yourself, under the name of
the model field it fills, and list the vocabularies to draw a box for, in the order shown:

```python
from django import forms

from controlled_vocabularies.forms import ConceptsByVocabularyField

DISCIPLINES = "http://example.org/earth-science-disciplines/"
METHODS = "http://example.org/data-collection-methods/"
REGIONS = "http://example.org/study-regions/"


class DatasetForm(forms.ModelForm):
    keywords = ConceptsByVocabularyField([DISCIPLINES, METHODS, REGIONS])

    class Meta:
        model = Dataset
        fields = ["name", "keywords"]
```

On a `ModelForm`, the field finds the model field of the same name and saves to it like any
other field. Each box is labelled with its vocabulary's name, and shows the vocabulary's
definition under it: its `skos:definition`, or its `dcterms:description` when it has none.

The field's own `label` and `help_text` belong to the whole group of boxes. The field is
optional unless you pass `required=True`, or one of its boxes is required.

## Declare a vocabulary's field yourself

Each box is a form field of its own. Pass `fields`, keyed by vocabulary, to declare one
yourself. A vocabulary you don't name gets an optional `MultiConceptChoiceField` with the
vocabulary's name and definition.

```python
from controlled_vocabularies.forms import (
    ConceptChoiceField,
    ConceptsByVocabularyField,
    MultiConceptChoiceField,
)
from django.utils.translation import gettext_lazy as _


class DatasetForm(forms.ModelForm):
    keywords = ConceptsByVocabularyField(
        [DISCIPLINES, METHODS, REGIONS],
        fields={
            METHODS: ConceptChoiceField(label=_("Main method"), required=True),
            REGIONS: MultiConceptChoiceField(
                required=False, help_text=_("Where the data was collected.")
            ),
        },
    )
```

What the field you declare decides:

- **How many concepts the box takes.** A `ConceptChoiceField` box takes one, a
  `MultiConceptChoiceField` box several. The limit is the form's, not the database's:
  `keywords` can still hold several methods.
- **The label and help text.** They replace the vocabulary's name and definition. A lazy
  translation shows in the reader's language, which helps when the vocabulary has no
  definition, or none in that language. A field left with Django's default help text of
  `""` shows the vocabulary's definition. Pass `help_text=False` to show no help text.
- **Whether the box is required.** A required box must hold a concept before the form saves.
  Like any Django field, a field you declare is required unless you pass `required=False`.
  An empty required box shows "Choose a concept in Main method." under itself. Give the field
  its own `error_messages={"incomplete": ...}` to word it yourself. The check runs when the
  form is submitted: the boxes carry no `required` attribute, because the browser's own check
  can't show its message on the select the search box hides.
- **The search box.** A subclass of either field with its own `widget_class` draws its own
  widget, which is how a project styles its boxes.

## Where errors show

Each box shows its own errors under itself, marks itself `aria-invalid`, and points
`aria-describedby` at them. They are left out of the field's own error list, so a form template
doesn't show them twice, but `form.errors` still lists them. An error about the whole field,
such as "This field is required." when every box is empty, shows with the field as usual.

## What the form keeps that it doesn't show

A box can only remove what it shows. When the record already holds concepts no box shows, the
field saves them back unchanged:

- a concept from a vocabulary the form doesn't list;
- a second concept from a vocabulary whose box takes one. The box shows the first.

## When the model field accepts fewer vocabularies

When the model field names the vocabularies it accepts, a box for any other vocabulary offers
nothing, so nobody could save a concept from it. `manage.py check` warns about such a box
(`controlled_vocabularies.W006`), naming the form, the vocabulary and the model field. The check
reads the forms your URL configuration imports.

## Style the boxes

The package draws plain, unstyled markup: a `<div data-concepts-by-vocabulary>` holding one
`<div data-vocabulary="…">` per box, each with a `<label>`, the search box, a list of its errors,
and the definition. A box with errors has a `data-invalid` attribute.
Style that markup in your own stylesheet, or override the template
`controlled_vocabularies/widgets/concepts_by_vocabulary.html` in your project.
