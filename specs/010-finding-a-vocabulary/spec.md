# FS-010: Finding a vocabulary

**Serves**: G7 (Vocabulary browsing — a human-facing interface to search and navigate concepts, across both locally managed and external vocabularies), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them), G9 (Embeddable and standalone — usable both installed into an existing Django project and run as a standalone system)

A site running this package can offer the people who visit it a way in to the vocabularies it holds. A developer opts in: the `ui` extra brings django-mvp, the `controlled_vocabularies.ui` app carries the browsing pages, and the project mounts their routes at an address of its choosing. `manage.py check` says when django-mvp is missing, and when the pages are mounted somewhere other than the path a vocabulary's identifier is composed against. The core package installs and runs without any of it. The first page, at the root of those routes, lists every vocabulary the site holds, imported or created in code, in alphabetical order. Each entry names the vocabulary, its publisher, what it covers, how many concepts and collections it holds, when it last changed and its identifier, and leads to the vocabulary's own page (FS-011). A person narrows the list by a word from a vocabulary's name or description, or by its publisher, licence or language, and orders it by name, size or last update. All of it is carried in the page's address, so a narrowed list can be shared. The page is read-only and carries no access rule of its own.

## User stories

### US-1 — A developer adds the browsing pages to a site — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** the package installed with its `ui` extra and `controlled_vocabularies.ui` listed in `INSTALLED_APPS` with django-mvp's apps, **When** `controlled_vocabularies.ui.urls` is included at a prefix of the project's choosing, **Then** the list of vocabularies is served at that prefix, and reverses by name as `controlled_vocabularies_ui:vocabulary-list`.
2. **Given** the ui app installed, **When** the app registry loads, **Then** it registers beside the core app under its own label, `controlled_vocabularies_ui`, and its routes under their own namespace, so both apps' routes can be mounted in one project.
3. **Given** `controlled_vocabularies.ui` listed but django-mvp not importable, **When** `manage.py check` runs, **Then** it reports the error `controlled_vocabularies.ui.E001`, naming the extra to install.
4. **Given** the core app installed without the ui app or its extra, **When** the project starts and `manage.py check` runs, **Then** it starts, its checks pass, and every core module imports, because no core module imports anything of the browsing stack.
5. **Given** the browsing routes mounted at a path other than the path of `CONTROLLED_VOCABULARIES_BASE_URI`, **When** `manage.py check` runs, **Then** it reports the warning `controlled_vocabularies.ui.W001`, naming both paths.
6. **Given** the routes mounted at the path of `CONTROLLED_VOCABULARIES_BASE_URI`, or not mounted at all, **When** `manage.py check` runs, **Then** it reports nothing for W001.
7. **Given** the routes mounted at the path of `CONTROLLED_VOCABULARIES_BASE_URI`, **When** a vocabulary created on this site is listed, **Then** its identifier and the address of its page on this site are the same path.

### US-2 — A developer presents the list of vocabularies in a layout of their own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a subclass of `VocabularyListView` that sets only its own `list_item_template`, routed at a path of the project's, **When** the page is requested, **Then** each vocabulary is drawn with that template, and the order, the counts, the search, the sort and the facets are the ones the package's own page has.

### US-3 — A person sees every vocabulary the site holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a site holding several vocabularies, **When** the list is requested, **Then** every vocabulary appears, once, including one added after an earlier request.
2. **Given** any vocabulary, **When** its entry is read, **Then** it shows the vocabulary's name, linking to the vocabulary's own page, and its description, cut short when it runs long.
3. **Given** a vocabulary that names its publisher, **When** its entry is read, **Then** the publisher is shown above the name.
4. **Given** any vocabulary, **When** its entry is read, **Then** it shows its identifier, as a link when it is a web address and as plain text otherwise: the publisher's identifier for an imported vocabulary, and the identifier composed for it for one created on this site.
5. **Given** a vocabulary, **When** its entry is read, **Then** it shows how many concepts it holds, counting concepts only, and a vocabulary holding none reads as none rather than blank.
6. **Given** a vocabulary holding collections and giving the date it was last modified, **When** its entry is read, **Then** it shows how many collections it holds and that date; a vocabulary holding none, or giving no date, says nothing about either.
7. **Given** a vocabulary with no description, **When** its entry is read, **Then** the rest is shown and no empty paragraph stands in for the description.
8. **Given** several vocabularies, **When** the list is requested twice, **Then** they come in the same alphabetical order both times, ignoring letter case, and two vocabularies sharing a name keep the same order.
9. **Given** a site holding no vocabularies, **When** the list is requested, **Then** the page loads and says the site holds no vocabularies.
10. **Given** a person who is not signed in, **When** the list is requested, **Then** it is served.

### US-4 — A person narrows the list by searching — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** several vocabularies, **When** a word from one vocabulary's name is searched for, **Then** that vocabulary remains and those not matching are gone.
2. **Given** a vocabulary whose description holds the word and whose name does not, **When** that word is searched for, **Then** the vocabulary is among the results.
3. **Given** a search in one letter case, in any script, **When** the matching text is in another case, **Then** it still matches.
4. **Given** a search holding `%`, `_` or a quote, **When** it is run, **Then** it is looked for as text.
5. **Given** a search of several words, **When** it is run, **Then** a vocabulary matching any of the words remains.
6. **Given** a search far longer than any real one, **When** it is run, **Then** the page answers, searching for the first hundred words and dropping the rest.
7. **Given** a search of nothing but whitespace, **When** it is run, **Then** nothing is filtered and the search box comes back empty.
8. **Given** a narrowed list, **When** its address is opened again, **Then** the same search is applied and the same vocabularies come in the same order.
9. **Given** more vocabularies than fit on one page, **When** the link to the second page of a search is followed, **Then** the search is still applied, and a search covers every vocabulary the site holds, not only the page being viewed.
10. **Given** a search matching nothing, **When** the results are shown, **Then** the page says nothing matched, repeats the term as text outside the search box, escaped, and offers a link back to the whole list; an empty site with no search offers no such link.

### US-5 — A person narrows the list by publisher, licence or language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** vocabularies from several publishers, **When** one publisher is chosen, **Then** only its vocabularies remain; with two chosen, the vocabularies of either remain.
2. **Given** vocabularies under several licences, **When** one licence is chosen, **Then** only the vocabularies under it remain.
3. **Given** vocabularies with different default languages, **When** a language is chosen, **Then** only the vocabularies whose default language it is remain.
4. **Given** a Creative Commons licence given by its address, **When** its option is read, **Then** it is named by its short name, such as *CC BY 4.0*.
5. **Given** a search or another facet in force, **When** a facet's options are read, **Then** each counts the vocabularies it would leave among those the search and the other facets leave, not counting the facet's own choice.
6. **Given** a facet on which fewer than two of the site's vocabularies differ, **When** the page is read, **Then** that facet is not offered.
7. **Given** a facet applied, **When** the page is read, **Then** the applied choice is named without its count.

### US-6 — A person orders the list by name, size or last update — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** the list, **When** its sort control is read, **Then** it offers name A-Z, name Z-A, most concepts and recently updated.
2. **Given** the sort by most concepts, **When** the list is read, **Then** the largest vocabulary comes first.
3. **Given** the sort by recently updated, **When** the list is read, **Then** the newest comes first and vocabularies giving no date come last.
4. **Given** the sort by name Z-A, **When** the list is read, **Then** the order is reversed, and the chosen order is marked as the current one.
5. **Given** an ordering the page does not offer, **When** it is requested in the address, **Then** it is ignored and the list comes in its default order.
6. **Given** a search and a chosen order, **When** both are in the address, **Then** both apply, and the sort control submits with the search box.

## Behaviour

### Installing the pages

- The `ui` extra in `pyproject.toml` carries `django-mvp` and `django-filter`, each with a `python_version >= '3.12'` marker, so on Python 3.11 the extra is unavailable rather than an install error. The core package's dependencies hold neither (`tests/test_ui/test_packaging.py`).
- `ControlledVocabulariesUIConfig` (`controlled_vocabularies/ui/apps.py`) names the app `controlled_vocabularies.ui` with the label `controlled_vocabularies_ui`, distinct from the core app's, and registers the two checks in `ready()`. `controlled_vocabularies/ui/__init__.py` holds a docstring and nothing else, because it is imported before the models are ready.
- `controlled_vocabularies/ui/urls.py` sets `app_name = "controlled_vocabularies_ui"` and routes `""` to `VocabularyListView` as `vocabulary-list`, beside the vocabulary, concept and collection pages (FS-002 for the address segments, FS-011 and FS-012 for the pages). Nothing is mounted automatically. The settings django-mvp needs (its apps, `CRISPY_TEMPLATE_PACK`, its context processor and middleware, a user model carrying its preferences, `EASY_ICONS`, `FLEX_MENUS`) are listed in `docs/how-to/add-the-browsing-pages-to-your-site.md`, and add to the core package's own configuration rather than replacing it.
- `check_mvp_installed()` (`controlled_vocabularies/ui/checks.py`) imports `mvp` and returns an `Error` with id `CHECK_ID` (`controlled_vocabularies.ui.E001`) when the import fails, naming the extra. A real import, so the check fails exactly as loading the routes would.
- `check_vocabulary_detail_route()` reverses `controlled_vocabularies_ui:vocabulary-detail` with a placeholder slug, takes the path it is mounted at, and compares it with the path of `conf.get_base_uri()`. When they differ it returns a `Warning` with id `CHECK_ID_ROUTE_MISMATCH` (`controlled_vocabularies.ui.W001`) naming both. A warning, because a reverse proxy may join them. When the route does not reverse, it reports nothing. The address of a page is always reversed from the route, never composed from the identifier (FS-002).
- No core module imports the browsing stack, and no module of the ui app imports the Django admin (`tests/test_ui/test_architecture.py`); the core boots and checks clean in a process with no ui app installed (`tests/test_ui/test_boot.py`).

### The list

- `VocabularyListView` (`controlled_vocabularies/ui/views.py`) is django-mvp's `MVPListView` over `ConceptScheme`, drawn by `conceptscheme_list.html` with one `conceptscheme_list_item.html` row per vocabulary, 24 to a page by django-mvp's default. Its default `ordering` is `[Lower("pref_label"), "pk"]`, a class attribute so it applies before the search narrows the queryset, and `pk` makes the order total across pages.
- `get_queryset()` annotates `concept_count` and `collection_count` (`Count("records")` filtered by `Record.Type.CONCEPT` and `Record.COLLECTION_TYPES`) and `modified`, read from the document's `dcterms:modified`. `get_context_data()` gives each row its `PublicationDetails.of(scheme)` (`controlled_vocabularies/ui/rows.py`) and its description in the reading language, falling back to the default language (`PropertyRows.in_reading_language`).
- A row shows the publisher above the name, the name (`display_label`) linking to `vocabulary-detail`, the description through `truncatewords:30`, the counts and the date on one line, and the identifier through the `identifier` component (`cotton/controlled_vocabularies/identifier.html`), a link with `rel="noopener"` only for an `http` or `https` address. A detail a vocabulary does not give is left out of the row. Whether a vocabulary was imported is not shown.
- An empty site gets `empty_state_heading`, "This site holds no vocabularies", with no message pointing at a create button.

### Searching

- The search is `q` on `VocabularyFilter` (`controlled_vocabularies/ui/filters.py`), a `VocabularySearch`. The filterset reads every vocabulary once into a `Profile`: its publisher, licence and default language, and `text`, its name in the reading language and its descriptions, lower-cased. A vocabulary is kept when its `text` holds any word of the lower-cased term. Matching happens in Python, so case is ignored in every script on every database, and no character of the term has a meaning. Reading every vocabulary on each request suits a site holding tens of vocabularies, not thousands.
- Only the first `MAX_SEARCH_WORDS` (100) words are searched. Every word is one more condition, and before the search moved into Python the expression passed SQLite's parser depth at roughly 400 words (django-mvp#281).
- `StrippedSearchMixin.setup()` replaces a `?q=` carrying surrounding whitespace with its stripped value before the filterset or the search box reads it, so a whitespace-only search filters nothing and does not come back in the box.
- A search that matches nothing gets django-mvp's no-match state, which offers **Clear all** back to the unsearched list; `conceptscheme_list.html` adds "You searched for “…”." above it, escaped.
- The term, the sort and the facets travel in the address (`?q=`, `?o=`, `?publisher=`, `?license=`, `?language=`) and the pager keeps them (`{% querystring %}` in django-mvp's pagination link). Searching, sorting and paging update the list in place through django-mvp's form, and the address follows.

### Facets

- `publisher`, `license` and `language` are `MultipleChoiceFilter`s drawn as `CountedCheckboxes`, a checkbox widget that adds an option's count when it draws it, so an applied filter is named without one. `offer_values()` makes a facet's choices the values the site's vocabularies carry, most common first, and removes a facet with fewer than two. `licence_name()` names a licence from `LICENCE_NAMES`, matching its address over either scheme and with or without the trailing slash; `language_name()` names a language in the reading language, or gives the code when Django does not know it.
- `filter_facet()` keeps the vocabularies whose value is any of those chosen. `count_facets()`, called from `VocabularyListView.get_context_data()`, counts each facet's options over what the search and the other facets leave.
- The facets sit in django-mvp's filter panel, at the end of the page (`filter_panel_attrs`), and `toolbar_filters` keeps the search and the sort in the toolbar.

### Sorting

- `o` is django-mvp's `SortFilter` with four options: `name_asc`, `name_desc`, `concepts_desc` (`F("concept_count").desc()`) and `modified_desc` (`F("modified").desc(nulls_last=True)`), each ending in `pk` so equal values cannot swap between pages. The keys never come from the address: an unknown key fails the field's validation and the default order holds. Names sort by `pref_label`, the name in the vocabulary's default language.

### Access

- The page carries no permission rule, as the concept search endpoint carries none (ADR 0008): every vocabulary in the database is listed to anyone who reaches the address, and a project that needs it restricted wraps the include where it mounts the routes. Every browsing page is read-only. The editing pages ADR 0020 gave addresses behind a `-` segment were removed by ADR 0024.

### Translation and indexing

- Every string the list shows is translatable: the empty-state heading, the counts (`{% blocktrans count %}`), the sort labels, the facet labels and the search echo; `tests/test_ui/test_templates.py` checks that no shipped template carries reader-visible text outside a translation tag. The E001 and W001 messages are lazily translated.
- The page's query count does not grow with the number of vocabularies it shows. No index is added for it: the list sorts on `pref_label` and counts through the records' foreign key.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The browsing pages are an opt-in app behind an extra**, so the core package carries no interface dependency, and django-mvp's Python 3.12 floor does not become the package's.
- **A missing django-mvp is a system-check error naming the extra**, rather than a `ModuleNotFoundError` on the first request.
- **A mount that disagrees with the base address is a warning**, because a reverse proxy may join them.
- **The search covers a vocabulary's name and description, not its concepts.** Finding a concept without knowing its vocabulary is not part of the package.
- **Alphabetical order by default**, the one order a reader can predict, made total with `pk`.
- **Two empty states, never one**: an empty site and a search that missed say different things.
- **The facets are publisher, licence and default language**, offered only when they can narrow the list.
- **No access rule of the page's own**, as for the search endpoint (ADR 0008).
- **An upstream defect is waited on, not overridden in a template** (ADR 0015).

## Out of scope

- What a vocabulary's own page shows: FS-011. A concept's or collection's page: FS-012. A page's RDF: FS-013.
- The address segments of the pages and the identifier composed from the base address: FS-002.
- What the publication details are and how the import keeps them: FS-005.
- Running the demonstration project, its seed command and its unattended walk, and the test material: FS-014.
- Searching for a concept across every vocabulary; an access rule of the package's own; a lifecycle that would leave a deprecated concept out of a count: not part of the package.

## Code

- `pyproject.toml` (the `ui` extra)
- `controlled_vocabularies/ui/__init__.py`, `controlled_vocabularies/ui/apps.py` (`ControlledVocabulariesUIConfig`)
- `controlled_vocabularies/ui/urls.py` (`app_name`, `vocabulary-list`)
- `controlled_vocabularies/ui/checks.py` (`check_mvp_installed`, `CHECK_ID`, `check_vocabulary_detail_route`, `CHECK_ID_ROUTE_MISMATCH`)
- `controlled_vocabularies/ui/views.py` (`VocabularyListView`, `StrippedSearchMixin`, `vocabulary_url`)
- `controlled_vocabularies/ui/filters.py` (`VocabularyFilter`, `VocabularySearch`, `Profile`, `CountedCheckboxes`, `MAX_SEARCH_WORDS`, `FACETS`, `LICENCE_NAMES`, `licence_name`, `language_name`)
- `controlled_vocabularies/ui/rows.py` (`PublicationDetails`, `PropertyRows.in_reading_language`)
- `controlled_vocabularies/ui/templates/controlled_vocabularies/ui/conceptscheme_list.html`, `conceptscheme_list_item.html`; `controlled_vocabularies/ui/templates/cotton/controlled_vocabularies/identifier.html`
- Docs: `docs/how-to/add-the-browsing-pages-to-your-site.md`, `docs/reference/finding-a-vocabulary.md`, `docs/reference/settings.md`, and `docs/adr/0008-the-concept-search-endpoint-carries-no-permission-rule.md`, `0014-database-collation-differences-are-disclosed-not-repaired.md`, `0015-upstream-defects-are-waited-on-not-worked-around.md`, `0020-curator-pages-sit-behind-a-dash-segment.md`
