# Implementation Plan: Choose concepts from several vocabularies in one field

**Branch**: `019-choose-concepts-by-vocabulary` | **Spec**: [spec.md](spec.md) | **Research**: [research.md](research.md)

## Summary

A new form field, `ConceptsByVocabularyField`, built on Django's `MultiValueField`. Each vocabulary it lists is one box: a sub-field (`ConceptChoiceField` or `MultiConceptChoiceField`) whose widget is narrowed to that vocabulary. The field's widget, `ConceptsByVocabularyWidget`, is a `MultiWidget` that draws the boxes through an overridable, unstyled template. The search endpoint and the concept widgets learn a `vocabulary` parameter. A system check, W006, warns about a box its model field refuses. The demo gains a Dataset model whose generic `keywords` field uses it.

## Technical context

Python 3.12+, Django 5.2 to 6.1, django-tomselect for the search boxes, pytest with pytest-django. No new dependency. One demo migration, none in the package.

## Constitution check

- Tests first, one `Test<Subject>` class per area (testing standard section 2).
- Errors raised with a `code` and asserted by code, never by wording (testing standard section 1, "Text"). The box's error is asserted by code `box` and by the box label being in its parameters, never the sentence.
- Markup a consumer styles against is behaviour: `data-concepts-by-vocabulary`, `data-vocabulary`, `data-invalid`, the ids `<box id>_error` and `<box id>_helptext`, `aria-invalid` and `aria-describedby` are tested. Wording and layout are not.
- Public names documented in the story that introduces them.

## Design

### Widgets and the search endpoint (`forms.py`, `views.py`)

- `ConceptWidgetValidationMixin` gains `vocabulary = None`. `get_queryset()`: with a model field, its restriction, narrowed by `scheme__uri=vocabulary` when set. With no model field but a vocabulary, the concepts of that vocabulary. With neither, none (unchanged).
- `ConceptWidgetReferenceMixin.get_autocomplete_params()` adds `vocabulary=` when set, alongside `field=`.
- `ConceptAutocompleteView.hook_queryset`: with a `vocabulary` parameter, narrow to it, on top of the declared field's restriction when one is named. A `field` reference that resolves to nothing still returns nothing. Vocabularies are public, so a vocabulary parameter alone reveals nothing the vocabulary pages don't.

### The field (`forms.py`)

- `ConceptsByVocabularyField(vocabularies, fields=None, **kwargs)`. Vocabularies by URI or by anything with a `.uri`. Refuses (`ValueError`) a vocabulary listed twice and a `fields` key not listed. Refuses (`TypeError`) a `fields` value that isn't a concept field. Each box's field is a deep copy of the one given, or `MultiConceptChoiceField(required=False)`. Its widget's `vocabulary` is set. `required` defaults to any box being required. `require_all_fields=False`. Reads no database when built.
- `link_boxes()` pairs each box field with the matching widget in the `MultiWidget` and copies `label` and `help_text` onto the widget as `box_label` and `box_help_text`. Called in `__init__` and in `__deepcopy__`, since a form deep-copies its fields.
- `get_bound_field(form, name)`: finds the model field of the same name on a model form, when it is a concept field, and gives it to every box widget. Works out `kept`: the held concepts no box shows (unlisted vocabularies, and every one after the first in a single box). Returns a `ConceptsByVocabularyBoundField`.
- `prepare_value` sorts concepts into boxes (`split_by_vocabulary`), unless already sorted. A `SortedValue` (a `list` subclass) marks data read from a submission as already sorted.
- `compress` merges every box's records with `kept`, each once by primary key.
- `has_changed` compares box by box after sorting the initial value.
- `clean` follows `MultiValueField.clean` box by box. An empty required box raises `ValidationError(code="box")` with the declared field's own `incomplete` message, or "Choose a concept in %(box)s." with `params={"box": label}` when the field kept the generic one. A box's own clean errors are re-raised with code `box`. Each box's messages are stored on its widget as `box_errors`, cleared at the start of each clean. Errors about the whole field keep their own codes.

### Box errors (`forms.py`)

- `ConceptsByVocabularyBoundField(BoundField)`: `errors` returns the form's errors for the field without those of code `box`. `form.errors` keeps them all.

### Drawing (`forms.py`, template)

- `ConceptsByVocabularyWidget(vocabulary_uris, widgets)`: `multiple` (per box, whether it takes several), `use_required_attribute()` returns `False`, `decompress`, `value_from_datadict` returning a `SortedValue`, and `get_context` building `widget.boxes`: label, help text, uri, id, errors and the box's rendered html.
- Label: `box_label`, else the vocabulary's `display_label()`, else its URI.
- Help text: `box_help_text` of `False` or `None` means none. Otherwise `box_help_text`, or when it is empty, the definition: `skos:definition`, else `dcterms:description`, in the active language, else the vocabulary's default language, else the first. Vocabulary names and definitions are read in one query per render.
- A box with errors gets `aria-invalid="true"`. `aria-describedby` names `<id>_error` and `<id>_helptext` for those present.
- Template `controlled_vocabularies/widgets/concepts_by_vocabulary.html`: a `div[data-concepts-by-vocabulary]` holding per box a `div[data-vocabulary=uri]` (with `data-invalid` when it has errors), a `label`, the box, `ul#<id>_error` and `div#<id>_helptext`. No classes, no styles.

### The check (`checks.py`, `apps.py`)

- `controlled_vocabularies.W006`, registered in `ready()`. Loads the URL configuration so views import their forms, then walks `BaseForm.__subclasses__()` recursively. For each model form field that is a `ConceptsByVocabularyField` over a restricted concept model field, warns for each listed vocabulary the model field doesn't accept, once per form, field and vocabulary, naming all three, with a hint.

### Demo

- `Dataset` with `name`, a generic `keywords` multi-concept field and a `methods` field restricted to the research-methods vocabulary. Migration `0002`. List, detail, create and edit pages, and a methods page whose form deliberately lists a vocabulary the methods field refuses, showing W006's warning. Menu entry.
- Two seed vocabularies (earth science disciplines, study regions), loaded and datasets created by `seed_demo`.
- The demo's own styled copy of the box template.

### Docs

- How-to `docs/how-to/choose-concepts-from-several-vocabularies.md` from the prototype, listed in the how-to index.
- W006 added wherever the reference lists the checks.

## Project structure

```
controlled_vocabularies/forms.py, views.py, checks.py, apps.py
controlled_vocabularies/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html
demo/models.py, migrations/0002_dataset.py, forms.py, views.py, urls.py, menus.py
demo/management/commands/seed_demo.py, demo/seed/*.ttl
demo/templates/demo/dataset_*.html, demo/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html
docs/how-to/choose-concepts-from-several-vocabularies.md, docs/how-to/index.md
tests/test_forms_by_vocabulary.py, tests/test_views.py, tests/test_checks.py, tests/test_demo/
```

## Risks

- The check reads only forms imported by the time it runs. Documented.
- Tom Select reads a box's `required` from the `<select>`. With the attribute gone, nothing else changes, since the search box has no required styling of its own.
