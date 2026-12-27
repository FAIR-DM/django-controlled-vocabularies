# FS-012: A concept's or collection's page

**Serves**: G7 (Vocabulary browsing — a human-facing interface to search and navigate concepts, across both locally managed and external vocabularies), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them), G6 (Multilingual concepts — labels and definitions carry per-language values, editable one language at a time)

Every concept and every collection the site holds has a page of its own, at the address made from its vocabulary's slug and its own (FS-002), so an identifier stored elsewhere, cited in a paper or handed on by a colleague leads somewhere a person can read. The page's title is the record's name and its identifier leads the page. Below it is a definition list of everything the record's document states, other than its hidden labels: one row per property, keyed by the property as a short form (`skos:prefLabel`, `skos:broader`), with the record's type first and a row naming its vocabulary. Labels, definitions and notes are shown in the language the site is read in, falling back to the vocabulary's default language. A value that names another record held here is a link to that record's page, written as a short form whose full identifier any reader can reach without leaving the page; a concept's page also shows the concepts that point at it, turned round (FS-003), and names the collections that gather it in a section of its own. A collection's page lists its members, an ordered collection's in their sequence. The pages are read-only, carry no access rule of their own and walk no further than one step from the record. Their RDF, the alternate links in their head and the downloads in their side panel are FS-013.

## User stories

### US-1 — A person opens a concept's page and reads what it records — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept with a preferred label, a definition and a scope note, **When** a person who is not signed in opens its address, **Then** a page is served whose title is the concept's name, and each of those values is on its own row, keyed by the property it was recorded under.
2. **Given** a concept carrying alternative labels and hidden labels, **When** its page is opened, **Then** the alternative labels appear and no hidden label appears anywhere on it.
3. **Given** a concept, **When** its page is read, **Then** the first row is its type, `rdf:type` reading `skos:Concept`, and a type statement stored in its document is not shown a second time.
4. **Given** a concept, **When** its page is read, **Then** its identifier leads the page beneath the title, as a link when it is an `http` or `https` address and as plain text otherwise: the publisher's identifier for an imported concept.
5. **Given** a concept carrying nothing beyond its preferred label, **When** its page is opened, **Then** it shows its type, its label, its identifier and its vocabulary, and no row for any property it does not carry.
6. **Given** a concept whose document states a property the package has no place for, such as one in another namespace, or a notation, **When** its page is opened, **Then** that property has its row too, after the known ones, keyed by its short form or, outside the known namespaces, by its full URI.
7. **Given** a concept whose document embeds a node, such as a structured note, **When** its page is opened, **Then** the node's statements are shown as one line of text.
8. **Given** a concept's page, **When** its breadcrumb trail is read, **Then** it leads to the site's home, then to the vocabulary's page, then names the concept.
9. **Given** an address in a real vocabulary naming no concept, or one whose vocabulary segment names no vocabulary, **When** it is opened, **Then** the response is "not found", and the two are not told apart.

### US-2 — A person reads a record's page in the language the site is read in — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept whose labels and definition exist in several languages, **When** its page is read in one of them, **Then** each value appears in that language only.
2. **Given** a concept with no value of a property in the reading language, **When** its page is read, **Then** that value appears in the vocabulary's default language, and where it has none there either, the values that carry no language are shown.
3. **Given** a vocabulary whose default language is one language and a concept whose labels exist only in another, **When** its page is read in a third, **Then** no row is blank: a property with nothing to show in either language has no row.
4. **Given** a property that is not a label, definition, note, title or description, such as a notation without a language, **When** the page is read in any language, **Then** every value of it is shown.

### US-3 — A person opens a collection's page and sees what it holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** an unordered collection holding three concepts, **When** its address is opened, **Then** the page shows its name, its type as `skos:Collection`, and one `skos:member` row carrying all three members.
2. **Given** an ordered collection, **When** its address is opened, **Then** its type reads `skos:OrderedCollection` and its members are in one `skos:memberList` row, in the publisher's sequence.
3. **Given** a collection holding no members, **When** its address is opened, **Then** the page shows the collection and says it holds no members, and shows no membership row.
4. **Given** a collection, **When** its page is read, **Then** its identifier leads the page, its breadcrumb trail leads home and to its vocabulary, and each member's full identifier is disclosed as on a concept's page.
5. **Given** an address in a real vocabulary naming no collection, or one whose vocabulary segment names no vocabulary, **When** it is opened, **Then** the response is "not found".

### US-4 — A person follows a record to the records around it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

The short form a link to a record held here is written as, `<vocabulary-slug>:<record-slug>`, is FS-002 (US-9). The concepts that point at a concept, shown from the other end, are FS-003 (US-5).

**Acceptance scenarios**

1. **Given** a concept with a broader concept, **When** its page is read, **Then** a `skos:broader` row shows the broader concept, and following it opens that concept's page.
2. **Given** a concept with a related concept, **When** its page is read, **Then** a `skos:related` row shows it, and following it opens its page.
3. **Given** a concept linked to a concept of another vocabulary held on this site, **When** its page is read, **Then** the short form carries the other vocabulary's slug and the link leads to that concept's page here.
4. **Given** a concept linked to a collection held here, **When** its page is read, **Then** the link leads to the collection's page.
5. **Given** a collection one of whose members belongs to another vocabulary held here, **When** its page is read, **Then** that member is shown with its own vocabulary's slug and leads to its page.
6. **Given** a concept imported with exact and close matches to concepts held nowhere on this site, **When** its page is read, **Then** each match is shown as its URI and is a link to that address when it is a web address, and plain text otherwise.
7. **Given** a concept stating a broader link to a URI no record of this site holds, or to a record since deleted, **When** its page is read, **Then** the link is shown as the URI, a link to that address when it is a web address and plain text otherwise.
8. **Given** a collection listing a URI no record holds, or a member since deleted, **When** its page is read, **Then** the member is shown as its URI in the same way.
9. **Given** any record's page, **When** its `skos:inScheme` row is read, **Then** it names the vocabulary by its name and leads to the vocabulary's page, whether or not the record's document states the vocabulary.
10. **Given** a concept in the middle of a chain five levels deep, **When** its page is read, **Then** it names only its immediate broader and narrower concepts, never a path to the top.

### US-5 — A person reaches the full identifier behind a short form, whatever they read with — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** any value shown as a short form, **When** a person hovers it with a pointer, **Then** the record's full identifier is shown.
2. **Given** the same value, **When** a person moves keyboard focus to it, **Then** the full identifier is revealed, and a screen reader reads it out as the link's description.
3. **Given** a concept of a vocabulary published elsewhere, **When** its short form is hovered, **Then** the identifier shown is the publisher's, while the link leads to the record's page on this site.
4. **Given** any row, **When** its term is hovered or read by a screen reader, **Then** the URI the term abbreviates is disclosed, beside the term for a screen reader rather than as a title.
5. **Given** a page showing several links, **When** it is read, **Then** each link's disclosed identifier is its own: no two share an element.

### US-6 — A person sees which collections a concept belongs to — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept gathered by two collections of its vocabulary, one ordered, **When** its page is opened, **Then** both are named under "Member of", apart from the property rows, each leading to its collection's page.
2. **Given** a concept no collection gathers, **When** its page is opened, **Then** no such section appears, rather than an empty one.
3. **Given** a collection that holds the concept's URI only in a literal, **When** the concept's page is opened, **Then** that collection is not named.
4. **Given** a concept in a collection, **When** its page is read, **Then** membership is never one of its property rows.

## Behaviour

### The two pages

- `ConceptDetailView` and `CollectionDetailView` (`controlled_vocabularies/ui/views.py`) are django-mvp `MVPDetailView`s over `Record`, routed as `concept-detail` and `collection-detail` (addresses: FS-002). `VocabularyPageMixin.setup()` resolves the vocabulary segment by slug, raising `Http404` ("No vocabulary matches this address.") when none matches; `get_queryset()` limits the record to that vocabulary's concepts (`Record.Type.CONCEPT`) or collections (`Record.COLLECTION_TYPES`) with `select_related("scheme")`, so a slug of the wrong kind is not found.
- The title is `str(record)`, the record's `display_label()` or, failing that, its URI (FS-001). `VocabularyPageMixin.get_breadcrumbs()` gives the trail Home, the vocabulary (linked to `vocabulary-detail`) and the record.
- `concept_detail.html` and `collection_detail.html` extend django-mvp's `detail_view.html`. Each leads with the record's identifier through the `identifier` component (a link with `rel="noopener"` only for an `http` or `https` address), then a `<dl>` of one `property-row` component per row. The side panel (`record-side`, "About this concept" or "About this collection") and the button that opens it hold the RDF downloads, and the head holds the alternate links (FS-013).
- The pages carry no access rule and no editing control. A project that wants one adds it to the view it mounts, or subclasses the views as it does the vocabulary's page (FS-011).

### The rows

- `PropertyRows(record, language).build()` (`controlled_vocabularies/ui/rows.py`) returns the rows, each a dict of `term`, `term_uri` (`Namespaces.expand(term)`) and `entries`. The first row is `rdf:type` from the record's `type` column, as text. Then one row per predicate the document states, the known ones in the order of `PREDICATE_ORDER` (`controlled_vocabularies/predicates.py`: labels, notation, definition and notes, hierarchy and association, mappings, membership, vocabulary, publication details) and any other in alphabetical order. `HIDDEN_CURIES` (`skos:hiddenLabel`, and `rdf:type`, already shown from the column) give no row. A predicate with nothing to show gives no row. Last comes `skos:inScheme` naming the record's vocabulary when the document states none.
- A predicate in `TRANSLATED_PREDICATES` shows its entries in the reading language, else the vocabulary's default language, else those with no language (`PropertyRows.in_reading_language`, the rule of `entries_in_reading_language` in `controlled_vocabularies/_language.py`, ADR 0016 as carried forward by ADR 0024). Every other predicate shows every entry.
- A literal shows its value. An embedded node shows its statements as `predicate value`, separated by semicolons, a nested node in parentheses (`PropertyRows.text`).
- A link (`PropertyRows.link`) to a record held on this site, in any vocabulary, has the text `<vocabulary-slug>:<record-slug>` and leads to its `concept-detail` or `collection-detail` page; a link to a vocabulary held here has the vocabulary's name and leads to `vocabulary-detail`; any other link shows its URI, as a link only when it is an `http` or `https` address and as text otherwise. Each link gets an `identifier_id` of its own.
- On a concept's page the links other concepts of the same vocabulary state to it are added, turned round (`PropertyRows.inferred_links`; FS-003). A collection's page turns nothing round.
- A collection's members are the entries of its own `skos:member` or `skos:memberList` row, in stored order (FS-004). `CollectionDetailView` sets `collection_has_members` from `member_uris()`; a collection with none shows "This collection holds no members."

### The term-and-value component

- `property_row.html` (`<c-controlled-vocabularies.property-row>`, under `cotton/controlled_vocabularies/` so it never shadows django-mvp's own `data_field.html`) draws one `<dt>`/`<dd>` pair, every value in a list. It is the only markup for a row on either page (ADR 0019).
- The term is wrapped in a daisyUI tooltip carrying `term_uri`, with the same URI in a visually hidden span beside it and no `title`. A link is wrapped in a tooltip carrying its `uri`, which daisyUI also reveals on keyboard focus, and points at a visually hidden span holding the URI through `aria-describedby`, so a screen reader reads it as the link's description without replacing the link's name.

### Collections that gather a concept

- `ConceptDetailView.get_context_data()` sets `concept_collections` to the collections of the concept's own vocabulary that list it under `skos:member` or `skos:memberList`, by `RecordQuerySet.linking_to()` (FS-004 US-3), ordered by `pref_label`. The template names them under "Member of" outside the `<dl>`, each linked to `collection-detail`, and leaves the section out when there are none.

### Safety

- Every value reaches the page as text escaped by the template layer; nothing is marked safe. A publisher-supplied identifier reaches an attribute only as a link's destination, or as the text of a tooltip or hidden span, escaped. An identifier is linked only when it is an `http` or `https` address, and the import refuses `javascript:`, `data:` and `vbscript:` identifiers (FS-002).

### Translation and indexing

- Every string the pages show is translatable: "Member of", "This collection holds no members.", "About this concept", "About this collection", "Alternate representations", the trail's "Home" and the 404 message (`tests/test_ui/test_templates.py::TestEveryShippedTemplateWrapsReaderVisibleTextInATranslationTag`, `tests/test_ui/test_views.py::TestTranslatableStrings`).
- A page's query count does not grow with the number of statements, relations or members it shows: `PropertyRows` loads every linked record and vocabulary in one query each and reads the turned-round links in one query on the `Link` table. No index is added for the pages: they look a record up by vocabulary and slug (`unique_record_slug_per_scheme`) and read links through the `Link` table's indexes (FS-003).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **The addresses are the ones the records already compose, a collection's with its own segment** (ADR 0017; FS-002).
- **The page is a definition list of everything the record states, keyed by the property's short form**, with hidden labels left out, as SKOS intends them never to be shown.
- **One language, the reading language falling back to the vocabulary's default**, as on the vocabulary's page (ADR 0016).
- **A short form's prefix is the vocabulary's slug** (ADR 0018); it links to the record's page here, and the full identifier is reachable on every kind of device.
- **One step in each direction and no path to the top**; walking up one step at a time reaches it.
- **Collection membership sits outside the definition list**, because SKOS gives `skos:member` no inverse.
- **The vocabulary row names the vocabulary**, since a vocabulary has no short form of its own.
- **The term-and-value component is this package's own** (ADR 0019): django-mvp's renders a heading and a paragraph, not a definition list.

## Out of scope

- A record's URI, slug, the page addresses and the `<vocabulary-slug>:<record-slug>` form: FS-002 (US-8, US-9).
- Reading the document, the copied columns and `display_label()`: FS-001.
- Links shown from both ends on a concept's page, and the `Link` table: FS-003 (US-5).
- A collection's members, `member_uris()` and finding the collections that hold a concept: FS-004.
- Installing and mounting the browsing pages: FS-010. The vocabulary's own page, and its links to each concept and collection: FS-011.
- A record's RDF, the alternate links in the page head and the downloads in the side panel: FS-013.
- What the demonstration project seeds for these pages and its unattended walk of them: FS-014.
- A path to the top of the hierarchy, a tree, every language at once, a status of the package's own, a prefix field of a vocabulary's own, and editing anything shown: not part of the package.

## Code

- `controlled_vocabularies/ui/views.py` (`ConceptDetailView`, `CollectionDetailView`: `get_queryset`, `get_context_data`, `get_representation_subject`; `VocabularyPageMixin`: `setup`, `get_breadcrumbs`)
- `controlled_vocabularies/ui/rows.py` (`PropertyRows`: `build`, `row`, `entries`, `text`, `link`, `inferred_links`, `in_reading_language`, `INVERSES`; `HIDDEN_CURIES`)
- `controlled_vocabularies/_language.py` (`entries_in_reading_language`); `controlled_vocabularies/predicates.py` (`PREDICATE_ORDER`, `TRANSLATED_PREDICATES`, `Namespaces.expand`)
- `controlled_vocabularies/ui/urls.py` (`concept-detail`, `collection-detail`)
- `controlled_vocabularies/ui/templates/controlled_vocabularies/ui/concept_detail.html`, `collection_detail.html`; `controlled_vocabularies/ui/templates/cotton/controlled_vocabularies/property_row.html`, `identifier.html`
- Docs: `docs/reference/a-concepts-own-page.md`, `docs/reference/a-collections-own-page.md`, and `docs/adr/0016-a-concept-is-named-in-the-reading-language.md`, `0017-a-collection-keeps-its-own-address-segment.md`, `0018-a-short-forms-prefix-comes-from-the-vocabularys-slug.md`, `0019-the-term-and-value-component-is-this-packages-own.md`
