# Decisions

## The field is declared, never built by a model field

A model field's form field is built from the model field alone, which cannot know which vocabularies a particular form wants a box for or how each box behaves. The field is therefore declared on the form, the way a developer overrides any model form field. This also leaves every existing form unchanged.

## Sub-fields, not sub-widgets

The maintainer chose Django's `MultiValueField` shape: a developer passes a form field per box. A field carries a label, help text, `required`, error messages and a widget, which is everything a box needs, so one argument covers every way a box can be changed. Passing widgets would have needed a separate argument for each.

## Box errors leave the field's own error list

Django collects a `MultiValueField`'s sub-field errors onto the field, where they read as belonging to the group. The field raises each box's error with its own code, keeps it for the box to draw, and the field's bound field leaves errors with that code out of its own list. `form.errors` still holds them, so the form is invalid and code that reads errors still sees them.

## No `required` attribute on a box

The search widget hides the `<select>` it fills. A browser refuses to submit a form with an empty required control it cannot show, and shows nothing. The field reports an empty required box on submission instead.

## Design review outcomes

- The test file is `tests/test_forms.py`, mirroring `forms.py`.
- Screen-reader state reaches the control a person uses through a few lines of script, since Tom Select copies only `aria-label` from the select it hides.
- Searching by vocabulary with no field named is recorded in a new ADR, because it changes ADR 0008's rule for this one case.
- `kept` is worked out at clean time, so drawing a form runs no extra query.
- The definition is read through the existing reading-language helper.
- W006 sees only forms imported by the time checks run. FR-012 doesn't say so. It is a limit of what a check can read, not a change to what the field does, so it is documented in the how-to rather than put back to the maintainer.
