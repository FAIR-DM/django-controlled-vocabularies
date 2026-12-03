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
optional unless you pass `required=True`.

## Let a vocabulary take one concept

Every box takes several concepts unless you give it another widget. Pass `widgets`, keyed by
vocabulary, to choose the widget for a box. A `ConceptWidget` box takes one concept, a
`MultiConceptWidget` box several:

```python
from controlled_vocabularies.forms import ConceptsByVocabularyField, ConceptWidget


class DatasetForm(forms.ModelForm):
    keywords = ConceptsByVocabularyField(
        [DISCIPLINES, METHODS, REGIONS],
        widgets={METHODS: ConceptWidget},
    )
```

The limit is the form's, not the database's: `keywords` can still hold several methods. A
widget can be a class or an instance, and a subclass of either widget works, so a project that
styles its widgets passes its own.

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
`<div data-vocabulary="…">` per box, each with a `<label>`, the search box, and the definition.
Style that markup in your own stylesheet, or override the template
`controlled_vocabularies/widgets/concepts_by_vocabulary.html` in your project.
