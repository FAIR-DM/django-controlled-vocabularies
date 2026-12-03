# Research

## Assumptions checked

- **The search widgets can be limited to one vocabulary.** Checked on the prototype: the widget passes a `vocabulary` parameter to the search endpoint, which filters by it on top of the model field's own restriction. A real browser search in each box returned only that vocabulary's concepts.
- **`MultiValueField` with `require_all_fields=False` honours each sub-field's `required`.** Read in Django 5.2's `django/forms/fields.py`: an empty required sub-field adds its `incomplete` message, which defaults to the parent's "Enter a complete value."
- **A bound field's error list can be filtered.** `BoundField.errors` reads `form.errors[name]`. A `get_bound_field` returning a subclass changes what the field's template shows without changing `form.errors`. Checked on the prototype in a real browser.
- **The browser blocks a hidden required select.** Checked on the prototype: with `required` on the hidden select, the submit was blocked with no message on screen and no request reached the server.

## Planning notes

- **The prototype is the agreed design, and its code a starting point.** Adopted. The build reads `PROTOTYPE.md` and the prototype's `forms.py`, `checks.py`, `views.py`, template and demo pages, and rebuilds each test-first. Its markup is copied across where it is good.
- **The demo carries its own styled copy of the box template.** Adopted. The package template stays unstyled, and the demo overrides it at the same path.
- **An issue asking django-mvp-forms for styled boxes is filed once this merges.** Adopted, as a step after the merge. Nothing in this repository depends on it.

## The prototype

From `PROTOTYPE.md` on `prototype-vocabulary-inputs` and issue #267. Every item it lists as built is in this feature. Items it lists as faked or skipped, and what this build does about each:

- No tests and no review: rebuilt test-first, reviewed.
- Lint not clean: the demo views get docstrings.
- The check can't see forms the URL configuration never imports: kept as a documented limit. A check can only read classes Python has imported, and importing every module of a project to look for forms would run their import-time code.
- Styling belongs to the project: unchanged.

Two things the prototype does that the spec settles differently or adds:

- FR-013 refuses a vocabulary listed twice. The prototype did not.
- The prototype seeded its datasets with its own command. The build folds them into `seed_demo`, so the demo has one seed command as before.

## What already exists

| Piece | Where the search stopped |
|---|---|
| Splitting one value across several inputs and merging it back | Django: `MultiValueField` and `MultiWidget` |
| One search box per vocabulary | This repo: `ConceptChoiceField`, `MultiConceptChoiceField` and their widgets, given a `vocabulary` |
| Narrowing a search to one vocabulary | This repo: `ConceptAutocompleteView` gains a `vocabulary` parameter |
| A vocabulary's name in the active language | This repo: `ConceptScheme.display_label()` |
| A vocabulary's definition in the active language | New code: a small helper over `Resource.values()`. The existing label lookup picks by language for labels only |
| Errors shown with one part of a field | New code: a `BoundField` subclass filtering by error code. Django has no per-sub-field error display |
| Warning about a misconfigured form | Django: the system checks framework, as W001 to W005 already use |
| Finding form classes for the check | Python: `__subclasses__()` over `BaseForm`. Django keeps no registry of forms |
| Styled boxes | Not this package's job (spec FR-011) |
