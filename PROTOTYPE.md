# Prototype: one search box per vocabulary

## The idea

One form field, declared by hand on a form, that lists several vocabularies. It draws a separate search box for each vocabulary, and when the form is cleaned every box's choices are merged into one list for a single multi-concept database field, such as a generic `keywords` field. The form field is never attached to a model field by default.

Concepts the record already holds from a vocabulary the form doesn't list are kept, never dropped.

When the form field sits on a model form and the model field only accepts some vocabularies, a developer who lists a vocabulary the model field doesn't accept gets a warning, because nobody could save a concept from that box.

## What it's based on

- Django's `MultiValueField` and `MultiWidget`, which split one value across several inputs and merge them back.
- The package's existing `MultiConceptChoiceField` and `MultiConceptWidget`, so each box is the same search box the package already draws.
- The package's autocomplete view, which now also takes a `vocabulary` parameter.

## What was built

- `ConceptsByVocabularyField(vocabularies, ...)` in `controlled_vocabularies/forms.py`, drawn by `ConceptsByVocabularyWidget`, one `VocabularyBoxWidget` per vocabulary.
- Each box is labelled with the vocabulary's name and searches only that vocabulary.
- Concepts from unlisted vocabularies are carried through the form and saved back unchanged.
- System check `controlled_vocabularies.W006` warns when a box's vocabulary is one the model field doesn't accept.
- A demo Dataset model with a generic `keywords` field and a restricted `methods` field, with list, detail, create and edit pages, and a methods page that makes the W006 mistake on purpose.
- Two small demo vocabularies (earth science disciplines, study regions) and `manage.py seed_vocabulary_inputs_prototype`, which seeds the demo and four datasets.

## Decided on my own

- A box offers only the concepts its model field also accepts, so a box for a vocabulary the model field refuses is empty rather than failing on save.
- The warning is a system check that reads every model form imported by the URL configuration.
- Box labels come from each vocabulary's name. There is no argument to override them yet.
- The field is optional unless `required=True` is passed.

## Faked or skipped

- No tests and no review.
- The prototype template hides django-tomselect's "X selected" text, which relies on a Bootstrap class the site's stylesheet doesn't define. That belongs in the forms package.
- Forms that are never imported by the URL configuration aren't seen by the check.

## Decisions

Waiting on Sam's look.
