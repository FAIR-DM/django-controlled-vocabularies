# FS-012 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/015-read-single-record/decisions.md (all of it: the opening, D1 to D8, "Gaps recorded, not solved" and D-015-01 to D-015-06; D7 is also FS-013's, D1 bears on FS-002's addresses and D2 on its short form, and D-015-06, on the demonstration project, is also FS-014's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/015-read-single-record/spec.md (its Clarifications, all three sessions, every question and answer; the coverage-scan answer on RDF is also FS-013's)

Each section below keeps its own numbers. Every section comes from 015, the old specification of a record's own page (now FS-012). A D-number (D1 to D8, D-015-01 to D-015-06), and an FR-, SC- or US-number, belongs to 015; its User Story 4, the links from a vocabulary's page, is now held by FS-011. A T-number names a task in 015's task list, and "plan.md §8" a section of its plan; "T004" in D-015-04's account of `conceptscheme_list_item.html`, and "D5/D7" and "T019" in D-015-05's account of an older test, name a task and a decision of 014 (the vocabulary's own page, now FS-011). "R4", "R6" and "R7" name items of `docs/ROADMAP.md` as it stood then: publication and deprecation, browsing, and scale. An "Article" is an article of `CONSTITUTION.md`. Issue numbers are this repository's: #140, #141 and #142 are the issues for the list of vocabularies, a vocabulary's page and a record's page (FS-010, FS-011, FS-012). The text was written while relations and collection members were held in relational tables (`ConceptRelation`, `CollectionMember`); what the code does now is in "Where the code differs" at the end.

## How these decisions were taken

From 015.

Rationale too long to sit inline in `spec.md`, and the reasoning behind ambiguities resolved without
the maintainer. Every decision here is reflected in a requirement; this file explains why, and what
was rejected.

### Clarifications, session 2026-08-24 (intake)

Seven decisions were taken with the maintainer at intake, each deciding what the feature is rather
than how it is built.

### Clarifications, session 2026-08-24 (drafting)

Ambiguities the intake decisions left open, resolved while drafting against the shipped models,
`CONTEXT.md` and the constitution.

### Clarifications, session 2026-08-24 (coverage scan)

Four further ambiguities surfaced by the structured coverage scan run over the drafted
specification. The scan found the domain model, the user journeys, the empty and not-found states,
the scale assumptions and the glossary already covered; these four were not.

## Where a record's page is served

From 015.

### Clarifications, session 2026-08-24 (intake)

- **Q: The issue says all three kinds are addressed the same way, so one path serves them all. The shipped models compose a concept's address as `{vocabulary}/{slug}` and a collection's as `{vocabulary}/collection/{slug}`. Which is it?** → A: The addresses stay exactly as the records already compose them. The maintainer's requirement is that a published record's identifier must equal the address it is served at, so an external consumer's stored identifier leads a reader back to the record here — and both shapes satisfy that. The extra segment is what keeps a collection's address visibly apart from a concept's. Evidence that a type discriminator is normal and permitted: SKOS constrains nothing about URI shape, AGROVOC distinguishes `…/agrovoc/c_1234` from `…/agrovoc/skosCollection_cb7b7c4a`, and GEMET distinguishes `…/gemet/concept/95` from `…/gemet/group/96`. Integrated into FR-001 and FR-002.
- **Q: Does this feature serve collections as well as concepts?** → A: Yes. The vocabulary page lists a vocabulary's collections unlinked on the explicit grounds that this feature gives them somewhere to lead, so serving only concepts would leave the dead address precisely where the previous feature promised it would be filled. There are two pages rather than the issue's three: an ordered collection is a collection of type `skos:OrderedCollection`, whose members are listed in a sequence, so it is the same page with its members in the publisher's sequence. Integrated into User Story 2, FR-002 and FR-013.

### Clarifications, session 2026-08-24 (drafting)

- **Q: What happens at an address naming no record?** → A: The page is reported as not found, the same as an address naming no vocabulary. An address whose vocabulary segment names no vocabulary is equally not found, rather than reported differently. Integrated into FR-001 and FR-002.

### D1 — A collection keeps its own address segment

**Decided:** the addresses served are exactly the ones the records already compose — a concept at the
vocabulary's address followed by its slug, a collection at the vocabulary's address followed by a
distinguishing segment and its slug.

The issue asked for one path serving every kind, on the reading that a published record's identifier
must equal the address it is read at so an external consumer's stored identifier leads back here.
That requirement is satisfied by either shape, and it is the requirement that matters.

The segment is not decoration. A concept's slug is unique among concepts and a collection's among
collections, so the same slug can legitimately exist as both inside one vocabulary. The segment is
what keeps the two address spaces disjoint. Flattening them would mean one slug space shared across
two tables, which no single database constraint can express, so uniqueness would become an
application-level check — the kind that loses a race or is bypassed by a bulk write. Minting two
records with one identity is the failure a linked-data system cannot recover from.

Three pieces of evidence were put to the maintainer and settled it:

- SKOS constrains nothing about URI shape. The Reference declines to require any particular
  dereferencing behaviour for concept, scheme or collection URIs and defers to the Cool URIs and
  Best Practice Recipes notes. The only hard rule is that one URI identifies one resource.
- AGROVOC distinguishes its concepts (`…/agrovoc/c_1234`) from its collections
  (`…/agrovoc/skosCollection_cb7b7c4a`) by a discriminator in the local name.
- GEMET distinguishes its concepts (`…/gemet/concept/95`) from its groups (`…/gemet/group/96`) by a
  path segment, which is the pattern the issue supposed nobody used.

**Rejected:** a shared slug namespace across concepts and collections. It is a change to what the
package stores and to how imports assign slugs, and it belongs with identity rather than with a
read-only browsing feature.

**ADR:** docs/adr/0017-a-collection-keeps-its-own-address-segment.md

## What the page shows

From 015.

### Clarifications, session 2026-08-24 (intake)

- **Q: What shape is the page?** → A: A definition list of everything recorded about the record, each row keyed by the predicate's CURIE — `skos:prefLabel`, `skos:broader` — with the value beside it. Any value that is itself a record shows as a CURIE too, carrying that record's full canonical identifier on hover and linking to it. Integrated into User Stories 1 and 3, and FR-003, FR-006 and FR-007.
- **Q: "Everything" includes hidden labels, which the previous feature established exist to be matched on and never shown. Do they appear?** → A: No. Every predicate except hidden labels, which stay out of sight — a hidden label is where a vocabulary keeps misspellings, superseded wording and terms deliberately retired, and a raw complete view would put all of them in front of any reader. Integrated into FR-004.

### Clarifications, session 2026-08-24 (drafting)

- **Q: A concept's page shows a definition. Which of the seven kinds of note does it show?** → A: All of them the record carries. The maintainer asked for everything recorded except hidden labels, and each kind of note has its own SKOS property to key its row on, so nothing has to be grouped or interpreted. Integrated into FR-003.
- **Q: What does a reader see for a predicate the record carries no value for in any available language?** → A: No row at all. A list of rows reading "none" for every property a publisher has not filled in tells a reader nothing and buries what was filled in. A record carrying nothing beyond its label shows its label, its type, its identifier and its vocabulary. Integrated into FR-018.

### Clarifications, session 2026-08-24 (coverage scan)

- **Q: A concept's status — draft, published, deprecated — "Everything recorded" would include it.** → A: The package keeps no status of its own. A concept its publisher marked `owl:deprecated` carries that statement in its document, and the page shows it as a row like any other statement. A lifecycle of the package's own belongs to the publication feature, R4. Integrated into Assumptions.

### D3 — Hidden labels stay hidden, against "everything"

**Decided:** every predicate except `skos:hiddenLabel`.

The maintainer asked for a raw view of everything recorded. Hidden labels exist in SKOS specifically
to be matched on and never displayed, which is the reading he took himself when specifying the
vocabulary page's search one feature ago. A hidden label is where a vocabulary keeps misspellings,
superseded wording, and terms deliberately retired — sometimes for being offensive. A complete raw
view would put every one of them in front of any reader who opens the page. Raised explicitly at
intake and confirmed.

**ADR:** none — this restates `skos:hiddenLabel`'s own published semantics and is already carried
as a requirement rather than a package decision; it chooses no architecture of its own.

### Gaps recorded, not solved

- **Cross-vocabulary mappings are not stored.** The import path reads a concept's exact, close,
  broad, narrow and related matches, reports them, and sets them aside, because the store they were
  meant to land in was deferred past the import feature. The page cannot show them however it is
  specified. Raised with the maintainer when the spec was approved.
- **A concept has no status.** The draft, published and deprecated lifecycle is in the project's
  language but no field holds it, and it belongs to the publication and curation features.
- **A vocabulary has no short prefix.** See D2.

## One language

From 015.

### Clarifications, session 2026-08-24 (intake)

- **Q: The issue asks for a record "in the languages its names and descriptions were recorded in", which is a different rule from the one the vocabulary page ships with. Which applies?** → A: The same rule the vocabulary page uses — the language the site is being read in, falling back to the vocabulary's own default language. One language, not all of them. Integrated into FR-005.

### D6 — One language, not every language a value was recorded in

**Decided:** the reading language, falling back to the vocabulary's default, exactly as the
vocabulary page already does.

The issue asked for a record in the languages its names and descriptions were recorded in, which
would have made a record page behave differently from every page leading to it. Put to the maintainer
with the alternative — a record's page being where the whole record is, so showing every language
there is defensible — and he chose consistency. A language switcher, or an "in other languages"
section, remains available later without contradicting anything specified here.

**ADR:** none — this follows the rule the vocabulary page already set rather than establishing one
of its own; that rule is recorded at `docs/adr/0016-a-concept-is-named-in-the-reading-language.md`.

## Short forms and links

From 015.

### Clarifications, session 2026-08-24 (intake)

- **Q: A CURIE needs a prefix per vocabulary, and nothing records one. Where does it come from?** → A: Derived from the vocabulary's slug, which is already unique across every vocabulary on the site, so the short form is never ambiguous and nobody has to maintain one. The cost, accepted: an imported vocabulary is shown under our slug rather than the prefix its own community uses, with the full canonical identifier still on hover and behind the link. Storing a real prefix per vocabulary changes what the package records and belongs with identity, not with browsing. Integrated into FR-006 and Assumptions.

### Clarifications, session 2026-08-24 (drafting)

- **Q: A CURIE links to "it" — the record's page on this site, or the canonical identifier the hover shows?** → A: The record's page on this site. The hover carries the canonical identifier, which for an imported record belongs to its publisher, while the link carries the reader somewhere they can actually read. A value that names a record this site does not hold, such as a mapping to another vocabulary, is shown as its URI, and is a link to that address when it is a web address. Integrated into FR-007.

### Clarifications, session 2026-08-24 (coverage scan)

- **Q: The full identifier is disclosed on hover. A keyboard user, a touch user and a screen reader have no hover. Is it unreachable for them?** → A: No, and the specification must not say hover as though it were the only way. Hovering is how a pointer reveals it; the requirement is that every reader can obtain the full identifier behind a short form without leaving the page, by whatever means their device offers. How that is done is a design question, but a page where a whole class of readers cannot expand a single short form does not meet the goal the short forms exist for. Integrated into FR-007 and SC-003.

### D2 — A short form's prefix comes from the vocabulary's slug

**Decided:** the prefix of a record's CURIE is the slug of the vocabulary holding it.

Nothing records a short prefix for a vocabulary. A vocabulary has a name, a slug, a description, a
default language and an identifier. Slugs are unique across every vocabulary on the site, so a prefix
derived from one is never ambiguous, needs no new field, and needs no curator to maintain it.

**The cost, accepted by the maintainer:** a vocabulary published elsewhere usually has a prefix its
own community already writes, and this site will show its own instead. Nothing is misidentified — the
full canonical identifier is disclosed behind every short form and the link leads to the record — but
the short form is not the one that community recognises. Recording a real prefix per vocabulary
changes what the package stores and belongs with identity.

**ADR:** docs/adr/0018-a-short-forms-prefix-comes-from-the-vocabularys-slug.md

### D-015-03 — The vocabulary row names the vocabulary, it does not abbreviate it

**Decided (2026-08-24, foundational phase):** the `skos:inScheme` row shows the vocabulary's
display name as its link text, with the vocabulary's own canonical identifier beside it and the
link leading to the vocabulary's page. It is not written as a short form.

FR-006 does not reach this row. A short form is a prefix naming the vocabulary that holds a record
and a local part naming the record within it, and a vocabulary is held by nothing and has no local
part of its own — the only short form available for it would be a bare prefix with an empty
reference, which is legal syntax and reads as a truncation. FR-011 requires the row and fixes its
property, not the form of its value, and FR-007's disclosure obligation is met either way: the
canonical identifier is on the page as text and the link leads somewhere a reader can read.

### D-015-01 — Two edge cases in the approved spec describe states the models refuse

**Decided (2026-08-24, design review):** the two cross-vocabulary edge cases in `spec.md` are struck
through and forward-tagged in place rather than deleted, and **no test is owed for either**.

`ConceptRelation._reject_cross_scheme` refuses a relation whose endpoints sit in different
vocabularies, enforced through `clean()` and re-applied in `save()`, and
`CollectionMember._reject_cross_scheme` does the same for membership — deliberately backstopped in
`save()` so a factory cannot bypass it. The fixtures the two edge cases need therefore cannot be
built. The spec's own Key Entities section already agrees: a relation links two concepts of one
vocabulary.

This is a fault in the approved specification rather than in the plan, which writes no task for
either. It changes nothing the feature delivers, so it is corrected in place rather than re-gated.
The short-form prefix still comes from the record's vocabulary, which is what those edge cases were
reaching for — it is simply always this record's own vocabulary.

## The records around it

From 015.

### Clarifications, session 2026-08-24 (intake)

- **Q: What does "where it sits among the records around it" cover?** → A: One step in every direction and no further: its broader concept, its narrower concepts, its related concepts, the collections it belongs to, and the vocabulary that holds it. No path back up to the top of the hierarchy — walking up one step at a time reaches it, and computing an ancestor chain on every page view is a cost R7 exists to deal with. Integrated into User Story 3, FR-010 and FR-011.

### Clarifications, session 2026-08-24 (drafting)

- **Q: Which collections a concept belongs to has no SKOS property to key it on. Where does it go?** → A: Its own section below the definition list, with a plain-language heading. Every row in the list is a statement the record makes about itself and has a real property behind it, including `skos:narrower`, which is shown from the broader links other concepts state. Membership is a statement other records make about this one, and inventing a CURIE for it would misrepresent the data. Integrated into FR-014.

### D8 — One step in each direction, and no path to the top

**Decided:** a concept shows its broader concept, its narrower concepts, its related concepts, the
collections gathering it and the vocabulary holding it. No ancestor chain.

Walking up one step at a time reaches the top of any hierarchy, and computing an ancestor chain on
every page view is a cost that grows with depth — which is the subject of R7, not of the first
read-only page. The tree navigation the maintainer removed from the vocabulary page is not
reintroduced by showing one step in each direction.

**ADR:** none — a scope boundary deferred to roadmap item R7 on cost grounds.

### D4 — Collection membership sits outside the definition list

**Decided:** the collections gathering a concept appear below the term-and-value pairs, under a
plain-language heading, not as a row.

Every row in the list is a statement the record makes about itself and has a real SKOS property
behind it — including `skos:narrower`, which is the inverse of the broader links stored and is a
genuine SKOS property. Membership is a statement other records make about this one: SKOS has
`skos:member` pointing from a collection to its concepts and no inverse of it. Keying the row on an
invented CURIE would misrepresent the data, and keying it on `skos:member` would reverse its meaning.

**Rejected:** omitting membership entirely. The maintainer asked for where a record sits among the
records around it, and the collections gathering it are part of that.

**ADR:** none — this is the presentation of one page, with no consequence beyond it.

## A collection's page

From 015.

### Clarifications, session 2026-08-24 (drafting)

- **Q: What distinguishes an ordered collection from an unordered one on the page?** → A: Its type row, which reads `skos:OrderedCollection` rather than `skos:Collection`, and the property its members appear under, which is `skos:memberList` rather than `skos:member`. Both are honest SKOS: an ordered collection genuinely is a distinct class with a distinct membership property. Integrated into FR-012 and FR-013.

## The term-and-value component

From 015.

### D5 — The term-and-value component is this package's own

**Decided:** build the reusable component here, and propose it upstream once its shape has proved
itself.

The user-interface package this project builds on ships a label-and-value component, but it renders a
heading and a paragraph rather than a definition list, so there is nothing upstream to consume. No
recorded rule forbids this package having components of its own, and the constitution already
reserves a test path for them.

**Rejected:** adding the component upstream first. It couples this feature to another package's
change and version bump for a component whose shape has not yet been proved in use. Promotion later
is cheap and better informed.

**ADR:** docs/adr/0019-the-term-and-value-component-is-this-packages-own.md

## Values an outside publisher supplied

From 015.

### Clarifications, session 2026-08-24 (coverage scan)

- **Q: A record's identifier can be a string an external publisher supplied, and the page puts it in a link and in whatever carries the full form.** → A: Values reach the reader as text through the template layer with nothing marked safe, and a publisher-supplied identifier reaches an attribute only as a link's destination — the same treatment the vocabulary page already gives an identifier it did not author. An import separately refuses an identifier that begins `javascript:`, `data:` or `vbscript:`. Integrated into FR-021.

## RDF at a record's address

From 015. Also in FS-013, which serves it.

### Clarifications, session 2026-08-24 (coverage scan)

- **Q: This is a linked-data package, and the address being served is the record's own identifier. Does asking that address for RDF return RDF?** → A: Not in this feature. Serving a machine-readable representation at the same address is a real and expected thing for a published vocabulary, and it is a different feature from a page a person reads: it has its own formats, its own round-trip fidelity rules, and it belongs with export rather than with browsing. Declared out of scope in the scope note and raised with the maintainer, when the spec was approved, as the obvious thing R6 leaves behind.

### D7 — A machine-readable representation is not served here

**Decided:** out of scope, and raised with the maintainer when the spec was approved.

The address being served is the record's own identifier, and a published vocabulary is conventionally
expected to return RDF when that address is asked for it. That is a real gap and the obvious thing
R6 leaves behind, but it is a different feature: its own formats, its own round-trip fidelity rules
under the constitution's article on them, and its natural home is export rather than browsing.

**ADR:** none — a scope boundary, recorded on the roadmap rather than as an architectural decision.

## Reading the page's records in few queries

From 015.

### D-015-02 — The relation helpers are not prefetchable, so each read carries its own select_related

**Decided (2026-08-24, design review):** the plan's single `prefetch_related` covering the relation
paths is dropped. `broader()`, `narrower()`, `related()` and `collections()` build fresh querysets
rather than iterating a cached related set, so a prefetch of those paths is never read. Each
record-valued read chains `.select_related("scheme")` on the queryset the helper returns; the label
and note helpers keep the prefetch, because they do read `.all()`.

`collections()` and `Collection.members()` return lists. For those the prefix comes from the record's
own already-loaded scheme, which is sound precisely because D-015-01's constraints make every
relation and every membership intra-vocabulary.

## The links from a vocabulary's page

From 015. The links themselves are FS-011's (its US-2, US-4 and US-6).

### D-015-04 — The concept row's "carries no link" assertion is superseded

**Decided (2026-08-24, US-4):** `test_a_concepts_row_carries_only_its_label` (test_views.py) was
written under 014 (the vocabulary's own page, now FS-011), when a concept had no page to lead to — its "no anchor
at all" assertion (`soup.find("a") is None`) was a correct claim about that state, not a claim this
feature happens to break. This feature's whole point, named by spec.md User Story 4 and plan.md §8
("The links the previous slices deferred"), is to make that assertion false: the row becomes the
link it was "always meant to be" once the concept's own page exists. `tasks.md` T019 lists
`tests/test_ui/test_views.py` among the files it touches, which is this feature naming the same file
as in-scope for the change.

The test was updated in place (renamed to
`test_a_concepts_row_carries_only_its_label_and_a_link_to_its_own_page`) rather than left red or
deleted: it keeps every other "carries only its label" assertion — no definition, no note, no
identifier, no relation-text, none of which US-4 touches — and its final assertion now checks the
row's one anchor resolves to the concept's own page. This mirrors the precedent already in this
codebase: `conceptscheme_list_item.html`'s own T004 superseded issue #140's "no entry may link to a
vocabulary" the same way, and `TestRowPartialLinksToTheVocabulary`'s docstring says so explicitly
rather than quietly deleting the old test.

**Rejected:** leaving the test in place and calling the task blocked. The test-first rule's prohibition
against touching a test authored outside this story exists to protect a failing pre-existing test as
evidence about intent someone else asserted. Here the design documents this story was built
from are that intent, dated after the test it supersedes, and explicit about superseding it by name
(User Story 4's own description: "The entries that have been plain text since the vocabulary page
shipped become the links they were always meant to be"). Blocking would report a story as unable to
proceed past the one requirement `tasks.md` names it should satisfy.

T020 supersedes a second such assertion, `test_nothing_links_to_a_collection`; that decision is
recorded separately at D-015-05 in T020's own commit, for the same reason and under the same
`tasks.md` file-scope naming.

### D-015-05 — The "nothing links to a collection" assertion is superseded

**Decided (2026-08-24, US-4):** `test_nothing_links_to_a_collection`
(`TestVocabularyDetailCollections`, test_views.py) predates this feature — its own class
docstring cites `tasks.md T019, decisions.md D5/D7`, both from 014 (now FS-011),
where a collection had no page to lead to. `conceptscheme_detail.html`'s own comment at the
collections block said the same thing in production code: "Nothing here links to a collection:
its address is issue #142." Both were correct claims about that state, superseded by this
feature the same way D-015-04 describes for T019's concept row, and for the same reason: `tasks.md`
T020 names `tests/test_ui/test_views.py` among the files it touches.

Replaced with `test_each_collection_links_to_and_reaches_its_own_page`, asserting the opposite
of the old claim — the entry's href reverses to the collection's own page and following it
returns 200 with the right object — and updated the class docstring to say why a class that once
proved an absence now proves a link. The production-code comment naming issue #142 as the
address's owner came out of `conceptscheme_detail.html` in the same commit, replaced by a comment
naming the actual mechanism (`vocabulary.slug`/`collection.slug`, no render_list_item isolation
to work around here since this loop renders inline in the page template, unlike T019's row
partial).

**Rejected:** the same alternative D-015-04 rejected, for the same reason — blocking T020 would
report the story as unable to satisfy the one requirement `tasks.md` names it should.

## The demonstration project

From 015. Also FS-014's, which holds the demonstration project.

### D-015-06 — The demo gains `LocaleMiddleware` so the seeded German note is reachable at all

**Decided (2026-08-24, US-6):** T024 asks the seed to carry "a value falling back across
languages" and the walk to exercise it. The demo had no way to read a page in anything but
`LANGUAGE_CODE` ("en"): `USE_I18N = True` was set, but no middleware ever consulted a request's
own language preference, so `get_language()` returned "en" for every request regardless of what
it asked for. A German-only note on "fieldwork" would have been real, correctly stored data that
no live request could ever reach — provably present in the database, unprovably present on any
page a person or `demo/smoke.py` could actually request.

Added `django.middleware.locale.LocaleMiddleware` to `demo/settings.py`, between
`SessionMiddleware` and `CommonMiddleware` (Django's own required position). No `LANGUAGES`
setting was added alongside it: Django's own default list already carries "de", and the demo
declares none of its own for the same reason `docs/adr/...` gives for not freezing a maintainer's
choice into a downstream project's migration (`_configured_language_codes()`, `models.py`) — the
demo is meant to read as an ordinary consuming project, not one carrying settings this package
would never ask a real project to add. `demo/smoke.py`'s own `get()` gained an optional `headers`
argument so the walk could request `Accept-Language: de` — the same header a real browser sends,
not a URL parameter or query string this package's own routes carry no concept of.

**Rejected:** seeding the German note without any way to read it live, and treating T006's own
`translation.override("de")` pytest coverage as sufficient proof of FR-005. That leaves the
seed content permanently unreachable by the one thing this task exists to run for real — "a real
run, not a reading" — and by `demo/smoke.py` itself, which is what runs unattended on every
proposed change (SC-008). Also rejected: giving the vocabulary itself a non-English
`default_language`, which would have needed no middleware change at all. `research_methods.ttl`'s
own preferred labels are all `@en`; a concept's identity anchor must carry a preferred label in
its target vocabulary's *effective default* language (`import_concepts`'s own requirement), so
every concept in the file would have been set aside rather than imported, and the demo would have
seeded nothing.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Where a record's page is served

- **One slug space per vocabulary, in one table** (D1, "A concept's slug is unique among concepts and a collection's among collections, so the same slug can legitimately exist as both inside one vocabulary … one slug space shared across two tables"). Concepts and collections are both rows of `Record` (ADR 0024), and `unique_record_slug_per_scheme` (`controlled_vocabularies/models.py`) makes a slug unique among all the records of a vocabulary, whatever their type. The collection's address keeps its own segment all the same (`collection-detail` in `controlled_vocabularies/ui/urls.py`; ADR 0017, restated by ADR 0024), and a concept's slug at a collection's address, or the reverse, is not found because each view's `get_queryset()` limits the record to its kind (FS-002 US-8).

### What the page shows

- **A stored `rdf:type` is not shown; the type row comes from the record's column** (the intake answer on the page's shape, "everything recorded about the record"). `PropertyRows.build()` (`controlled_vocabularies/ui/rows.py`) writes the `rdf:type` row from `Record.type` and leaves the stored statement out (`HIDDEN_CURIES`), so a document whose stated type differs from the column shows the column's.
- **Cross-vocabulary mappings are stored and shown** ("Gaps recorded, not solved", first item, "The import path reads a concept's exact, close, broad, narrow and related matches, reports them, and sets them aside"). Since ADR 0024 an import keeps every statement in the record's document (FS-005), and the page shows a mapping as a row like any other, as its URI or as a link to a record held here (`tests/test_ui/test_views.py::TestConceptDetailOfAnImportedConcept`).
- **A concept still has no status of its own, and a vocabulary no prefix** (the other two gaps). A publisher's `owl:deprecated` is shown as a row of its own, after the known predicates, like any predicate outside `PREDICATE_ORDER`.

### One language

- **After the default language come the values that carry no language** (the intake answer and D6, "falling back to the vocabulary's own default language"). `entries_in_reading_language()` (`controlled_vocabularies/_language.py`), which `PropertyRows.in_reading_language()` calls, tries the reading language, then the default language, then the entries with no `@language`. Only the predicates of `TRANSLATED_PREDICATES` are narrowed this way; any other, such as a notation, shows every value.

### Short forms and links

- **A link to a record of another vocabulary held here is a short form with that vocabulary's slug** (D-015-01, "the two cross-vocabulary edge cases in `spec.md` are struck through … no test is owed for either"). `ConceptRelation._reject_cross_scheme` and `CollectionMember._reject_cross_scheme` went with the relational tables (ADR 0024): a document may link to any URI, and `PropertyRows.__init__` loads every linked record by URI whatever its vocabulary, so `PropertyRows.link()` writes it as `<its-vocabulary-slug>:<its-slug>` and links to its page. The two struck edge cases describe what the code does now (FS-012 US-4 scenarios 3 and 5; neither has a test of its own). The links turned round on a concept's page still come only from concepts of its own vocabulary, and only collections of its own vocabulary are named under "Member of" (FS-003, FS-004).
- **The vocabulary row's identifier is disclosed, not printed beside it** (D-015-03, "with the vocabulary's own canonical identifier beside it"). The row's entry carries the vocabulary's URI as any link does: in the tooltip and the visually hidden span the link names with `aria-describedby` (`property_row.html`), not as text beside the name. The row is added from the record's vocabulary when the document states no `skos:inScheme`, and a stated one naming a vocabulary held here is written the same way.

### The records around it

- **The relation helpers are gone, and so is the prefetch question** (D-015-02, "`broader()`, `narrower()`, `related()` and `collections()` build fresh querysets … `collections()` and `Collection.members()` return lists"). None of those methods exists. `PropertyRows` reads the record's own document, loads the records and vocabularies its links name in one query each, and reads the links other concepts state to it in one query on the `Link` table (`PropertyRows.inferred_links`); `ConceptDetailView.get_context_data()` finds the collections with `RecordQuerySet.linking_to()`. The query count stays flat as statements, relations and members grow (`TestConceptDetailQueryCount`, `TestCollectionDetailQueryCount`).

### RDF at a record's address

- **The record pages serve RDF** (the coverage-scan answer and D7, "Not in this feature"). Issue #231 added it at the same addresses, by `Accept` or `?format=` (`RepresentationMixin`, `controlled_vocabularies/ui/representations.py`; FS-013), and each record page gained a side panel listing the downloads.

### The links from a vocabulary's page

- **The tests D-015-04 and D-015-05 name have moved on** (D-015-04, "renamed to `test_a_concepts_row_carries_only_its_label_and_a_link_to_its_own_page`"; D-015-05, "updated the class docstring"; the precedent `TestRowPartialLinksToTheVocabulary`). A row of a vocabulary's page now shows the broader concept, the definition, the identifier and the collections as well (FS-011), and none of those names is in the test suite. The row's link to the concept is asserted by `TestVocabularyDetailConceptRow` and `TestVocabularyDetailConceptList::test_a_search_narrowed_result_links_to_and_reaches_its_own_page`; `TestVocabularyDetailCollections::test_each_collection_links_to_and_reaches_its_own_page` is as D-015-05 left it, and the collections now sit in the page's side panel (FS-011).
