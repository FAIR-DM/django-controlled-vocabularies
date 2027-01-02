# FS-003: Relations between concepts

**Serves**: G4 (Faithful round-trip of managed vocabularies — vocabularies you author and manage here export as complete, valid SKOS, with nothing lost), G5 (Scale to large vocabularies — tens of thousands of concepts stay responsive to search, browse, and autocomplete), G7 (Vocabulary browsing — a human-facing interface to search and navigate concepts, across both locally managed and external vocabularies), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them)

Concepts link to one another through a broader/narrower hierarchy and a symmetric related association, so a vocabulary is a graph rather than a flat list. A link is a statement in the document of the concept that states it: an entry holding the target's URI under `skos:broader`, `skos:narrower` or `skos:related`, kept exactly as the publisher stated it. Only the stated direction is stored. A concept may sit under several broader concepts, and the package refuses nothing in a published graph: a self link, a repeated link, a pair stated both broader and related, a link to another vocabulary or to a URI the site does not hold, and a loop are all kept. Every link a record states is copied into the `Link` table each time the record is saved, so a developer can ask which records link to a concept with an indexed query rather than by reading every document, and a person reading a concept's page sees each relation from both ends. Links to concepts of other vocabularies (`skos:exactMatch`, `skos:closeMatch` and the other mapping predicates) are statements like any other and are copied the same way. How a document and its links are read in general is FS-001.

## User stories

### US-1 — A developer reads the broader, narrower and related concepts a concept states — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept "Granite" whose document states "Igneous rock" under `skos:broader`, **When** `granite.linked_uris("skos:broader")` is read, **Then** it returns the URI of "Igneous rock".
2. **Given** "Granite" stating both "Igneous rock" and "Plutonic rock" under `skos:broader`, **When** its broader links are read, **Then** both URIs are returned, in stored order.
3. **Given** a concept whose document states another under `skos:narrower`, **When** `linked_uris("skos:narrower")` is read, **Then** it returns that URI.
4. **Given** "Granite" stating "Quartz" under `skos:related`, **When** `linked_uris("skos:related")` is read, **Then** it returns the URI of "Quartz".
5. **Given** a concept that states no broader, narrower or related link, **When** `linked_uris()` is read for any of the three, **Then** the result is an empty list.

### US-2 — A developer finds the records that link to a concept — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

The other end of a link is read, never stored: the concepts narrower than "Igneous rock" that state it from their own side are the records linking to it under `skos:broader`.

**Acceptance scenarios**

1. **Given** "Granite" stating "Igneous rock" under `skos:broader`, **When** `Record.objects.linking_to(igneous.uri, "skos:broader")` is read, **Then** it returns "Granite".
2. **Given** a record linking to a URI only under `skos:related`, **When** `linking_to()` is read for that URI under `skos:broader`, **Then** the record is left out; **When** it is read naming no predicate, **Then** the record is returned.
3. **Given** a record that holds a concept's URI only as a literal, **When** `linking_to()` is read for that URI, **Then** the record is left out.
4. **Given** a record that states the same link twice, **When** `linking_to()` is read, **Then** the record is returned once.
5. **Given** records none of which link to a URI, **When** `linking_to()` is read for it, **Then** the result is empty.

### US-3 — A developer relies on the links table staying in step with the documents — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a record whose document states links and literals, **When** it is saved, **Then** it has one `Link` row for each top-level link entry, holding the record as `source`, the key as stored as `predicate` and the entry's URI as `target`.
2. **Given** a link stored under a predicate written as a full URI, **When** the record is saved, **Then** its row's `predicate` is the full URI as written.
3. **Given** a literal entry, or a link inside an embedded node, **When** the record is saved, **Then** it gives no row.
4. **Given** a document that states the same link twice, **When** the record is saved, **Then** it has two rows for it.
5. **Given** a saved record whose document is changed, a link removed and another added, **When** it is saved again, **Then** its rows are those of the new document, and saving once more leaves one set of rows.
6. **Given** a saved record, **When** it is saved with `update_fields` that leaves out `data`, **Then** its rows are kept as they were; **When** `update_fields` names `data`, **Then** they are rebuilt.
7. **Given** a record whose document is changed with `QuerySet.update()`, **When** the record is loaded again and `refresh_links()` is called, **Then** its rows match the new document.
8. **Given** a record with links, **When** it is deleted, **Then** its rows are deleted with it.
9. **Given** a site upgrading whose records have no `Link` rows yet, **When** migration `0003_record_links` is applied, **Then** each record's rows are built once, however many batches the records span, and the migration can be reversed.
10. **Given** a `Link` row, **When** it is shown as text, **Then** it reads as the source's URI, the predicate and the target.

### US-4 — A developer stores a vocabulary's links as its publisher stated them — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** "Granite" stating "Igneous rock" both under `skos:broader` and under `skos:related`, **When** it is saved, **Then** both statements are stored and both are read back.
2. **Given** a concept stating a link to its own URI, **When** it is saved, **Then** the statement is stored and nothing refuses it.
3. **Given** a concept stating a link to a concept of another vocabulary, or to a URI no record of the site holds, **When** it is saved, **Then** the statement and its `Link` row are stored as given.
4. **Given** a broader chain whose top concept states the bottom one as broader, closing a loop, **When** the records are saved, **Then** every statement is stored, no error is raised, and nothing walks the hierarchy on the save.

### US-5 — A person reading a concept's page sees each relation from both ends — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** "Granite" stating "Igneous rock" under `skos:broader`, **When** the page of "Igneous rock" is read, **Then** "Granite" is shown under `skos:narrower`, although no narrower statement was made.
2. **Given** a concept stating another under `skos:narrower`, **When** the other's page is read, **Then** the concept is shown under `skos:broader`.
3. **Given** "Granite" stating "Quartz" under `skos:related`, **When** the page of "Quartz" is read, **Then** "Granite" is shown under `skos:related`.
4. **Given** two concepts each stating the other under `skos:related`, **When** either page is read, **Then** the other is shown once, not twice.
5. **Given** a concept of another vocabulary stating "Igneous rock" under `skos:broader`, **When** the page of "Igneous rock" is read, **Then** that concept is not shown under `skos:narrower`.
6. **Given** a concept stating a collection under `skos:broader`, **When** the collection's page is read, **Then** it shows no `skos:narrower`: a collection's page turns no link round.
7. **Given** "Granite" whose broader link to "Igneous rock" is removed from its document and saved, **When** the page of "Igneous rock" is read, **Then** "Granite" is no longer shown under `skos:narrower`.

## Behaviour

### A link is a statement

- A link is a `{"@id": "…"}` entry in the stating record's `data` document, under the predicate the publisher used, and the document is its only source of truth (FS-001). `Resource.linked_uris(curie)` returns the `@id` of each link entry under a predicate, in stored order.
- Only the stated direction is stored. A file that states the hierarchy only with `skos:broader`, only with `skos:narrower`, or with both, is kept that way, and no inverse statement is written into any document, by the import or by a save (FS-005).
- A link is written by editing the document and saving the record; there is no method that adds or removes one, and no page or admin that edits one.

### The links table

- `Link` (`controlled_vocabularies/models.py`) has `source`, a foreign key to the stating `Record` (`related_name="links"`, `on_delete=CASCADE`); `predicate`, the key as stored in the document, a CURIE such as `skos:broader` or a full URI, up to 500 characters; and `target`, the entry's `@id`, up to 500 characters. `target` is a URI and not a foreign key, because a link may name a record the site does not hold. `str()` of a row is `source.uri predicate target`.
- `Record.link_rows()` returns one unsaved row for each top-level link entry of the record's document, every predicate included: literals and links inside an embedded node give none, and neither does a link whose predicate or target is longer than `LINK_URI_MAX_LENGTH` (500), which stays in the document. `Record.save()` builds a new record's rows; for a saved record it calls `Record.refresh_links()`, which deletes its rows and builds them again, unless a save with `update_fields` leaves out `data`. Both happen in the save's transaction, with no savepoint, so a failure rolls back the caller's transaction as a failed save would.
- A write that skips `save()`, such as `QuerySet.update()` or `bulk_create()`, leaves the rows as they were until `refresh_links()` is called on each record, loaded again.
- The table carries no unique constraint, so a link stated twice gives two rows. An import writes each distinct statement a file makes once, so it never repeats a link in a document (FS-005). Deleting the record a link names leaves the link and its row in place.
- Migration `0003_record_links` creates the table and builds the rows of every record already held (`build_links`), reading records and writing rows 1,000 at a time.

### Finding who links to a record

- `RecordQuerySet.linking_to(uri, *curies)` narrows records to those with a `Link` row whose `target` is `uri`, under one of `curies` when any are given, with an `EXISTS` subquery. A record that holds the URI only as a literal is not returned, and one that states the link more than once is returned once. It chains with any other filter.
- The walk down a whole branch of the hierarchy, `RecordQuerySet.in_branch()`, reads the same table and is FS-008's. Finding the collections that hold a concept with `linking_to()` is FS-004's.

### The other end of a link

- A concept's page shows, beside the links its own document states, the links other concepts of the same vocabulary state to it, turned round: a `skos:broader` link read as `skos:narrower`, `skos:narrower` as `skos:broader`, and `skos:related` as `skos:related` (`PropertyRows.INVERSES`, `PropertyRows.inferred_links`, `controlled_vocabularies/ui/rows.py`). It is one query on the `Link` table, whose sources are the concepts of the page's vocabulary.
- A turned-round link already stated by the concept is not shown again, and a source that states the same link twice is listed once. The turned-round entries follow the stated ones, ordered by the stating concept's `pref_label`.
- Only a concept's page turns links round; a collection's page shows only what its document states. A link stated by a concept of another vocabulary is not turned round.
- How each link is written on the page, as a short form leading to a record held here or as its URI otherwise, is FS-002 (US-9) and FS-012. A vocabulary's page reads the same table for its top concepts and each concept's broader concept (FS-011). A record's RDF holds only what its document states, with no inverse added (FS-013).

### Kept as published

- The package enforces no SKOS rule on links. A self link, a repeated link, a pair stated both `skos:broader` and `skos:related`, a link to a concept of another vocabulary, a link to a URI held nowhere, and a cycle in the broader chain are stored as stated; `validate_document` checks only the document's shape (FS-001).
- Nothing walks the hierarchy when a record is saved, so a cycle costs nothing to store. The one walk the package makes, the branch restriction, ends on a cycle (FS-008).

### Translation and indexing

- `Link.source`, `predicate` and `target` each have a lazily translated `verbose_name` and a non-empty, lazily translated `help_text` (held to that standard with the other models' fields, FS-001).
- `Link` has one declared index, `link_target_predicate` on `(target, predicate)`: who links to this URI, under which predicates. The index the `source` foreign key carries serves rebuilding one record's rows. There is no index on `predicate` alone and no unique constraint (ADR 0025).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A link is a statement in the stating record's document, kept as stated** (ADR 0024). The relational `ConceptRelation` model of 0.1.0, which stored one canonical direction and refused self links, duplicates, broader and related pairs and links across vocabularies, was replaced in 0.2.0.
- **Only the stated direction is stored; the other end is read.** The pages turn a link round when they show it, and a developer reads it with `linking_to()`.
- **No SKOS integrity rule is enforced on links, and cycles are not prevented.** What is wrong in a published graph is the publisher's to correct.
- **Links are copied into the `Link` table, rebuilt from the document on every save** (ADR 0025). The document stays the only source of truth; the table exists so the pages and the branch restriction ask who links to a record with an index instead of reading every document.
- **No tree library and no closure table** (ADR 0025): a tree library holds one parent per node and breaks on a cycle or an unheld target; a closure table costs more than a recursive query earns at the measured sizes.
- **The turned-round links come only from concepts of the page's own vocabulary**; a link stated from another vocabulary is shown on the page of the concept that states it.

## Out of scope

- The document, `validate_document` and `linked_uris()` as readers of any statement: FS-001.
- The short form a link to a record held here is written as: FS-002.
- Collections, their members and the collections that hold a concept: FS-004.
- What the import stores from a file's links: FS-005.
- Restricting a field to a branch of the hierarchy, `in_branch()`: FS-008.
- A vocabulary's top concepts and the broader concept on each row of its page: FS-011. The rest of a concept's page: FS-012. A record's RDF: FS-013.
- The test factories `LinkFactory`, `relation_graph` and `concept_below`: FS-014.
- Editing a link through a page or the admin: not part of the package (`GOALS.md` G1).

## Code

- `controlled_vocabularies/models.py` (`Link`, `Link.__str__`, the index `link_target_predicate`; `Record.save`, `Record.link_rows`, `Record.refresh_links`; `RecordQuerySet.linking_to`; `Resource.linked_uris`)
- `controlled_vocabularies/migrations/0003_record_links.py` (`build_links`)
- `controlled_vocabularies/ui/rows.py` (`PropertyRows.INVERSES`, `PropertyRows.inferred_links`, `PropertyRows.entries`)
- Docs: `docs/reference/reading-a-row.md`, `docs/explanation/what-an-import-keeps.md` (the `Link` table), `CONTEXT.md` (**Relation**, **Mapping**, **Link**), and `docs/adr/0024-a-vocabulary-is-stored-as-documents-of-its-published-statements.md`, `0025-a-records-links-are-copied-into-a-table.md`
