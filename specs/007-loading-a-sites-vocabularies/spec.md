# FS-007: Loading a site's vocabularies

**Serves**: G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them), G2 (One-field consumption — attach concepts to any Django model through a single field, so a vocabulary evolves as data rather than a code release of every consumer)

A site rarely uses one vocabulary, and the vocabularies it uses have to be in its database on every machine it runs on. `manage.py sync_vocabularies` loads all of them in one run, and is meant to run on every deploy. It loads two kinds: each vocabulary declared in the `CONTROLLED_VOCABULARIES` setting, under the slug the site gives it, and each vocabulary a concept field on an installed model names, read from the `source` the field gives or else from its URI. A model shipped in a reusable app therefore brings its vocabularies with it, and a project installing the app declares nothing. Each vocabulary is imported in a transaction of its own, through the same import as `import_skos` (FS-005), and gets its own report. Nothing is deleted: a record a source no longer lists is reported and kept. A vocabulary that fails is reported with its reason and leaves nothing behind, the others still load, and the command exits non-zero so a deploy script stops. A run can be limited to named vocabularies and rehearsed with `--dry-run`. With `CONTROLLED_VOCABULARIES_CACHE_DIR` set, every document fetched from an address is kept between runs, downloaded again only when the publisher has changed it, and imported from the kept copy while the publisher's server is down. Where a vocabulary comes from is remembered in settings and in field declarations, never in the database. A site upgrading from 0.1.0 loads its vocabularies again.

## User stories

### US-1 — A developer declares the site's vocabularies and loads them with one command — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary declared in `CONTROLLED_VOCABULARIES` under a slug, with a local file as its source, **When** `sync_vocabularies` runs in an empty database, **Then** the vocabulary is loaded and holds the declared slug, whatever its URI.
2. **Given** several declared vocabularies, **When** the command runs, **Then** every one of them is loaded in that one run.
3. **Given** a declared `http` or `https` address, **When** the command runs, **Then** the document is fetched as `import_skos` fetches one (FS-005) and loaded.
4. **Given** a declaration with a `format`, for a source whose name and server name no serialization, **When** the command runs, **Then** the source is read in that format.
5. **Given** a declared vocabulary already loaded, **When** the command runs again, **Then** it is found by its declared slug and updated in place, and no row is duplicated.
6. **Given** a source that no longer lists a record the vocabulary holds, **When** the command runs, **Then** the record is reported and kept.
7. **Given** a vocabulary that loads, **When** the command prints its report, **Then** the report comes under the slug or URI it was loaded by and says how many records were created, updated and absent from the source, as `import_skos` reports; at verbosity 0 nothing is printed.
8. **Given** a site that declares nothing and whose models name no vocabulary, **When** the command runs, **Then** it loads nothing and succeeds.

### US-2 — A developer limits a run to some vocabularies, or rehearses it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** one or more names on the command line, **When** the command runs, **Then** only those vocabularies are loaded: a declared one named by its slug, one a field names by its URI.
2. **Given** a name that is neither declared nor named by a concept field, **When** the command runs, **Then** it is refused before anything is loaded.
3. **Given** `--dry-run`, **When** the command finishes, **Then** every report was printed and nothing was kept, for the declared vocabularies and for those fields name alike.
4. **Given** `--dry-run` and a source that fails, **When** the command finishes, **Then** it still fails.

### US-3 — A developer's deploy stops when a vocabulary cannot be loaded — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** several declared vocabularies, one of which cannot be loaded, **When** the command runs, **Then** the others are loaded, the failing one is reported on the error output with its reason and nothing of it is kept, and the command exits non-zero, saying how many of how many could not be loaded.
2. **Given** a declared source that publishes a vocabulary other than the one already held under its slug, **When** the command runs, **Then** it is refused and neither vocabulary changes.
3. **Given** a vocabulary already loaded under a different slug, **When** it is declared and the command runs, **Then** it is reported naming the slug it holds, and it is not renamed.
4. **Given** a declared source that declares no vocabulary of its own, **When** a vocabulary is already held under its key, **Then** the source is loaded into that vocabulary; **when** nothing is held there, **then** it is refused, because there is nothing to load it into.
5. **Given** a declared key that is not a valid slug, or a declaration with no `source`, **When** the command runs, **Then** that declaration is reported as a failure and the others still load.

### US-4 — A developer installing a reusable app gets the vocabularies its models name — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** an installed model whose concept field, declared on the model itself or inherited from an abstract model, names a vocabulary with a source, **When** the command runs with nothing declared, **Then** the vocabulary is loaded from that source.
2. **Given** an abstract model that no installed model inherits, **When** the command runs, **Then** nothing it names is loaded.
3. **Given** a field naming a vocabulary by its URI with no source, **When** the command runs, **Then** the vocabulary is read from its URI, asking for Turtle, RDF/XML or JSON-LD.
4. **Given** a vocabulary that is also declared in settings, **When** the command runs, **Then** it is loaded from the declaration and no field's source is read for it.
5. **Given** several fields naming one vocabulary with different sources, **When** the command runs, **Then** it is loaded once, from the first field giving a source, and each other source is named as not read.
6. **Given** a field whose source publishes a vocabulary other than the URI it names, **When** the command runs, **Then** that source is refused and nothing of it is kept, the others still load, and the command exits non-zero.
7. **Given** a vocabulary a field names, already loaded, **When** the command runs again, **Then** it is updated in place and no row is duplicated.

### US-5 — A developer keeps the vocabularies a site fetches between runs — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** `CONTROLLED_VOCABULARIES_CACHE_DIR` naming a directory and a vocabulary fetched before, **When** the command runs, **Then** the request carries `If-None-Match` and `If-Modified-Since` from the kept copy, and a `304 Not Modified` imports the kept copy.
2. **Given** a kept copy, **When** the server cannot be reached, answers with a server error or the transfer times out, **Then** the kept copy is imported and the command reports the error and how long ago the server last sent or confirmed the copy.
3. **Given** no kept copy, **When** the fetch fails, **Then** the vocabulary fails as it does without a cache.
4. **Given** a kept copy, **When** the server answers `404`, or sends a document that does not parse, **Then** the vocabulary fails and the kept copy is not imported.
5. **Given** `--refresh`, **When** the command runs, **Then** every vocabulary is downloaded without asking whether it changed, a failure is not covered by a kept copy, and what was downloaded is kept.
6. **Given** no cache directory, **When** the command runs, **Then** nothing is kept between runs.

## Behaviour

### Declaring vocabularies

- `CONTROLLED_VOCABULARIES` is a dict, read by `conf.get_declared_vocabularies()`, which returns `{}` when the setting is absent. Each key is the slug the vocabulary is given on this site. Each value holds a `source`, a local path as a string or a `Path`, or an `http`/`https` address, and optionally a `format` (`turtle`, `xml` or `json-ld`).
- A key is checked against the `ConceptScheme.slug` field's own validators before its source is read, so letters, digits, hyphens and underscores pass and anything else fails that declaration. A declaration with no `source` fails too.
- A file shipped with the project is the documented first choice: it loads the same way on every machine, and a deploy does not depend on a remote server being up. A vocabulary a project publishes itself is shipped and declared the same way.

### The command

- `Command.handle()` (`controlled_vocabularies/management/commands/sync_vocabularies.py`) reads the declarations and `field_vocabularies()`, refuses with a `CommandError` any name given on the command line that is neither a declared slug nor a URI a field names, then loads the declared vocabularies first, in declaration order, and the vocabularies fields name after them.
- Each vocabulary goes through `attempt()`: `sync()` runs the load inside `transaction.atomic()`, and for a dry run raises `DryRun` (from `import_skos`'s command, FS-005) inside the block so the transaction rolls back after the report is made. A `SkosImportFailed` becomes a `CommandError` carrying every fatal finding, and any other `SkosImportError` a `CommandError` carrying its message.
- A vocabulary that loads is printed under the name it was loaded by, its slug or its URI, with `ReportRenderer`'s lines indented beneath it. One that fails is written to stderr as `name: reason`. At verbosity 0 nothing is printed on stdout; a failure is still written to stderr.
- After every vocabulary has been attempted, the command raises `CommandError` saying how many of how many could not be loaded when any failed, so it exits non-zero.
- `import_skos()` is called with the vocabulary held under the declared slug, or the vocabulary a field names, as its target, so the import refuses a source that declares some other vocabulary, and a source declaring none loads into the held one (FS-005).

### Finding a declared vocabulary again

- `load()` looks the slug up among the held vocabularies before importing. When one is held, the source is imported into it, so every later run finds it by its declared slug and never by a slug derived from its URI.
- When none is held, the import creates the vocabulary and `load()` then gives it the declared slug. When the source's vocabulary was already held under another slug (loaded by `import_skos`, for example), `load()` raises a `CommandError` naming the URI and the slug it holds, and the vocabulary is not renamed, because pages and links may already use its slug.

### Vocabularies the models name

- `field_vocabularies()` walks `concept_fields()` (`controlled_vocabularies/checks.py`), the `ConceptField` and `MultiConceptField` instances on every installed, concrete model, including fields inherited from an abstract one, and collects each `Vocabulary` by its URI, the declarations carrying a source first.
- A URI already loaded by a declaration in this run is skipped. A URI held by a vocabulary whose slug is declared is loaded from that declaration instead, when this run has not attempted it already.
- Otherwise `load_named()` reads the first declaration's `source`, or the URI itself when none gives one. When nothing was held under that URI and the import did not create it, the source publishes some other vocabulary, and a `CommandError` says so; the transaction rolls back and nothing of it is kept.
- A vocabulary loaded from a field takes the slug derived from its URI (FS-002).
- `report_unused_sources()` prints, under that vocabulary's report, each other source a field gave for it, as one that was not read. It prints nothing at verbosity 0.

### Fetching and the cache

- An address is fetched by `SourceResolver` (`controlled_vocabularies/management/sources.py`), exactly as for `import_skos`: `http` and `https` only, the standard library's handlers and nothing else, a 30-second read timeout, a 50 MiB ceiling and a 10-minute total deadline, and the address the document was served from as its base URI (FS-005; ADR 0006, ADR 0007). The fetch sends `ACCEPT`, naming Turtle, RDF/XML and JSON-LD before anything else, or `ACCEPT_NAMED_FILE` (`*/*`) for an address ending in an RDF file's extension, which names one representation already.
- `conf.get_cache_dir()` reads `CONTROLLED_VOCABULARIES_CACHE_DIR`, and returns `None` when it is absent. With a directory set, `Command.read()` hands each `SourceResolver` a `SourceCache`; `import_skos` never passes one. A local path is read as before and never copied.
- `SourceCache` keeps each address as two files named by the SHA-256 of the address: the body, and a JSON file holding its media type, the address it was served from, its `ETag`, its `Last-Modified` and when the server last sent or confirmed it. Each is written to a temporary file in the directory and moved into place, so a run reading the directory beside another never sees half a file. The directory is created on first use. A kept copy whose files cannot be read counts as none.
- With a copy kept, `SourceResolver.fetch()` sends `CachedCopy.conditional_headers()`. A `304` refreshes the copy's time and imports it. A server error (5xx), a connection that fails, and a transfer that fails or passes its deadline fall back on the copy, and `Command.read()` writes the reason and its age (`timesince`) to stderr. Any other refusal, such as a `404`, fails as it would without a cache, because the address itself is wrong. A fresh document replaces the kept copy before it is imported, so a document that does not parse fails, and is what the next run asks about.
- `--refresh` sets `SourceResolver.refresh`, which skips the kept copy, sends no conditional headers, never falls back, and keeps what it downloads.

### Upgrading from 0.1.0

- 0.2.0 stores a vocabulary in two tables in place of the seven earlier ones, and its migrations start again at a new `0001_initial` with no data migration, because the package is before 1.0 (FS-001). A site on 0.1.0 loads its vocabularies again from their published files after upgrading, and attaches again any concept a row of its own models referred to (`docs/how-to/upgrade-from-0-1-0.md`).

### Translation and indexing

- The command's help, the help of each argument, and every message it prints or raises are translatable with named placeholders; `TestSyncVocabulariesCommandI18nSweep` and `TestSourcesI18nSweep` sweep both modules' source for a bare literal or a positional placeholder. The count of failures uses `ngettext_lazy`.
- The command adds no model field and no index.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A site's vocabularies are declared in settings, keyed by the slug the site gives each.** Where a vocabulary comes from is remembered there and in field declarations, never in the database.
- **A field names its vocabulary by URI and may say where it is published** (ADR 0026), so a model in a reusable app brings its vocabularies; a project that wants its own copy declares it, and the declaration wins.
- **Every vocabulary loads in a transaction of its own.** A failure is reported and leaves nothing behind, the others still load, and the exit status tells a deploy script.
- **A declared vocabulary is found again by its slug, and a vocabulary is never renamed** to match a declaration.
- **Nothing is deleted.** A record a source no longer lists is reported and kept.
- **Fetching is `import_skos`'s own**: one source resolver, the standard library, bounded in time and size (ADR 0007), with identifiers resolved against the address the document was served from (ADR 0006).
- **The cache holds documents, never imported records, and covers a server that failed, never an address the server refused.**
- **A dry run is the real run rolled back** (ADR 0005).

## Out of scope

- The `Vocabulary(uri, source=, format=)` declaration, the refusal of a slug where a field names a vocabulary, a field's migration recording only URIs, and the warning `controlled_vocabularies.W001` for a vocabulary a field names that is not loaded yet: FS-006.
- The import itself, its report, the single-file command `import_skos`, the rules of a fetch and the untrusted-input scan: FS-005.
- The slug derived from a URI, and what a slug may be: FS-002.
- The storage change from 0.1.0 to 0.2.0: FS-001.
- The fixture vocabularies, the HTTP stub the tests serve them from, the test models naming vocabularies, and the translation sweep: FS-014.
- Scheduling repeat runs, retrying a failed one, deleting records a source no longer lists, and storing in the database where a vocabulary was fetched from: not part of the package.

## Code

- `controlled_vocabularies/management/commands/sync_vocabularies.py` (`Command`: `handle`, `attempt`, `fail`, `render`, `report_unused_sources`, `sync`, `read`, `load`, `load_named`; `field_vocabularies`; the command `sync_vocabularies` with `--dry-run` and `--refresh`)
- `controlled_vocabularies/management/sources.py` (`SourceCache`, `CachedCopy`, `Fallback`, `TransferFailed`, and `SourceResolver`'s `cache`, `refresh`, `fallback`, `fetch`, `keep`, `fall_back`, `accept`; `ACCEPT`, `ACCEPT_NAMED_FILE`; shared with FS-005)
- `controlled_vocabularies/conf.py` (`get_declared_vocabularies`, `get_cache_dir`)
- `controlled_vocabularies/checks.py` (`concept_fields`)
- Settings: `CONTROLLED_VOCABULARIES`, `CONTROLLED_VOCABULARIES_CACHE_DIR`
- Reused from FS-005: `controlled_vocabularies/management/rendering.py` (`ReportRenderer`), `controlled_vocabularies/management/commands/import_skos.py` (`DryRun`), `controlled_vocabularies/exchange/skos.py` (`import_skos`)
- Docs: `docs/how-to/load-the-vocabularies-your-site-uses.md`, `docs/how-to/upgrade-from-0-1-0.md`, `docs/reference/settings.md`, `CONTEXT.md` (**Declared vocabulary**, **Vocabulary cache**, **Dry run**), and `docs/adr/0004-operator-error-is-not-this-packages-to-prevent.md`, `0005-a-preview-is-the-real-operation-rolled-back.md`, `0006-a-document-identity-comes-from-where-it-was-published.md`, `0007-outbound-fetches-are-restricted-by-removing-handlers.md`, `0026-a-field-names-its-vocabulary-by-uri-and-may-say-where-it-is-published.md`
