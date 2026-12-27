# FS-013 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/018-serve-rdf-representations/decisions.md (all of it: D1 to D12)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/018-serve-rdf-representations/spec.md (its Clarifications, all five sessions, every question and answer)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/015-read-single-record/decisions.md (D7, a machine-readable representation left out of the record pages; also FS-012's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/015-read-single-record/spec.md (the coverage-scan answer on RDF at a record's address; also FS-012's)

Each section below keeps its own numbers. A D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line: 018 (serving a vocabulary or record as RDF from its page, now FS-013) or, for the one section on why the record pages first left RDF out, 015 (a record's own page, now FS-012). "R4", "R6" and "R7" name items of `docs/ROADMAP.md` as it stood then: publication, browsing, and scale. An "Article" is an article of `CONSTITUTION.md`. Issue numbers are this repository's: #231 is the issue for this feature. What the code does now, where it differs, is in "Where the code differs" at the end.

## How these decisions were taken

From 018.

### Clarifications, session 2026-10-27 (intake)

Three decisions were taken with the maintainer at intake.

### Clarifications, session 2026-10-27 (drafting)

Ambiguities the intake decisions left open, resolved while drafting against the shipped models,
`CONTEXT.md` and the constitution.

### Clarifications, session 2026-10-27 (coverage scan)

Ambiguities surfaced by the structured coverage scan over the drafted specification. The scan found
the actors, the scope, the domain model and the glossary covered. These four were not.

## What the representation holds

From 018.

### Clarifications, session 2026-10-27 (intake)

- **Q: Does a vocabulary's representation include its concepts and collections?** → A: Not in this feature. A vocabulary's representation is the vocabulary's own statements only, the same rule as a record's. The whole vocabulary in one file is the export, and it is a later feature. Integrated into FR-003 and the scope note.

### Clarifications, session 2026-10-27 (drafting)

- **Q: A concept's page lists its narrower concepts and the collections that gather it, which are statements other records make. Does its RDF include them?** → A: No. The representation is the record's own document, exactly as published, and nothing inferred or gathered from elsewhere. Adding the inverse statements would put statements in the output that the publisher never made, and a later re-import of that output would store them as though they had. Integrated into FR-003.
- **Q: Hidden labels are kept off the record pages. Are they in the RDF?** → A: Yes. They are kept out of sight on a page because a person should not read them, and they exist precisely for software to match on. The representation carries every statement in the document. Integrated into FR-003.
- **Q: The page shows one language. Which languages does the RDF carry?** → A: Every language each value was recorded in, whatever language the site is being read in. Integrated into FR-003.
- **Q: A record whose document embeds a blank node, such as a structured note: what does it look like in the RDF?** → A: As a blank node carrying the same statements. The document keeps an embedded node because a blank node has no identifier that survives storage, so it comes out as a new blank node with the same content. Integrated into FR-003 and Edge Cases.

### Clarifications, session 2026-10-27 (walkthrough)

- **Q: A concept's page shows the vocabulary that holds it, from the record's own link to it, even when the stored statements do not name it. Does the RDF name it too?** → A: Yes. A record whose document states no `skos:inScheme` has its own vocabulary stated, as its class is stated when the document gives none. A document that states one keeps exactly what it states. Integrated into FR-003.

### D1. A row's class is stated from its column when its document does not state it

A vocabulary or record authored on this site has no `rdf:type` in its document: the demo's own
vocabulary carries only a label and a description. Its class is recorded all the same, by the
`type` column on a record and by the model on a vocabulary. The representation states that class
when the document does not, and adds nothing when it does, so an imported row comes out exactly as
published. Without it, an authored vocabulary's RDF would not say it is a `skos:ConceptScheme`, and
the importer, which finds a vocabulary by that type, could not read it back. This is a statement
the row records, so FR-003's "nothing else" holds.

**ADR:** docs/adr/0028-a-rows-rdf-is-its-own-document-and-what-the-row-records.md

### D11. A record names its vocabulary when its document does not

At the walkthrough, a demo concept's page showed `skos:inScheme` while its RDF did not: the page adds
the row from the record's link to its vocabulary, and the representation served only the document.
The maintainer chose to state it. A record whose document states no `skos:inScheme` gets one naming
its own vocabulary, by the same rule as D1, so a client fetching one concept can follow it to its
vocabulary and the importer can place it.

**ADR:** docs/adr/0028-a-rows-rdf-is-its-own-document-and-what-the-row-records.md

## Which vocabularies, and by which identifier

From 018.

### Clarifications, session 2026-10-27 (intake)

- **Q: Which vocabularies offer it?** → A: Every vocabulary the site displays, imported or authored here. The RDF describes each subject by its original identifier, including when that identifier is an address on its publisher's site rather than this one. Integrated into FR-001 and FR-004.

## Which formats are offered

From 018.

### Clarifications, session 2026-10-27 (intake)

- **Q: Which serializations are offered?** → A: Every serialization the installed rdflib can write a graph in. The list follows rdflib rather than a list this package maintains, so a format rdflib adds reaches the site without a change here. Integrated into FR-002.

### Clarification, session 2026-10-27 (design review)

- **Q: rdflib's `pretty-xml` writer adds statements to a graph holding an RDF list, in some processes and not others. Is it offered?** → A: No. An ordered collection's member list is an RDF list, so it would serve statements the record does not hold, against FR-003 and FR-012. The plain RDF/XML writer produces the same syntax faithfully and stays offered. Integrated into FR-002.

### Clarifications, session 2026-10-27 (coverage scan)

- **Q: Some serializations rdflib registers cannot write a plain graph. Which ones are offered?** → A: Those that can describe one graph. A format whose output is a change between two graphs, rather than a graph, is not a representation of anything and is not offered. A format that writes a named set of graphs is offered when the one graph can be written as such a set. Which formats fall where is settled when the feature is planned, against the rdflib version the package supports. Integrated into FR-002 and Assumptions.

### D2. Every format is written from a dataset's default graph

N-Quads and TriX refuse a plain graph, and TriG accepts one but writes its statements into a graph
named by a random blank node, which a reader expecting one graph reads as empty. Every serializer
accepts a `Dataset`, so the graph is copied into a dataset's default graph and written from there
for every format: a format that names graphs then holds the statements in its default graph, and
the others write exactly what they wrote from the graph. `patch` is the one serializer left out,
because its output is a change set.

**ADR:** none — a detail of how rdflib's writers are called, local to the format table.

### D4. Four serializers borrow a sibling's media type and extension

rdflib registers no media type for `pretty-xml`, `longturtle`, `nt11` or `hext`, and no file suffix
for them either. The first three write RDF/XML, Turtle and N-Triples, so they carry those types and
extensions. `hext` is line-delimited JSON (`application/x-ndjson`, `.hext`). They are reachable by
`?format=` only, because `Accept` names a media type and each type already belongs to the
serializer that registers it. Of the formats with several suffixes, RDF/XML takes `rdf` and
JSON-LD `jsonld`, where rdflib lists `xml` and `json` first.

**ADR:** none — a lookup table filling gaps in rdflib's registry, local to the format table.

### D6. `pretty-xml` is not offered

rdflib 7.6.0's `pretty-xml` writer writes an ordered collection's member list correctly, as an
`rdf:parseType="Collection"` under `skos:memberList`, and in some runs also writes the list's
tail a second time as a free-standing blank node. Which runs depends on the order rdflib visits
blank nodes, which changes with every process. Read back, the second copy is two or three extra
list cells (`rdf:first`/`rdf:rest` statements on blank nodes nothing points at): four or six
statements the record does not hold. The collection, its members and their order are unchanged,
and a re-import ignores the fragment, but the output is not the record's statements and fails
FR-003 and FR-012. `xml` writes the same syntax faithfully and stays offered. This narrows FR-002
and was put to the maintainer as a change to the specification.

**ADR:** none — a fault of one rdflib writer, recorded in docs/how-to/read-a-row-back-as-rdf.md; revisit if rdflib fixes it.

### D7. A format's name is the shortest one rdflib registers

rdflib registers `ttl`, `turtle` and `text/turtle` for one serializer. The shortest name without a
`/` is the one the alternate links use and the refusal lists, so a reader sees one spelling
everywhere. Every registered name is still accepted.

**ADR:** none — a naming choice local to the format table.

## Choosing the response

From 018.

### Clarifications, session 2026-10-27 (drafting)

- **Q: What does a client get when its `Accept` header names only types the site cannot produce?** → A: A refusal saying the type is not available, never the HTML page. A client that names an RDF type is software that will try to parse the answer, and HTML handed to an RDF parser fails somewhere far from the cause. A header that accepts anything (`*/*`), as every browser's does, still gets the page. Integrated into FR-006 and FR-007.
- **Q: An unknown `?format=` value?** → A: Refused with a message naming the formats that are available. The parameter is typed by a person, so the answer should tell them what to type instead. Integrated into FR-007.

### Clarifications, session 2026-10-27 (coverage scan)

- **Q: A cache between the site and its readers could store the Turtle answer and hand it to a browser.** → A: Every response at these addresses, the HTML page included, states that it varies with the `Accept` header. Integrated into FR-008.
- **Q: An address naming no vocabulary or no record, asked for RDF?** → A: Not found, the same as for the page, whatever format is asked for. The refusal of an unknown format applies only to an address that names something. Integrated into FR-011.

### D3. On an equal rank, the page wins

`HttpRequest.get_preferred_type()` breaks a tie by the order of the client's header, so
`Accept: text/turtle, text/html` would select Turtle. The spec gives the page for an equal rank, so
after negotiation an RDF choice is overruled when HTML is accepted at the same quality. Reading the
quality uses `HttpRequest.accepted_type()`, so no header parsing is written here.

**ADR:** none — local to the negotiation in one mixin, and documented in docs/how-to/ask-a-page-for-rdf.md.

### D8. The page path resolves nothing extra

When the outcome is the HTML page, the view renders as it did before, with no lookup of its own,
so a browser's request costs no extra query. The subject is resolved only on the paths that answer
with RDF or a refusal, before answering, so an address naming nothing is still a 404 there.

**ADR:** none — local to one view method.

### D9. Cleanup: the response is chosen in `get()`

The first build decided the outcome in a helper returning a serialization, `None`, `False` or the
string `"unknown"`, and `get()` branched on all four. `?format=` and `Accept` are now handled in
two plain branches of `get()`, and negotiation returns a media type or `None`. Behaviour and tests
are unchanged.

**ADR:** none — a cleanup with no change in behaviour.

### D10. Review fixes: an unwritable term is a 406, and Accept parameters are set aside

RDF/XML cannot write a property whose address ends in `/` or whose last part starts with a digit,
and an import keeps such properties. That request is refused with the same 406 as a type the site
cannot produce, and the row is served in every other format. An accepted type's parameters, such
as a JSON-LD `profile` or a `charset`, are set aside when matching, because Django's matching does
not let an accepted type with parameters match an offered type without them. Each offered type
takes the quality of the most specific entry it matches, and the page is offered first, so a tie
still gives the page. An entry with `q=0` is dropped by Django before matching, so it cannot be read
as a refusal of HTML. No known client sends one, and the limitation is documented.

**ADR:** none — local to the negotiation in one mixin, and documented in docs/how-to/ask-a-page-for-rdf.md.

## Finding and downloading the RDF from a page

From 018.

### Clarifications, session 2026-10-27 (drafting)

- **Q: How does software find out that a page has RDF behind it?** → A: The page names its RDF alternatives in its document head, the conventional way for a crawler or linked-data tool to discover them. It names the four serializations the import reads (Turtle, RDF/XML, JSON-LD and N-Triples), not all of them. They are the ones a consumer is most likely to want, and the rest stay reachable by name. Integrated into FR-010.

### Clarifications, session 2026-10-27 (walkthrough)

- **Q: A person can reach `?format=` only by typing it. Should the page offer the formats itself?** → A: Yes. Each vocabulary page and record page lists every serialization the site offers under "Alternate representations" in its side panel, which starts level with the page title, each link downloading the file. Integrated into User Story 2 and FR-015.

### Clarifications, session 2026-10-27 (coverage scan)

- **Q: What is a downloaded file called?** → A: The subject's slug with the format's usual file extension, so a downloaded concept and its vocabulary do not overwrite each other in the same folder. A record's file is named by its own slug, and the vocabulary slug is not added to it. Integrated into FR-009.

### D12. The downloads are listed in each page's side panel

The original interpretation offered a visible download link and it was dropped when a vocabulary's
representation was narrowed to its own statements. At the walkthrough the maintainer asked for it
back, first as a menu in the title row, then, having seen both, as a list under "Alternate
representations" in the side panel. Each of the three pages lists every serialization the site
offers there, under the name readers know it by (`Serialization.label`), sorted by that name. A
vocabulary's page adds it as the last section of its "About this vocabulary" panel. The concept
and collection pages gain a panel of their own, with a button to open it below the breakpoint.
All three panels start level with the page title. The section is a heading and a list, not a term
in a description list, because it states nothing about the record. django-mvp's side panel always
shows its label as a heading, and the maintainer chose to keep it.

**ADR:** none — a page layout choice, local to the three templates.

## Where the code sits

From 018.

### D5. The graph and the format table are core, the negotiation is the `ui` extra

Building a graph from a row and knowing which formats exist describe the data and rdflib, and the
later export of a whole vocabulary needs both without any page. They sit in `exchange/`, which
already holds the import, and run on the core package's Python 3.11. Only choosing a response for
a request belongs to the pages.

**ADR:** docs/adr/0028-a-rows-rdf-is-its-own-document-and-what-the-row-records.md (its last paragraph).

## Why the record pages first left RDF out

From 015. Also in FS-012.

### Clarifications, session 2026-08-24 (coverage scan)

- **Q: This is a linked-data package, and the address being served is the record's own identifier. Does asking that address for RDF return RDF?** → A: Not in this feature. Serving a machine-readable representation at the same address is a real and expected thing for a published vocabulary, and it is a different feature from a page a person reads: it has its own formats, its own round-trip fidelity rules, and it belongs with export rather than with browsing. Declared out of scope in the scope note and raised with the maintainer, when the spec was approved, as the obvious thing R6 leaves behind.

### D7 — A machine-readable representation is not served here

**Decided:** out of scope, and raised with the maintainer when the spec was approved.

The address being served is the record's own identifier, and a published vocabulary is conventionally
expected to return RDF when that address is asked for it. That is a real gap and the obvious thing
R6 leaves behind, but it is a different feature: its own formats, its own round-trip fidelity rules
under the constitution's article on them, and its natural home is export rather than browsing.

**ADR:** none — a scope boundary, recorded on the roadmap rather than as an architectural decision.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Which formats are offered

- **`pretty-xml` has no borrowed media type or extension, because it is not offered** (D4, "rdflib registers no media type for `pretty-xml`, `longturtle`, `nt11` or `hext` … The first three write RDF/XML, Turtle and N-Triples, so they carry those types and extensions"; research R2, "`pretty-xml` → `rdf`"). D6 later left `pretty-xml` out. `EXCLUDED` (`controlled_vocabularies/exchange/serializations.py`) holds `patch` and `pretty-xml`, and `MEDIA_TYPES` and `EXTENSIONS` fill the gaps for `longturtle`, `nt11` and `hext` only.
- **The list is read once per process, not on every request** (research R2, "The list is read from `rdflib.plugin.plugins(kind=Serializer)` at request time"). `Serialization.all()` is cached with `functools.cache`, so a serializer rdflib adds is offered once the process starts again. The tests clear the cache to register one (`tests/test_exchange/test_serializations.py::TestSerializationTable::test_a_serializer_registered_at_test_time_is_offered`).

### Choosing the response

- **Negotiation is the package's own loop over Django's parsed header, not `get_preferred_type()`** (research R3, "`HttpRequest.get_preferred_type(media_types)` … `HttpRequest.accepted_type(media_type)` returns the matching `MediaType`, whose quality is readable"; D3, "Reading the quality uses `HttpRequest.accepted_type()`"). D10's fix replaced them: `RepresentationMixin.negotiated_media_type()` (`controlled_vocabularies/ui/representations.py`) offers `text/html` first and then each negotiable media type, gives each the quality of the first entry of `request.accepted_types_by_precedence` that matches it with the entry's parameters set aside (`MediaType(main/sub).match()`), and keeps the first of the highest quality, so a tie still gives the page.
