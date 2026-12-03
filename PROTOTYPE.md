# Prototype: one search box per vocabulary

Record: https://github.com/FAIR-DM/django-controlled-vocabularies/issues/267

## The idea

One form field, declared by hand on a form, that lists several vocabularies. It draws a separate search box for each vocabulary, and when the form is cleaned every box's choices are merged into one list for a single multi-concept database field, such as a generic `keywords` field. The form field is never attached to a model field by default.

Concepts a record already holds from a vocabulary the form doesn't list are kept, never dropped.

When the form field sits on a model form and the model field only accepts some vocabularies, a developer who lists a vocabulary the model field doesn't accept should get a warning, because nobody could save a concept from that box.

## What it's based on

- Django's `MultiValueField` and `MultiWidget`, which split one value across several inputs and merge it back on clean.
- The package's existing `MultiConceptChoiceField` and `MultiConceptWidget`, so each box is the search box the package already draws.
- Django's system checks framework for the developer warning.

## What was built

Branch `prototype-vocabulary-inputs`. Seed with `python manage.py seed_vocabulary_inputs_prototype`.

- `ConceptsByVocabularyField(vocabularies, fields=None, ...)` in `controlled_vocabularies/forms.py`, drawn with one search box per vocabulary. Each box is labelled with the vocabulary's name, shows the vocabulary's definition under it, and searches only that vocabulary.
- `fields` declares a vocabulary's box as a form field of its own. A `ConceptChoiceField` box takes one concept, a `MultiConceptChoiceField` box (the default) several. The limit is the form's, not the database's. The field's `label` and `help_text` replace the vocabulary's name and definition, and a required field makes its box required.
- The concept widgets take a `vocabulary`, so a field subclass with its own `widget_class`, such as a project's styled one, works as a box.
- The package's template is plain, unstyled markup. The demo overrides it with its own styling.
- How-to page: `docs/how-to/choose-concepts-from-several-vocabularies.md`.
- Concepts no box shows are saved back unchanged: those from vocabularies the form doesn't list, and a second concept in a box that takes one.
- System check `controlled_vocabularies.W006` warns when a box's vocabulary is one the model field doesn't accept.
- The autocomplete view takes a `vocabulary` parameter.
- A demo Dataset model with a generic `keywords` field and a `methods` field restricted to one vocabulary. It has list, detail, create and edit pages, and a methods page that makes the W006 mistake on purpose.
- Two small demo vocabularies: earth science disciplines and study regions. The demo's Main method box is required, so the create page shows a box's own error.

## Decided on my own

- A box offers only the concepts its model field also accepts, so a box for a vocabulary the model field refuses is empty rather than failing on save.
- The warning is a system check that reads every model form imported by the URL configuration.
- A declared field left with Django's default help text of `""` shows the vocabulary's definition. `help_text=False` shows none.
- An empty required box is reported as "Choose a concept in <box>.", unless the field has its own `incomplete` message.
- The boxes carry no `required` attribute. The browser's own check stops the form on the hidden select with nothing on screen, so the empty box is reported when the form is submitted.
- A box's errors are left out of the field's own error list so the form template doesn't show them twice. `form.errors` still lists them.
- The whole field is required when any box is.
- A box's help text is the vocabulary's `skos:definition`, falling back to `dcterms:description`, in the active language where there is one.
- When a single-choice box's vocabulary already holds several concepts, the box shows the first and the rest are kept.
- The field is optional unless `required=True` is passed.

## Faked or skipped

- No tests and no review.
- Styling belongs to the project, not this package. The demo's own template override works round the clipped results and the visible status line until django-mvp-forms styles these widgets: https://github.com/django-mvp/django-mvp-forms/issues/286 and https://github.com/django-mvp/django-mvp-forms/issues/285.
- The check can't see forms the URL configuration never imports.
- Lint is not clean (missing docstrings on the demo views).

## Decisions

- 2026-12-03: The package ships no styling for its widgets: only the mechanics, such as which endpoint a box searches. django-mvp-forms provides styled widgets for these fields.
- 2026-12-03: A developer declares a form field per vocabulary, keyed by the vocabulary, following Django's `MultiValueField` sub-fields. One way to customise a box: how many concepts it takes, its label, its help text, whether it's required, and its widget. Undeclared boxes fill everything in from the vocabulary.
- 2026-12-03: A box's label and help text default to its vocabulary's name and definition. `help_text=False` turns the help text off.
- 2026-12-03: Each box shows its own errors under itself.
