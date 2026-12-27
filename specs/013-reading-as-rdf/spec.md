# FS-013: Reading a vocabulary or record as RDF

**Serves**: G3 (Standards-compliant publishing — serve valid SKOS/RDF at stable, permanent concept URIs, with content negotiation), G4 (Faithful round-trip of managed vocabularies — vocabularies you author and manage here export as complete, valid SKOS, with nothing lost), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them)

A vocabulary or record held by the package can be read back as RDF: the statements of its own document, in every language, with its identifier as the subject, unchanged. A developer holding a row calls `to_graph()` for an `rdflib.Graph` and writes it in any format the installed rdflib can write faithfully through `Serialization`. The same statements are served at the address of the row's page (FS-011, FS-012): software asking for an RDF media type in its `Accept` header gets that serialization in place, a person adding `?format=` to the address downloads it as a file, and a browser keeps getting the page. Each page names its RDF alternatives in its head and lists every format in its side panel. Nothing gathered from other rows is added, so a concept's narrower concepts and the collections that gather it, which its page shows, are not in its RDF; a row's class and a record's vocabulary are stated from the row when its document states neither. A request the site cannot answer in the format asked for is refused, never answered with the page. The export of a whole vocabulary in one file is not built.

## User stories

### US-1 — A developer reads a vocabulary or record as an RDF graph — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a record whose document states labels in two languages, a definition and a broader concept, **When** `record.to_graph()` is called, **Then** the graph holds every one of those statements, in both languages, with the record's `uri` as the subject.
2. **Given** a vocabulary holding concepts and collections, **When** `scheme.to_graph()` is called, **Then** the graph holds the vocabulary's own statements and none about any record it holds.
3. **Given** a concept another concept names `skos:narrower`, or that collections gather, **When** its graph is built, **Then** it holds no statement its own document does not make.
4. **Given** a row whose document states no `rdf:type`, **When** its graph is built, **Then** it states `skos:ConceptScheme` for a vocabulary or the record's `type` for a record; **Given** a document that states a type, even one differing from the row's class, **Then** that type is kept and nothing is added.
5. **Given** a record whose document states no `skos:inScheme`, **When** its graph is built, **Then** it names the record's own vocabulary; **Given** one that states it, **Then** only what it states is kept; a vocabulary's graph gets no `skos:inScheme`.
6. **Given** an ordered collection, **When** its graph is built, **Then** `skos:memberList` is one RDF list in stored order, and `skos:member` entries stay plain statements.
7. **Given** a document holding an embedded node, or a node inside an embedded node, **When** its graph is built, **Then** each is a blank node carrying the same statements.
8. **Given** a literal with a datatype stored as a short form, a plain literal, a JSON number or boolean, and a key stored as a full URI, **When** the graph is built, **Then** the datatype is expanded and kept, the plain literal stays plain, the number and boolean keep rdflib's datatypes, and the statement comes out under the full URI.
9. **Given** a record whose identifier is a `urn:`, **When** its graph is built, **Then** the subject is that identifier unchanged.
10. **Given** a row whose document is empty, **When** its graph is built, **Then** the graph holds exactly the type statement.
11. **Given** a document in the stored shape that is not saved, **When** `document_graph(uri, document, rdf_class)` is called, **Then** it returns the same graph a saved row would.
12. **Given** every row an import of a published file stored, **When** each graph is built, **Then** it is the part of the file's graph that row's subject states.

### US-2 — A developer writes a graph in any format the installed rdflib offers — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** the installed rdflib, **When** `Serialization.all()` is read, **Then** it lists every serializer rdflib registers except `patch` and `pretty-xml`, including one registered after the package was written.
2. **Given** any name rdflib registers for an offered serializer, short or a media type, **When** `Serialization.named(name)` is called, **Then** it returns that serializer; an unknown name returns `None`.
3. **Given** a serialization, **When** its `name`, `media_type`, `extension` and `label` are read, **Then** they are the shortest registered name without a `/`, the registered media type or a neighbour's where rdflib registers none, the usual file extension, and the name a reader knows the format by, or its short name when the package knows no label.
4. **Given** a graph, **When** `serialize()` writes it in any offered format, **Then** the result is bytes that read back to the same statements, and a format that names graphs holds them in its default graph.
5. **Given** a graph holding a term the format cannot express, such as a property ending in `/` written as RDF/XML, **When** `serialize()` is called, **Then** it raises `ValueError`.

### US-3 — A program fetches a vocabulary's or record's RDF from its address — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept with labels in two languages, a definition and a broader concept, **When** a client requests its address with `Accept: text/turtle`, **Then** the response is Turtle describing the concept by its identifier, holding every one of those statements in every language, served in place with no `Content-Disposition`.
2. **Given** a vocabulary held here, **When** a client requests its address asking for JSON-LD, **Then** the response describes the vocabulary by its identifier with its own statements and none about any concept or collection it holds.
3. **Given** an ordered collection, **When** a client requests its address asking for RDF, **Then** its members come back as a list in the publisher's sequence.
4. **Given** a concept whose page lists narrower concepts other concepts point at, **When** a client requests its RDF, **Then** the response holds no statement the concept's own document does not; hidden labels, kept off the page, are in it.
5. **Given** a vocabulary imported from a publisher whose identifiers are addresses on their own site, **When** a client requests one of its concepts here asking for RDF, **Then** the response describes the concept by the publisher's identifier.
6. **Given** any vocabulary's, concept's or collection's address, **When** a browser requests it with the header it normally sends, with `*/*`, or with no `Accept` header, **Then** it gets the HTML page it gets without this feature, and nothing is looked up for the RDF first.
7. **Given** an `Accept` header ranking HTML and an RDF type at the same quality, including `text/turtle, */*`, **When** it is sent, **Then** the page is returned; with HTML ranked lower, the RDF type is returned.
8. **Given** an accepted type carrying parameters, such as a JSON-LD `profile` or a `charset`, **When** it is sent, **Then** it still selects its serialization.
9. **Given** an `Accept` header naming only types the site cannot produce, `text/plain` alone included, **When** it is sent, **Then** the response is a plain-text 406 listing the types on offer, never the HTML page.
10. **Given** a row holding a term one format cannot express, **When** that format is asked for, **Then** the response is the same 406, not a server error, and every other format serves it.
11. **Given** an address naming no vocabulary or no record, or a collection's slug at a concept's address, **When** RDF is asked for, **Then** the response is "not found".
12. **Given** any response at these addresses, the page included, **When** its headers are read, **Then** they say it varies with `Accept`.
13. **Given** a `HEAD` request asking for RDF, **When** it is answered, **Then** it has the status and headers of the matching `GET` and no body.
14. **Given** a page a project has put behind a login requirement, **When** a client asks it for RDF, **Then** it is answered as a browser would be, by the requirement.
15. **Given** every vocabulary and record of the demonstration data, **When** each is fetched in every negotiable format, **Then** each response reads back to the row's own statements.

### US-4 — A program finds a page's RDF alternatives in its head — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary's, concept's or collection's page, **When** software reads its head, **Then** it finds `<link rel="alternate">` elements for Turtle, RDF/XML, JSON-LD and N-Triples, in that order, each with its media type, and whatever the base template puts in the head is kept.
2. **Given** each alternate link, **When** its address is requested, **Then** it returns the media type it names.

### US-5 — A user downloads a vocabulary or record as an RDF file — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept's page, **When** a user opens its address with `?format=ttl`, **Then** the browser downloads a Turtle file named with the concept's slug and `.ttl`, holding the concept's statements; a vocabulary's file is named with its slug and the format's extension.
2. **Given** a vocabulary's page, **When** a user opens its address with `?format=` naming any offered serialization, or a media type, **Then** they get the vocabulary's own statements in that serialization, with its media type, whatever search or list parameters the address also carries.
3. **Given** a request carrying both `?format=` and an `Accept` header asking for something else, a browser's included, **When** it reaches a record's address, **Then** the format named by the parameter is returned.
4. **Given** a record's address, **When** a user opens it with `?format=` naming a format that does not exist, or empty, **Then** the response is a plain-text 400 naming the formats that do, not settled by `Accept`, and no HTML page.
5. **Given** an address naming no record, **When** a user opens it with `?format=ttl`, **Then** it is reported as not found.
6. **Given** a vocabulary's, concept's or collection's page, **When** a user opens its side panel, **Then** it lists every offered serialization under "Alternate representations", by the name readers know it by, and choosing one downloads the subject's statements as an attachment in that format.
7. **Given** a `HEAD` request with `?format=`, **When** it is answered, **Then** it carries the download headers and no body.

### US-6 — A developer serves RDF from a view of their own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a project's detail view over `Record` that lists `RepresentationMixin` first in its bases and returns `self.get_object()` from `get_representation_subject()`, **When** it is asked for Turtle, **Then** it answers with the record's Turtle, as the package's pages do.
2. **Given** such a view behind `LoginRequiredMixin`, **When** an anonymous client asks it for RDF, **Then** the login requirement answers first, as it does for a browser.
3. **Given** such a view, **When** its template is rendered, **Then** the context holds `rdf_alternates` and `rdf_downloads`, the lists the head's links and the side panel are drawn from.
4. **Given** a view that lists the mixin and does not say what its subject is, **When** it is asked for RDF, **Then** `get_representation_subject()` raises `NotImplementedError`.

## Behaviour

### The graph

- `Resource.to_graph()` (`controlled_vocabularies/models.py`) calls `document_graph(self.uri, self.recorded_document(), self.rdf_class)` (`controlled_vocabularies/exchange/graph.py`). `rdf_class` is `skos:ConceptScheme` on `ConceptScheme` and the `type` column on `Record`. `Resource.recorded_document()` is the document as stored; `Record.recorded_document()` adds `skos:inScheme` naming the record's vocabulary when the document states none (ADR 0028).
- `document_graph()` expands each key with `Namespaces.expand()` (a full URI stays as written), turns `{"@id": …}` into a URI, `{"@value": …}` into a literal with its `@language`, or its `@type` expanded, or rdflib's own datatype for a JSON number or boolean, and any other entry into a blank node carrying its statements, recursively. `skos:memberList` becomes one RDF list (`rdflib.collection.Collection`) in stored order. `rdf:type` is added from `rdf_class` only when the graph holds none for the subject. The prefixes of `PREFIXES` are bound so a serialization comes out readable.
- Nothing is read from other rows: no inverse link, no label of a linked record, no member of a vocabulary.

### The formats

- `Serialization` (`controlled_vocabularies/exchange/serializations.py`) groups the names rdflib registers per serializer (`rdflib.plugin.plugins(kind=Serializer)`), leaving out `EXCLUDED` (`patch`, whose output is a change set, and `pretty-xml`, which in some runs writes part of an RDF list twice). `Serialization.all()` is built once per process.
- `name` is the shortest registered name without a `/`; `negotiable` is whether rdflib registers a media type for it; `media_type` is that type, else `MEDIA_TYPES` (`longturtle` → `text/turtle`, `nt11` → `application/n-triples`, `hext` → `application/x-ndjson`); `extension` is `EXTENSIONS` (`xml` → `rdf`, `json-ld` → `jsonld`, and the three without a suffix) or the first suffix `rdflib.util.SUFFIX_FORMAT_MAP` maps to it; `label` is `LABELS`, else the name.
- `serialize()` copies the graph and its prefixes into a `rdflib.Dataset`'s default graph and writes it as UTF-8 bytes, so N-Quads, TriX and TriG hold the statements in their default graph. A term the format cannot express raises `ValueError`.

### Answering at a page's address

- `RepresentationMixin` (`controlled_vocabularies/ui/representations.py`) is first in the bases of `VocabularyDetailView`, `ConceptDetailView` and `CollectionDetailView`; each says what its subject is in `get_representation_subject()` (the vocabulary resolved in `setup()`, or `get_object()`). The vocabulary list and the concept search endpoint are untouched.
- `get()`: with `?format=`, the subject is resolved (a 404 for an address naming nothing), an unknown name is `unknown_format()`, a 400 naming every short name, and the response is an attachment named `<slug>.<extension>` (`content_disposition_header`). Without it, `negotiated_media_type()` chooses: `"text/html"` renders the page as before, with nothing looked up; `None` resolves the subject and answers `refusal()`, a 406 listing `text/html` and every negotiable media type; an RDF type answers in place. A `ValueError` from `serialize()` is the same 406. Every RDF response carries the serialization's media type.
- `negotiated_media_type()` offers `text/html` first, then each negotiable media type. Each takes the quality of the first accepted entry, in Django's order of precedence, that matches it with the entry's parameters set aside; the highest quality wins, and a tie goes to the page. Django drops an entry with `q=0` before matching, so it is not read as a refusal.
- `dispatch()` adds `Vary: Accept` to every response, the page included. `HEAD` is answered by `get()`, with the body dropped. The mixin answers after the view's own `dispatch()`, so an access rule on the view applies to the RDF as to the page.
- `get_context_data()` adds `rdf_alternates` (Turtle, RDF/XML, JSON-LD and N-Triples, `ALTERNATES`, each with its media type and `?format=<name>`) and `rdf_downloads` (every serialization by label, sorted ignoring case).

### On the pages

- The `rdf-alternates` component writes one `<link rel="alternate" type=… href=…>` per alternate; each detail template calls it in its `head` block after `{{ block.super }}`.
- The `rdf-representations` component draws a section headed "Alternate representations" and one download link per format. It is the last section of a vocabulary's "About this vocabulary" panel (FS-011), and the only content of the side panel a concept's or collection's page gains (FS-012), opened below the `xl` breakpoint by a button of the same name beside the title.

### Translation and indexing

- The 400 and 406 messages ("This address can be downloaded with ?format= set to: %(offered)s.", "This address can be served as: %(offered)s.") and the panel's heading are translatable. A format's `label` is a proper name and is not translated.
- Nothing is stored for a representation, and no index is added: the subject is looked up as its page looks it up.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A row's RDF is its own document, plus its class and, for a record, its vocabulary, each only when the document states none** (ADR 0028). Nothing other rows state is added, so an imported row reads back exactly as published.
- **The graph and the format table are in the core package**, so a developer and a later export reach the same graph without the pages; only choosing a response belongs to the `ui` extra.
- **The formats follow the installed rdflib**, less `patch` and `pretty-xml`, each written from a dataset's default graph.
- **`?format=` wins over `Accept`; without it, the page wins every tie**, and a request the site cannot answer is a 400 or 406, never the page.
- **The four formats the import reads are named in the page head**, and every format is listed in the side panel.
- **A downloaded file is named by the subject's own slug**, so a concept and its vocabulary do not overwrite each other.

## Out of scope

- The document and its reading methods: FS-001. A row's identifier and the page addresses: FS-002. What the import keeps, which is what comes back out: FS-005.
- The `ui` extra and the vocabulary list: FS-010. A vocabulary's page: FS-011. A concept's or collection's page: FS-012.
- The demonstration data the round trip is checked against: FS-014.
- The export of a whole vocabulary in one file, publishing a vocabulary under this site's own identifiers, and RDF from the vocabulary list or the concept search endpoint: not built.

## Code

- `controlled_vocabularies/models.py` (`Resource.to_graph`, `Resource.recorded_document`, `Resource.rdf_class`; `ConceptScheme.rdf_class`; `Record.rdf_class`, `Record.recorded_document`)
- `controlled_vocabularies/exchange/graph.py` (`document_graph`)
- `controlled_vocabularies/exchange/serializations.py` (`Serialization`: `all`, `build`, `named`, `for_media_type`, `serialize`; `EXCLUDED`, `MEDIA_TYPES`, `LABELS`, `EXTENSIONS`)
- `controlled_vocabularies/predicates.py` (`PREFIXES`, `Namespaces.expand`)
- `controlled_vocabularies/ui/representations.py` (`RepresentationMixin`: `get_representation_subject`, `dispatch`, `get`, `negotiated_media_type`, `refusal`, `unknown_format`, `get_context_data`; `ALTERNATES`)
- `controlled_vocabularies/ui/views.py` (`VocabularyDetailView`, `ConceptDetailView`, `CollectionDetailView`: `get_representation_subject`)
- `controlled_vocabularies/ui/templates/cotton/controlled_vocabularies/rdf_alternates.html`, `rdf_representations.html`; `controlled_vocabularies/ui/templates/controlled_vocabularies/ui/conceptscheme_detail.html`, `concept_detail.html`, `collection_detail.html`
- Docs: `docs/how-to/read-a-row-back-as-rdf.md`, `docs/how-to/ask-a-page-for-rdf.md`, and `docs/adr/0028-a-rows-rdf-is-its-own-document-and-what-the-row-records.md`
