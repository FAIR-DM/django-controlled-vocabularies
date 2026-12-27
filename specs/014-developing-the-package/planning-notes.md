# FS-014 planning notes

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/019-choose-concepts-by-vocabulary/planning-notes.md (its third paragraph, on the demonstration's copy of the box template; the whole file is in FS-009's planning notes)

This is the third paragraph of 019's planning notes, word for word. 019 is the old specification for choosing concepts from several vocabularies in one field, now FS-009; "this merges" means that work. The box template is the package's `controlled_vocabularies/widgets/concepts_by_vocabulary.html`, and the demo's copy is `demo/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html`.

The demo carries its own styled copy of the box template, because the package ships none. django-mvp-forms is to provide styled boxes, and an issue asking for them is filed there once this merges.
