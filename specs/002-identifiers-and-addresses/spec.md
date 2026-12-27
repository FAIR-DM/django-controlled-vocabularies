# FS-002: Identifiers and addresses

**Serves**: G2 (One-field consumption — attach concepts to any Django model through a single field, so a vocabulary evolves as data rather than a code release of every consumer), G3 (Standards-compliant publishing — serve valid SKOS/RDF at stable, permanent concept URIs, with content negotiation), G4 (Faithful round-trip of managed vocabularies — vocabularies you author and manage here export as complete, valid SKOS, with nothing lost), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them)

Every vocabulary, concept and collection has one identifier, its `uri`, and one slug. A row that arrives from a publisher keeps the URI the publisher gave it, exactly as given. A row created in code without one is given a URI once, when it is first saved, composed from the site's configured base address and its slugs. A row's slug is made once too: from the last part of its URI where it has one, from its preferred label where it has none, or exactly as a developer supplies it. Neither ever changes afterwards, so a renamed concept, a vocabulary whose name arrives in another language, or a change of the site's base address moves no identifier and no address. A person browsing a site reads each vocabulary, concept and collection at an address made from its slugs, whoever owns its URI, and a link to a record held on the site is written as a short form made from the same slugs. A developer finds a row by its URI whether it is the site's own or a publisher's. An import refuses a subject whose identifier cannot be held.

## User stories

### US-1 — A developer relies on a row keeping the URI its publisher gave it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept recorded with the URI `https://publisher.example/Vocab/Granite`, **When** its `uri` is read, **Then** exactly that string is returned, not a value composed from this site's base address.
2. **Given** that concept, **When** its name changes and it is saved, **Then** its `uri` and its slug are unchanged.
3. **Given** that concept, **When** the site's `CONTROLLED_VOCABULARIES_BASE_URI` is changed and the concept is saved, **Then** its `uri` is unchanged.
4. **Given** a vocabulary and a collection each imported with a URI from a publisher, **When** their `uri` values are read, **Then** each is the URI it was given, and a concept's URI is not derived from its vocabulary's.
5. **Given** a record matched by its URI on a later import, **When** the import replaces its document, **Then** its URI is not rewritten, normalised or re-cased.
6. **Given** a `urn:` identifier, or an identifier in any other scheme that cannot carry executable content, **When** it is imported, **Then** it is held verbatim.

### US-2 — A developer looks a row up by its URI — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept whose `uri` is a publisher's, **When** it is looked up with `Record.objects.get(uri=...)`, **Then** that concept is returned.
2. **Given** a concept created on this site, **When** it is looked up by its own `uri`, **Then** it is returned.
3. **Given** a URI no record holds, **When** it is looked up, **Then** `Record.DoesNotExist` is raised, for a publisher's URI as for one of this site's.
4. **Given** a vocabulary, **When** it is looked up with `ConceptScheme.objects.get(uri=...)`, **Then** it is returned.

### US-3 — A developer creates a row without a URI and it is given one, once — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a base address of `https://example.org/vocabularies`, **When** a vocabulary named "Rock types" is created without a URI, **Then** its URI is `https://example.org/vocabularies/rock-types`.
2. **Given** that base address, a vocabulary with the slug `geothermics` and a concept created in it without a URI whose slug is `heat-flow`, **When** its URI is read, **Then** it is `https://example.org/vocabularies/geothermics/heat-flow`.
3. **Given** a collection created without a URI, **When** its URI is read, **Then** it sits under a `collection` segment: `https://example.org/vocabularies/geothermics/collection/igneous`.
4. **Given** a row given a URI, **When** its name changes and it is saved, or the base address changes and it is saved, **Then** its URI is unchanged.
5. **Given** a project that sets no `CONTROLLED_VOCABULARIES_BASE_URI`, **When** a row is created without a URI, **Then** its URI is composed from `http://localhost:8000/vocabularies`, and a trailing slash on a configured base address is ignored.
6. **Given** two vocabularies, or two records, holding the same URI, **When** the second is saved, **Then** the database refuses it.

### US-4 — A developer relies on a slug made once and never moved — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a record created with the URI `https://publisher.example/vocab/Granite-Rock`, **When** it is saved, **Then** its slug is `granite-rock`; a URI with a trailing slash gives the segment before it; a URI with a fragment, `https://publisher.example/vocab#gabbro`, gives `gabbro`.
2. **Given** a record created without a URI and named "Igneous Rock", **When** it is saved, **Then** its slug is `igneous-rock`.
3. **Given** a name in a non-Latin script, such as "地質時代", **When** a slug is made from it, **Then** the slug keeps its letters.
4. **Given** a name with no character a slug can hold, such as "!!!", **When** a record is saved, **Then** its slug is `record`.
5. **Given** three records named "Granite" in one vocabulary, **When** they are saved, **Then** their slugs are `granite`, `granite-2` and `granite-3`; and three vocabularies named "Rocks" are `rocks`, `rocks-2` and `rocks-3`.
6. **Given** two records named "Granite" in two vocabularies, **When** they are saved, **Then** both have the slug `granite`.
7. **Given** a saved record or vocabulary, **When** its name changes and it is saved, **Then** its slug is unchanged.
8. **Given** two records of one vocabulary with the same slug, or two vocabularies with the same slug, **When** the second is written around the model's own slug-making, **Then** the database refuses it.

### US-5 — A developer supplies a slug — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a new record, **When** it is created with the slug `custom-slug`, **Then** its slug is exactly that value and is not made from its name or URI.
2. **Given** a record with a supplied slug, **When** its name changes and it is saved, **Then** the slug is unchanged.
3. **Given** a supplied slug that another record of the same vocabulary holds, **When** the record is cleaned with `full_clean()`, **Then** it is refused, because a slug is unique within its vocabulary.

### US-6 — A developer imports a vocabulary and its addresses never move — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept published as `https://example.org/rocks/granite`, **When** it is imported, **Then** its slug is `granite`; and published as `https://example.org/rocks#granite`, its slug is `granite`, the fragment.
2. **Given** a vocabulary imported once, **When** the publisher renames a concept and the file is imported again, **Then** the concept's slug and address are unchanged.
3. **Given** a vocabulary imported once, **When** its own name arrives in a different language on a later import, **Then** the vocabulary's slug is unchanged, and so is the address of every record in it.
4. **Given** two records in one vocabulary whose identifiers end in the same segment, **When** the file is imported, **Then** both are imported with distinct slugs, the suffix given in the order of their identifiers, and both keep them when the same file is imported again.
5. **Given** a record another vocabulary holds, **When** a file places it in the vocabulary being imported with `skos:inScheme` or `skos:topConceptOf`, **Then** it moves into that vocabulary and takes a slug unused there; **When** the file does not place it there, **Then** it is left where it is.

### US-7 — A developer relies on an import refusing an identifier that cannot be held — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a file whose concept or collection is a blank node, **When** it is imported, **Then** the whole run is refused and nothing is written.
2. **Given** a file holding a subject whose identifier begins `javascript:`, `data:` or `vbscript:`, **When** it is imported, **Then** the whole run is refused with a translated message and nothing is written.
3. **Given** a file holding an identifier longer than the 500 characters the `uri` column holds, **When** it is imported, **Then** the whole run is refused and nothing is written.
4. **Given** a refused re-import, **When** the database is read, **Then** what an earlier import stored is unchanged.

### US-8 — A user reads a vocabulary, concept or collection at an address this site makes from its slugs — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

A person browsing the site reaches an imported concept on this site even though its URI points at its publisher's.

**Acceptance scenarios**

1. **Given** an imported concept whose URI is on its publisher's site, **When** its page is opened, **Then** it is at `<mount>/<vocabulary-slug>/<concept-slug>/` on this site, and the page names the publisher's URI.
2. **Given** a collection, **When** its page is opened, **Then** it is at `<mount>/<vocabulary-slug>/collection/<collection-slug>/`, and a collection's slug at a concept's address, or a concept's slug at a collection's, finds nothing.
3. **Given** a row created on this site, with the pages mounted at the path of the base address, **When** its page address is compared with its URI, **Then** their paths are the same.
4. **Given** a concept or collection slugged in a non-Latin script, **When** its page is opened, **Then** it is served.
5. **Given** two vocabularies each holding a concept with the slug `granite`, **When** each address is opened, **Then** each serves the concept of the vocabulary its address names.

### US-9 — A user reads a link to a record held on this site as a short form — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept page whose statements link to another record held on this site, **When** the link is read, **Then** its text is `<vocabulary-slug>:<record-slug>` and it leads to that record's page.
2. **Given** a link to a record held nowhere on this site, **When** it is read, **Then** its text is the URI itself.

## Behaviour

### The URI

- `uri` is a `CharField` of up to 500 characters, unique for each model (`Resource.uri`). It is the row's identity; the database key never is. A vocabulary and a record are in separate tables, so uniqueness does not reach across them.
- `Resource.mint_identity()`, called from `save()`, gives a row the URI and slug it lacks and never changes one it has. A row saved with a `uri` keeps it verbatim: it is never composed, normalised or re-cased. A row saved without one is given `minted_uri()`: `{base}/{vocabulary-slug}` for a vocabulary (`ConceptScheme.minted_uri`), `{base}/{vocabulary-slug}/{record-slug}` for a concept and `{base}/{vocabulary-slug}/collection/{record-slug}` for a collection (`Record.minted_uri`), where `{base}` is `conf.get_base_uri()`.
- `conf.get_base_uri()` reads `CONTROLLED_VOCABULARIES_BASE_URI`, falling back to `DEFAULT_BASE_URI` (`http://localhost:8000/vocabularies`), without a trailing slash. It decides only the URI of a row created without one.
- Lookup by URI is the ORM's own: `Record.objects.get(uri=...)`, `ConceptScheme.objects.get(uri=...)`, `in_bulk(..., field_name="uri")`. There is no lookup method of the package's own, and no reading of this site's address back into slugs.
- Nothing stops a caller changing a stored `uri` or `slug` by writing around the model, for example with `QuerySet.update()`. Keeping a published identifier still is a matter of not editing it; a value that differs between two imports of the same vocabulary is a problem in the source file.

### The slug

- `slug` is a `SlugField` allowing Unicode, up to 255 characters. A vocabulary's is unique across vocabularies (`ConceptScheme.slug`, `unique=True`); a record's is unique within its vocabulary, whatever its type (`unique_record_slug_per_scheme`). A concept and a collection of one vocabulary therefore never share a slug, and a collection's address keeps its own segment besides (ADR 0017's segment, restated by ADR 0024).
- `mint_identity()`: a row with both a URI and a slug keeps both. A row with a URI and no slug takes its slug from the URI's fragment, else its last path segment (a trailing slash ignored), else its `pref_label`. A row with neither keeps a supplied slug, or takes one from its `pref_label`, and is then given its URI.
- `unique_slug()` slugifies with `allow_unicode=True`, cuts the base to `SLUG_BASE_LENGTH` (240) to leave room for a suffix, falls back to the model's name (`record`, `conceptscheme`) when nothing is left, and adds `-2`, `-3` and so on until no sibling (`siblings()`: every vocabulary, or the records of the same vocabulary) holds it. A supplied slug is kept as given and is not checked against siblings on save; a collision is refused by the database, or by `full_clean()` through the constraint.
- An import reads a file's records in the order of their identifiers (`SkosImporter.record_nodes`), so collision suffixes are the same on every run. A record matched by its URI keeps the slug it holds. A record another vocabulary holds is moved only when the file places it in the vocabulary being imported (`skos:inScheme`, `skos:topConceptOf`, or the vocabulary's `skos:hasTopConcept`); its slug is cleared and made again among its new siblings. Otherwise it is left alone and named in the report (FS-005).
- A vocabulary loaded from the `CONTROLLED_VOCABULARIES` setting takes the slug it is declared under (FS-007).

### Identifiers an import refuses

- `SkosImporter` refuses the whole run, before anything is written, for a subject that is a blank node, whose identifier's scheme is in `UNSAFE_SCHEMES` (`javascript`, `data`, `vbscript`), or whose identifier is longer than the `uri` column (`SkosImporter.identifiable`, `exchange/skos.py`). Every other scheme is accepted. Refusing those schemes keeps a hostile value out of the database; the pages still escape what they render, and link an identifier only when it is an `http` or `https` address (FS-011, FS-012). The report's fatal reasons and how a refused run is shown are FS-005's.
- A relative identifier resolves against the address a document was published at, the one it was served from after a redirect, not where a copy was read (ADR 0006, FS-005).

### Addresses on this site

- The browsing pages (`controlled_vocabularies/ui/urls.py`, namespace `controlled_vocabularies_ui`) route `<str:slug>/` to `vocabulary-detail`, `<str:slug>/<str:concept_slug>/` to `concept-detail` and `<str:slug>/collection/<str:collection_slug>/` to `collection-detail`. `<str:…>` rather than `<slug:…>`, because Django's slug converter refuses non-ASCII. An address is made from where the pages are mounted and the slugs, never from the URI. Where the pages are mounted, and `ui.W001`, which warns when that disagrees with the path of the base address, are FS-010's.
- A concept page's link to a record held on this site is written `<vocabulary-slug>:<record-slug>` and leads to its page (`PropertyRows.link`, `controlled_vocabularies/ui/rows.py`). The prefix is the vocabulary's slug, not a prefix its publisher uses (ADR 0018).

### Translation and indexing

- `uri` and `slug` carry lazily translated `verbose_name` and `help_text`, and the import's refusals are translated messages with named placeholders (FS-005).
- Both `uri` columns are unique, so the lookup by URI is an indexed equality; the vocabulary slug is unique; `unique_record_slug_per_scheme` serves a lookup by vocabulary and slug.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A row has one `uri`, held verbatim when a publisher gave it and composed once when it did not** (ADR 0024). The earlier split into a stored `static_uri`, a composed `uri` that moved with renames until publication, and a `local_url` (ADR 0001) is gone.
- **A slug is made once and read back forever** (ADR 0002). A renamed concept, a name arriving in another language, or a change in the site's languages never moves an address.
- **A slug comes from the published identifier, never from a translated name.** An opaque identifier gives an opaque address, accepted because a stable address matters more than a readable one.
- **A collision is resolved by a numeric suffix when the slug is made**, in the order of the identifiers on import, not refused.
- **Uniqueness is a per-model database constraint, and nothing more.** No check reaches across the two tables, and no save-time guard keeps a stored identifier from being rewritten around the model.
- **An import refuses only identifiers that cannot be held**: a blank node, `javascript:`, `data:` and `vbscript:`, and anything longer than the column.
- **A collection keeps its own address segment** beside a concept's, and **a short form's prefix is the vocabulary's slug** (ADR 0017, ADR 0018).

## Out of scope

- The models, the document, the reading methods and the copied columns: FS-001.
- Importing a file, the report and its fatal reasons, and the untrusted-input scan: FS-005. Loading a vocabulary under its declared slug: FS-007.
- Installing and mounting the browsing pages and the `ui.W001` check: FS-010. What a vocabulary's, concept's or collection's page shows: FS-011, FS-012. Serving RDF at a page's address: FS-013.
- Test factories that make a row with a publisher's URI: FS-014.
- Publishing a vocabulary under this site's own URIs, a rename tool that deliberately moves an address, and a prefix field of a vocabulary's own: not built.

## Code

- `controlled_vocabularies/models.py` (`Resource.uri`, `Resource.slug`, `Resource.mint_identity`, `Resource.unique_slug`, `Resource.siblings`, `Resource.minted_uri`, `SLUG_BASE_LENGTH`; `ConceptScheme.slug`, `ConceptScheme.minted_uri`; `Record.minted_uri`, `Record.siblings`; `unique_record_slug_per_scheme`)
- `controlled_vocabularies/conf.py` (`get_base_uri`, `DEFAULT_BASE_URI`); the setting `CONTROLLED_VOCABULARIES_BASE_URI`
- `controlled_vocabularies/exchange/skos.py` (`SkosImporter.run`, `SkosImporter.record_nodes`, `SkosImporter.claimed_nodes`, `SkosImporter.identifiable`, `UNSAFE_SCHEMES`)
- `controlled_vocabularies/ui/urls.py` (`vocabulary-detail`, `concept-detail`, `collection-detail`), `controlled_vocabularies/ui/rows.py` (`PropertyRows.link`)
- Docs: `docs/explanation/identifiers.md`, `docs/explanation/slugs-and-addresses.md`, `docs/reference/settings.md`, and `docs/adr/0001-uri-identity-dynamic-until-static.md`, `0002-an-address-is-minted-once-and-read-back-forever.md`, `0006-a-document-identity-comes-from-where-it-was-published.md`, `0017-a-collection-keeps-its-own-address-segment.md`, `0018-a-short-forms-prefix-comes-from-the-vocabularys-slug.md`, `0024-a-vocabulary-is-stored-as-documents-of-its-published-statements.md`
