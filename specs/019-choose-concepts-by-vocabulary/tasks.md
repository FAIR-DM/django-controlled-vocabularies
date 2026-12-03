# Tasks: Choose concepts from several vocabularies in one field

**Feature**: `019-choose-concepts-by-vocabulary` · **Spec**: [`spec.md`](./spec.md) · **Plan**: [`plan.md`](./plan.md) · **Research**: [`research.md`](./research.md)

Every task is test-first: the test is written and seen to fail before the change that makes it pass. Test scope per task is one class or one file. The full suite runs once per dispatch group.

New tests for the field go in `tests/test_forms.py`, one `Test<Subject>` class per area. Endpoint tests go in `tests/test_views.py`, check tests in `tests/test_checks.py`, demo tests under `tests/test_demo/`.

The prototype branch `prototype-vocabulary-inputs` holds working code for every task. Read it, then rebuild it test-first. Never cherry-pick from it.

---

## Phase 1: User Story 1 — A developer gives a concept field a search box per vocabulary (P1)

### Group 1

- [ ] T001 [US1] A concept widget can be narrowed to one vocabulary

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

`ConceptWidgetValidationMixin` and `ConceptWidgetReferenceMixin` gain `vocabulary = None`. A widget with a vocabulary offers only that vocabulary's concepts the model field accepts, or that vocabulary's concepts when it has no model field. Its search requests carry `vocabulary=`. A widget without one behaves exactly as before (FR-002).

- [ ] T002 [US1] The search endpoint narrows to a vocabulary

**Files**: `controlled_vocabularies/views.py`, `tests/test_views.py`

A `vocabulary` parameter narrows results to that vocabulary, on top of a named field's restriction. With no field named, it returns that vocabulary's concepts and never a collection. A `field` reference that resolves to nothing still returns nothing (FR-014). Write the ADR (`docs/adr/`, next free number) that supersedes ADR 0008's rule that a search is never scoped from the request's own values, for this case only.

### Group 2

- [ ] T003 [US1] The field builds one box per vocabulary

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

`ConceptsByVocabularyField(vocabularies, fields=None, **kwargs)` and `ConceptsByVocabularyWidget`, exported from the module. CHANGELOG `Unreleased: Added` entry (add `CHANGELOG.md` to this task's files). Vocabularies by URI or by an object with `.uri`. One optional `MultiConceptChoiceField` box per vocabulary, its widget narrowed to it, in order. A vocabulary listed twice is refused. Building reads no database (FR-001, FR-013).

- [ ] T004 [US1] Each box is drawn with its vocabulary's name and definition

**Files**: `controlled_vocabularies/forms.py`, `controlled_vocabularies/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html`, `tests/test_forms.py`

The plain template from the plan. Label: the vocabulary's name, else its URI. Help text: `skos:definition`, else `dcterms:description`, in the active language. Help text linked by `aria-describedby`. A vocabulary not in the database draws a box with its URI as label and offers nothing. A vocabulary name and definition containing markup render escaped. The definition is read through the existing `PropertyRows.in_reading_language`, as a `ConceptScheme.definition()` method (US1 scenarios 1 to 3 and 8, FR-005, FR-006, FR-011).

- [ ] T005 [US1] A record's concepts are sorted into their boxes and saved back together

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

On a model form the field finds its model field by name. Drawing sorts the held concepts into boxes. Saving writes every box's choices to the model field, each once. On a plain form, cleaning returns the chosen concepts. An untouched submission reports no change. A disabled field draws the record's concepts and saving keeps them (US1 scenarios 4 to 6, 10, 11, edge case "disabled", FR-003).

- [ ] T006 [US1] Concepts of an unlisted vocabulary are kept

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

A record holding a concept from a vocabulary the field doesn't list still holds it after the form saves (US1 scenario 7, FR-010).

- [ ] T007 [US1] How-to page

**Files**: `docs/how-to/choose-concepts-from-several-vocabularies.md`, `docs/how-to/index.md`

Declaring the field, what is kept, styling the markup, with a warning that help text may be imported text and must not be marked safe in an override. The example is the demo's dataset form as written in `demo/forms.py`. Sections for declaring a box's field and for errors are added by later stories. README points at the page (add `README.md` to this task's files).

### Group 3

- [ ] T008 [US1] W006 warns about a box its model field refuses

**Files**: `controlled_vocabularies/checks.py`, `controlled_vocabularies/apps.py`, `tests/test_checks.py`, `docs/how-to/choose-concepts-from-several-vocabularies.md`

Warns once per form, field and vocabulary, for every model form imported by the time checks run (the URL configuration is loaded first), naming all three, for a model form whose field lists a vocabulary the model field doesn't accept. Silent for an unrestricted model field, a plain form and an accepted vocabulary (US1 scenario 9, FR-012).

- [ ] T009 [US1] The demo's dataset pages

**Files**: `demo/models.py`, `demo/migrations/0002_dataset.py`, `demo/forms.py`, `demo/views.py`, `demo/urls.py`, `demo/menus.py`, `demo/templates/demo/dataset_*.html`, `demo/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html`, `demo/seed/earth_science_disciplines.ttl`, `demo/seed/study_regions.ttl`, `demo/management/commands/seed_demo.py`, `tests/test_demo/`

From the prototype, with docstrings on its views. Its form is the how-to's example, so its edit-page save test demonstrates SC-004. `seed_demo` loads the two vocabularies and creates the datasets. The list, detail, create, edit and methods pages render, and the edit page saves. The methods page shows W006's warning.

---

## Phase 2: User Story 2 — A developer sets up one box by declaring its field (P1)

### Group 1

- [ ] T010 [US2] `fields` declares a box's field, keyed by vocabulary

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

A declared field replaces the default box, with its widget narrowed to the vocabulary. A widget that isn't one of the package's concept widgets is not narrowed, which the docs say. A key the field doesn't list is refused, and so is a value that isn't a concept field (US2 scenarios 8 to 10, FR-004, FR-013).

- [ ] T011 [US2] A single box takes one concept, and the rest are kept

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

A `ConceptChoiceField` box takes one concept and shows the first the record holds. Every other concept of that vocabulary is kept on save (US2 scenarios 1 and 11, FR-010).

- [ ] T012 [US2] A declared label and help text replace the vocabulary's

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

A declared label replaces the name. A declared help text replaces the definition. The default empty help text shows the definition. `False` or `None` shows none (US2 scenarios 2 to 5, FR-005, FR-006).

- [ ] T013 [US2] A required box is reported by name

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

A required declared field makes its box required, and the whole field required unless the developer says otherwise. An empty required box with another filled refuses the form with code `box` and the box's label in the error's parameters, or with the field's own `incomplete` message (US2 scenarios 6 and 7, FR-007, FR-008).

- [ ] T014 [US2] Document declaring a box's field

**Files**: `docs/how-to/choose-concepts-from-several-vocabularies.md`, `demo/forms.py`

The section on `fields`: how many, label and help text, `help_text=False`, required, widget. The demo's form declares a single required "Main method" box and a regions box with its own help text.

---

## Phase 3: User Story 3 — A person sees each box's errors under it (P2)

### Group 1

- [ ] T015 [US3] A box's errors are drawn with the box, not the field

**Files**: `controlled_vocabularies/forms.py`, `controlled_vocabularies/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html`, `demo/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html`, `tests/test_forms.py`

`ConceptsByVocabularyBoundField`. A box's errors are drawn in `#<id>_error` inside its `[data-vocabulary]`, which gains `data-invalid`. They are absent from the bound field's errors and present in `form.errors`. A whole-field error stays in the bound field's errors. Other boxes keep their values (US3 scenarios 1, 2, 5, 6, FR-009).

- [ ] T016 [US3] A box with errors is marked for assistive technology, and no box blocks the browser

**Files**: `controlled_vocabularies/forms.py`, `tests/test_forms.py`

`aria-invalid="true"` and `aria-describedby` naming the error list and the help text, on the select, and copied by a few lines of script in the widget's `Media` onto the Tom Select control a person actually uses (Tom Select copies only `aria-label`). No box's select carries `required` (US3 scenarios 3 and 4, FR-009).

**Files**: also `controlled_vocabularies/static/controlled_vocabularies/js/` (new script beside `concept-inline.js`).

- [ ] T017 [US3] Document where errors show

**Files**: `docs/how-to/choose-concepts-from-several-vocabularies.md`

---

## Dependencies

Phase 1 groups in order, then Phase 2, then Phase 3. Each group leaves the tree green.
