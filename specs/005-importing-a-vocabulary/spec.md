# FS-005: Importing a vocabulary

**Serves**: G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them), G6 (Multilingual concepts — labels and definitions carry per-language values, editable one language at a time), G4 (Faithful round-trip of managed vocabularies — vocabularies you author and manage here export as complete, valid SKOS, with nothing lost)

A vocabulary arrives in this package by import. A developer points `import_skos()` at a published SKOS file in Turtle, RDF/XML or JSON-LD, and the vocabulary the file declares becomes one `ConceptScheme` row and each of its concepts and collections one `Record` row, each holding the URI its publisher gave it and every statement the file makes about it, in every language the file offers. Running the same import again brings the vocabulary up to date in place: every row is matched by its URI, a record the file contains ends up matching the file, and a record the file no longer mentions is left alone and named in the report. A run lands whole or not at all, and a file that could make the process expand entities without limit or fetch something from elsewhere is refused before it is parsed. The import returns a report as data rather than text. An operator runs the same import from a terminal with `import_skos`, naming a file on disk or the address the publisher serves it from, rehearses it with `--dry-run`, reads how many records were created, updated and left untouched, and relies on the exit status in a deployment script. Loading every vocabulary a site declares, and those its fields name, is `sync_vocabularies` (FS-007).

## User stories

### US-1 — A developer imports a published SKOS file from Python — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

A developer has a vocabulary published as a file and wants it in the database without retyping it.

**Acceptance scenarios**

1. **Given** a Turtle file declaring a vocabulary and three concepts, **When** it is imported, **Then** the vocabulary exists holding the URI the file gave it, the three concepts exist holding theirs, and each concept belongs to that vocabulary.
2. **Given** the same vocabulary published as RDF/XML and as JSON-LD, **When** each is imported into an empty database, **Then** the result is the same rows holding the same URIs and the same documents.
3. **Given** a file whose extension does not name its serialization, **When** it is imported with `serialization=` stating it, **Then** it imports as if the extension had. **Given** a file in a serialization other than Turtle, RDF/XML or JSON-LD, even when one is named, or a file that cannot be parsed or is not there, **When** it is imported, **Then** `SkosImportError` is raised naming the file, and the database is unchanged.
4. **Given** a file whose vocabulary URI is already held by a vocabulary here, whether imported or created in code, **When** it is imported, **Then** that vocabulary is updated rather than a second one created.
5. **Given** a file declaring no vocabulary of its own, **When** it is imported with no target, **Then** the run is refused and says why. **When** it is imported with `scheme=` naming an existing vocabulary, **Then** its concepts are added to that vocabulary, which keeps its own document.
6. **Given** a file declaring a vocabulary, **When** it is imported with `scheme=` naming a different one, **Then** the run is refused and nothing is written.
7. **Given** a file declaring more than one vocabulary, **When** it is imported with no target, **Then** the run is refused and names the vocabularies it found.
8. **Given** a file in which a concept, a collection or the vocabulary is a blank node, has a URI beginning `javascript:`, `data:` or `vbscript:`, or has a URI longer than the 500 characters the `uri` column holds, **When** it is imported, **Then** the run is refused, the report names the subject, and the database is unchanged.
9. **Given** a file with several separate problems of that kind, **When** it is imported, **Then** one run reports all of them, on the `SkosImportFailed` it raises, rather than stopping at the first.
10. **Given** a file that describes a concept it places in another vocabulary, as a file often does for a concept it maps to, **When** it is imported, **Then** that concept is not written and is named in the report's `held_elsewhere`.
11. **Given** a collection whose `skos:memberList` loops back on itself, **When** the file is imported, **Then** `SkosImportError` is raised naming it, and nothing is written.
12. **Given** any completed run, **When** its report is read, **Then** the URIs created, the URIs updated, the URIs present here but absent from the source and the URIs held by another vocabulary are each a list the caller reads, and a refused run's findings are a list of reasons and subjects, never a message to parse.
13. **Given** a file declaring a vocabulary and no concepts or collections, **When** it is imported, **Then** the run succeeds with the vocabulary and no records, and the report says what was created.

### US-2 — A developer imports the same file again and the vocabulary is brought up to date — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

By the time an import is run again, other data may already point at these concepts, so the vocabulary is updated in place, never deleted and created again.

**Acceptance scenarios**

1. **Given** a vocabulary imported once, **When** the identical file is imported again, **Then** nothing is created, no row is duplicated or recreated, every row keeps its database key and its document, and the report lists every row as updated.
2. **Given** a concept whose preferred label the publisher has since corrected, **When** the updated file is imported, **Then** the concept keeps its URI, its database key and its slug, and carries the new label.
3. **Given** a concept from which the publisher has removed an alternative label, a note or a link, **When** the updated file is imported, **Then** that statement is gone from the record, because the file is authoritative for every record it contains.
4. **Given** a concept or collection the updated file no longer mentions, or one added here by hand, **When** the file is imported, **Then** it is untouched, still present and still holding its URI, and the report names it as absent from the source.
5. **Given** a vocabulary whose own name, description or publication details the publisher has changed or dropped, **When** the updated file is imported, **Then** the vocabulary's document matches the file, and the vocabulary keeps its URI and its default language.
6. **Given** a record held by another vocabulary here, **When** a file places it in the vocabulary being imported, with `skos:inScheme`, `skos:topConceptOf` or the vocabulary's `skos:hasTopConcept`, **Then** it moves into that vocabulary and takes a slug unused there. **When** the file describes it without placing it, **Then** it is left untouched and named in `held_elsewhere`.
7. **Given** a run that is refused partway through, on a first import or a re-import, **When** it fails, **Then** the database is exactly as it was before the run started.
8. **Given** a vocabulary imported into a site configured for one language, **When** the site is configured for more languages and the same file is imported again, **Then** nothing stored changes: every value, URI, slug and database key is as it was.
9. **Given** a vocabulary imported once, **When** the publisher renames a concept, or the vocabulary's own name arrives in a different language, and the file is imported again, **Then** the slug and address of the vocabulary and of every record in it are unchanged (how a slug is made: FS-002).

### US-3 — A developer imports every statement a vocabulary publishes, in every language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

A published concept carries labels in several languages, notes, a notation, mappings and sometimes statements outside SKOS. All of it is kept.

**Acceptance scenarios**

1. **Given** a concept with preferred labels tagged `en`, `en-gb`, `en-us`, `fr`, `de` and `sv-se`, **When** it is imported, **Then** every one is stored under the tag the publisher gave it, whatever the site's `LANGUAGES` holds, side by side and with none substituted for another.
2. **Given** a site configured for `en-gb` only, or for `en` only, **When** a vocabulary tagged `en`, `en-gb` or `fr` is imported, **Then** each value is stored under its published tag and nothing is reported as set aside.
3. **Given** a concept with alternative and hidden labels, a definition and notes of several kinds, **When** it is imported, **Then** each is stored under the predicate it was published under, in its own language, and several values in one language are all kept.
4. **Given** a concept carrying a `skos:notation`, a mapping such as `skos:exactMatch` and a predicate from outside SKOS, **When** it is imported, **Then** each is stored in the concept's document, a mapping as a link, and none is set aside.
5. **Given** a literal with a datatype other than a plain string, or with no language, **When** it is imported, **Then** it is stored with its datatype, or with no language.
6. **Given** a statement whose object is a blank node, **When** it is imported, **Then** the blank node's own statements are stored embedded in the entry, a cycle of blank nodes ends, and importing the same file again stores the same document.
7. **Given** the vocabulary's own statements, such as its name, publisher, licence, version and date of change, **When** the file is imported, **Then** they are kept in the vocabulary's document.
8. **Given** a subject with no type that names the vocabulary with `skos:inScheme` or `skos:topConceptOf`, or that the vocabulary names with `skos:hasTopConcept`, **When** the file is imported, **Then** it becomes a concept. **Given** a subject that is neither typed as a concept or collection nor placed in the vocabulary, **Then** it is not a record and its statements are not kept. **Given** a subject typed as several of `skos:Concept`, `skos:Collection` and `skos:OrderedCollection`, **Then** it becomes a record of the last of those it matches.
9. **Given** a concept with no preferred label in the vocabulary's default language, **When** it is imported, **Then** it is still created (which name it shows: FS-001).

### US-4 — A developer gets a new vocabulary whose default language comes from what it publishes — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary whose records' preferred labels are mostly in `de-at`, **When** it is imported, **Then** the vocabulary's default language is `de-at` and every concept's `pref_label` is its `de-at` label.
2. **Given** a vocabulary whose labels carry no language tag, **When** it is imported, **Then** its default language is the site's `LANGUAGE_CODE`.
3. **Given** a vocabulary already held with the default language `en`, **When** a file mostly in `fr` is imported into it, or it is passed as `scheme=`, **Then** its default language is still `en`.

### US-5 — A developer imports the links between concepts as they were stated — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a file stating that one concept is broader than another, **When** it is imported, **Then** the stating concept's document holds the link under `skos:broader`.
2. **Given** a file stating the same relationship from the other end, as narrower, **When** it is imported, **Then** that concept's document holds it under `skos:narrower`, and no inverse the file did not state is stored.
3. **Given** a file stating that two concepts are related, **When** it is imported, **Then** the statement is stored once, in the document that made it.
4. **Given** a link whose other end is neither in the file nor held here, **When** the file is imported, **Then** the run succeeds and the link is stored.
5. **Given** a re-import of a file from which a link has been removed, **When** it runs, **Then** the link is gone and both concepts remain.
6. **Given** a file stating that a concept is broader than itself, or a cycle of broader links, **When** it is imported, **Then** each link is stored as published.

### US-6 — A developer imports collections, ordered ones in order — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a file containing a collection with members, **When** it is imported, **Then** the collection is a record of type `skos:Collection` holding its URI, inside the imported vocabulary, and `member_uris()` returns exactly those members.
2. **Given** a file containing an ordered collection, **When** it is imported, **Then** its type is `skos:OrderedCollection`, `member_uris()` returns its members in the order the file listed them, and the cells of the list are not records. **When** a re-import changes that order, **Then** the new order is stored.
3. **Given** an ordered collection stating members with both `skos:memberList` and `skos:member`, **When** it is imported, **Then** both are kept as stated.
4. **Given** a collection whose member is neither in the file nor held here, **When** it is imported, **Then** the collection is created and the member is stored as stated.
5. **Given** a re-import in which a collection has gained one member and lost another, **When** it runs, **Then** its membership matches the file and it keeps its URI.
6. **Given** a collection identified only by a blank node, **When** the file is imported, **Then** the run is refused and names it, on the rule that governs concepts.

### US-7 — A developer imports untrusted files, and one that would expand without limit or fetch from elsewhere is refused — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

An imported file is untrusted input. A developer offering an upload, or importing a file a third party published, is protected without doing anything.

**Acceptance scenarios**

1. **Given** an RDF/XML file declaring entities (such as nested entities that expand a few hundred bytes into megabytes) or referencing an external DTD or entity, **When** it is imported, **Then** `UnsafeRdfXmlError` is raised before the file is parsed, naming why, and nothing is written.
2. **Given** a JSON-LD file whose `@context` names a remote location, as a string, inside an array at any depth or on an embedded node, or carries an `@import`, **When** it is imported, **Then** `UnsafeJsonLdError` is raised before the file is parsed, and nothing is fetched.
3. **Given** ordinary RDF/XML with no DTD, or JSON-LD with an inline context carrying no such reference, **When** it is imported, **Then** it imports normally.
4. **Given** code that catches `(SkosImportError, SkosImportFailed)`, **When** the safety scan refuses a file, **Then** that code catches it, because both unsafe-file errors are `SkosImportError` subclasses.
5. **Given** a refused run whose subject carries control characters, escape sequences or newlines from the document, **When** its findings are rendered, **Then** those characters are stripped, so a document cannot drive an operator's terminal or fake an extra line.

### US-8 — An operator imports a vocabulary file from a terminal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

An operator setting up or refreshing a deployment has a published SKOS file on disk and works from a shell or a deployment script, not a Python prompt.

**Acceptance scenarios**

1. **Given** an empty database and a published SKOS file on disk, **When** `python manage.py import_skos <path>` is run, **Then** the vocabulary and its records exist afterwards and the output names how many records were created.
2. **Given** a database already holding that vocabulary, **When** the command is run again with the same file, **Then** the output names what was updated rather than created, and no record is duplicated.
3. **Given** a file whose serialization cannot be told from its name, **When** the command is run with `--format`, **Then** it imports as if the name had carried it.
4. **Given** a path that does not exist, **When** the command is run with it, **Then** it fails naming the path, writes nothing and exits non-zero. **Given** a path that exists and cannot be read, **Then** it fails saying so, distinctly from a missing one.
5. **Given** the command's options, **When** they are read, **Then** none names a target vocabulary: the source declares which vocabulary it is.

### US-9 — An operator imports a vocabulary straight from its publisher's address — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a published document reachable over HTTP or HTTPS whose URIs are absolute, **When** the command is run with that URL, **Then** it lands exactly as importing the same bytes from a file would, with the same records and the same report, and nothing records where it came from.
2. **Given** a published document stating its URIs relative to its own address, **When** the command is run with that URL, including one that redirects, **Then** its records are stored under URIs resolved against the address it was served from, never under a temporary file's location.
3. **Given** a URL that cannot be reached, answers with an error status, or does not answer, **When** the command is run with it, **Then** it fails naming the URL and what went wrong, writes nothing and exits non-zero, after a read timeout of 30 seconds at most.
4. **Given** a URL answering with something that is not RDF, such as a publisher's landing page, **When** the command is run with it, **Then** it fails saying the content could not be read, rather than reporting an empty vocabulary.
5. **Given** a source whose scheme is neither `http` nor `https`, **When** the command is run with it, **Then** it is refused as an unsupported source naming the scheme. **Given** a Windows path such as `C:/vocab/skos.ttl`, **Then** it is read as a path.
6. **Given** a URL that redirects to a scheme other than `http` or `https`, **When** it is fetched, **Then** it is refused without a connection being opened. **Given** a response larger than 50 MiB, or a transfer still running after ten minutes, **Then** it is abandoned and nothing is written.
7. **Given** a fetched document, **When** its serialization is settled, **Then** it is `--format` when given, else the extension of the address it was served from, else its `Content-Type`, and with none of those the command refuses it and says to pass `--format`.
8. **Given** an address that does not end in an RDF file's extension, **When** it is fetched, **Then** the request asks for Turtle, RDF/XML or JSON-LD, so an address serving several representations answers with one the importer reads.
9. **Given** a URL import, completed or refused, **When** the command finishes, **Then** no temporary file is left behind.

### US-10 — An operator rehearses an import with a dry run — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a populated database, **When** a source is imported with `--dry-run`, **Then** the output reports what would be created and updated, and no row anywhere has changed.
2. **Given** the same database and source, **When** a dry run is followed by a live run, **Then** the two reports are equal.
3. **Given** a source that would be refused, **When** it is dry-run, **Then** the refusal is reported and the command exits non-zero.
4. **Given** any dry run, **When** it finishes, **Then** its output ends by saying nothing was kept.

### US-11 — An operator reads what a run did — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** an import, **When** the command finishes, **Then** the output names how many records were created, how many updated and how many the vocabulary holds that the source no longer mentions, and then names each of those.
2. **Given** a file describing records that belong to another vocabulary, **When** the command finishes, **Then** the output also names how many were left untouched for that reason, and names each.
3. **Given** a run where nothing was created, updated or left untouched, **When** the command finishes, **Then** every count prints as zero rather than being left out.
4. **Given** `--verbosity 0`, **When** the command finishes, **Then** nothing is printed.

### US-12 — An operator relies on the exit status to stop a deployment when a run is refused — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a source declaring no vocabulary, including an empty file or one with no SKOS in it, **When** the command is run with it, **Then** it is refused saying the source declares no vocabulary, nothing is written and the exit status is non-zero.
2. **Given** a source the safety scan refuses, from a path or a URL, **When** the command is run with it, **Then** it is refused with that reason and nothing is parsed.
3. **Given** a source whose content is refused for several reasons, **When** the command is run with it, **Then** every reason is printed, not only the first, and nothing is written.
4. **Given** a source declaring more than one vocabulary, **When** the command is run with it, **Then** the importer's refusal is printed unchanged.
5. **Given** a source that imports and leaves records it no longer mentions in place, **When** the command finishes, **Then** the exit status is zero, because leaving them is a completed import.

### US-13 — A developer imports one of several vocabularies a file declares by naming it — **delivered**

Delivered in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/308 (v0.4.3)

Issue: https://github.com/FAIR-DM/django-controlled-vocabularies/issues/290

A published file sometimes declares a second vocabulary beside its own, for instance one its concepts map to. A developer who names the one they want gets it, rather than a refusal.

**Acceptance scenarios**

1. **Given** a file declaring two vocabularies, **When** it is imported with `scheme=` naming one of them, **Then** the run is not refused, and that vocabulary and the records the file places in it are imported.
2. **Given** the same import, **When** its report is read, **Then** the records the file places in the other vocabulary are not written and are named in `held_elsewhere`.
3. **Given** a file declaring two vocabularies, neither of them the one named, **When** it is imported, **Then** the run is refused as a mismatch and nothing is written.

## Behaviour

### Reading a file

- `import_skos(file, *, serialization=None, scheme=None, base_uri=None)` (`controlled_vocabularies/exchange/skos.py`) runs a `SkosImporter` and returns its `ImportReport`. The serialization is `serialization` when given, else `rdflib.util.guess_format` on the file's name; anything outside `SUPPORTED_FORMATS` (`turtle`, `xml`, `json-ld`) raises `SkosImportError` before rdflib sees the file. Content is never sniffed.
- RDF/XML is passed through `scan_rdf_xml` and JSON-LD through `scan_json_ld` (`exchange/safety.py`) before rdflib parses it, and the parse reads the file from its path so its base is the file's own location, or `base_uri` when given. A parse failure is raised as `SkosImportError` naming the file, or the `base_uri` when given, never a temporary file.
- `import_skos()` never makes a network request. A URL is fetched by the command first (below), and only the fetched bytes reach the scan.

### Which subjects become records

- The vocabulary is the subject the file types `skos:ConceptScheme`. With `scheme=` given, a declared vocabulary of another URI is `VOCABULARY_TARGET_MISMATCH`; without it, none is `VOCABULARY_UNDETERMINED` and more than one `VOCABULARY_AMBIGUOUS`. A file declaring the target and another vocabulary is meant to import the target (US-13); today `SkosImporter.declared_scheme` counts the other as a mismatch, so the run is refused.
- A subject typed `skos:Concept`, `skos:Collection` or `skos:OrderedCollection` becomes a record of that type, the last matched in that order winning (`RECORD_CLASSES`). An untyped subject that names the vocabulary with `skos:inScheme` or `skos:topConceptOf`, or that the vocabulary names with `skos:hasTopConcept`, becomes a concept. A record subject the file places in another vocabulary and not in this one is named in `held_elsewhere` and not written. Records are processed in URI order.
- A record subject that is a blank node is `MISSING_IDENTITY`, a URI whose scheme is in `UNSAFE_SCHEMES` (`javascript`, `data`, `vbscript`) is `REFUSED_IDENTITY`, and a URI longer than the `uri` column (500) is `IDENTIFIER_TOO_LONG`. Blank nodes used as structure, such as the cells of a `skos:memberList`, are read normally.

### What is kept

- Every statement a subject makes is kept in its row's `data` document (`SkosImporter.document`), keyed by predicate as a CURIE where its namespace has one of the fixed prefixes (`Namespaces.compact`) and as the full URI otherwise. A literal is `{"@value": …}` with its `@language` exactly as published, or an `@type` for a datatype other than `xsd:string`; a link is `{"@id": …}`; a blank node is embedded as its own statements, and one already being described is written empty so a cycle ends. Entries are sorted so the same file stores the same text; `skos:memberList` keeps its sequence. A `skos:memberList` that loops raises `SkosImportError`.
- `settings.LANGUAGES` plays no part in what is stored, and no language tag is matched, substituted or dropped. Nothing a file says about a record or the vocabulary is set aside. How the stored document is read, and how `pref_label` and `search_text` are copied from it, is FS-001's; the `Link` rows copied from a record's links are FS-003's; `member_uris()` is FS-004's.

### The vocabulary and its default language

- `SkosImporter.upsert_scheme` uses the vocabulary passed as `scheme=`, else the one already holding the declared URI, else a new one. A new vocabulary's `default_language` is the most common `@language` among its records' `skos:prefLabel` entries, or `settings.LANGUAGE_CODE` when none has one; an existing one keeps its own. The vocabulary's document is replaced by the file's statements about it each run. A file declaring no vocabulary, imported with `scheme=`, leaves that vocabulary's document alone.

### Running an import again

- Every row is matched by its `uri`. A matched record's type and document are replaced whole by what the file says now, so a statement the publisher dropped is gone; its database key, URI and slug stay. Nothing is ever deleted: each record of the vocabulary that the file did not mention is listed in `absent_from_source` and left as it was.
- A record held by another vocabulary moves into this one only when the file places it here with `skos:inScheme`, `skos:topConceptOf` or `skos:hasTopConcept`; its slug is then made again so it is unused in its new vocabulary. Otherwise it is named in `held_elsewhere` and left untouched.

### Refusals and the report

- The whole run is one `transaction.atomic()`. Every fatal finding is collected before anything is written, and any finding raises `SkosImportFailed`, carrying the report whose `fatal` lists them, so nothing is kept. `SkosImportError` (a file that cannot be read as usable SKOS) and `SkosImportFailed` (a readable file refused for its content) are sibling `ValidationError` subclasses in `exchange/exceptions.py`; `UnsafeRdfXmlError` and `UnsafeJsonLdError` subclass `SkosImportError`. All are exported from `controlled_vocabularies.exchange`.
- `ImportReport` (`exchange/report.py`) is a dataclass of lists: `created`, `updated` (the vocabulary's URI included), `absent_from_source`, `held_elsewhere` and `fatal`. A `FatalFinding` holds a `FatalReason`, the subject and its named placeholders, and `render()` formats `FatalReason.template` with `CONTROL_CHARACTERS` stripped from every value. The reasons are closed: `MISSING_IDENTITY`, `REFUSED_IDENTITY`, `IDENTIFIER_TOO_LONG`, `VOCABULARY_UNDETERMINED`, `VOCABULARY_TARGET_MISMATCH`, `VOCABULARY_AMBIGUOUS`. A reason names an outcome, and its message must hold on every path that raises it (ADR 0003).

### Untrusted input

- `scan_rdf_xml` runs the bytes through `defusedxml.sax` with a handler that does nothing, refusing entity declarations and external DTD or entity references as `UnsafeRdfXmlError`. Well-formedness is left to rdflib.
- `scan_json_ld` collects every `@context` at any depth (`iter_context_values`) and refuses, as `UnsafeJsonLdError`, a string context, a string inside an array context at any depth, and an object context with a string `@import` (`check_context_value`). Malformed JSON is left to rdflib's own parser to report.

### The `import_skos` command

- `import_skos` (`controlled_vocabularies/management/commands/import_skos.py`) takes one `source` and the options `--format` and `--dry-run`, plus Django's own `--verbosity`. It has no option naming a target vocabulary (ADR 0004). It checks a path that exists and cannot be read before importing, resolves the source with `SourceResolver`, and calls `import_skos()` with the resolved path, serialization and base URI. A refusal is raised as `CommandError`: every finding's `render()` on its own line for `SkosImportFailed`, the message for `SkosImportError`. The resolver's temporary file is removed whatever the outcome.

### Fetching a source

- `SourceResolver.classify` (`management/sources.py`) treats a value starting `http://` or `https://`, in any case, as a URL, refuses any other scheme of more than one character, and reads everything else as a path, so `C:` is a drive letter. A path goes to the import unchanged.
- A URL is fetched through `OPENER`, an `OpenerDirector` holding only `HTTPHandler`, `HTTPSHandler`, `HTTPRedirectHandler`, `HTTPErrorProcessor`, `UnknownHandler` and `HTTPDefaultErrorHandler`, so a redirect to another scheme cannot open a connection (ADR 0007). Each read has `TIMEOUT_SECONDS` (30), the body is written in chunks to a temporary file under `MAX_RESPONSE_BYTES` (50 MiB) and `MAX_TOTAL_SECONDS` (600), and a failure names the source as typed. The request sends `ACCEPT` (Turtle, then RDF/XML, then JSON-LD) unless the address ends in an RDF file's extension, when it sends `ACCEPT_NAMED_FILE`.
- The base URI handed to the import is the address the document was served from after redirects (ADR 0006). The serialization is `--format`, else the served address's extension, else `CONTENT_TYPE_SERIALIZATIONS[Content-Type]`, else a refusal asking for `--format`.
- `sync_vocabularies` (FS-007) fetches through the same `SourceResolver`, adding a `SourceCache` that `import_skos` never uses.

### Dry run

- `--dry-run` wraps the import in an outer `transaction.atomic()` and raises the private `DryRun` exception carrying the report once the import returns, so the importer's own transaction becomes a savepoint discarded with it. The importer is not told; the report is the one a live run against the same state produces (ADR 0005). A refused dry run raises as a live one does.

### Output

- `ReportRenderer` (`management/rendering.py`) yields, in order: the created, updated and absent-from-source counts, each absent record by URI, the count of records belonging to another vocabulary, each of those by URI, and for a dry run a last line saying nothing was kept. Every count prints, zero included, with a plural form chosen by `ngettext_lazy`. At verbosity 0 it yields nothing; a refusal is unaffected, since it is raised rather than rendered. The created and updated counts include the vocabulary itself.

### Translation

- Every message the import, the safety scan, the source resolver and the command put in front of a person, the command's help and its arguments' help included, is wrapped for translation with named placeholders only. The help strings are forced to `str` when the parser is built, because argparse refuses a lazy translation object. Developer-facing diagnostics, such as the `defusedxml` exception chained to an unsafe-file error, are not translated.
- The import adds no model field and no index.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **An import keeps every statement it reads, in every language, as published.** No tag is matched against `settings.LANGUAGES`, and nothing is set aside, so nothing has to be fetched again the day a site wants another language (ADR 0024).
- **Every row is matched by its URI, and re-import upserts.** The file is authoritative for each record it contains; a record it does not mention is reported and kept, because something may already reference it. Retiring a concept is never a side effect of reading a file.
- **The file says which vocabulary it is.** A programmatic caller may name a target for a file that declares none, or have one checked; the command takes no target, and pointing it at the wrong source is the operator's mistake to make (ADR 0004).
- **A run lands whole or not at all, and reports every problem at once.** The fatal set is small: a record subject whose URI cannot be held (a blank node, which no re-import could find again, an unsafe scheme, or a URI longer than its column), or a file whose vocabulary cannot be told.
- **The report is data, not text,** and each reason names an outcome whose message is true wherever it is raised (ADR 0003).
- **Imported files are untrusted.** RDF/XML and JSON-LD are scanned before parsing, at the cost of one dependency (`defusedxml`), and the fetch can only ever speak http and https, with three bounds on a transfer (ADR 0007). The operator is trusted, so the command does not restrict which addresses it fetches.
- **A fetched document's URIs resolve against the address it was served from** (ADR 0006).
- **A dry run is the real import rolled back,** never a prediction, and says so in its output (ADR 0005).
- **Leaving records untouched is a completed import,** so it exits zero; only a refusal exits non-zero.

## Out of scope

- The document's shape and its reading API, the copied columns `pref_label` and `search_text`, and which name a record shows in which language: FS-001.
- How a slug and an address are made, and the URI composed for a row created without one: FS-002.
- The `Link` table and the inverse links pages infer: FS-003. A collection's membership read back: FS-004.
- Naming a vocabulary on a field, with the source it is published at: FS-006.
- Declaring a site's vocabularies in settings, loading them and the vocabularies its fields name with `sync_vocabularies`, the vocabulary cache, and importing again after upgrading from 0.1.0: FS-007.
- The pages that show an imported vocabulary and its records: FS-010 to FS-012. Giving a vocabulary or record back as RDF: FS-013.
- The fixture vocabularies, the HTTP stub the tests serve them from, and the translation sweep: FS-014.
- An upload page or any other web-facing way to import, deleting or retiring records a source no longer mentions, storing where a vocabulary was fetched from, scheduling repeat runs, a target-vocabulary option on the command, restricting which addresses the command fetches, translating content between languages, and a throughput target for very large vocabularies (G5).

## Code

- `controlled_vocabularies/exchange/skos.py` (`import_skos`, `SkosImporter` with `read_graph`, `declared_scheme`, `record_nodes`, `claimed_nodes`, `claimed_elsewhere`, `identifiable`, `document`, `entry`, `upsert_scheme`, `upsert_record`; `SUPPORTED_FORMATS`, `UNSAFE_SCHEMES`, `RECORD_CLASSES`)
- `controlled_vocabularies/exchange/report.py` (`ImportReport`, `FatalFinding`, `FatalReason`, `FATAL_TEMPLATES`, `CONTROL_CHARACTERS`), `controlled_vocabularies/exchange/exceptions.py` (`SkosImportError`, `SkosImportFailed`, `UnsafeRdfXmlError`, `UnsafeJsonLdError`), `controlled_vocabularies/exchange/__init__.py`
- `controlled_vocabularies/exchange/safety.py` (`scan_rdf_xml`, `scan_json_ld`, `check_context_value`, `iter_context_values`)
- `controlled_vocabularies/predicates.py` (`Namespaces.compact`, shared with FS-001)
- `controlled_vocabularies/management/commands/import_skos.py` (`Command`, `DryRun`), `controlled_vocabularies/management/rendering.py` (`ReportRenderer`)
- `controlled_vocabularies/management/sources.py` (`SourceResolver`, `ResolvedSource`, `OPENER`, `ACCEPT`, `ACCEPT_NAMED_FILE`, `CONTENT_TYPE_SERIALIZATIONS`, `TIMEOUT_SECONDS`, `MAX_RESPONSE_BYTES`, `MAX_TOTAL_SECONDS`; shared with FS-007, whose `SourceCache` lives here too)
- Docs: `docs/how-to/import-a-skos-file-from-python.md`, `docs/how-to/import-a-single-file-from-the-command-line.md`, `docs/reference/the-import-report.md`, `docs/explanation/what-an-import-keeps.md`, `docs/explanation/untrusted-input.md`, `CONTEXT.md` ("Importing published vocabularies"), and `docs/adr/0003-a-report-reason-is-an-outcome-and-its-message-must-always-be-true.md`, `0004-operator-error-is-not-this-packages-to-prevent.md`, `0005-a-preview-is-the-real-operation-rolled-back.md`, `0006-a-document-identity-comes-from-where-it-was-published.md`, `0007-outbound-fetches-are-restricted-by-removing-handlers.md`, `0024-a-vocabulary-is-stored-as-documents-of-its-published-statements.md`
