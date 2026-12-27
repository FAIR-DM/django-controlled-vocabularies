# FS-006: Attaching concepts to a model

**Serves**: G2 (One-field consumption — attach concepts to any Django model through a single field, so a vocabulary evolves as data rather than a code release of every consumer)

A developer attaches concepts to a model of their own with one field: `ConceptField` for one concept, `MultiConceptField` for several. The field names the vocabularies its concepts come from, each by the URI its publisher gave it, optionally with the address it is published at. From that one declaration the developer gets a relation to `Record` limited to concepts, a restriction to the named vocabularies that holds in a form, in validation and, for several concepts, wherever a membership is written, protection from deletion for every concept a row holds, and a row that reads its concepts' names and URIs back. The column holds the concept's URI, so the value means something without a join. Nothing about a vocabulary is read while the model is imported, so a project migrates and starts before any vocabulary has been loaded, and `manage.py check` names what it is missing. Narrowing a field further, to a collection or a branch, is FS-008.

## User stories

### US-1 — A developer attaches one concept to a model with one declaration — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a model declaring a `ConceptField` naming a vocabulary that is loaded, **When** a concept of that vocabulary is assigned and the row saved and reloaded, **Then** the same concept comes back.
2. **Given** that model, **When** `makemigrations` and `migrate` run, **Then** a migration is made and applied, and `makemigrations --check` then reports no change.
3. **Given** a declaration passing `null`, `blank` and `related_name`, **When** the model is used, **Then** each behaves as on any other foreign key, and the column carries its foreign-key index.
4. **Given** a field declared optional with no concept assigned, **When** the row is validated and saved, **Then** it saves without error.

### US-2 — A developer attaches several concepts to a model with one declaration — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a model declaring a `MultiConceptField` naming a vocabulary that is loaded, **When** two of its concepts are attached and the row reloaded, **Then** both come back and no third.
2. **Given** that model, **When** `makemigrations` and `migrate` run, **Then** a migration is made and applied, and `makemigrations --check` then reports no change.
3. **Given** a row holding a concept, **When** the same concept is attached again, **Then** the row holds it once and nothing is reported as an error.
4. **Given** a row holding two concepts, **When** one is removed, **Then** the row holds the other and the removed concept still exists.
5. **Given** a declaration passing `related_name`, **When** the concept's side is read, **Then** the reverse accessor returns the rows holding it.
6. **Given** a model declaring a `ConceptField` and a `MultiConceptField`, or two `MultiConceptField`s, **When** it is used, **Then** each field has its own membership table and reverse accessor, and Django reports no clash.

### US-3 — A developer names the vocabularies a field draws on: one, several or none — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a field naming a vocabulary by its URI, **When** it is declared, **Then** it restricts to that vocabulary.
2. **Given** a field naming `Vocabulary(uri, source=…, format=…)`, **When** it is declared, **Then** it restricts to that vocabulary and keeps the source and format for loading it (FS-007).
3. **Given** a field naming a list of vocabularies, one of them twice, **When** it is declared, **Then** it restricts to their union and holds each URI once, the first declaration of it kept.
4. **Given** a field naming no vocabulary, **When** it is declared, **Then** it restricts to no vocabulary.
5. **Given** a field naming a vocabulary by a slug, an empty string, a value that is not a string, or a Windows path, **When** the module declaring it is imported, **Then** it is refused with a `TypeError` saying to name it by its URI.
6. **Given** a field naming a vocabulary with a source, **When** its migration is made, **Then** the migration records the URI and not the source, and the field rebuilt from what it records is equivalent.
7. **Given** any declaration, **When** the module declaring it is imported, **Then** no database query is made.

### US-4 — A developer's field admits only concepts of the vocabularies it names — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a `ConceptField` naming one vocabulary, **When** a row holding a concept of another vocabulary is cleaned with `full_clean()`, **Then** it is refused with a message naming the expected vocabulary, and a concept of the named vocabulary passes.
2. **Given** either field naming one vocabulary, **When** a form is built from the model, **Then** it offers only that vocabulary's concepts, and a submission carrying a concept of another vocabulary is rejected.
3. **Given** a `MultiConceptField` naming one vocabulary, **When** a concept of another vocabulary is attached through the relation, from the row's side or the concept's, **Then** it is refused with a message naming the expected vocabulary and the row's set is unchanged.
4. **Given** the same field, **When** several concepts are set at once and one is from another vocabulary, **Then** the whole write is refused and the row's set is unchanged.
5. **Given** either field naming two vocabularies, **When** a concept of either is assigned, attached or offered, **Then** it is accepted, and a concept of a third vocabulary is refused with a message naming both.
6. **Given** either field naming no vocabulary, **When** a concept of any vocabulary is assigned or attached, **Then** it is accepted, and a form offers every concept in the database.
7. **Given** either field, whatever it names, **When** a collection is assigned, attached or offered, **Then** it is never accepted or offered, because the field holds concepts only.
8. **Given** a field naming no vocabulary, **When** a URI no concept holds is assigned, **Then** it is refused without naming an empty vocabulary.
9. **Given** a vocabulary loaded after the project started, **When** a form is next built, **Then** its concepts are offered, with no restart.

### US-5 — A developer cannot delete a concept a row holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a row holding a concept through either field, **When** the concept is deleted, singly or by a queryset delete, **Then** the deletion is refused with `ProtectedError`, and the concept, the row and, for several concepts, the membership remain.
2. **Given** the same row, **When** the vocabulary holding that concept is deleted, **Then** the deletion is refused and nothing in the vocabulary is removed.
3. **Given** a concept no row holds, **When** it is deleted, **Then** it is deleted.
4. **Given** a row holding concepts, **When** the row itself is deleted, **Then** it goes, with its memberships, and every concept it held remains.
5. **Given** a concept removed from every row's set, **When** it is deleted, **Then** the deletion succeeds.
6. **Given** a field naming no vocabulary, **When** a concept it holds is deleted, **Then** the deletion is refused, because the protection does not depend on the restriction.

### US-6 — A developer reads back the names and URIs of a row's concepts — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a row whose concept has a preferred label in the active language, **When** `get_<field>_label()` is read, **Then** it is the label in that language, and `get_<field>_labels()` gives one such label for each concept of a `MultiConceptField`.
2. **Given** a concept with no preferred label in the active language, **When** its label is read from the row, **Then** it is the concept's `pref_label`, its name in the vocabulary's default language.
3. **Given** a row holding concepts, **When** `get_<field>_uri()` or `get_<field>_uris()` is read, **Then** it is each concept's own URI, unchanged.
4. **Given** a row holding nothing, including a `MultiConceptField` row not yet saved, **When** either accessor is read, **Then** a single field returns `None` and a several-concept field an empty list, with no error.
5. **Given** a model that already defines a method of an accessor's name, **When** the field is declared, **Then** the model's own method is kept.

### US-7 — A developer reads a concept's URI straight from the row's column — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a row holding a concept through a `ConceptField`, **When** its column is read, **Then** it holds the concept's URI, not a database id.
2. **Given** a row written with only a concept's URI in the column, **When** it is reloaded, **Then** it reads back the concept.
3. **Given** a loaded row, **When** `get_<field>_uri()` is read, **Then** no query is made.
4. **Given** a URI no concept holds, **When** a row is written with it, **Then** the database refuses it, as for any foreign key.
5. **Given** a `MultiConceptField`, **When** its membership table is read, **Then** its concept column holds the concept's URI too.

### US-8 — A developer requires a several-concept field to hold at least one concept — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a `MultiConceptField` declared with `blank=True`, **When** a saved row with no concepts is cleaned, **Then** it passes, and a form submitted with nothing selected is valid.
2. **Given** a `MultiConceptField` declared without `blank=True`, **When** a saved row with no concepts is cleaned with `full_clean()`, **Then** it is refused with a message naming the field.
3. **Given** the same required field, **When** a form is submitted with nothing selected, **Then** it is rejected.
4. **Given** two required fields on one model, **When** a saved row is cleaned, **Then** each empty one is reported, and an error on another field is reported beside them.
5. **Given** a row not yet saved, **When** it is cleaned, **Then** the required-set rule is not applied, because its memberships cannot exist yet.
6. **Given** a model inheriting from one that declares a required field, **When** a row is cleaned, **Then** each empty field is reported once.

### US-9 — A developer migrates and starts before any vocabulary is loaded, and the check names what is missing — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a model whose field names a vocabulary that is not loaded, **When** `makemigrations` and `migrate` run against a database with no tables yet, **Then** both succeed.
2. **Given** the same project, **When** `manage.py check` runs, **Then** it reports the warning `controlled_vocabularies.W001`, naming the model, the field and the vocabulary's URI, for either field.
3. **Given** a field naming several vocabularies of which one is not loaded, **When** `check` runs, **Then** it warns about that one only.
4. **Given** a field naming no vocabulary, or naming only vocabularies that are loaded, even with no concepts, **When** `check` runs, **Then** it reports nothing for it.
5. **Given** a project that lists `controlled_vocabularies.W001` in `SILENCED_SYSTEM_CHECKS`, **When** `check` runs, **Then** it reports nothing for it.
6. **Given** a database whose tables do not exist yet, or no database configured at all, **When** `check` runs, **Then** the check reports nothing rather than failing.
7. **Given** the same project with the vocabulary not loaded, **When** a form is built from the model, **Then** it offers no choices and does not raise.

### US-10 — A developer who passes an option the field sets itself is told so — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a `ConceptField` declared with `on_delete` or `to_field`, **When** the module is imported, **Then** it is refused with a `TypeError` saying the field sets it itself.
2. **Given** a `MultiConceptField` declared with `through`, **When** the module is imported, **Then** it is refused with a `TypeError` saying the field makes its own membership model.
3. **Given** either field declared with `limit_choices_to`, **When** the module is imported, **Then** it is refused with a `TypeError` saying the field derives it.

## Behaviour

### The two fields

- `ConceptField` (`controlled_vocabularies/fields.py`) is a `ForeignKey` to `controlled_vocabularies.Record` with `to_field="uri"` and `on_delete=PROTECT`. `MultiConceptField` is a `ManyToManyField` to the same model. Both share `ConceptFieldMixin` and take `vocabulary=`, and FS-008's `collection=` and `branch=`; every other argument passes through to the Django field. The consumer may not supply `on_delete`, `to_field`, `through` or `limit_choices_to`.
- Both render as this package's search control, `ConceptChoiceField` or `MultiConceptChoiceField` (`ConceptFieldMixin.formfield()`; FS-009).
- The value held is the concept's URI: `<field>_id` on the consuming row and the concept column of the membership table, so a default is written as a URI and a dump reads without a join (#220).

### Naming vocabularies

- `vocabulary=` takes one URI or `Vocabulary`, a list of them, or nothing. `ConceptFieldMixin.normalise_vocabulary()` makes it a tuple of distinct `Vocabulary` values in declaration order, keeping the first of each URI. `require_uri()` refuses a value without a URI scheme of at least two characters, so a slug or a Windows drive path is refused with a `TypeError` naming the class and the argument.
- `Vocabulary(uri, source=None, format=None)` is a frozen dataclass. `source` is a local path or an `http(s)` address, and `format` a serialization the source's name or server does not give. `manage.py sync_vocabularies` loads every vocabulary an installed model's fields name, from its `source` or from its URI (FS-007).
- `ConceptFieldMixin.deconstruct()` records `vocabulary` as the tuple of URIs, and `collection` and `branch` when set, and removes `to`, `to_field`, `on_delete` and `limit_choices_to`. A source never reaches a migration, so moving one needs none. A migration that names a slug is refused as a model is (ADR 0026).

### The restriction

- `apply_vocabulary()` installs `resolve_restriction` as `limit_choices_to`. It returns, when called, `Q(type=Record.Type.CONCEPT)`, narrowed to `scheme__uri__in` the named URIs when there are any, and further by a collection or branch (FS-008). Nothing is queried while a declaration is read; the restriction is read each time a value is validated, a form is built, the widget renders or a search runs, so a vocabulary loaded later is picked up with no restart (ADR 0010).
- `ConceptField.validate()` refuses a value outside the restriction with the message `refusal()` picks: `invalid` naming the vocabularies' URIs, or `invalid_unrestricted` for a field naming none, keeping the foreign key's own `params`.
- A `MultiConceptField` is written through its manager after the row is saved, which validation never sees, so `refuse_concepts_the_restriction_does_not_admit()`, an `m2m_changed` receiver connected to each declaration's membership model in `contribute_to_class()`, refuses on `pre_add` any incoming concept outside the restriction, from the row's side (`pk_set`) or the concept's (`instance`), with the same messages. Raising aborts the whole write. It is connected for every concrete declaration, so none takes Django's fast path that skips the signal.
- A write aimed straight at the membership table, and a queryset `update()` of a `ConceptField` column, go round the restriction, as round every model-level rule.

### Deletion

- `ConceptField` is `on_delete=PROTECT`. `create_membership_model()` builds each `MultiConceptField`'s membership model, `<Model>_<field>`, as Django builds its own, with `on_delete=PROTECT` on the concept and `CASCADE` on the row. Django's collector applies both to a single delete, a queryset delete and a delete cascading from a vocabulary. Django writes no `ON DELETE` clause, so SQL run outside the ORM is not stopped.
- The membership model is `auto_created`, so it never appears in a migration or in `deconstruct()`, and its table is made and dropped with the consuming model's.

### Reading back

- `ConceptField.contribute_to_class()` adds `get_<name>_label()`, the concept's `display_label()` (FS-001), and `get_<name>_uri()`, the column's own value. `MultiConceptField` adds `get_<name>_labels()` and `get_<name>_uris()`, empty for an unsaved row. `contribute_accessor()` leaves a name the model already defines alone.
- Reading labels over a list costs a query per row, which `select_related("<field>")` or `prefetch_related("<field>")` collapses; `get_<field>_uri()` costs none.

### Required means at least one

- `full_clean()` skips many-to-many fields, so `MultiConceptField.install_required_set_check()` wraps the consuming class's `full_clean()` once, tagged so a subclass inheriting it is not wrapped again. The wrapper finds the class's required `MultiConceptField`s when called and adds a `required` error, `"%(field)s requires at least one concept."`, for each empty one, merged with the original errors.
- It runs only for a saved row and only when `validate_unique` is true. `ModelForm._post_clean()` passes `validate_unique=False` before `save_m2m()` writes the submission, so a form's own `required` decides there (#124). A plain `save()` checks nothing. A model that overrides `full_clean()` after declaring the field shadows the wrapper.

### The missing-vocabulary check

- `check_concept_field_vocabularies()` (`controlled_vocabularies/checks.py`), registered untagged in `ControlledVocabulariesConfig.ready()`, reads every URI the concept fields of installed models name in one query and returns a `Warning` with id `CHECK_ID` (`controlled_vocabularies.W001`) for each field and URI not loaded, hinting to run `sync_vocabularies` or silence the check. It is a warning because `migrate` runs the checks first, and it returns nothing on `DatabaseError` or `ImproperlyConfigured`, because a missing table or database is no evidence that a vocabulary is missing.

### Translation and indexing

- `default_help_text` on each field and the messages in `default_error_messages` and the required-set rule are lazily translated, with named placeholders. The `TypeError`s a declaration raises are developer diagnostics at import time and stay untranslated. The membership model's `verbose_name` is translated as Django's own is. W001's message and hint are translated.
- The foreign key keeps its index. The membership table's two foreign keys each carry their index and the pair is unique; the write guard looks concepts up by URI, which is unique. No other index is added.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A field names each vocabulary by its URI**, optionally with where it is published, and never by slug (ADR 0026, which superseded ADR 0022).
- **One parameter, three shapes**: one vocabulary, several (their union) or none, which gives up only the restriction and keeps the delete protection, the readback and the required rule.
- **A missing vocabulary is a warning, never a failure to start**, and the check is silent when it cannot ask the database.
- **The restriction is derived from the declaration on every path** (ADR 0010): validation and the form for one concept, and the relation's own write path, in both directions, for several.
- **A concept a row holds cannot be deleted** (`CONSTITUTION.md` Article IX); the protection runs one way.
- **The set of concepts is unordered**, and attaching a concept twice holds it once.
- **Required means at least one concept**, checked by `full_clean()` on a saved row.
- **An option the field owns is refused, never merged** (`on_delete`, `to_field`, `through`, `limit_choices_to`).
- **The column holds the concept's URI** (#220).
- **The two fields do not share an implementation** beyond `ConceptFieldMixin`.

## Out of scope

- How a concept and its name are stored and read: FS-001. Its URI: FS-002.
- Narrowing a field to a collection or a branch, and the check `controlled_vocabularies.W005`: FS-008.
- Loading the vocabularies a field names, `sync_vocabularies` and `CONTROLLED_VOCABULARIES`: FS-007.
- The search control a field renders as, its endpoint, the admin and the checks W002 to W004 and W006: FS-009.
- An order over a row's concepts, a cap on how many it holds, and a deprecated concept treated apart from others: not part of the package.
- Test models and factories (`tests/testapp/models.py`, `tests/factories.py`): FS-014.

## Code

- `controlled_vocabularies/fields.py` (`ConceptField`, `MultiConceptField`, `ConceptFieldMixin`, `Vocabulary`, `require_uri`, `create_membership_model`, `refuse_concepts_the_restriction_does_not_admit`; `ConceptFieldMixin.normalise_vocabulary`, `resolve_restriction`, `vocabulary_uris`, `refusal`, `apply_vocabulary`, `contribute_accessor`, `formfield`, `deconstruct`; `ConceptField.validate`, `contribute_to_class`; `MultiConceptField.install_required_set_check`, `contribute_to_class`)
- `controlled_vocabularies/checks.py` (`check_concept_field_vocabularies`, `concept_fields`, `CHECK_ID`), `controlled_vocabularies/apps.py` (`ControlledVocabulariesConfig.ready`)
- Docs: `docs/how-to/attach-a-concept-to-a-model.md`, `docs/how-to/attach-several-concepts-to-a-model.md`, `README.md`, `CONTEXT.md` (**ConceptField**, **`Vocabulary`**, **MultiConceptField**), `CONSTITUTION.md` Article IX, and `docs/adr/0010-a-restriction-is-derived-on-every-path-not-carried-on-one.md`, `0026-a-field-names-its-vocabulary-by-uri-and-may-say-where-it-is-published.md`
