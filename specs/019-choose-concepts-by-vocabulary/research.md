# Research

## Assumptions checked

- **The search widgets can be limited to one vocabulary.** Checked on the prototype: the widget passes a `vocabulary` parameter to the search endpoint, which filters by it on top of the model field's own restriction. A real browser search in each box returned only that vocabulary's concepts.
- **`MultiValueField` with `require_all_fields=False` honours each sub-field's `required`.** Read in Django 5.2's `django/forms/fields.py`: an empty required sub-field adds its `incomplete` message, which defaults to the parent's "Enter a complete value."
- **A bound field's error list can be filtered.** `BoundField.errors` reads `form.errors[name]`. A `get_bound_field` returning a subclass changes what the field's template shows without changing `form.errors`. Checked on the prototype in a real browser.
- **The browser blocks a hidden required select.** Checked on the prototype: with `required` on the hidden select, the submit was blocked with no message on screen and no request reached the server.
