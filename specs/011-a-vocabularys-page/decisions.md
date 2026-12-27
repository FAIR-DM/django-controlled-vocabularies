# FS-011 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/014-look-inside-a-vocabulary/decisions.md (the opening and D1 to D8, D10 to D12, D16 and D17; D13 is FS-010's, and D9, D14 and D15, on the demonstration project and a test factory, are FS-014's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/014-look-inside-a-vocabulary/spec.md (its Clarifications, all three sessions, every question and answer)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/013-find-a-vocabulary/decisions.md (D15, letter case on each database, which the concept search shares)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line: 014 (looking inside a vocabulary, now FS-011) or, for the one section shared with the list of vocabularies, 013 (now FS-010). A T-number names a task in that specification's task list, and "plan Key design decision 1" a section of its plan. "#140 D6" names a decision of 013 as it was first written, whose number its current text gives to another. Where the text names a roadmap item ("R4", "R7", "R9") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research means that section of the same old specification. Goal numbers (G5, G8) are those of `GOALS.md`, and an "Article" is an article of `CONSTITUTION.md`. Issue and pull request numbers are this repository's unless a repository is named: #140, #141 and #142 are the issues for the list of vocabularies, a vocabulary's page and a record's page (FS-010, FS-011, FS-012), #205 the issue that kept a vocabulary's publication details on import (FS-005), and django-mvp#282 and #290 are issues of django-mvp. The text was written while a vocabulary was held in relational tables (`Concept`, `ConceptLabel`, `ConceptNote`) and against django-mvp 0.19; what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 014.

Decisions taken without asking the maintainer, and the rationale too long to sit inline in
`spec.md`. Each records what was ambiguous, what was chosen, and why the choice is defensible
against the intake decisions, the shipped models, `CONTEXT.md`, `GOALS.md` and the constitution.

The maintainer's own intake decisions are in `spec.md` under `## Clarifications`, not here.

### Clarifications, session 2026-08-20 (intake)

Six decisions were taken with the maintainer at intake, because each decides what the feature is
rather than how it is built.

### Clarifications, session 2026-08-20 (coverage scan)

Five further ambiguities surfaced by the structured coverage scan over the drafted specification,
resolved here against the intake decisions, the shipped models, `CONTEXT.md` and the constitution.

### Clarifications, session 2026-10-22 (layout settled on the running page)

The maintainer reviewed a working version of the page and settled its layout.

## One flat list, and no hierarchy walk

From 014.

### Clarifications, session 2026-08-20 (intake)

- **Q: How does a visitor work down through the vocabulary from the top?** → A: **They do not, in this feature.** The specification first read to the issue's own words and gave the page a hierarchy stepped through one level at a time; the maintainer removed it on reading it back. The page holds one flat, searchable list of every concept the vocabulary holds. How concepts relate to one another is shown on a concept's own page, which is #142's, and until that exists a reader cannot follow a concept anywhere. Integrated into User Story 2, FR-006 and the scope note.

- **Q: What are the ways into the terms, then, and how do they relate?** → A: One list and one search over it. The list holds every concept in the vocabulary; the search narrows that same list, the way a search narrows the list of vocabularies. Collections sit apart from it, listed as their own thing, because a collection is a publisher's grouping rather than a concept. The maintainer asked for it kept relatively simple, to be expanded once it can be seen. Integrated into User Stories 2, 3 and 4.

### D2 — ~~The hierarchy is shown one level at a time, not as a whole tree~~ *(withdrawn)*

> **Withdrawn 2026-08-20, before the specification was signed off.** The maintainer read this back
> and removed hierarchy navigation from the feature entirely: the page holds one flat, searchable
> list of every concept, and how concepts relate is shown on a concept's own page, which is #142's.
> The reasoning is kept because it was acted on — the specification, the stories and the issue graph
> all carried it for a time — and because it is the argument to answer if a tree is ever proposed
> for this page again. Superseded by `spec.md` FR-006 and User Story 2.

**Ambiguity**: "work down through it from the top" does not say whether the whole hierarchy is
rendered at once, expandable in place, or navigated one level at a time.

**Chosen**: one level at a time. The page opens at the concepts nothing is broader than; following
one shows the concepts directly narrower than it, with the path from the top on the page.

**Why defensible**: rendering the whole hierarchy puts every concept in the vocabulary on one page.
G5 names tens of thousands of concepts as the scale this package must stay responsive at, and the
demonstration's DCMI vocabulary is small only because it is a demonstration — the first real
vocabulary the package meets (R9, the heat-flow vocabularies) is not. A whole-tree render would have
to be undone by R7 rather than extended by it. It also loses the property that makes a position
linkable: a tree expanded in place has no address, so a colleague cannot be sent the place you
reached. The maintainer asked for this kept relatively simple; one level at a time is the simpler of
the two to specify, to test and to reason about, and it is the one that does not need replacing.


**ADR:** none — withdrawn before the specification was signed off, so it constrains nothing.

### D3 — ~~Following a concept is not a link to a concept~~ *(withdrawn)*

> **Withdrawn 2026-08-20, with D2.** Nothing on the page is followable at all now, so the
> distinction this decision drew has nothing left to apply to. `spec.md` FR-011 states the plain
> rule that replaced it: nothing on the page links to an individual record.

**Ambiguity**: FR-014 forbids linking to an individual concept, and D2 requires following a concept
to see what is under it. These read as contradictory.

**Chosen**: what is followed is this same vocabulary page showing a different part of the same
vocabulary. A concept's own page — what the concept holds, its definition, its notes, its relations
— is #142's and does not exist.

**Why defensible**: the rule the maintainer set is that a link lands in the change that gives it
somewhere to lead, and #140 established it by shipping its entries unlinked. Following a concept
here leads somewhere that exists: this page, scoped. Nothing on the page leads to an address nothing
serves, which is the property the rule protects. The distinction is stated in `spec.md` FR-007 and
in the Edge Cases so that it cannot be read as an oversight.


**ADR:** none — withdrawn with D2.

## What the page says about the vocabulary

From 014.

### Clarification, session 2026-08-20 (intake)

- **Q: The issue says the page shows "who publishes it". Nothing in the data model records a publisher — does this feature start recording one?** → A: Not in this feature, which showed provenance only. The import now keeps the publisher a vocabulary's file states, with its other publication details (#205), and the page shows them. Integrated into FR-021 and Assumptions.

### Clarifications, session 2026-10-22 (layout settled on the running page)

- **Q: Where does what the page says about the vocabulary go?** → A: In a side panel beside the list of concepts, at the end of the page, behaving exactly as django-mvp's filter panel does on a list page. The title and lead text stay the vocabulary's name and description. Integrated into FR-002, FR-015 and FR-020.

- **Q: What does the panel say?** → A: The identifier, the default language, how many concepts there are, the top concepts where the vocabulary has a hierarchy, and every collection with its member count and whether it is ordered. Integrated into FR-015 and FR-020.

- **Q: The importer reads publication details (publisher, licence, version) from a SKOS file. Are they shown?** → A: Yes, in the side panel, once the import keeps them (#205). Integrated into FR-021.

## The identifier as a link

From 014.

### Clarification, session 2026-08-20 (intake)

- **Q: The vocabulary's identifier — plain text, as it is on the list of vocabularies, or a link?** → A: A link, for every vocabulary. The point of SKOS is that a vocabulary is a linked thing, and presenting a record without rendering its link makes little sense. A vocabulary published elsewhere links to its publisher; a vocabulary created here links to this page, its identifier having been composed from this site's address when it was created. This reverses the decision taken one feature ago that an identifier is never a link, and the maintainer expects to revisit it once he has seen it working. Integrated into FR-004, and applied to the list of vocabularies in FR-013.

### D8 — The list page's identifier becomes a link in this change

**Ambiguity**: the maintainer's instruction that a linked-data record should render its link was
given about a vocabulary's own page. Whether it also revises the list page's plain-text identifier —
a decision taken deliberately one feature ago (#140 D6, "the identifier is never a link — it is not
always a resolvable address") — was asked twice and answered about the published/unpublished axis
instead.

**Chosen**: yes. FR-013 makes the list page's identifier a link, alongside the entry link this
feature was always going to add there.

**Why defensible**: leaving the two pages disagreeing about whether an identifier is a link would
ship an inconsistency the next reader has to discover and explain. The maintainer's stated reason —
"it doesn't make much sense to me to present a vocabulary or a record without rendering the link" —
is about what a record is, not about which page it appears on, and it is stated broadly enough
("a vocabulary or a record") to cover both. The decision is provisional on both pages by the
maintainer's own framing ("make it a link and we will see how it goes"), so revisiting it later
revisits it in one place rather than two. What is *not* changed is which vocabularies show an
identifier at all on the list page: that stays as #140 settled it, the publisher's identifier for an
imported vocabulary and none for one held here.


**ADR:** none — provisional by the maintainer's own framing ("make it a link and we will see how it goes"), so it is not yet a rule future work must abide by.

## Links to concepts and collections

From 014.

### Clarification, session 2026-08-20 (intake)

- **Q: Do the concepts and collections shown here link to their own pages?** → A: Yes, now that #142 serves those addresses. Integrated into FR-011.

## What a row shows

From 014.

### Clarification, session 2026-08-20 (coverage scan)

- **Q: What does an entry in the list of concepts tell a reader?** → A: Its label, its broader concept, its definition cut short, its identifier and the collections that hold it, as settled with the maintainer on the running page (session 2026-10-22). Integrated into FR-012.

### D5 — A row shows a label and nothing else

**Ambiguity**: how much of a concept a row in the list or in search results carries.

**Chosen**: the label. No definition, no notes, no identifier, and — since the hierarchy came out
with D2 — no indication of what a concept is broader or narrower than.

**Why defensible**: a definition per row turns a list a visitor scans into prose they must read, and
a definition is what #142's page is for — putting it here would build the part of #142 that is
cheapest to build and leave the part that matters. An earlier revision also showed whether a concept
had anything under it, which the one-level-at-a-time navigation needed; with a flat list it is a
claim about a relation the page otherwise says nothing about, and the maintainer's instruction is
that relations belong on a concept's own page.


**ADR:** none — what one row of one list carries. The next page to show a concept is free to decide otherwise.

## Naming a concept

From 014.

### Clarification, session 2026-08-20 (coverage scan)

- **Q: A concept has labels in several languages. Which one does a visitor see?** → A: The one in the language they are reading the site in, where the concept has one, falling back to its `pref_label`, its name in the vocabulary's own default language. Falling back rather than showing nothing matters because a vocabulary imported from a publisher carries whatever languages that publisher wrote in, which need not include the visitor's. Integrated into FR-010.

### D4 — A concept is named in the reading language, falling back to the vocabulary's own

**Ambiguity**: a concept carries `Concept.label` — its preferred label in the vocabulary's effective
default language — plus a `ConceptLabel` row per other language. Nothing said which a visitor sees.

**Chosen**: the preferred label in the language the site is being read in, where the concept carries
one; otherwise the vocabulary's own default language, which is `Concept.label`.

**Why defensible**: constitution Article XII requires the interface to work in the reader's
language, and a vocabulary imported from a publisher carries whatever languages that publisher
wrote in, which need not include the reader's. Showing nothing rather than falling back would leave
unnamed rows on the page for exactly the imported vocabularies G8 exists to support. Falling back to
the vocabulary's default rather than to any available language keeps the fallback predictable: the
default language is the one the vocabulary's identity is anchored in, so it is the one a curator
guaranteed exists.


**ADR:** docs/adr/0016-a-concept-is-named-in-the-reading-language.md

### D11 — The queryset's label annotation is named `resolved_label`

**Ambiguity**: the annotation carrying a concept's name in the reading language was called
`display_label` in the first draft of the plan.

**Chosen**: `resolved_label`.

**Why defensible**: `Concept.display_label()` is an existing public method on the same model, called
from the forms, the fields and the package's own concept-search endpoint. Django sets an annotation
as a plain instance attribute, so a concept fetched through this view's queryset would carry a
string where every other code path finds a bound method, and calling it would raise. The page
template would still render, so nothing here would fail — the next feature to hold one of these
instances is where it would surface.


**ADR:** none — the name of one annotation, chosen to avoid a collision inside one queryset.

## Order

From 014.

### Clarification, session 2026-08-20 (coverage scan)

- **Q: In what order do the concepts appear?** → A: Alphabetically by `pref_label`, the name in the vocabulary's default language, case-insensitively, and the same on every request. It is the only order a reader can predict, it is the same whichever language is being read, and it is the order the list of vocabularies already uses. Integrated into FR-007.

### D16 — Choosing a sort loses the stable tiebreak, and that gap goes upstream

**Context**: the vocabulary list and the vocabulary's own page both had a fixed order and no way
for a reader to change it. Sorting was reported as broken; it was in fact never built. Both views
carry a stable default (`[Lower("name"), "pk"]` and `[Lower("resolved_label"), "pk"]`), and the
`pk` on the end is what D2 and D11 both argue for: without a total order, two rows that tie can
land on either of two pages, or on neither, once pagination is in play.

django-mvp's `OrderMixin` applies a chosen ordering as `queryset.order_by(choice[2])` — one
argument. Django rejects a sequence there (`FieldError: Invalid order_by arguments`, checked on
5.2 with both a tuple of strings and a list of expressions). So a declared ordering can be one
column and no more, and a chosen sort cannot carry the tiebreak the default has.

**Rejected**: re-applying the tiebreak in this package's own `get_queryset()`. It would land
after the search mixin's `.distinct()`, which is the operand order D2 exists to avoid — and on
PostgreSQL a `SELECT DISTINCT` whose `ORDER BY` names an expression outside the select list is
an error, not a slow query. Also rejected: overriding the mixin's private `_apply_ordering`, and
encoding a composite sort key in one annotated column. The first forks upstream's internals in a
consumer, the second is clever where the problem is upstream's to solve.

**Chosen**: declare two orderings per view, each a single expression, and raise the limitation
upstream as django-mvp#290 with the two-line fix (unpack a sequence when one is given). The
package ships the sort control readers asked for; the tiebreak returns when upstream takes the
change, at which point each entry grows a `"pk"` and nothing else here changes.

**Why defensible**: the exposure is two rows tying on the sort column *and* the tie straddling a
page boundary *and* the reader paging through it — narrow, and it costs a reordering, not a wrong
answer. Carrying a local re-implementation of an upstream mixin to close it would be permanent,
would outlive the upstream fix, and is the kind of thing this package removed a template override
to avoid.

**ADR:** none — an application of the standing rule that an upstream gap is raised upstream and
worked around locally only when the cost of waiting is higher than the cost of the workaround.

## Searching

From 014.

### Clarification, session 2026-08-20 (intake)

- **Q: What does searching a vocabulary's concepts match on?** → A: Every name a term goes by — its preferred label, its alternative labels, and its hidden labels, the last of which exist in SKOS precisely to be matched on without ever being shown. Definitions are not matched: prose matching returns results whose connection to the search a visitor cannot see. Integrated into FR-008 and FR-009.

### Clarification, session 2026-08-20 (coverage scan)

- **Q: A concept's notation was agreed as a search target at intake. Can it be matched?** → A: No. A notation is kept in a concept's document like any other statement, but a record's `search_text` copy holds the three kinds of label only, and the search matches that copy. Matching notations is a change to what the copy holds, not to how the vocabulary is browsed. Integrated into FR-009 and Assumptions.

### D1 — A notation cannot be searched, because nothing stores one

**Ambiguity**: the maintainer agreed at intake that the search should match "any label a term goes
by, including the ones kept hidden for the purpose, and on its notation".

**Chosen**: the search matches the three kinds of label and nothing else. The notation is recorded
in `spec.md` as a gap, in FR-010 and in Assumptions, and raised when the spec was approved.

**Why defensible**: `CONTEXT.md` defines a notation as "a `skos:notation` — a typed, language-
*independent* code for a concept", but no field on `Concept` holds one, no `ConceptNote` kind covers
one, and no import path populates one. The search can only match what the data model records.
Adding a notation field is a change to what the package *stores* — a migration, an import mapping,
an export mapping, and a round-trip fidelity obligation under constitution Article XI — and none of
that belongs inside a feature about browsing. Silently dropping it from the agreed scope would have
been the alternative, and a gap the maintainer agreed to is exactly the kind that must be stated
rather than absorbed.


**ADR:** none — a gap in what the data model records, not a standing rule. It is stated in the specification and will be settled by the change that adds a notation field.

### D6 — A search covers the whole vocabulary, never the page being viewed

**Ambiguity**: whether a search run from the second page of a long list is scoped to that page.

**Chosen**: the whole vocabulary, always.

**Why defensible**: a search confined to the page being viewed is silently wrong exactly when the
list is long enough to need one, and its failure is a well-formed empty result indistinguishable
from a term the vocabulary does not hold. #140 settled the identical question for the list of
vocabularies the same way.


**ADR:** none — the same rule FS-010 already settled for the list of vocabularies, applied one level down. It inherits rather than establishes.

### D17 — The search box is filled from the stripped term, not the raw one

**Context**: django-mvp's search component fills the box from `search_query`, which its mixin
sets to the raw `?q=` value. Its queryset, and this package's own empty states, both use the
stripped value. A whitespace-only query therefore filtered nothing while coming back in the box
as whitespace — the page read as searched when it was not, which is the same half-searched state
D4 was written to prevent, arriving by a different route.

**Rejected**: overriding django-mvp's search component to strip at render time. That is a
template override in a consumer, for one line.

**Chosen**: overwrite `search_query` in `get_context_data()` with the same stripped term the
queryset was filtered on, in both views.

**Why defensible**: `search_query` is documented context, not internals, and a view setting its
own context values is the ordinary extension point. Both views already compute the stripped term
for their empty states, so this makes one value serve the queryset, the empty states and the box
rather than letting the box disagree with the other two.

**ADR:** none — an application of D4's own reasoning (a search state that half-agrees with the
queryset is worse than no state) to a second context variable, not a new decision.

From 013.

### D15 — The SQLite case-folding limit is disclosed rather than worked around
**Ambiguous**: the requirement says search ignores letter case, and the spec's edge cases name a
search differing only by case in a non-Latin script. On SQLite that does not hold: `LIKE` folds
ASCII letters and no others, so `Ökologie` is found by `ÖKOLOGIE` and not by `ökologie`. SQLite is
the only database this repo tests. PostgreSQL, which the package supports and which its
consuming projects run, folds the whole of Unicode.

**Chosen**: state the difference — in the README where the search is described, in the requirement,
and in a test that pins both halves — and change no query. Recorded as
docs/adr/0014-database-collation-differences-are-disclosed-not-repaired.md, because every later
search surface in this package meets the same wall.

**Why defensible**: there is no repair above the database (`Lower()` compiles to the same ASCII-only
`LOWER()`), and the two below it — registering a case-folding function on the project's connections,
or maintaining a normalised column — each cost more than the difference. The reason this could not
be left as it was is the failure mode rather than the limit itself: the reader is shown the no-match
empty state, which looks exactly like a correct answer. The existing non-Latin test could not have
caught it either, since Japanese has no case and the assertion passes either way.

**ADR:** docs/adr/0014-database-collation-differences-are-disclosed-not-repaired.md

## Empty states

From 014.

### Clarification, session 2026-08-20 (coverage scan)

- **Q: What does a reader see when a vocabulary holds nothing, or a search matches nothing?** → A: Three distinct messages, never one. A vocabulary holding no concepts says so. A search matching nothing says so, repeats what was searched for, and offers the way back. A vocabulary holding no collections shows a dash where its collections would be named, as any missing value is shown. Integrated into FR-014 and FR-015.

### D7 — Three empty states, not one

**Ambiguity**: what is shown when a vocabulary holds no concepts, when a search matches nothing, and
when a vocabulary holds no collections.

**Chosen**: a vocabulary with no concepts says so; a search matching nothing says so, repeats the
term and offers the way back; a vocabulary with no collections shows no collections section at all.

**Why defensible**: #140 established that collapsing an empty database into an empty search result
tells someone whose search missed that the site is empty. The same fault applies one level down.
Collections differ from both because their absence is unremarkable — most vocabularies have none —
and an empty section headed "Collections" is noise on every page rather than information on one.


**ADR:** none — the wording and presence of empty states on one page, sealed inside this view.

## Paging

From 014.

### D10 — The list of concepts is paged

**Ambiguity**: #140 paginates the list of vocabularies. Nothing said whether the list of a
vocabulary's concepts is paged, or only its search results.

**Chosen**: the list is paged at a fixed size, search in force or not, with any search preserved
across pages (FR-016).

**Why defensible**: the unpaged case is the unbounded one. A vocabulary holds far more concepts than
a site holds vocabularies — the goal this package pursues names tens of thousands — so a page that
paginates only search results puts every concept in the vocabulary on the page a reader arrives at
first.


**ADR:** none — a page size on one view, following what the list of vocabularies already does.

## Tests

From 014.

### D12 — The new view's tests join `tests/test_ui/test_views.py`

**Ambiguity**: the first draft of the plan gave the new view its own test module.

**Chosen**: its tests are new classes inside the existing `tests/test_ui/test_views.py`.

**Why defensible**: both views live in one `controlled_vocabularies/ui/views.py`, and the recorded
standard puts one test module per source module, splitting per unit with classes rather than extra
files. A second module for the same source file is the case that standard names as non-conforming.


**ADR:** none — an application of the recorded testing standard, not a new decision.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### What a row shows

- **A row shows the broader concept, the definition, the identifier and the collections as well as the label** (D5, "the label. No definition, no notes, no identifier"). The maintainer settled the row on the running page (the coverage-scan answer on what an entry tells a reader, and the 2026-10-22 session). `concept_list_item.html` draws the broader concept above the label, the definition through `truncatewords:30`, the identifier through the `identifier` component and each collection as a badge; `VocabularyDetailView.describe_rows()` (`controlled_vocabularies/ui/views.py`) reads them once for the page.
- **Every concept and collection links to its own page** (D3, "nothing on the page links to an individual record"). The label links to `concept-detail` and each collection to `collection-detail`, now that a record's page exists (FS-012).

### Naming and ordering a concept

- **A concept's name is read from its document, and there is no annotation** (D4, "`Concept.label` … plus a `ConceptLabel` row per other language"; D11, the `resolved_label` annotation; D16, `[Lower("resolved_label"), "pk"]`). There is no `Concept` or `ConceptLabel`. A row's name is `Record.display_label()` (`controlled_vocabularies/models.py`): the `skos:prefLabel` entry in the active language, else the copied `pref_label`, the name in the vocabulary's default language. The page sorts on `pref_label` (`ordering = [Lower("pref_label"), "pk"]`), so the collision D11 avoided cannot arise. ADR 0016, superseded by ADR 0024, is restated there.
- **A chosen sort keeps its tiebreak** (D16, "a declared ordering can be one column and no more"). django-mvp's `SortFilter` takes a sequence (django-mvp#290, closed). `ConceptFilter.o` (`controlled_vocabularies/ui/filters.py`) offers `label_asc` and `label_desc`, each ending in `pk`.

### Searching

- **The search is a django-filter filter, bounded at ten words** (R3 and the 014 text throughout: django-mvp's `search_fields` on the view). `VocabularyDetailView` sets `filterset_class = ConceptFilter`, whose `q` is django-mvp's `SearchFilter` over `pref_label` and `search_text`. It searches the first ten words, `SearchFilter`'s default `max_words`; the list of vocabularies searches a hundred (FS-010).
- **The search box submits** (R3, "the search works through the address and not through the box"). django-mvp#282 is closed. `conceptscheme_detail.html` puts the search box and the sort in one `filterForm` in its `page.toolbar` block, beside the side panel's **About** button (`TestVocabularyDetailChosenConceptOrder::test_the_search_box_and_the_sort_control_both_submit_to_a_form_that_exists`).
- **A search that matches nothing does not repeat the term outside the search box** (014's FR-014 and User Story 3, "repeats what was searched for"; R3). django-mvp 0.52 stopped repeating the term in its no-match state, and unlike `conceptscheme_list.html` (#286), `conceptscheme_detail.html` adds no line of its own: the term comes back only as the search box's value, which is what `TestVocabularyDetailConceptSearchEmptyState::test_a_search_matching_nothing_returns_200_and_echoes_the_term` finds. `docs/reference/a-vocabularys-own-page.md` still says the term is repeated.
- **The stripped term is written back into the request** (D17, "overwrite `search_query` in `get_context_data()`"). `StrippedSearchMixin.setup()` replaces the `?q=` value before the filterset or the box reads it.
- **A notation is kept, and still not searched** (R9 and D1, "no field on `Concept` holds a notation … and no import path populates one"). An import keeps `skos:notation` in the record's document like any other statement (CONTEXT.md, **Notation**). `Record.save()` fills `search_text` from `skos:prefLabel`, `skos:altLabel` and `skos:hiddenLabel` only, so a notation is still not matched, as the coverage-scan answer says.

### The side panel and collections

- **A vocabulary with no collections shows a dash** (D7, "a vocabulary with no collections shows no collections section at all"). The 2026-10-22 session put the collections in the side panel, where `conceptscheme_detail.html` shows a dash for none, as for any missing value.
- **Only a web address is linked as an identifier** (D8 and the intake answer, "a link, for every vocabulary"). The `identifier` component links the identifier only when it starts `http://` or `https://`, and shows any other as text (`TestVocabularyDetailDescriptionAndIdentifier::test_an_identifier_that_is_not_a_web_address_is_shown_but_not_linked`). A vocabulary created on this site has an `http` or `https` identifier composed from the base address (FS-002), so it is always linked.
- **The rows are drawn by the page's own loop** (R4, `render_list_item` and the list component). `conceptscheme_detail.html` draws a daisyUI list in its `page.results` block, including `list_item_template` once per concept `with object=object only`, so a row still sees only its object, as R4 required.

### What the import reads

- **One importer reads every record** (R7, "`CollectionImporter.import_collections` … (`exchange/skos.py:1588`)" and "the concept label path … (`exchange/skos.py:923`)"). `SkosImporter` (`controlled_vocabularies/exchange/skos.py`) types a subject from `RECORD_CLASSES` (`skos:Concept`, `skos:Collection`, `skos:OrderedCollection`) and keeps every predicate in its document, labels included (FS-005).

### Paging

- **A page holds 24 concepts** (D10, "a fixed size"). The size is django-mvp's default `paginate_by`, and the pager keeps the search through `{% querystring %}`, as R5 found.
