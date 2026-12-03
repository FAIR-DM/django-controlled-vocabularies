# Choose concepts from several vocabularies in one field

`ConceptsByVocabularyField` is a form field that fills one `MultiConceptField` from a separate
search box per vocabulary. A generic `keywords` field can then take concepts from a disciplines
vocabulary, a methods vocabulary and a regions vocabulary, each searched in its own box, and
save them all together.

The search box itself needs the same setup as any concept control: see
[Choose a concept](choose-a-concept.md).

## Declare the field on a form

The field is never built from a model field. Declare it on the form yourself, under the name of
the model field it fills, and list the vocabularies to draw a box for, in the order shown. Name
each vocabulary by its URI, or by anything with a `uri`, such as a `Vocabulary`. This is the
form the demo project uses for its datasets:

```python
from django import forms

from controlled_vocabularies.forms import (
    ConceptChoiceField,
    ConceptsByVocabularyField,
    MultiConceptChoiceField,
)
from demo.models import DISCIPLINES, METHODS, REGIONS, Dataset


class DatasetForm(forms.ModelForm):
    keywords = ConceptsByVocabularyField(
        [DISCIPLINES, METHODS, REGIONS],
        fields={
            METHODS: ConceptChoiceField(label="Main method", required=True),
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
```

`fields` hands a vocabulary's box a field of its own, keyed by the vocabulary. A vocabulary you
leave out gets an optional `MultiConceptChoiceField`. A key for a vocabulary the field doesn't
list raises `ValueError`, and a value that isn't a `ConceptChoiceField`, a
`MultiConceptChoiceField` or a subclass of one raises `TypeError`.

On a `ModelForm`, the field finds the model field of the same name and saves to it like any
other field. Each box searches only its own vocabulary, and only the concepts the model field
accepts. Each box is labelled with its vocabulary's name and shows the vocabulary's definition
under it: its `skos:definition`, or its `dcterms:description` when it has none, in the language
being read. A vocabulary that has neither shows no help text.

Building the field reads no database, so a form that names a vocabulary you have not imported
yet still imports. Its box is labelled with the vocabulary's URI and offers nothing until the
vocabulary is loaded.

On a plain form, which has no model field, cleaning returns the chosen concepts as a list.

Listing a vocabulary twice raises `ImproperlyConfigured`.

## Set up one box

Declare the box's field under the vocabulary's key in `fields`. Each setting below belongs to
that field, and the form copies it, so one field can be declared once and reused.

### Choose how many concepts a box takes

A `MultiConceptChoiceField` takes several concepts. A `ConceptChoiceField` takes one. When the
record already holds more than one concept from a vocabulary whose box takes one, the box shows
the first and the form saves the others back unchanged.

### Change a box's label and help text

`label` replaces the vocabulary's name above the box. `help_text` replaces the vocabulary's
definition under it. Django's default `help_text=""` leaves the definition in place. To show no
help text at all, pass `help_text=False` (or `None`).

```python
REGIONS: MultiConceptChoiceField(required=False, label="Region", help_text=False)
```

### Require a box

`required=True` on a box's field makes that box required, and makes the whole field required
unless you pass `required` to `ConceptsByVocabularyField` yourself. Leaving a required box empty
while another box is filled refuses the form with an error of code `box`, reading "Choose a
concept in Main method." with the box's label filled in. To word it yourself, give the box's
field `error_messages={"incomplete": "Pick a main method."}`; the message may use `%(box)s` for
the label. When every box is empty, a required field reports its own `required` error instead.

### Change a box's widget

Pass `widget=` to the box's field. The box is narrowed to its vocabulary only when the widget is
one of the package's concept widgets (`ConceptWidget`, `MultiConceptWidget`) or a subclass of
one. Use one of those. Any other widget has no list of concepts to offer, so the box accepts
none of them and every choice made in it is refused.

## What the form saves

Saving writes every box's choices to the model field together, each concept once. A form
submitted with nothing changed reports no change for the field, and a disabled field draws the
record's concepts and keeps them.

## What the form keeps that it doesn't show

A box can only remove what it shows. When the record already holds concepts no box shows, the
field saves them back unchanged:

- a concept from a vocabulary the form doesn't list;
- a second concept from a vocabulary whose box takes one. The box shows one of them, the same one
  each time the form is drawn.

## Find a box that offers nothing

A box for a vocabulary the model field doesn't accept offers nothing, and no concept from it can
be saved. `manage.py check` reports it as `controlled_vocabularies.W006`, once for each form,
field and vocabulary, naming all three. It stays silent when the model field names no vocabulary,
when the form is a plain form, and when the model field accepts the vocabulary.

The check reads the model forms that have been imported by the time it runs. It loads your URL
configuration first, which imports your views and so most forms. A form that no view imports, and
that nothing else has imported by then, is not checked.

## See where a box's errors show

An error that belongs to one box shows under that box, in a list with the id `<box id>_error`
(for example `id_keywords_0_error`), and the box's `<div data-vocabulary>` gains `data-invalid`.
These errors are an empty required box and anything the box's own field refuses, such as a
concept that doesn't exist. They carry the code `box`. `form.errors` still lists them, so the
form is invalid, but `form["keywords"].errors` leaves them out so the same message isn't drawn
twice.

An error about the whole field keeps its own code and stays in `form["keywords"].errors`. That is
the `required` error when every box is empty, and any error raised by the field's own validators.

A box with errors is also marked for assistive technology: its select gets `aria-invalid="true"`
and an `aria-describedby` naming its error list and its help text. The field ships a small script
that copies both onto the search control a person types in, since the search box copies only
`aria-label`. No box's select carries `required`: the search box hides the select, so the browser
would block the submit with nothing on screen. The field reports an empty required box under the
box instead.

If you override the template `controlled_vocabularies/widgets/concepts_by_vocabulary.html`, keep
the error list, or a box's errors disappear:

- `<ul id="{{ box.id }}_error">` listing `box.errors`, drawn only when there are errors, because
  the select's `aria-describedby` points at that id.

Keep `data-invalid` on the box's `<div data-vocabulary>` when `box.errors` is not empty as well, if
your styles mark a box with errors through it.

## Style the boxes

The package draws plain, unstyled markup: a `<div data-concepts-by-vocabulary>` holding one
`<div data-vocabulary="…">` per box, each with a `<label>`, the search box and the vocabulary's
definition. The field draws it through `ConceptsByVocabularyWidget`. Style that markup in your own stylesheet, or override the template
`controlled_vocabularies/widgets/concepts_by_vocabulary.html` in your project.

A box's help text can be imported text: a vocabulary's definition comes from the file it was
loaded from. The default template draws it escaped. If you override the template, never mark
that text safe with `|safe` or `mark_safe`, or a definition containing markup runs in your
visitors' browsers.
