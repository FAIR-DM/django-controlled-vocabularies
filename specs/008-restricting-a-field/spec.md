# FS-008: Restricting a field to a collection or branch

**Serves**: G2 (One-field consumption — attach concepts to any Django model through a single field, so a vocabulary evolves as data rather than a code release of every consumer)

A vocabulary of thousands of concepts is too much to offer in one field. A developer narrows a concept field inside the one vocabulary it names, in one of two ways: to the members of a collection the publisher defined (`collection=`), or to a branch of the hierarchy, one concept and every concept below it (`branch=`). Each names its target by URI. The restriction holds wherever the field's vocabulary restriction holds (FS-006): in the choices a form and the search offer, in validation, and on a several-concept field's write path. It is read each time it is used, so an import that changes the collection or the links below the root changes the field with no code change and no restart. A declaration that could mean two things is refused when the model is imported, and a target that has not been loaded is reported by `manage.py check`. Where the collection is ordered, a person browsing the choices sees them in the publisher's sequence. The walk down a branch is also a queryset method a developer can call.

## User stories

### US-1 — A developer restricts a field to a collection's members — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a field naming a vocabulary and one of its collections, **When** a member of the collection is assigned and the row validated, **Then** validation passes.
2. **Given** the same field, **When** a concept of the vocabulary that is not a member is assigned, **Then** validation fails with a message naming the collection.
3. **Given** a form built from the model, **When** its choices are read, **Then** they are exactly the collection's members.
4. **Given** the same declaration on a `MultiConceptField`, **When** a set holding a non-member is attached, from the row's side or the concept's, **Then** the whole write is refused and the row's set is unchanged, and a set of members attaches.
5. **Given** a concept added to the collection's document after the project started, **When** the field's choices are next read, **Then** it is among them.
6. **Given** an ordered collection, **When** the field's choices are read, **Then** its members are admitted as an unordered collection's are.
7. **Given** a collection with the same address segment in another vocabulary, **When** the field's choices are read, **Then** only the named vocabulary's collection counts.
8. **Given** a collection listing a URI no concept holds, a collection, or a concept of another vocabulary, **When** the field's choices are read, **Then** that member offers nothing and causes no error.
9. **Given** the declaration, **When** `makemigrations` and then `makemigrations --check` run, **Then** a migration records the collection's URI and the check reports no further change.

### US-2 — A developer restricts a field to a branch of the hierarchy — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a field naming a vocabulary and a concept of it as the branch root, **When** the root, or a concept two levels below it, is assigned, **Then** validation passes.
2. **Given** a concept below the root only because the root's document states it as `skos:narrower`, or only because its own document states `skos:broader` the root, **When** it is assigned, **Then** validation passes.
3. **Given** the same field, **When** a concept in a sibling branch is assigned, **Then** validation fails with a message naming the branch, and the concept above the root is refused too, because the branch runs downward only.
4. **Given** a root with nothing below it, **When** the field's choices are read, **Then** they are exactly the root.
5. **Given** a form built from the model, **When** its choices are read, **Then** they are exactly the branch, and a submission outside it is rejected.
6. **Given** the same declaration on a `MultiConceptField`, **When** a set holding a concept outside the branch is attached, from the row's side or the concept's, **Then** the whole write is refused and the row's set is unchanged, and a concept below the root attaches.
7. **Given** a concept added below the root after the project started, **When** the field's choices are next read, **Then** it is among them.
8. **Given** a collection linked below the root, or a concept of another vocabulary with the same address segment, **When** the field's choices are read, **Then** neither is among them.
9. **Given** the declaration, **When** `makemigrations` and then `makemigrations --check` run, **Then** a migration records the root's URI and the check reports no further change.

### US-3 — A developer reads a branch of the hierarchy as a queryset — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary three levels deep, **When** `Record.objects.in_branch(vocabulary_uri, root_uri)` is read, **Then** it returns the root and every record below it, at any depth.
2. **Given** links stated from either side at different levels, **When** the branch is read, **Then** every step follows both `skos:broader` from below and `skos:narrower` from above.
3. **Given** the same vocabulary, **When** the branch is read, **Then** the root's broader concept and its siblings are not in it.
4. **Given** stored links that form a cycle, **When** the branch is read, **Then** the read ends and returns each record once.
5. **Given** a concept below the root linked to a concept of another vocabulary, **When** the branch is read, **Then** neither that concept nor anything below it is returned.
6. **Given** a root URI held only by another vocabulary, or by no record, **When** the branch is read, **Then** it is empty.
7. **Given** the branch, **When** it is filtered further, **Then** it chains like any other queryset.

### US-4 — A developer's declaration that could mean two things is refused — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a collection or branch restriction on a declaration naming several vocabularies, or none, **When** the module is imported, **Then** it is refused with a `TypeError` saying the restriction needs exactly one vocabulary.
2. **Given** a declaration naming one vocabulary and a collection, or one and a branch, **When** the module is imported, **Then** it is accepted.
3. **Given** a declaration giving both a collection and a branch, **When** the module is imported, **Then** it is refused with a `TypeError` saying a field carries at most one restriction.
4. **Given** a collection or branch given as a slug, an empty string or a value that is not a string, **When** the module is imported, **Then** it is refused with a `TypeError` saying to name it by its URI.
5. **Given** a declaration with no restriction, naming several vocabularies or none, **When** the module is imported, **Then** it behaves as FS-006 describes.
6. **Given** any declaration with a restriction, **When** the module is imported, **Then** no database query is made.

### US-5 — A developer is told by `manage.py check` when a restriction's target has not been loaded — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** fields restricted to a collection and to a branch whose targets are not in the database, **When** `check`, `makemigrations` and `migrate` run, **Then** all succeed.
2. **Given** a field restricted to a collection the named vocabulary does not hold, **When** `check` runs, **Then** it reports the warning `controlled_vocabularies.W005`, naming the model, the field, the collection's URI and the vocabulary.
3. **Given** a collection URI that another vocabulary holds and the named one does not, or that the named vocabulary holds as a concept, **When** `check` runs, **Then** it is still reported, and an ordered collection satisfies it.
4. **Given** a field restricted to a branch whose root is not a concept of the named vocabulary, because it is missing, is a collection or is held by another vocabulary, **When** `check` runs, **Then** it reports `controlled_vocabularies.W005`, naming the model, the field, the root's URI and the vocabulary.
5. **Given** a collection that exists with no members, or a root that exists with nothing below it, **When** `check` runs, **Then** it reports nothing.
6. **Given** a project that lists `controlled_vocabularies.W005` in `SILENCED_SYSTEM_CHECKS`, **When** `check` runs, **Then** it reports nothing for it.
7. **Given** a database whose tables do not exist yet, **When** `check` runs, **Then** the check reports nothing rather than failing.
8. **Given** any number of restricted fields, **When** the check runs, **Then** it makes one query.

### US-6 — A person filling in a form browses an ordered collection's members in the publisher's sequence — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a field restricted to an ordered collection whose sequence is neither alphabetical nor the order the concepts were created in, **When** the person opens the search with nothing typed, **Then** the choices come in the collection's sequence.
2. **Given** the collection's sequence changed by a later import, **When** the search is next opened, **Then** it shows the new sequence.
3. **Given** the same field, **When** the person types a search term, **Then** the matches come back in the search's own order, by name, not in the collection's sequence.
4. **Given** a field restricted to an unordered collection, **When** the search is opened, **Then** only its members are offered, in the search's own order.
5. **Given** a member removed from the ordered collection, **When** the search is opened, **Then** it is gone and the others keep their relative order.

## Behaviour

### Declaring a restriction

- `ConceptField` and `MultiConceptField` take `collection=` and `branch=`, each the URI of its target (FS-006 for the fields). `ConceptFieldMixin.apply_restriction()` (`controlled_vocabularies/fields.py`) refuses both together, refuses a value that is not a URI through `require_uri()`, and refuses a restriction unless the declaration names exactly one vocabulary, each with a `TypeError` naming the class. A target's address is unique only within its vocabulary, so a restriction is resolved within that one (ADR 0021, as carried forward by ADR 0024; ADR 0026, ADR 0027).
- `ConceptFieldMixin.deconstruct()` records `collection` or `branch` beside the vocabulary's URI, never the `Q` it resolves to. Adding or changing one needs a migration.

### Resolving it

- `ConceptFieldMixin.resolve_restriction()`, the field's `limit_choices_to`, adds the restriction to the `Q` it already returns, so validation, a form's choices, the search control's queryset, the search endpoint and the several-concept field's write guard all follow from it (ADR 0010). It runs each time it is called, never while the declaration is read.
- A collection: the record of the named vocabulary with that URI and a collection type, `Record.COLLECTION_TYPES`; its members are `member_uris()` (FS-004), the entries under `skos:memberList` then `skos:member`. The field admits those of its members that are concepts of the vocabulary. A collection that is missing admits nothing.
- A branch: `uri__in` the subquery `Record.objects.in_branch(vocabulary_uri, root_uri)`, still limited to concepts, so a collection below the root is never admitted. A root that is missing, is a collection or belongs to another vocabulary admits nothing.
- `ConceptField.validate()` refuses a value outside the restriction with `invalid_restricted` ("… is not a valid concept in the '%(restriction)s' collection.") or `invalid_branch` ("… in the branch under '%(restriction)s'."), chosen by `refusal()`; the several-concept field's write guard raises the same messages.
- A queryset `update()`, or a write straight at a membership table, goes round the restriction. A concept removed from the collection, or moved out of the branch, stays on a row that holds it until the row is next validated.

### The branch walk

- `RecordQuerySet.in_branch(scheme_uri, root_uri)` (`controlled_vocabularies/models.py`) is one `WITH RECURSIVE` query over the `Link` table (FS-003), sent as a subquery inside the filter, with every table and column name from model metadata and every value a bound parameter. From the root, each step joins the links whose `skos:broader` target is a record found so far, or whose `skos:narrower` source is one, to the record at the other end, keeping only records of the vocabulary. `UNION` ends the walk on a cycle, returning each record once. It runs on SQLite and PostgreSQL.
- The links are copies of each record's document, so the branch follows the links as the last save or import stored them; a write that skips `save()` is followed once `refresh_links()` runs (ADR 0025).

### An ordered collection's sequence

- `ConceptAutocompleteView.order_queryset()` (`controlled_vocabularies/views.py`) orders the search's results by each member's place in the collection's `skos:memberList` (a `Case` over `linked_uris("skos:memberList")`), then `pk`, when the request names a field restricted to a collection, the collection is a `skos:OrderedCollection` and no search term is typed. Otherwise the view's own order, `(Lower("pref_label"), "pk")`, holds. No sequence is promised anywhere else, including a form's own queryset (ADR 0023).

### The check for an absent target

- `check_concept_field_restriction_targets()` (`controlled_vocabularies/checks.py`), registered in `ControlledVocabulariesConfig.ready()`, reads the vocabulary, URI and type of every restricted field's target in one query and returns a `Warning` with id `CHECK_ID_MISSING_RESTRICTION_TARGET` (`controlled_vocabularies.W005`) for a collection missing from its vocabulary or a branch root that is not a concept of it. It has its own id so that silencing W001 says nothing about a mistyped target, and it returns nothing on `DatabaseError` or `ImproperlyConfigured`.

### Translation and indexing

- `invalid_restricted`, `invalid_branch`, the W005 messages and their hints are lazily translated with named placeholders (`value`, `restriction`; `model`, `field`, `target` or `root`, `vocabulary`). A restricted field with no `help_text` of its own gets `default_restricted_help_text`, a static translated string that does not name the target. The declaration `TypeError`s stay untranslated.
- No index is added. The walk to children stating `skos:broader` reads the `Link` index on `(target, predicate)`, the walk to those a parent states as `skos:narrower` the foreign key's index on `source`, and both end at a record's unique URI (ADR 0027).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A field carries at most one restriction**, and a restriction needs exactly one vocabulary: a collection and a branch together could mean their overlap or their union (ADR 0021, carried forward by ADR 0024 and ADR 0027).
- **A restriction names its target by URI** (ADR 0026, which superseded ADR 0022's slug).
- **A bad declaration fails when the model is imported**, as `on_delete`, `through` and `limit_choices_to` already do.
- **An absent target is a warning with its own id, W005**, for the same reason a missing vocabulary is a warning.
- **A restriction is read live, on every path**, through `limit_choices_to` (ADR 0010).
- **A branch is inclusive, runs downward only, follows a link stated from either side, holds concepts only and ends on a cycle**, in one recursive query over `Link` (ADR 0027).
- **An ordered collection's sequence reaches browsing, not searching**, on the search endpoint and nowhere else (ADR 0023).

## Out of scope

- The fields themselves, naming vocabularies, the vocabulary restriction, deletion and W001: FS-006.
- What a collection is and `member_uris()`: FS-004. The `Link` table and `refresh_links()`: FS-003. Loading collections and links by import: FS-005.
- The search control and its endpoint apart from the ordered sequence: FS-009.
- Restricting a field to a list of concepts, and combining a collection with a branch: not part of the package (ADR 0024, ADR 0021).
- Test models with restricted fields (`CoreSample`, `DrillCore`, `IgneousSample`, `IgneousLog`): FS-014.

## Code

- `controlled_vocabularies/fields.py` (`ConceptFieldMixin.apply_restriction`, `resolve_restriction`, `refusal`, `apply_vocabulary`, `deconstruct`; `require_uri`; `default_restricted_help_text`; the messages `invalid_restricted` and `invalid_branch`)
- `controlled_vocabularies/models.py` (`RecordQuerySet.in_branch`)
- `controlled_vocabularies/views.py` (`ConceptAutocompleteView.order_queryset`, `declared_field`)
- `controlled_vocabularies/checks.py` (`check_concept_field_restriction_targets`, `CHECK_ID_MISSING_RESTRICTION_TARGET`)
- Docs: `docs/how-to/restrict-a-field-to-a-collection.md`, `docs/how-to/restrict-a-field-to-a-branch.md`, `CONTEXT.md` (**Restriction**, **Branch**), and `docs/adr/0021-a-field-carries-one-restriction-never-a-combination.md`, `0022-a-restriction-names-its-target-by-slug.md`, `0023-a-curators-order-reaches-browsing-not-searching.md`, `0027-a-field-may-be-restricted-to-a-branch-read-from-the-links-table.md`
