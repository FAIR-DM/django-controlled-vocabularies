# Decisions

## D1: The field is declared, never built by a model field

A model field's form field is built from the model field alone, which cannot know which vocabularies a particular form wants a box for or how each box behaves. The field is therefore declared on the form, the way a developer overrides any model form field. This also leaves every existing form unchanged.

**ADR:** none — the how-to page says how to declare the field, and no other code builds on the choice

## D2: Sub-fields, not sub-widgets

The maintainer chose Django's `MultiValueField` shape: a developer passes a form field per box. A field carries a label, help text, `required`, error messages and a widget, which is everything a box needs, so one argument covers every way a box can be changed. Passing widgets would have needed a separate argument for each.

**ADR:** none — it follows Django's own `MultiValueField` shape, so a reader expects it

## D3: Box errors leave the field's own error list

Django collects a `MultiValueField`'s sub-field errors onto the field, where they read as belonging to the group. The field raises each box's error with its own code, keeps it for the box to draw, and the field's bound field leaves errors with that code out of its own list. `form.errors` still holds them, so the form is invalid and code that reads errors still sees them.

**ADR:** none — local to this feature, nothing downstream inherits it

## D4: No `required` attribute on a box

The search widget hides the `<select>` it fills. A browser refuses to submit a form with an empty required control it cannot show, and shows nothing. The field reports an empty required box on submission instead.

**ADR:** none — local to this feature, nothing downstream inherits it

## D5: Design review outcomes

- The test file is `tests/test_forms.py`, mirroring `forms.py`.
- Screen-reader state reaches the control a person uses through a few lines of script, since Tom Select copies only `aria-label` from the select it hides.
- Searching by vocabulary with no field named is recorded in a new ADR, because it changes ADR 0008's rule for this one case.
- `kept` is worked out at clean time, so drawing a form runs no extra query.
- The definition is read through the existing reading-language helper.
- W006 sees only forms imported by the time checks run. FR-012 doesn't say so. It is a limit of what a check can read, not a change to what the field does, so it is documented in the how-to rather than put back to the maintainer.

**ADR:** docs/adr/0029-a-search-may-name-a-vocabulary-when-no-field-is-named.md

## D6: The test that ignored `vocabulary=` beside a field is rewritten

**Decision:** `TestConceptAutocompleteRestrictionFromDeclaration::test_the_request_naming_a_different_vocabulary_directly_is_ignored` becomes `test_a_vocabulary_the_field_does_not_declare_never_widens_it`. The same request (a field declared for rock types, a mineral vocabulary named) now returns nothing, not the rock concept.

**Why:** FR-014 and ADR 0029 make the endpoint read `vocabulary=` on top of a named field's restriction. The old assertion said the endpoint never reads it, which no longer holds. Its point, that a request can't reach concepts outside the declaration, still holds and is what the rewritten test asserts.

**Revisit if:** the endpoint ever lets a request name a vocabulary in place of a field's restriction, not inside it.

**ADR:** docs/adr/0029-a-search-may-name-a-vocabulary-when-no-field-is-named.md

## D7: `ConceptScheme.definition()` picks the language itself

**Decision:** `definition()` chooses the entry by the active language, then the vocabulary's default language, then the entry with no language, in `models.py`. It does not call `PropertyRows.in_reading_language`, as the design review asked.

**Why:** `tests/test_ui/test_architecture.py` forbids any core module importing `controlled_vocabularies.ui`, and a call-time import still counts. Both the architecture test and `PropertyRows.in_reading_language`'s own tests must stay unchanged, so the rule was copied rather than shared.

**Revisit if:** the reading-language rule moves into the core (a method on `Resource`) with `PropertyRows` delegating to it, which removes the copy.

**ADR:** none — local to this feature, nothing downstream inherits it

## D8: The demo seeds four vocabularies, and two demo tests say so

**Decision:** `seed_demo` loads the two new vocabularies the dataset pages use, so `tests/test_demo/test_seed.py` expects four vocabularies and `tests/test_demo/test_demo.py` finds the imported one by name. The mistaken form on the methods page is built when the page asks for it, so the demo's own system checks stay silent.

**Why:** Both tests assumed the demo held exactly two vocabularies, which this feature changes by design. No assertion was weakened. A form declared at import would make every start of the demo print W006.

**Revisit if:** the demo's seed is split per page.

**ADR:** none — it concerns the demo only
