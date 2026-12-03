# Planning notes

The design was tried out on the branch `prototype-vocabulary-inputs`. Its `PROTOTYPE.md` and issue #267 record what was built and every decision taken. This feature is the whole of that prototype: the form field, the box template, the vocabulary parameter on the search endpoint and the widgets, the system check, the how-to page and the demo's dataset pages.

The prototype's code is a starting point, not the build. It has no tests, and its lint is not clean.

The demo carries its own styled copy of the box template, because the package ships none. django-mvp-forms is to provide styled boxes, and an issue asking for them is filed there once this merges.
