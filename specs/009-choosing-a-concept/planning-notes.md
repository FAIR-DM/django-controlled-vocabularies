# FS-009 planning notes

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/019-choose-concepts-by-vocabulary/planning-notes.md (all of it)

These are 019's planning notes, word for word. 019 is the old specification for choosing concepts from several vocabularies in one field, now FS-009; "this feature" and "this merges" mean that work. #267 is this repository's issue for the prototype, and `PROTOTYPE.md` a file on the branch `prototype-vocabulary-inputs`.

The design was tried out on the branch `prototype-vocabulary-inputs`. Its `PROTOTYPE.md` and issue #267 record what was built and every decision taken. This feature is the whole of that prototype: the form field, the box template, the vocabulary parameter on the search endpoint and the widgets, the system check, the how-to page and the demo's dataset pages.

The prototype's code is a starting point, not the build. It has no tests, and its lint is not clean.

The demo carries its own styled copy of the box template, because the package ships none. django-mvp-forms is to provide styled boxes, and an issue asking for them is filed there once this merges.
