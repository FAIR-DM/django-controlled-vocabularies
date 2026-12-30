# FS-011: A vocabulary's page

**Serves**: G7 (Vocabulary browsing — a human-facing interface to search and navigate concepts, across both locally managed and external vocabularies), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them), G6 (Multilingual concepts — labels and definitions carry per-language values, editable one language at a time)

Every vocabulary the site holds has a page of its own, at `<mount>/<vocabulary-slug>/` under wherever the browsing pages are mounted (FS-010), reached from the list of vocabularies or opened directly. Its title is the vocabulary's name and its lead its description. The main column is one flat, searchable list of every concept the vocabulary holds, named in the language the site is read in where the concept has a label in it and in the vocabulary's default language otherwise, in alphabetical order. Each row says what the concept sits under, what it means, its identifier and the collections that hold it, and leads to the concept's own page (FS-012). A search narrows the list by every name a concept goes by, including the hidden labels a publisher keeps for the purpose, which are matched and never shown. A side panel describes the vocabulary: its identifier, its default language, its publication details, how many concepts it holds, its top concepts where it has a hierarchy, and its collections. The page does not walk the hierarchy: how concepts relate in full is shown on a concept's own page.

## User stories

### US-1 — A person opens a vocabulary's page and knows what it is — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary held on this site, **When** its address is requested by a person who is not signed in, **Then** a page is served whose title is the vocabulary's name, and a vocabulary named in a non-Latin script is served the same way.
2. **Given** a vocabulary with a description, **When** its page is read, **Then** the description is the lead, in the reading language where the vocabulary has one in it, cut short when it runs long; a vocabulary with no description has no lead.
3. **Given** any vocabulary, **When** its page is read, **Then** its identifier is shown beside the list, as a link when it is a web address and as plain text otherwise: the publisher's address for a vocabulary published elsewhere, and the address composed for it for one created on this site.
4. **Given** a vocabulary, **When** its page is read, **Then** its default language is named beside the list, in the reading language, or by its code when Django does not know it.
5. **Given** a vocabulary whose publisher, creator, licence, version or last-modified date is known, **When** its page is read, **Then** each is shown beside the list, a detail given as a web address is a link to it and any other is plain text, and a detail the vocabulary does not give is shown as a dash.
6. **Given** a vocabulary, **When** its page is read, **Then** the number of concepts it holds is shown beside the list.
7. **Given** an address naming no vocabulary the site holds, **When** it is requested, **Then** the response is "not found".

### US-2 — A person reads every concept the vocabulary holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary whose concepts form a broader/narrower hierarchy several levels deep, **When** its page is opened, **Then** every concept appears once, in one flat list, with no concept nested under another.
2. **Given** a collection in the vocabulary, or a concept of another vocabulary, **When** the page is opened, **Then** neither is in the list.
3. **Given** a concept with a preferred label in the language the site is read in, **When** it is shown, **Then** that label names it; a concept with none in that language is named by its preferred label in the vocabulary's default language.
4. **Given** the list, **When** the page is requested twice, **Then** the concepts come in the same alphabetical order by their preferred label in the vocabulary's default language, ignoring case, and two concepts with the same label keep the same order.
5. **Given** any concept in the list, **When** its row is read, **Then** its label links to the concept's own page, and its identifier is shown, as a link to the identifier itself when it is a web address.
6. **Given** a concept with a broader concept, **When** its row is read, **Then** the broader concept is named above its label, in the reading language, whether the concept states it with `skos:broader` or the broader concept names it with `skos:narrower`; a stated broader concept wins over one that only names it.
7. **Given** a concept with a definition, **When** its row is read, **Then** the definition is shown cut short, in the reading language where the concept has one in it and in the vocabulary's default language otherwise.
8. **Given** a concept held by collections, **When** its row is read, **Then** each collection is named, linking to its page.
9. **Given** a concept with none of those, **When** its row is read, **Then** only its label and its identifier are shown; its alternative and hidden labels are never shown.
10. **Given** more concepts than fit on one page, **When** the list is read, **Then** it is divided into pages, and the second page renders.
11. **Given** a vocabulary holding no concepts, **When** its page is opened, **Then** it says the vocabulary holds no concepts, and the title, lead and side panel are still shown.
12. **Given** a vocabulary whose concepts form a hierarchy, stated with `skos:broader`, with `skos:narrower` or with both, **When** its page is read, **Then** the concepts with no broader concept are named beside the list, in the reading language, each linking to its page; a concept whose broader concept is held in another vocabulary is not among them, and a vocabulary with no hierarchy names none.

### US-3 — A person orders the concepts by label — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary's page, **When** its sort control is read, **Then** it offers the concepts by label, A-Z and Z-A.
2. **Given** the sort Z-A, **When** the list is read, **Then** the order is reversed.
3. **Given** an ordering the page does not offer, **When** it is requested in the address, **Then** it is ignored and the list comes in its default order.
4. **Given** a search and a chosen order, **When** both are in the address, **Then** both apply, and the search box and the sort control submit to the same form.

### US-4 — A person finds a concept inside the vocabulary by any name it goes by — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary's page, **When** a word from a concept's preferred label is searched for, **Then** that concept remains in the list and concepts not matching are gone.
2. **Given** a concept with an alternative label, or a preferred label in another language, **When** a word appearing only there is searched for, **Then** the concept is found.
3. **Given** a concept with a hidden label, **When** a word appearing only in that label is searched for, **Then** the concept is found, and the hidden label is shown nowhere on the page.
4. **Given** a concept matching on several of its labels at once, **When** the search is run, **Then** it is listed once.
5. **Given** a concept whose definition holds the word and whose labels do not, **When** that word is searched for, **Then** the concept is not among the results.
6. **Given** a concept in another vocabulary matching the search, **When** the results are shown, **Then** it is not among them.
7. **Given** a search in one letter case, **When** the matching text is in another, **Then** it matches for ASCII letters on every database; on SQLite, letters outside ASCII match only in the same case.
8. **Given** a search holding `%`, `_` or a quote, **When** it is run, **Then** it is looked for as text.
9. **Given** more concepts than fit on one page, **When** a search is run from the second page, or a page link is followed with a search in force, **Then** the search covers every concept in the vocabulary and stays applied.
10. **Given** a narrowed list, **When** its address is opened again, **Then** the same concepts are shown.
11. **Given** a search matching nothing, **When** the results are shown, **Then** the page says nothing matched and offers a link back to the whole vocabulary; a vocabulary holding no concepts, with no search, offers no such link, and a search of nothing but whitespace is not a search.
12. **Given** a row found by a search, **When** its label is followed, **Then** it reaches the concept's own page.

### US-5 — A person whose search inside a vocabulary matched nothing sees the term repeated — **delivered**

Delivered in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/308 (v0.4.3)

Issue: https://github.com/FAIR-DM/django-controlled-vocabularies/issues/292

**Acceptance scenarios**

1. **Given** a search on a vocabulary's page that matches nothing, **When** the results are shown, **Then** the term is repeated as text outside the search box, escaped, as on the list of vocabularies.

### US-6 — A person sees the collections the publisher made — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary holding collections, **When** its page is read, **Then** each collection is named beside the list, apart from the list of concepts, linking to its own page.
2. **Given** a collection, **When** it is shown, **Then** it shows how many members it has, and a collection whose members carry a deliberate order is marked as ordered.
3. **Given** a vocabulary holding no collections, **When** its page is read, **Then** a dash stands where they would be named.

## Behaviour

### The page

- `VocabularyDetailView` (`controlled_vocabularies/ui/views.py`) is routed as `vocabulary-detail` at `<str:slug>/` (FS-002). It is django-mvp's `MVPListView` over `Record`, not a detail view over `ConceptScheme`, because django-mvp's detail page is empty below its heading by design and a list view brings the search, the paging and the empty states. `setup()` resolves the vocabulary by its slug into `self.vocabulary`, raising `Http404` ("No vocabulary matches this address.") when none matches, and sets the queryset to the vocabulary's concepts with `select_related("scheme")`.
- `get_page_title()` is the vocabulary's `display_label()`. `get_page_lead()` is its `dcterms:description` in the reading language, else the default language (`PropertyRows.in_reading_language`), cut to 40 words with `Truncator`. A vocabulary with no description has an empty lead.
- The page is `conceptscheme_detail.html`, extending django-mvp's `list_view.html`. The list is a daisyUI list with one `concept_list_item.html` row per concept, 24 to a page by django-mvp's default. The pager keeps any search in force.
- An empty vocabulary gets `empty_state_heading`, "This vocabulary holds no concepts". A search that matches nothing gets django-mvp's no-match state, which offers **Clear all** back to the whole vocabulary; unlike the list of vocabularies, the page does not repeat the term outside the search box (US-5).
- The page carries no access rule of its own and is read-only, as the list is (FS-010). A project that wants a different presentation subclasses `VocabularyDetailView`, as it does the list (FS-010 US-2).

### The list of concepts

- The default `ordering` is `[Lower("pref_label"), "pk"]`, so the order is the same whichever language is read, and `pk` makes it total across pages.
- A row's name is the concept's `display_label()`: its label in the active language, else `pref_label` (FS-001; ADR 0016, as carried forward by ADR 0024).
- `describe_rows()` reads, once for the whole page, each row's broader concept, its definition and the collections that hold it, because the row partial is rendered in an isolated context holding only the object. The broader concept is the first `skos:broader` the concept states, else the first concept of the vocabulary that names it with `skos:narrower`, read from the `Link` table (FS-003), and named by its `display_label()`. The definition is the concept's `skos:definition` in the reading language, else the default language. The collections are those of the vocabulary whose `member_uris()` hold the concept (FS-004).
- `concept_list_item.html` draws the broader concept above the label, the label linking to `concept-detail`, the definition through `truncatewords:30`, the identifier through the `identifier` component (a link with `rel="noopener"` only for an `http` or `https` address), and each collection as a badge linking to `collection-detail`, its name cut to 40 characters with the whole name as the link's title. What a concept does not have is left out.

### Searching and sorting

- `ConceptFilter` (`controlled_vocabularies/ui/filters.py`) carries the search and the sort. `q` is django-mvp's `SearchFilter` over `pref_label` and `search_text`, the copied column holding every label in every language, alternative and hidden labels included (FS-001), and no notes. It ORs `icontains` across every word and both fields, searches the first ten words (django-mvp's default `max_words`), and returns each concept once. The queryset is already the vocabulary's concepts, so no other vocabulary's concept can match.
- Case folding is the database's: ASCII letters on every database, and letters outside ASCII on PostgreSQL only, because SQLite's `LIKE` folds ASCII alone (ADR 0014, pinned by `test_case_insensitive_matching_covers_ascii_letters_only_on_sqlite`).
- `StrippedSearchMixin` strips `?q=` before the filterset or the search box reads it (FS-010).
- `o` is a `SortFilter` with `label_asc` and `label_desc`, each ending in `pk`. The toolbar (`page.toolbar` block) holds the search box and the sort in one `filterForm`, with the side panel's **About** button beside the sort.

### The side panel

- The `page.side` block is django-mvp's side panel (`c-mvp.page.side`, id `vocabulary-about`), at the end of the page and level with the title, a column from the `xl` breakpoint and a drawer below it opened by **About**.
- It holds the identifier (`identifier` component); the default language, named by `get_language_info()` in the reading language, or the code; the publication details from `PublicationDetails.of()` (`controlled_vocabularies/ui/rows.py`) through the `publication_detail` component, which links a value starting `http://` or `https://`, shows any other as text and a missing one as a dash; the concept count; the top concepts; the collections; and the RDF downloads (FS-013). Nothing on the page says whether the vocabulary was imported: the package keeps no such flag (ADR 0024).
- `top_concepts()` returns, by name, the vocabulary's concepts that state no `skos:broader` and that no concept of the vocabulary names with `skos:narrower`, both read from `Link`. When the vocabulary's concepts state neither predicate it returns none, because every concept would be a top concept and the panel would repeat the list.
- The collections are the vocabulary's records of `Record.COLLECTION_TYPES`, by name, each with `member_count`, the length of its `member_uris()`, and the word "ordered" for a `skos:OrderedCollection`. A vocabulary with none shows a dash.

### Translation and indexing

- Every string the page shows is translatable: the panel's headings, the empty state, the 404 message, the member count (`{% blocktrans count %}`) and the sort labels (`tests/test_ui/test_views.py::TestTranslatableStrings`, `tests/test_ui/test_templates.py`). A value read from a document is escaped.
- The page's query count does not grow with the number of concepts it shows. No index is added for it: it filters records by their vocabulary's foreign key, sorts on `pref_label`, and reads links through the `Link` table's indexes (FS-003).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **One flat list, no hierarchy walk.** The maintainer removed stepping through the hierarchy from this page; a concept's relations are shown on its own page (FS-012).
- **A list view over the vocabulary's concepts**, because django-mvp's detail page is empty below its heading by design.
- **The search matches every label, never a note**, and a hidden label is matched and never shown.
- **A concept is named in the reading language and sorted by its default-language label**, so the order is the same in every language (ADR 0016, carried forward by ADR 0024).
- **The vocabulary's identifier is a link**, provisionally, because a linked-data record shown without its link makes little sense; only a web address is linked.
- **What the page says about the vocabulary sits in a side panel** that behaves as django-mvp's filter panel does.
- **Collections sit apart from the concepts**, because a collection is a publisher's grouping, not a concept.
- **An upstream defect is waited on, not overridden in a template** (ADR 0015).

## Out of scope

- Installing and mounting the browsing pages, and the `ui.W001` check: FS-010. The list of vocabularies: FS-010.
- A concept's or collection's own page, and how concepts relate in full: FS-012. The page's RDF downloads and alternate links: FS-013.
- The address segments and the identifier composed from the base address: FS-002. The labels, `search_text` and `display_label()`: FS-001. The `Link` table: FS-003. Collections and `member_uris()`: FS-004. The publication details the import keeps: FS-005.
- What the demonstration project seeds for this page, and its unattended walk: FS-014.
- Matching a concept's notation; searching for a concept across every vocabulary; walking the hierarchy on this page; editing anything shown: not part of the package.

## Code

- `controlled_vocabularies/ui/views.py` (`VocabularyDetailView`: `setup`, `get_page_title`, `get_page_lead`, `get_context_data`, `concept_links`, `top_concepts`, `describe_rows`; `StrippedSearchMixin`)
- `controlled_vocabularies/ui/filters.py` (`ConceptFilter`)
- `controlled_vocabularies/ui/rows.py` (`PublicationDetails`, `PropertyRows.in_reading_language`)
- `controlled_vocabularies/ui/urls.py` (`vocabulary-detail`)
- `controlled_vocabularies/ui/templates/controlled_vocabularies/ui/conceptscheme_detail.html`, `concept_list_item.html`; `controlled_vocabularies/ui/templates/cotton/controlled_vocabularies/identifier.html`, `publication_detail.html`
- Docs: `docs/reference/a-vocabularys-own-page.md`, and `docs/adr/0014-database-collation-differences-are-disclosed-not-repaired.md`, `0015-upstream-defects-are-waited-on-not-worked-around.md`, `0016-a-concept-is-named-in-the-reading-language.md`
