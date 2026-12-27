# FS-001: Vocabularies and concepts

**Serves**: G2 (One-field consumption — attach concepts to any Django model through a single field, so a vocabulary evolves as data rather than a code release of every consumer), G6 (Multilingual concepts — labels and definitions carry per-language values, editable one language at a time), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them)

A vocabulary is stored as one `ConceptScheme` row, and each concept or collection in it as one `Record` row. Every statement published about a row is kept in its `data` document, a JSON object in which each key is a predicate and each value a list of entries shaped as JSON-LD writes them: a literal with at most a language or a datatype, a link, or an embedded node holding statements of its own. The document is the only source of truth. A row also carries copies of what its document says, refreshed on every save so that lists sort and search without reading inside documents: `pref_label`, the name in the vocabulary's default language, on both models, and `search_text`, every preferred, alternative and hidden label, on a record. A developer reads a row's statements through its reading methods, in any language the publisher used, whatever languages the site configures. An import normally fills these rows; a developer may also create them in code. How a row's URI and slug are made is FS-002.

## User stories

### US-1 — A developer holds a vocabulary as one row — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** an empty database, **When** a vocabulary is created with the English name "Geothermics" in its document and the default language `en`, **Then** it can be retrieved, and its `pref_label` is "Geothermics".
2. **Given** that vocabulary, **When** its name in the document is changed to "Geothermal Science" and it is saved, **Then** its `pref_label` is "Geothermal Science".
3. **Given** a vocabulary whose document states no `skos:prefLabel` and a `dcterms:title`, **When** its name is read, **Then** it is the title.
4. **Given** a vocabulary holding records, **When** the vocabulary is deleted, **Then** its records are deleted with it.
5. **Given** a vocabulary, **When** it is shown as text, **Then** it reads as its name, and as its URI when it has no name.

### US-2 — A developer holds the concepts and collections of a vocabulary — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** the vocabulary "Geothermics", **When** a record of type `skos:Concept` with the English preferred label "Heat flow" is added to it, **Then** the record belongs to that vocabulary and its `pref_label` is "Heat flow".
2. **Given** a record, **When** its type is read, **Then** it is one of `skos:Concept`, `skos:Collection` and `skos:OrderedCollection`, and `is_collection` is true for the last two.
3. **Given** a vocabulary containing records, **When** `scheme.records` is listed, **Then** every record added to it, and only those, is returned.
4. **Given** a record nothing references, **When** it is deleted, **Then** it is gone from its vocabulary's records.
5. **Given** a record, **When** it is shown as text, **Then** it reads as its name, and as its URI when it has no name.

### US-3 — A developer stores every statement in a document, and a malformed one is refused — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a document mapping predicates to lists of literals, links, literals with a datatype, numbers and embedded nodes, **When** it is validated, **Then** it is accepted.
2. **Given** a value that is not an object (a list, a string, `None` or a number), **When** it is validated as a document, **Then** it is refused with the code `document_not_object`.
3. **Given** a document in which a predicate holds something other than a list of entries, or an entry carries both a language and a datatype, an unknown `@` key, a link with a qualifier, or a value that is not text, a number or a boolean, **When** it is validated, **Then** it is refused with the code `document_bad_entries`, naming the predicate.
4. **Given** a row whose document is malformed, **When** the row is cleaned with `full_clean()`, **Then** the error is reported on `data`.
5. **Given** a document holding two preferred labels in one language, or a broader link to a concept held nowhere on the site, **When** it is saved, **Then** it is stored as given.

### US-4 — A developer reads a row's name in any language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept with the preferred labels "Granite" (en) and "Granit" (de), **When** `label("de")` is called, **Then** it returns "Granit".
2. **Given** a concept named in `en-GB`, **When** `label("EN-gb")` is called, **Then** it returns the name, because the language tag is matched without regard to case.
3. **Given** a concept with no name in French, **When** `label("fr")` is called, **Then** it returns `None`.
4. **Given** a concept with preferred labels in English and German, **When** `display_label()` is called while German is active, **Then** it returns the German label, and while a language it has no label in is active, its `pref_label`.
5. **Given** any language tag a publisher used, **When** a label in it is stored, **Then** it is kept and read back, whether or not the site's `LANGUAGES` setting lists it.

### US-5 — A developer reads alternative and hidden labels, definitions and notes per language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept whose document holds two English alternative labels and one German one, **When** `values("skos:altLabel")` is read, **Then** it returns all three entries, each with its language, in stored order.
2. **Given** a concept with hidden labels, **When** `values("skos:hiddenLabel")` is read, **Then** they are returned, held apart from its alternative labels.
3. **Given** a concept whose document holds a definition, a scope note, an example, an editorial note, a history note, a change note and a general note in two languages, **When** each predicate is read with `values()`, **Then** each returns its own entries, each tagged with its language.
4. **Given** a predicate a row's document does not hold, **When** it is read with `values()`, **Then** the result is empty.

### US-6 — A developer reads a row's links and single values — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept linking to two broader concepts, **When** `linked_uris("skos:broader")` is read, **Then** it returns both URIs in stored order.
2. **Given** a predicate holding only literals, **When** `linked_uris()` is read for it, **Then** the result is empty.
3. **Given** a notation `GR-01`, a publisher given as a link and a version given as the number 3, **When** `first_value()` is read for each, **Then** it returns `"GR-01"`, the publisher's URI and `"3"`, and an empty string for a predicate the row does not hold.
4. **Given** a vocabulary whose document holds a definition in English and German, **When** `definition()` is read while German is active, **Then** it returns the German one; while a language it has none in is active, the one in the vocabulary's default language; and `dcterms:description` when it states no `skos:definition`.

### US-7 — A developer gives each vocabulary a default language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary whose default language is `en`, **When** a concept with English and German preferred labels is saved, **Then** its `pref_label` is the English one.
2. **Given** a vocabulary whose default language is `de`, **When** the same concept is saved in it, **Then** its `pref_label` is the German one.
3. **Given** a concept that holds only a German preferred label in a vocabulary whose default language is English, **When** it is saved, **Then** its `pref_label` is the German label.
4. **Given** a record, **When** its `default_language` is read, **Then** it is its vocabulary's.
5. **Given** a vocabulary with no default language, **When** it is cleaned with `full_clean()`, **Then** it is refused, because the default language is required.
6. **Given** a vocabulary whose default language is changed after it holds records, **When** each record is next saved, **Then** its `pref_label` follows the new default language.

### US-8 — A developer sorts and searches on columns copied from the document — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept with preferred, alternative and hidden labels and a definition, **When** it is saved, **Then** `search_text` holds every preferred, alternative and hidden label, one per line, and not the definition.
2. **Given** a saved concept, **When** its document is changed and it is saved, **Then** its `pref_label` and `search_text` follow the new document.
3. **Given** a saved concept or vocabulary, **When** its document is changed and it is saved with `update_fields=["data"]`, **Then** its `pref_label`, and a record's `search_text`, are refreshed and saved too.
4. **Given** a row whose document holds no name, **When** it is saved, **Then** its `pref_label` is empty.
5. **Given** a name longer than the column, **When** the row is saved, **Then** `pref_label` holds the name cut to 255 characters.

## Behaviour

### The two models

- `ConceptScheme` and `Record` share the abstract base `Resource` (`controlled_vocabularies/models.py`), which declares `uri`, `slug`, `pref_label` and `data` and the reading methods. `ConceptScheme` adds `default_language` (required, up to 16 characters) and a slug unique across vocabularies. `Record` adds `scheme` (a foreign key, `related_name="records"`, `on_delete=CASCADE`), `type` (`Record.Type`: `CONCEPT`, `COLLECTION` and `ORDERED_COLLECTION`, stored as the CURIE of the SKOS class) and `search_text`. `Record.COLLECTION_TYPES` holds the two collection types and `is_collection` says whether a record is one of them. How `uri` and `slug` are made is FS-002.
- A record belongs to exactly one vocabulary and is deleted with it. A record a consuming model references is protected from deletion (FS-006).
- `str()` of a row is `display_label()`, else its `uri`.

### The document

- `data` is a `JSONField` validated by `validate_document` when the row is cleaned. A document is an object; each key is a predicate, not starting with `@`; each value is a list of entries. An entry is a link (`{"@id": "…"}` and nothing else), a literal (`@value` of text, a number or a boolean, with at most one of `@language` and `@type`, each a string), or an embedded node, which is an object of statements validated the same way. `save()` does not call `full_clean()`, so a row written in code is not validated unless the caller cleans it.
- A key is a CURIE when its namespace is one of the six fixed prefixes in `PREFIXES` (`skos`, `dcterms`, `owl`, `rdf`, `rdfs`, `xsd`), and the full URI otherwise. `Namespaces.compact()` and `Namespaces.expand()` translate between the two (`controlled_vocabularies/predicates.py`).
- Statements are kept as published. The package enforces no SKOS rule on them: two preferred labels in one language, labels repeated across preferred, alternative and hidden, and a link to a concept held nowhere are all stored as given. Each entry carries its own language, so one language's labels and notes are stored without supplying or altering another's. A notation is a statement like any other, with no column of its own.

### Reading a row

- `values(curie)` returns the entries under a predicate, empty when there are none. `label(language)` returns the first literal in that language, matched without regard to case, under the model's `name_curies` in order (`skos:prefLabel` for a record; `skos:prefLabel`, then `dcterms:title` for a vocabulary), or `None`. `display_label()` returns `label()` in the active language, else `pref_label`. `linked_uris(curie)` returns the `@id` of each link entry in stored order. `first_value(curie)` returns the first entry's `@value`, else its `@id`, as text, or an empty string.
- `ConceptScheme.definition()` returns the vocabulary's `skos:definition`, else its `dcterms:description`, read through `entries_in_reading_language` (`controlled_vocabularies/_language.py`): the entries in the active language, else in the vocabulary's default language, else the entries that carry no language.
- A record's members, `member_uris()`, are FS-004's; its links as rows, `Link`, `refresh_links()` and `RecordQuerySet.linking_to()`, are FS-003's; `to_graph()` and `recorded_document()` are FS-013's.

### Copied columns and the default language

- `save()` sets `pref_label` from `name_in_default_language()`: the name in the row's default language (a vocabulary's own `default_language`; a record reads its vocabulary's), else the first literal under `name_curies` in any language, else an empty string, cut to `PREF_LABEL_MAX_LENGTH` (255).
- `Record.save()` sets `search_text` to every literal under `skos:prefLabel`, `skos:altLabel` and `skos:hiddenLabel`, in that order, one per line. A save with `update_fields` that names `data` also saves the copied columns (`derived_fields`).
- The default language is set on the vocabulary and is not checked against the site's `LANGUAGES`. A vocabulary an import creates takes the most common language among its records' preferred labels, or `LANGUAGE_CODE` when none carries one (FS-005). Changing a vocabulary's default language changes no URI or slug; each record's `pref_label` follows it when that record is next saved.
- Lists sort by `pref_label`, so a list's order is the same in every reading language, and a row is shown by its name in the reading language, else by `pref_label` (ADR 0024).

### Translation and indexing

- Every concrete, editable field of `ConceptScheme`, `Record` and `Link` has a lazily translated `verbose_name` and a non-empty, lazily translated `help_text`; `Record.Type`'s labels are translated.
- `validate_document`'s messages are translated, and the one that names a predicate carries it as the named placeholder `%(predicate)s` in `params`.
- `ConceptScheme.slug` and both `uri` columns are unique, so indexed. `Record.scheme` carries its foreign-key index. `unique_record_slug_per_scheme` makes a record's slug unique within its vocabulary. `record_scheme_type_label` indexes `scheme`, `type` and `Lower("pref_label")`, the order a vocabulary's concepts are listed in. `data` and `search_text` carry no index in the model: a question across documents is left to the project that needs it (ADR 0024), and the trigram indexes concept search uses on PostgreSQL are made by migration 0002 (FS-009).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A vocabulary is two tables holding documents of its published statements** (ADR 0024). The seven tables of 0.1.0 (`Concept`, label, note, relation and collection rows) were replaced in 0.2.0 by `ConceptScheme` and `Record`, with migrations restarting at a new `0001_initial` and no data migration; a site on 0.1.0 imports its vocabularies again after upgrading.
- **The document is the only source of truth.** `pref_label` and `search_text` are copies, refreshed on every save, kept only so sorting and searching need no lookup inside documents.
- **Statements are kept as published.** No SKOS rule is enforced, and a language tag is stored as the publisher wrote it, whatever the site configures.
- **The default language is the vocabulary's**, required, and decides which name is copied into `pref_label`. The site's `LANGUAGE_CODE` is only the fallback for a vocabulary an import creates from labels that carry no language.
- **A row is named in the reading language, else by `pref_label`, and lists sort by `pref_label`** (ADR 0024, which superseded ADR 0016's sorting by the name shown).
- **Field metadata, translated messages and deliberate indexes are the package's to provide**, because a project using a third-party package cannot add them.

## Out of scope

- How a row's URI and slug are made and kept, and the address a row is viewed at: FS-002.
- Relations between concepts and the `Link` table: FS-003. Collections and `member_uris()`: FS-004.
- Importing a published file, and the default language an import chooses: FS-005. Loading a site's declared vocabularies, and upgrading from 0.1.0: FS-007.
- Attaching a concept to a model, and the protection of a referenced record: FS-006.
- Concept search and its PostgreSQL indexes: FS-009. The browsing pages that show a row's statements: FS-010 to FS-012. A row's own RDF, `to_graph()`: FS-013.
- Test factories (`ConceptSchemeFactory`, `RecordFactory`, `labelled`) and the package-wide translation sweep: FS-014.
- Creating, editing or deleting a vocabulary through a page, and a lifecycle of the package's own on a concept: not part of the package (ADR 0024, `GOALS.md` G1).

## Code

- `controlled_vocabularies/models.py` (`Resource`, `ConceptScheme`, `Record`, `Record.Type`, `validate_document`, `PREF_LABEL_MAX_LENGTH`; `Resource.values`, `label`, `display_label`, `linked_uris`, `first_value`, `name_in_default_language`, `derived_fields`, `name_curies`; `ConceptScheme.definition`; `Record.is_collection`, `COLLECTION_TYPES`; the constraint `unique_record_slug_per_scheme` and the index `record_scheme_type_label`)
- `controlled_vocabularies/_language.py` (`entries_in_reading_language`), `controlled_vocabularies/predicates.py` (`PREFIXES`, `Namespaces`)
- `controlled_vocabularies/migrations/0001_initial.py`
- Docs: `docs/reference/reading-a-row.md`, `docs/explanation/what-an-import-keeps.md`, `CONTEXT.md`, and `docs/adr/0016-a-concept-is-named-in-the-reading-language.md`, `0024-a-vocabulary-is-stored-as-documents-of-its-published-statements.md`
