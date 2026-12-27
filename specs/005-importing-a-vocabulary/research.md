# FS-005 research

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/006-import-published-skos/research.md (all of it: the opening and R1 to R7)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/007-import-keeps-published/research.md (all of it: the opening and R1 to R5)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/008-import-from-command-line/research.md (all of it: the opening and R1 to R8; R2, R3 and R4 are also FS-007's, since `sync_vocabularies` fetches through the same source resolver, and R8, the HTTP stub the tests serve fixtures from, also bears on FS-014)

Each section below keeps its own R-numbers, and the D-, FR-, SC- and US-numbers it cites belong to the old specification named in its section's "From 0NN." line: 006 (importing a published SKOS file), 007 (an import keeping every published language) and 008 (running an import from the command line). A D-number refers to that old specification's decisions, which are in [decisions.md](decisions.md) under the same topic or another. `#49`, `#50`, `#51` and `#52` are this repository's issues for identifiers, the import, its languages and the command. A T-number names a task in that old specification's task list, its `tasks.md`. R1 to R6 written without a section of their own (as in "R1 shipped no such document" or "roadmap item R2") are the roadmap's items, `docs/ROADMAP.md`. Much of this was written before ADR 0024 replaced the relational tables (`Concept`, `ConceptLabel`, `ConceptNote`, `ConceptRelation`, `Collection`) with documents of published statements; it is kept as it was, and [decisions.md](decisions.md)'s "Where the code differs" says what the code does now.

## How this research was done

From 006.

Questions the plan needed answered before it could commit to an approach. Everything below was
established by running it against `rdflib` 7.6.0 in this project's environment, not from memory.

From 007.

Technical questions the plan depends on, answered before it was written. Each entry states the
question, what was actually checked, and the decision that follows.

From 008.

Unknowns resolved before planning. Each entry states the question, what was measured or read, and
what the plan takes from it. Findings that changed the spec are marked.

## Reading a published file

From 006.

### R1 — Does rdflib read all three serializations out of the box?

Yes, with no extra plugin. `rdflib` 7.6.0 resolves `turtle`, `xml`, and `json-ld` natively —
JSON-LD stopped being a separate `rdflib-jsonld` package at rdflib 6.

`rdflib.util.guess_format` maps the extensions a curator will actually have:

| Filename | `guess_format` |
|---|---|
| `.ttl` | `turtle` |
| `.rdf` | `xml` |
| `.xml` | `xml` |
| `.jsonld` | `json-ld` |
| `.json` | `json-ld` |

So FR-002's "determined from the file" is satisfied by extension for the ordinary case. A file
with an unhelpful extension needs the caller to state the serialization, which FR-002 already
allows. Sniffing content is not attempted: guessing between Turtle and JSON-LD by inspecting bytes
is a heuristic that fails silently, and a wrong guess produces a parse error whose message points
at the wrong problem.

### R5 — Which write path must the importer use?

`Concept.add_label` and `Concept.add_note` run `full_clean()` before saving; `.objects.create()`
does not. The language check (`settings.LANGUAGES`), the one-preferred-per-language rule, and the
default-language-preferred refusal all live in `clean()`. The importer therefore goes through the
model helpers rather than bulk-creating rows, and treats a `ValidationError` from them as a
set-aside entry rather than a crash.

This costs per-row saves on a large vocabulary. It is the right default: correctness first, and
the invariants are the reason the models have helpers at all. If a real heat-flow vocabulary shows
this to be too slow, the fix is a deliberate, tested batching change with the same validation
applied, not a silent switch to `bulk_create` that skips it.

### R7 — Atomicity

`django.db.transaction.atomic` around the whole run satisfies FR-003 directly. The one thing to
watch: collecting every problem rather than raising at the first (FR-003, second half) means the
run keeps going after a fatal finding, so the rollback is triggered deliberately at the end when
any fatal entry exists, rather than by letting the first exception escape. Set-aside entries never
trigger it.

From 008.

### R1 — What the existing entry point needs from a source

`import_skos(file, *, serialization=None, scheme=None)` delegates to `SkosImporter`, whose
`run()` calls `SkosGraph.from_file(file, serialization=...)` (`skos.py:1922`). `from_file` takes a
path, requires `Path(file).is_file()`, guesses the serialization from the file extension when the
caller does not state it, scans RDF/XML and JSON-LD bytes for unsafe constructs, and only then
lets `rdflib` parse the file.

The scan runs on bytes read from the path, and `rdflib` then reads the file a second time from the
path itself. `from_file`'s own docstring records why that second read is deliberate: a file-based
parse establishes the base URI from the file's location, which pre-read `data=` bytes would
silently change (#50, D13).

**Taken into the plan:** a fetched source must reach this same function. Handing a URL to
`rdflib`'s own remote parsing would skip the safety scan entirely, which is the one thing
`UnsafeRdfXmlError` and `UnsafeJsonLdError` exist to prevent.

## What an import keeps, and matching on re-import

From 006. The model names in R4 and R6 are the relational tables that ADR 0024 later replaced; see "Where the code differs" in [decisions.md](decisions.md).

### R4 — Which SKOS predicates map onto which models?

Fixed by what R1 built; no new modelling. The mapping the importer implements:

| SKOS | Lands as |
|---|---|
| `skos:ConceptScheme` | `ConceptScheme` |
| `skos:Concept` | `Concept` |
| `skos:prefLabel` (vocabulary default language) | `Concept.label` |
| `skos:prefLabel` (other languages) | `ConceptLabel`, kind `preferred` |
| `skos:altLabel` / `skos:hiddenLabel` | `ConceptLabel`, kinds `alternative` / `hidden` |
| `skos:definition` | `ConceptNote`, kind `definition` |
| `skos:scopeNote` / `skos:example` / `skos:editorialNote` / `skos:historyNote` / `skos:changeNote` / `skos:note` | `ConceptNote`, matching kind |
| `skos:broader` | `ConceptRelation` kind `broader`, source = narrower side |
| `skos:narrower` | the same row, with the ends swapped |
| `skos:related` | `ConceptRelation` kind `related`, stored once |
| `skos:Collection` / `skos:OrderedCollection` | `Collection`, `ordered` false / true |
| `skos:member` / `skos:memberList` | `CollectionMember`, with `position` from the list |
| `skos:inScheme` / `skos:topConceptOf` / `skos:hasTopConcept` | scheme membership |
| `skos:notation`, `skos:exactMatch` and the other mapping properties, anything else | set aside, reported |

`Concept.label` carrying the default-language preferred label is not a shortcut: `ConceptLabel`
actively **refuses** a `preferred` row in the scheme's effective default language, because that
would plant a second identity anchor. So the split is mandatory, not stylistic.

### R6 — Matching an existing record on re-import

`ConceptScheme.objects`, `Concept.objects`, and `Collection.objects` all carry `get_by_uri` from
the shared `StaticUriLookupMixin`, which #49 added specifically so this feature could upsert a
vocabulary, concept, or collection by identifier through one path. It tries the stored
`static_uri` first and falls back to parsing a base-relative local identifier, and it raises
`DoesNotExist` for a falsy or non-string argument rather than matching an arbitrary provisional
record.

So matching needs no new lookup. A record found this way is updated; a `DoesNotExist` means create.

## Collections

From 006.

### R2 — How is an ordered collection's member list carried?

`skos:memberList` points at an RDF list, which is a chain of blank nodes by construction. `rdflib`
exposes it directly: `Graph.items(head)` yields the members in order.

Verified:

```
<http://x.org/c> a skos:OrderedCollection ;
    skos:memberList ( <http://x.org/1> <http://x.org/2> ) .
```

→ the `skos:memberList` object is a `BNode`, and `g.items(o)` returns
`[URIRef('http://x.org/1'), URIRef('http://x.org/2')]`.

This is the structural blank-node case D3 carves out of the fatal rule: the list nodes are not
identities and are read normally. Only a `skos:Concept` or `skos:Collection` that is *itself* a
blank node fails the run.

## Languages

From 007. Written while an import still matched published languages against `settings.LANGUAGES`; the import now keeps every language as published (see "Where the code differs" in [decisions.md](decisions.md)).

### R1 — Django's own language-variant resolver is close, and does not fit

**Question.** `django.utils.translation.get_supported_language_variant` already matches a requested
language against `settings.LANGUAGES`. Article X says use the framework's own mechanism rather than
inventing one. Does it implement the rule FR-001 to FR-003 describe?

**What was checked.** The installed Django's source, and its behaviour under a configured
`LANGUAGES` of `en`, `en-gb`, `cy`, `sga`:

```
'en'     -> 'en'
'en-gb'  -> 'en-gb'
'en-us'  -> 'en'
'cy'     -> 'cy'
'sga'    -> LookupError
'fr'     -> LookupError
check_for_language('sga') -> False
check_for_language('cy')  -> True
```

**Finding.** It matches in both directions, which is the part that looked promising: specific to
generic through the `rfind("-")` loop, and generic to specific through the non-strict branch that
scans supported codes for one starting with `generic-`. Two of its other semantics disqualify it.

The blocking one is the last two lines above. `sga` is declared in `LANGUAGES` and the resolver
still refuses it, because every candidate must pass `check_for_language`, which asks whether Django
can find a **translation catalog** for that language. Django ships no `sga` catalog, so a site
configured for Old Irish resolves nothing and stores nothing. That is not a hypothetical for this
package: the vocabularies it exists to hold are research vocabularies, and languages Django does not
translate its own admin into are exactly the languages such vocabularies carry. Adopting this
resolver would make the feature silently useless for the case it was written for, and the failure
would look like a language mismatch rather than a missing catalog.

The second is narrower. The non-strict branch returns the first supported code starting with the
generic prefix, in `settings.LANGUAGES` order. FR-002 requires the least specific configured
language, which is a rule about the codes rather than about their declaration order. The two agree
whenever the bare base language is configured, and diverge when it is not — a site on `en-gb` and
`en-au` receiving an `en-us` value gets whichever the project happened to list first.

There is a third difference worth recording without weighing much: the resolver consults
`LANG_INFO[...]["fallback"]`, Django's own table of related-language fallbacks such as `zh-hk` to
`zh-hant`. That is more than "share a base language", and it is behaviour this spec never asked for.

**Decision.** Implement the rule against `settings.LANGUAGES` directly. It is roughly fifteen lines
— split a tag at the first hyphen, lower-case, prefer an exact match, then the least specific
configured language sharing the base. Article X asks for the framework's mechanism where the
framework owns the concern, and the framework's mechanism here answers a different question:
"which language should this HTTP request be served in", where refusing a language with no catalog
is correct. Which language a stored record is filed under is not that question.

**Consequence for the reader.** The reason the code does not call this function needs to be in the
code, not only here. A later maintainer who finds a hand-rolled matcher beside an obvious Django
utility will replace it, and the tests that catch the regression are the ones a site with an
uncatalogued language would need. A docstring and a test named for `sga` are cheaper than that
round trip.

### R2 — Predominance is a property of the whole file, so it is computed once, before concepts

**Question.** FR-003 settles a contest by "the variant the vocabulary predominantly publishes in".
Predominance across what, and computed when?

**Finding.** Across the whole vocabulary being imported, not per concept. A per-concept reading
makes the answer depend on which concepts happen to carry which variant, so two concepts in one
file could resolve the same base language differently, and a curator reading the result could not
explain it. Across the file, one variant wins for the whole run and the outcome is stable.

This means a pass over the graph's language tags before any concept is written, producing a ranking
per base language. `SkosGraph` already walks the graph for other purposes and
`determine_default_language` already counts label languages across concept nodes, so the shape
exists.

**Revised at the design review (two architecture findings).** Two things the first version of this
entry left open, both of which two implementations would have answered differently:

*Where the traversal lives.* The first version gave `LanguageMatcher` a second constructor that
reads a parsed graph. That drags rdflib into the new module and duplicates a count `SkosGraph`
already performs over the same nodes and the same predicate. `SkosGraph` **is** this codebase's RDF
boundary, and it needs one read-only method returning the tag counts — not a second home for graph
reading. `LanguageMatcher` then takes `(configured_languages, counts)`, the pure form it was always
described as, imports nothing from rdflib, and is testable with a dict.

*What is counted.* The denominator is **`skos:prefLabel` only** — not every label predicate, and not
notes. That is the reading consistent with D4 (a contest exists only where the destination holds one
value, and only preferred labels do) and with D5 (the rule reuses the count
`determine_default_language` already performs). Because it is the same denominator, the one new
`SkosGraph` method feeds both, and the second traversal disappears rather than being justified.

**Decision.** One counting method on `SkosGraph`. The matcher is built once per run from those
counts, before `import_concepts`, and is immutable for the run. Two consequences the plan carries:
the vocabulary's default language must be resolved *after* the matcher exists, and `SkosImporter.run`
builds the matcher and passes it to `SchemeResolver` and `ConceptImporter` as a constructor argument
rather than letting them build it for themselves.

### R3 — The account is derived, not accumulated

**Question.** FR-008 wants counts of what was not stored, per published language. Does that need a
new bucket on the report, kept in step as entries are added?

**Finding.** No. Every value not stored for a language reason is already a `SetAsideEntry` carrying
its reason and its `language` param, and `ImportReport.set_aside_by_reason` already groups by
reason. The count is a fold over data the report holds.

Deriving it keeps one source of truth. A parallel counter maintained alongside the entries can
disagree with them, and the first symptom is a curator being told a number that the entry list
contradicts.

**Decision.** A method on `ImportReport` that folds `set_aside`, not a field that accumulates. It
returns an empty mapping rather than nothing when there is nothing to report (FR-008), so a caller
never distinguishes "clean run" from "feature absent".

### R4 — A substitution is a normalisation, and a contest loser needs its own name

**Question.** Two report vocabularies could grow here. What actually needs adding?

**Finding, first version.** One new member, not two.

A value stored under a configured language other than its published tag is a value that *was*
stored, under something other than what the file said. `NormalizedReason` is exactly that bucket
and #50's docstring says so in as many words. It needs one new member and one message template.
**That half stands.**

The second half did not. It reused `SetAsideReason.SURPLUS_PREFERRED_LABEL` for contest losers,
passing the published tag as `language`, on the argument that a near-duplicate reason would split one
concept across two names.

**Overturned at the design review (a specification finding, verified).** The argument had the concept wrong.
`SURPLUS_PREFERRED_LABEL` means *a concept carries more than one preferred label in one and the same
language* — #50 added it for exactly that, and its template (`report.py:140`) says so in words a
curator reads: "'%(subject)s' carries more than one preferred label in the language '%(language)s'".
For a value published `en-us` and beaten by an `en-gb` sibling, the file carries exactly one `en-us`
preferred label, so that sentence is **false**. Article XI's "surfaced to the user, never silent" is
not met by surfacing it wrongly.

The two populations also have different remedies, which is what FR-008's account exists to tell a
curator apart:

- A same-language duplicate: nothing the curator configures will recover it. The file simply asserts
  two preferred labels in one language.
- A variant contest loser: configuring its published tag **does** recover it.

Folding both under one reason makes the account fail its stated purpose — FR-008 requires it to be
"sufficient for a caller to rank languages by what configuring them would recover", and a
same-language duplicate counted under `en` on an `en` site tells the curator that configuring a
language they already have would recover content. Folding neither drops the losers FR-005 requires to
be reported. A closed vocabulary exists precisely so that two causes with two remedies carry two
names.

**Decision.** Add `NormalizedReason.LANGUAGE_SUBSTITUTION` for a stored-under-another-language value.
Add a second `SetAsideReason` member for a variant contest loser, with its own truthful template
naming both the published tag and the configured language it lost to. `SURPLUS_PREFERRED_LABEL`
keeps its existing meaning, unchanged.

### R5 — The stories all touch one module, so they run sequentially

**Question.** Stories are the unit of work, and each was built in its own working copy. Four
of the five stories here change `exchange/skos.py`. Does that collide?

**Finding.** It would, under parallel fan-out. Every language decision in the importer lives in
`import_labels`, `_import_notes`, `determine_default_language`, and `preferred_label_in`, and the
stories cut across those methods by behaviour rather than by file.

Only one working copy was used at a time, so the stories ran one after another regardless. This is
recorded so the constraint is deliberate rather than incidental: even with several working copies, these stories would not be candidates to run in parallel, and a future reader deciding to fan them out should know that the
decomposition is behavioural, not modular.

**Decision.** The stories run one after another, each rebased on the previous. The foundational phase lands
the matcher and the report changes first, so every story afterwards edits call sites rather than
racing to create the same new module.

## Untrusted input

From 006.

### R3 — Is parsing untrusted RDF/XML safe? **No, not entirely.**

Article V names imported RDF as untrusted input, so this was probed rather than assumed. Two
separate attacks, two different answers.

**External entities: not exploitable.** A document declaring
`<!ENTITY xxe SYSTEM "file:///path/to/secret">` and referencing it parses without error, and the
entity resolves to the empty string. A canary file written to disk and referenced this way did not
appear in the parsed graph. rdflib's RDF/XML parser does not retrieve external entities.

**Internal entity expansion: exploitable.** The classic billion-laughs shape is expanded in full.
A document of a few hundred bytes, declaring eight nested entities each repeating the previous one
five times, produced a single literal of **781,250 characters**. The amplification is unbounded in
the document's own size — a few more levels is gigabytes of memory, and nothing in rdflib or
Python's `xml.sax` caps it.

This is a denial-of-service route into any deployment that lets a curator upload a vocabulary
file, which is exactly what this feature enables. It has to be closed here rather than left to a
consumer.

**Options considered:**

1. **Refuse any document carrying a DTD.** One line, no dependency. Rejected: entity declarations
   for namespace shortening (`<!ENTITY skos "http://www.w3.org/2004/02/skos/core#">`) are a common
   idiom in hand-authored RDF/XML, so this would refuse legitimate published files.
2. **Cap the input file size.** Does not help — the amplification happens during parsing, from an
   input that is already small.
3. **Parse RDF/XML through `defusedxml`, with entity declarations forbidden.** Closes the bomb
   completely and leaves external entities closed too. Costs one small, single-purpose runtime
   dependency, and refuses the namespace-entity files from option 1 — but refuses them with a
   clear, translatable message rather than by exhausting memory.

**Chosen: option 3.** Article V treats imported RDF as untrusted, and a memory-exhaustion route
that a curator can trigger with a 400-byte file is not something to leave open for the convenience
of an authoring idiom that a re-serialization fixes. The refusal message names the cause, so a
curator meeting it knows what to do. Recorded as decisions.md D9 and surfaced in the plan
notification, since it adds a dependency and narrows what files import.

**Mechanism, since rdflib gives no injection point.** `rdflib.plugins.parsers.rdfxml.create_parser`
calls `xml.sax.make_parser()` itself and accepts no parser argument, so a defused parser cannot be
handed in, and monkeypatching a third-party internal is not something to ship. The fix is a
**pre-flight scan**: run the bytes through `defusedxml.sax` with a do-nothing content handler
first, and only hand them to rdflib if that returns cleanly. Verified — the bomb above raises
`EntitiesForbidden` at the scan and an ordinary RDF/XML document passes it untouched. The cost is
one extra XML pass, on RDF/XML input only.

## Sources and fetching

From 008. These sections bear on both commands, `import_skos` here and `sync_vocabularies` (FS-007), since both fetch through the same source resolver.

### R2 — Base URI, and why a temporary file is not sufficient on its own

**This finding changed the spec.** Measured against `rdflib` 7.6 in the project environment.

A published vocabulary may state its identifiers relative to the document that carries them, which
is ordinary SKOS: `<>` for the scheme, `<concept-a>` for a concept. Parsing resolves those against
the base URI, and the base URI comes from where the document was read.

| Source of the same bytes | Resulting concept identity |
|---|---|
| Parsed from `/tmp/tmpXXXX/vocab.ttl` | `file:///tmp/tmpXXXX/concept-a` |
| Parsed with the publisher's address as base | `https://example.org/concept-a` |

So downloading to a temporary file and importing that path gives a relative-URI vocabulary
identities derived from a temporary directory name — different on every run, and meaningless to
every other system. Article IX makes a concept's URI its identity, and #49 built the whole matching
path on the identifier a publisher assigned. A `file:///tmp/...` identity fails both.

Two consequences:

1. **The plan must carry the fetched document's address into the parse as its base URI.** A
   temporary file alone is not enough. `rdflib.Graph.parse` accepts `publicID` for exactly this,
   and it was confirmed to produce the publisher's identities from the same bytes.
2. **SC-002 as approved was wrong.** It said importing by URL and importing the identical bytes from
   disk produce the same records. For a document using relative URIs that is false, and it is
   false in the direction where the URL form is the correct one. The criterion has been amended to
   require sameness for absolute-URI documents and to require the publisher's address to be the
   base for a fetched one. This is a correction to a criterion drafted here, not a change to what
   the maintainer approved, and it is reported at the plan notification.

**Taken into the plan:** `SkosGraph.from_file` gains an optional base-URI argument threaded through
`SkosImporter` and `import_skos`, defaulting to today's behaviour so no existing caller changes. The
command supplies the URL when it fetched one and nothing when it read a path.

### R3 — Fetching with the standard library

`urllib.request.urlopen(url, timeout=...)` covers the whole requirement: HTTPS, redirects, a
timeout, and a status that raises `HTTPError` on a non-2xx answer. No new runtime dependency is
needed, which is what the spec assumed and what Article VII prefers.

Two measured behaviours shape the plan.

**`urlopen` opens `file://` URLs.** Passing `file:///tmp/secret.txt` returned the file's contents.
An operator can already read any local file by passing its path, so this is not an escalation of
what they can do. It matters for a different reason: with redirects followed automatically, the
scheme of the *final* request is chosen by the remote server rather than by the operator. Python's
own `HTTPRedirectHandler` restricts redirect targets to `http`, `https` and `ftp`, so `file://` is
already closed, but `ftp://` is not.

Checking the final URL on the response object does not close that: the response only exists once
`urlopen` has followed the redirect and completed the transfer, so the FTP connection has already
been made and the body already pulled. The fetch therefore uses an opener carrying the
`http`/`https` handlers alone, which has no handler for any other scheme and so raises before a
connection is attempted. Removing a handler, rather than adding a check.

**`build_opener` cannot build that opener** (corrected during T008, `decisions.md` D15). It merges
its own default handlers for every protocol not overridden by an instance of the same default
class, so `build_opener(HTTPHandler, HTTPSHandler, HTTPRedirectHandler, HTTPErrorProcessor)` still
carries a live `FTPHandler`, `FileHandler` and `DataHandler`. The opener is an `OpenerDirector()`
with six handlers added by hand instead: `HTTPHandler`, `HTTPSHandler`, `HTTPRedirectHandler`,
`HTTPErrorProcessor`, `UnknownHandler`, `HTTPDefaultErrorHandler`. The last two are what make an
unhandled scheme and a non-2xx status raise, rather than `open()` returning `None`.

**`urlopen`'s timeout is per socket operation, not per transfer.** It bounds each individual read,
so a server that answers slowly but continuously never trips it, and nothing bounds the number of
bytes written to the temporary file and then read again by the safety scan — whose own module
docstring names document size as the denial-of-service route it exists for. The copy is therefore
read in chunks against a byte ceiling and abandoned when it is passed.

**A Windows drive letter parses as a URL scheme.** `urlsplit("C:/vocab/skos.ttl").scheme` is
`"c"`. A rule of "has a scheme, therefore a URL" would send a Windows path down the network path.

**Taken into the plan:** the source is classified by an explicit `http://` / `https://` prefix test,
case-insensitive. Anything else is a filesystem path, except a value whose parsed scheme is longer
than one character, which is refused as an unsupported source. The single-character exemption is
what keeps `C:\` a path.

### R4 — Choosing the serialization for a fetched document

`rdflib.util.guess_format` maps file extensions only: `.ttl` → `turtle`, `.rdf` → `xml`, `.jsonld`
→ `json-ld`, and `None` for a name with no recognised extension. It knows nothing about media
types.

A URL frequently ends in a recognisable extension, so `guess_format` can be called on the URL's own
path. When it cannot answer, the response's `Content-Type` is the only other evidence, and after
that the operator has to say. The temporary file needs no matching suffix either way: a fetched
source always reaches `import_skos` with the serialization stated explicitly, or is refused before
it gets there, so `from_file`'s own guess is never consulted for one.

**Taken into the plan:** resolution order for a fetched source is the explicit `--format` option,
then the URL path's extension, then the response `Content-Type` mapped to the three supported
serializations, then a refusal naming what is missing and how to supply it. A local path keeps
today's behaviour untouched.

## The command, its dry run and its output

From 008.

### R5 — Previewing inside a transaction

`SkosImporter.run` already wraps its work in `transaction.atomic()` (`skos.py:1925`), and raises
`SkosImportFailed` on a fatal finding, which is what rolls a refused run back today.

A dry run needs the opposite: roll back a run that *succeeded*. The Django pattern is an outer
`atomic()` block exited by raising a sentinel exception caught immediately outside it. The inner
`atomic()` becomes a savepoint, and the outer rollback discards everything including the savepoint.

**Taken into the plan:** the command wraps its call in an outer `atomic()` and raises a private
sentinel after capturing the report. The importer is not modified and knows nothing about
dry run, which is what keeps the dry run's report identical to a live one by construction
rather than by agreement.

### R6 — What the report already offers a renderer

`ImportReport` carries `created`, `updated`, `set_aside`, `absent_from_source`, `normalized` and
`fatal`, with `set_aside_by_reason()` grouping entries by reason and `language_account()` returning
counts per language. Every entry renders its own message through `render()`, in the caller's active
language at display time.

**Taken into the plan:** the renderer reads these directly and parses no rendered message, which is
the constraint `report.py`'s module docstring states for this feature. Nothing is added to
`ImportReport`.

### R7 — Where the code and its tests belong

Django resolves management commands from `<app>/management/commands/<name>.py`, so the path is
fixed by the framework. testing standard §4 mirrors the source tree, giving
`tests/test_management/test_commands/test_<name>.py` with `__init__.py` at each level.

Article XIV exempts management-command entry points from its cohesion rule, so `Command` stays the
framework's shape. The rendering and the source resolution are not entry points and do carry
subjects of their own, so each is a class.

**Taken into the plan:** the command module holds `Command`; source resolution and report rendering
are classes in sibling modules under the command package's own namespace, not in `exchange/`, since
neither has a second caller today (Article III).

### R8 — Serving a fixture over HTTP in tests

The suite uses `pytest-django` and `factory_boy` from the `mvp-shared[test]` bundle. Nothing in it
serves HTTP today, and `tests/fixtures/skos/` already holds the SKOS documents #50 and #51 use.

`http.server.ThreadingHTTPServer` on an ephemeral port, started in a fixture and torn down after,
serves a fixture file with a chosen status and `Content-Type` using only the standard library. That
covers every URL scenario the spec names: success, a non-2xx status, HTML content, and a redirect.
A connection that never answers is tested against a socket that accepts and never responds, so the
timeout is exercised without a real wait.

**Taken into the plan:** one HTTP stub fixture in `tests/conftest.py` or a sibling, reusable and
parameterised by status, body and content type. No new test dependency.
