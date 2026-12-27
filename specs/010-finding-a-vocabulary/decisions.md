# FS-010 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/013-find-a-vocabulary/decisions.md (the opening and D1 to D16, D22 and D23; D17 to D21, on the demonstration project, are FS-014's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/013-find-a-vocabulary/spec.md (its Clarifications, both sessions, every question and answer)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/014-look-inside-a-vocabulary/decisions.md (D8, D13, D16 and D17, which bear on the list of vocabularies and its checks; D9, D14 and D15 are FS-014's, and the rest of it is FS-011's)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line: 013 (finding a vocabulary, now FS-010) or 014 (looking inside a vocabulary, now FS-011). A T-number names a task in that specification's task list, and a phase (Phase 1, Phase 2) a phase of that list; a file named beside it (`plan.md`, `tasks.md`) belonged to the old specification's own folder. 013's User Story 3 is the demonstration project, now FS-014. "#140 D6" in 014's text names a decision of 013 as it was first written, whose number its current text gives to another. Where the text names a roadmap item ("R1", "R4", "R5", "R6", "R7") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research ("research R4", "`decisions.md` D6") means that section of the same old specification. An "Article" is an article of `CONSTITUTION.md`. Issue and pull request numbers are this repository's unless a repository is named: #140, #141 and #142 are the issues for the list of vocabularies, a vocabulary's page and a record's page (FS-010, FS-011, FS-012), and django-mvp#281, #282 and #290 are issues of django-mvp. The text was written while a vocabulary was held in relational tables (`Concept`, `ConceptLabel`, `static_uri`), before the browsing pages used django-filter, and against django-mvp 0.19; what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 013.

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking the
maintainer. Each entry records what was unclear, what was chosen, and why the choice is defensible.
Decisions taken *with* the maintainer live in `spec.md` under `## Clarifications`.

### Clarifications, session 2026-08-19 (intake)

Four decisions were taken with the maintainer at intake, because each decides what the feature is rather than how it is built.

### Clarifications, session 2026-08-19 (coverage scan)

Five further ambiguities surfaced by the structured coverage scan over the drafted specification, resolved here against the intake decisions, the shipped models, `CONTEXT.md` and the constitution.

## What the search covers

From 013.

### Clarification, session 2026-08-19 (intake)

- **Q: Does the search box search the list of vocabularies, or does it search concepts across them?** → A: The list of vocabularies only. A person who knows the term but not which vocabulary holds it is not served by this feature. That is a genuine gap against the goal this feature serves, which names searching concepts across vocabularies, and no roadmap item currently fills it — recorded here, and raised when the spec was approved, rather than widened into this page. Integrated into FR-006 and User Story 2.

## What an entry shows

From 013.

### Clarification, session 2026-08-19 (intake)

- **Q: What does an entry tell a reader?** → A: Its publisher where it names one, its name, its description, how many concepts and collections it holds, when it was last updated, and its identifier. An entry is laid out as a concept is on a vocabulary's page, with the publisher above the name where the broader concept sits. Whether a vocabulary was imported is not shown on the entry. The languages a vocabulary carries were considered and deliberately left out: it is the most expensive thing to work out per entry and the least often needed. Integrated into FR-002 and FR-003.

### Clarification, session 2026-08-19 (coverage scan)

- **Q: Does the concept count include collections, and does it exclude anything?** → A: Concepts only, and nothing is excluded. Collections group concepts and are not concepts; counting them would overstate the size of a vocabulary. Nothing is excluded because there is nothing yet to exclude — the concept lifecycle that would make a deprecated concept a candidate for exclusion is not built (R4), so the count is simply how many concepts the vocabulary holds. Integrated into FR-002.

### D3 — The count is concepts, and nothing is excluded from it
**Ambiguous**: a vocabulary holds concepts, collections and ordered collections, and a concept has
a lifecycle in the design that would eventually make a deprecated concept a candidate for exclusion.
"How many concepts it holds" could mean any of several numbers.

**Chosen**: the number of concepts in the vocabulary. Collections are not counted. Nothing is
excluded.

**Why defensible**: a collection groups concepts and is not one, so counting it would report a
vocabulary as larger than it is, twice over for a concept in two collections. Nothing is excluded
because there is nothing to exclude: the `draft` → `published` → `deprecated` lifecycle is design
intent (`docs/brainstorm.md`), the concept model carries no status field today, and a rule written
now for a state that does not exist would be an untested assumption dressed as a requirement. When
R4 builds the lifecycle it decides whether a deprecated concept still counts, which is a decision it
is equipped to make and this feature is not. This is FR-002.

**ADR:** none — the decision defers to R4 rather than settling anything. R4 will need one when it
chooses whether a deprecated concept still counts.

### D6 — Imported is read from the identifier, and R4 will complicate it
**Ambiguous**: "authored here" versus "imported" is not a field. The only signal the data carries is
whether the identifier was fixed by someone else — `static_uri` present means the record's identity
belongs to a publisher.

**Chosen**: an entry is shown as imported when its identifier is fixed, and as held here when it is
not.

**Why defensible**: it is the only signal available, and it is correct for every vocabulary that can
exist today. It is knowingly incomplete for one that cannot yet: publishing a vocabulary from this
site (R4) also fixes its identifier, at which point a locally authored vocabulary would read as
imported. That is R4's to settle — it is the feature that creates the second way for an identifier
to become fixed, and it will have to distinguish them for export and for the curator interface as
well as for this page. Recording the limit here means R4 meets it as a known consequence rather than
as a bug report from this page. This is FR-003 and the fourth assumption in `spec.md`.

**ADR:** none — R4 will need one if it chooses a mechanism rather than a field.

### D14 — A long description is shortened in the template, not clamped in CSS
**Ambiguous**: an entry has to stay scannable when a description runs to several paragraphs. The
usual answer is a `line-clamp-*` class, which keeps the whole text in the page and shortens only
what is drawn.

**Chosen**: shorten the text itself, with `truncatewords`.

**Why defensible**: the class would not work. This package ships no stylesheet — the browsing page
uses the prebuilt one django-mvp distributes, which is generated by scanning django-mvp's own
templates. A utility class upstream does not already use is simply absent from that file, so the
class renders, matches nothing and reports nothing. `line-clamp-3` is absent today, checked rather
than assumed. The wider point outlives this one class: any utility class this package writes and
django-mvp does not already use is a silent no-op for projects loading the prebuilt stylesheet, so
behaviour that has to hold cannot be placed in one.

**Revisit if**: the package gains a stylesheet build of its own, or django-mvp starts distributing a
safelist a consumer can rely on. A clamp is the better rendering when it can be trusted to apply.

**ADR:** none — one template's rendering, and the constraint behind it belongs in the packaging
notes rather than a standing decision.

## Links from the list

From 013.

### Clarification, session 2026-08-19 (coverage scan)

- **Q: Is a vocabulary's name a link to the vocabulary?** → A: Yes, to the vocabulary's own page, which #141 serves. #141 depends on this feature rather than the other way round, and turned the name into a link in the same change that gave it somewhere to lead. Integrated into FR-013.

### D1 — An entry names a vocabulary without linking to it
**Ambiguous**: a list of vocabularies that cannot be clicked is an unusual thing to ship, and the
data already carries the address every entry would link to — every scheme composes a local URL from
the site's configured address and its own slug, and has done since R1. Nothing serves that address.
The specification could have required the link and left it broken until #141 lands.

**Chosen**: no entry links to the vocabulary it names. #141 turns the name into a link in the same
change that gives it somewhere to lead.

**Why defensible**: the alternative ships a front door whose every door leads to a missing page, in
a release that may sit between the two features for as long as it takes to build the second. It is
also the reason #141 was made to depend on this feature rather than the reverse: the dependency
exists precisely because the second feature completes the first. The cost is one line of the
specification (FR-013) and one line of it deleted later, against a release where the package's first
public page is visibly broken. This is FR-013 and User Story 1.

**ADR:** none — no standing rule, a sequencing decision local to this pair of features.

From 014.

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

## Order

From 013.

### Clarification, session 2026-08-19 (coverage scan)

- **Q: In what order does the list appear?** → A: Alphabetically by name, case-insensitively, and the order does not change between requests. The alternatives — most recently imported first, largest first — each encode a guess about why a person came to the page, and alphabetical is the order a reader can predict well enough to scan. Integrated into FR-004.

### D2 — Alphabetical order, not most-recent or largest
**Ambiguous**: nothing in the issue or in grilling states an order, and a list with no stated order
is a list whose order can change between two requests to the same database.

**Chosen**: alphabetically by name, case-insensitively, stable across requests.

**Why defensible**: every other candidate encodes a guess about why the reader came. "Most recently
imported first" serves the administrator who just ran an import and nobody else; "largest first"
asserts that a big vocabulary matters more than a small one. Alphabetical is the only order a reader
can predict before the page loads, which is what makes a list scannable rather than merely sorted.
This is FR-004.

**ADR:** none — the spec states it as a requirement, and it binds this one list. Nothing downstream inherits a rule from it.

From 014.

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

## Searching the whole list before paging

From 013.

### Clarification, session 2026-08-19 (coverage scan)

- **Q: What happens when the list is longer than a page?** → A: It is paginated at a fixed size, and a search applies to every vocabulary the site holds rather than to the page being viewed. A search that only looked at the current page would be silently wrong exactly when the page is long enough to need one. Integrated into FR-008 and FR-010.

### D5 — Search runs over the whole set, before paging
**Ambiguous**: pagination and search interact, and the failure is silent in the direction that
matters. A search applied to the page being viewed returns plausible results.

**Chosen**: the search selects from every vocabulary the site holds; the results are then divided
into pages. Paging preserves the search.

**Why defensible**: the wrong version fails exactly when the feature is needed. On a short list,
searching one page and searching all of them give the same answer; the divergence starts at the
length that made search worth having, and the result — "no vocabulary matches" on a site that holds
one — is indistinguishable from a correct answer. This is FR-008 and FR-010, and the reason User
Story 2 carries an acceptance scenario that searches from the second page.

**ADR:** none — FR-008 already carries it as a requirement; an ADR would restate the spec rather than explain a choice the spec does not.

## Empty states and a search of whitespace

From 013.

### Clarification, session 2026-08-19 (coverage scan)

- **Q: What does a reader see when there is nothing to show?** → A: Two distinct messages, never the same one. An empty database says the site holds no vocabularies, which tells an administrator that an import has not run. A search matching nothing says so, repeats what was searched for, and offers the way back to the full list. Collapsing the two would tell someone whose search missed that the site is empty. Integrated into FR-009 and FR-011.

### D4 — Two distinct empty states, never one
**Ambiguous**: a page showing no vocabularies has two causes — the site holds none, or the search
matched none — and the simplest implementation shows the same words for both.

**Chosen**: distinct wording for each. An empty site says the site holds no vocabularies. A search
matching nothing says so, repeats what was searched for, and offers the way back to the full list.

**Why defensible**: the two readers are different people in different situations. An administrator
seeing "no vocabularies here" after an import needs to know the import did not land; a visitor whose
search missed needs to know their search missed, not that the site is empty — and being told a
populated site is empty is a false statement the page has the information to avoid. Repeating the
search term back matters for the same reason a form redisplays what was typed: a mistyped word is
invisible once the box is the only record of it. This is FR-009 and FR-011.

**ADR:** none — FR-009 and FR-011 carry it as requirements on this page. If the sibling pages adopt
the same split it becomes a house rule worth recording, and #141 is the place to notice that.

### D13 — A search of nothing but whitespace is not a search
**Ambiguous**: `?q=%20%20` filters nothing, because the search mixin strips the term before
testing whether there is one. The view was already reading the stripped term for its empty states,
but the page was branching on the raw value, so the box came back prefilled with the whitespace and
the way-back link offered to undo a search that had not happened.

**Chosen**: put the stripped term in the context under its own name and branch the page on that.
The raw value keeps whatever it means to the mixin. The page never reads it.

**Why defensible**: "a search is in force" now means one thing everywhere on the page, and it means
the same thing the queryset means. Stripping in the template instead would have put the same rule in
two places, and the second copy is the one that drifts.

**ADR:** none — an internal consistency fix, not a design choice.

From 014.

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

## Facets

From 013.

### Clarification, session 2026-08-19 (intake)

- **Q: What can the list be filtered by?** → A: The publication details a vocabulary carries: its publisher, its licence and its language. Search stays the primary way in. The facets became worth having once vocabularies kept their publication details on import (#207), because a site holding several vocabularies from one publisher needs a way to see that set. Integrated into User Story 4 and FR-019 to FR-022.

## Who can see the page

From 013.

### Clarification, session 2026-08-19 (intake)

- **Q: Who can see the page?** → A: Anyone who reaches it. The package carries no access rule of its own here, exactly as its concept search endpoint carries none (ADR 0008), and a project that needs the page restricted restricts it where it mounts the package's routes. The consequence was named and accepted: a vocabulary has no draft state, so one is visible from the moment it exists. Access control for the browsing interface is a later question, not this feature's. Integrated into FR-005 and Assumptions.

## Letter case on each database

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

## Bounding the search

From 013.

### D16 — The search term is bounded in this view, not left to upstream
**Ambiguous**: django-mvp's search mixin ORs one condition per word per search field with no
bound, straight from `?q=`. Past roughly 400 words the expression exceeds SQLite's parser depth
limit and the page raises `OperationalError`, which is a 500 on a page anyone can reach from a
query string short enough to fit an ordinary request line. The defect is upstream's, and the
standing rule is to raise an upstream defect rather than work around it.

**Chosen**: file it upstream (django-mvp#281) **and** bound the term here, in `setup()`, before
anything has read it. The bound is 100 words.

**Why defensible**: this is handling input at our own boundary rather than reworking upstream's
markup or logic, and it stays correct whether or not upstream grows a bound of its own — a view
that caps its own input is not a fork of anything. Bounding in `setup()` rather than in the
queryset is what keeps the filtered queryset, the page's context and the empty states agreeing on
what was searched for, since the mixin reads the request directly rather than through a method a
subclass could override.

The bound's own cost is named rather than hidden: matching is OR, so dropping words drops matches,
and a truncated search answers a narrower question than the one asked. That is why 100 and not 10 —
far above any search a person means, far below where the database gives out. A test pins both
halves, the 200 and the truncation.

**Revisit if**: django-mvp caps the expression itself, or the search stops being OR across words.
The first makes this redundant rather than wrong; the second changes what truncation costs.

**ADR:** none — one view's input handling against a named upstream defect, expected to outlive the
defect but not to bind anything else.

## The search box and django-mvp's defects

From 013.

### D10 — The wrapping form owns `id="filterForm"`; the submit button is written by hand, not inherited
**Ambiguous**: research R4's chosen fix ("wrap django-mvp's search action in a `GET` form of our
own") reads as inheriting `cotton/page/list/actions/search.html` wholesale. Rendering it wholesale
does fix the submission defect, but it also brings the component's own submit button, whose label
is `text="Search"` — a bare string literal, not `{% trans %}`d, with no `c-vars` exposed to override
it. Plan.md's own key design decision #2 additionally commits to "our own `{% trans %}`d submit
button", which the component cannot produce no matter how it is called.

**Chosen**: the block builds the field directly with `<c-form.field>` — the same primitive
`actions/search.html` itself calls, with the same `name="q"`, `value`, `aria-label` and icon-prelabel
slot — inside our own `<form method="get" id="filterForm">`, and renders our own `<c-button
type="submit" text="{% trans "Search" %}">` beside it. The field's own `form="filterForm"` attribute
is kept (matches research R4's framing — redundant rather than wrong, now that the id exists on the
enclosing form) rather than dropped, so the markup stays legible against upstream's own component.

**Why defensible**: the alternative that keeps the component's button (accepting an English-only
label, contrary to the plan) or renders both buttons side by side (confusing, untested by the task's
own acceptance criteria) are both worse than the one extra `<c-form.field>` call this duplicates.
The duplication is the field's config only — one component call — not the six-file duplication R4's
option 2 rejected. Confirmed by rendering the page: exactly one `<form id="filterForm">`, one input
named `q`, one submit button, translated.

**Revisit if**: django-mvp exposes a `button_text` (or similar) var on `actions/search.html` —
raised in the issue this block's own comment names — at which point the block can go back to
rendering the component directly.

**ADR:** none — a workaround for a named upstream defect, scoped to one template and expected to be
reverted. Recording it as an ADR would outlive the problem it describes.

### D23 — No page template of our own; the blocked tests are skipped and named
**Ambiguous**: django-mvp's shipped search control is inert on a page that renders search without
a filter control — its input and button carry `form="filterForm"` and only the filter action
defines that element. An earlier revision of this feature overrode django-mvp's page template to
supply the missing form, its own translatable submit button, and the link back to the unsearched
list. That made every requirement pass.

**Chosen**: the override is deleted. This package ships the row partial and nothing else, and the
page is django-mvp's own. Three tests are skipped, each naming django-mvp/django-mvp#282 and the
condition that unskips it: the box's own submission, the link back to the full list, and the
whitespace-only prefill.

**Why defensible**: the maintainer's ruling, and the reasoning generalises past this feature. A
template override in a consumer is invisible once it works, and it outlives the upstream release
that made it unnecessary — nothing ever goes red to say "you can delete this now". django-mvp
exists so that consuming packages do not carry their own copies of its markup; a shell whose
consumers all carry overrides has stopped being a shell, and every override makes the next upstream
fix harder to adopt. A skipped test with a reason is the opposite: it is visible in every run, it
names what it waits for, and it turns back into coverage the moment upstream ships.

The cost is stated rather than hidden. Until #282 lands, the search box on the page cannot be
submitted from a browser — a request carrying `?q=` still filters exactly as specified, and every
test of that behaviour still runs. FR-006's control and FR-009's link back are, for now, delivered
by the query string alone. The README says so.

**Revisit if**: #282 lands — tracked on this repository as #147. Unskip all three, delete the README's paragraph, and check whether the
actions area is reachable without an override before writing anything.

**ADR:** docs/adr/0015-upstream-defects-are-waited-on-not-worked-around.md — this is a standing
rule about how this package treats its interface dependency, not a decision about one page.

## Installing the pages and wiring a project

From 013.

### D7 — Declaring the extra and first importing it land in one commit; the repo's own pre-commit gate requires it
**Ambiguous**: T001 declares `django-mvp` as an optional dependency and its acceptance says
`deptry` runs clean. But nothing under `controlled_vocabularies/` imports `mvp` until T005's
`ui/checks.py` does, and this repo's `.pre-commit-config.yaml` runs `deptry` as a commit-time hook
— not just a check run when a story is finished. A first attempt to commit T001's `pyproject.toml`/`poetry.lock`
alone was rejected by the hook: `DEP002 'django-mvp' defined as a dependency but not used in the
codebase`. Committing `checks.py`'s import without T001's dependency declaration fails the inverse
way — `DEP001`, an import with nothing declaring it. The two halves are only ever valid together.

**Chosen**: `ui/checks.py` genuinely does `try: import mvp` inside `check_mvp_installed` (not
`importlib.util.find_spec`, which `deptry`'s static scan does not count as usage), and T001's
`pyproject.toml`/`poetry.lock`/workflow changes land in the same commit as T005's `checks.py` and
`apps.py`. T002, T003 and T004 land as their own separate commits in between — none of them touch
`pyproject.toml` or import `mvp`, so the gate has no opinion on them. Task IDs T001 and T005 both
appear in that commit's subject and body so the mapping from commit to task stays traceable.

**Why defensible**: this is a tooling constraint discovered while implementing, not a design
choice — the gate is correct (an optional dependency nobody imports yet, and an import nobody
declared, are both real defects to catch in a shipped commit) and there is no way to satisfy it
one task at a time without a throwaway import or a temporary `per_rule_ignores` entry, either of
which is scope invented purely to appease the hook and removed moments later.

**ADR:** none — a Phase 1 commit-sequencing note, not a design choice future work revisits.

### D8 — `tests/urls.py` is untouched while the apps are installed; the ui mount waits for the routes
**Ambiguous**: T003's own text in `tasks.md` says `tests/urls.py` should mount
`controlled_vocabularies.ui.urls` under a non-empty prefix. But that module is created by T006
(Phase 2, US-1), which is out of Phase 1's scope — the instructions for building the story name "the ui view,
templates, urls" as US-1's work, not Phase 1's, and T003's acceptance criterion in those instructions
tests only `INSTALLED_APPS` and `manage.py check`, not a urls.py mount.

**Chosen**: leave `tests/urls.py` exactly as it was before this story. `tests/settings.py`'s
`ROOT_URLCONF` still resolves to it unchanged. T006 adds the `include()` line when
`controlled_vocabularies/ui/urls.py` exists to point it at.

**Why defensible**: `include("controlled_vocabularies.ui.urls")` imports its target the moment
`tests/urls.py` itself is loaded (Django's URL resolver, unlike a settings string, is not lazy
about a string `include()` target) — mounting it now would raise `ModuleNotFoundError` from
`manage.py check`'s own URL-resolution checks, failing T003's actual acceptance
before it could ever pass. Nothing downstream in this phase reads `tests/urls.py`'s ui mount;
T004's boot proof resolves against `tests.urls_core` instead.

**ADR:** none — a scope boundary already drawn by those instructions' own prohibitions, not a new choice.

From 014.

### D13 — `tests/test_checks.py`'s clean-check baseline is left red by the new route check

**Ambiguity**: none at spec or plan level — this surfaced only when the full check suite ran at the end
of the story, and no task names it.

**Found**: `tests.settings` imports `CONTROLLED_VOCABULARIES_BASE_URI = "https://example.org/
vocabularies"` from `tests.settings_core`, unchanged, while also installing
`controlled_vocabularies.ui` and mounting its routes at `/browse/` (`tests/urls.py`) — a
vocabulary/vocabulary mismatch of exactly the kind `controlled_vocabularies.ui.W001` (T005) exists
to report, on the project's own test settings. `tests/test_checks.py::TestCheckSurvivesUnmigratedDatabase::
test_check_reports_nothing_against_an_unmigrated_connection` asserts `manage.py check` is silent
under `tests.settings` and now sees this one warning.

**Not chosen**: overriding `CONTROLLED_VOCABULARIES_BASE_URI` in `tests/settings.py` to agree with
the `/browse/` mount — tried, reverted. Eleven pre-existing tests in `tests/test_models.py` and
`tests/test_factories.py` assert `.uri`/`.local_url` against the literal string
`https://example.org/vocabularies/...`, not through `conf.get_base_uri()`, and all eleven broke.
Moving the ui app's mount in `tests/urls.py` to `/vocabularies/` instead was also not chosen: it
collides with the core app's own mount at that prefix, and the file's own docstring records that
the two prefixes are deliberately different so a hard-coded path in either app would be caught.

**Chosen** (settled when the stories were brought together, superseding the deferral this entry first recorded): move the
mounts. `controlled_vocabularies.ui.urls` is mounted at `vocabularies/`, the path the base address
already names, and the core app's autocomplete route moves to `widget/` so the two prefixes stay
deliberately different and neither can match by accident. The base address itself does not move, so
none of the eleven `test_models.py`/`test_factories.py` assertions change: `/vocabularies` is the
better public path for a vocabulary's identifier, and `/browse` was the arbitrary half of the pair.
Four literals move with the mounts — one in `tests/test_urls.py`, two in `tests/test_ui/test_urls.py`,
and the pair of overrides in `tests/test_ui/test_checks.py`, whose agreeing case now needs no
override at all and asserts the check's silence against a correctly wired project rather than a
contrivance.

Silencing the warning for the test settings was rejected outright: a check the project's own test
run suppresses is a check nothing exercises end to end.

**Revisit if**: never — the test project now demonstrates the wiring the check asks for.


**ADR:** none — the wiring of this repository's own test project.

From 013.

### D22 — The demo wires the whole package, not only the part this feature added
**Ambiguous**: `demo/settings.py` was built from the README's browsing section alone, which
documents what the `ui` extra needs and nothing else. That section is not wrong — it adds to the
package's base configuration rather than replacing it — but a demo built from it starts with three
warnings from the package's own system checks: the core routes are not mounted, `django_tomselect`
is not installed, and its middleware is absent.

**Chosen**: the demo installs `django_tomselect` and its middleware and mounts
`controlled_vocabularies.urls`, so it starts silently. The test asserts on `run_checks()` rather
than on `manage.py check`'s exit code.

**Why defensible**: the demo's whole purpose is to be read as an example of how to wire this
package. An example that warns on every startup is a worked example of the mistake, and the reader
most likely to copy it is the one least able to tell which warnings are safe to ignore. The
management command exits zero on warnings, so an exit-code assertion would have passed this
configuration forever — which is exactly what happened. `run_checks()` is what makes the silence
the thing under test.

The README gains a sentence saying the browsing section adds to the base configuration rather than
replacing it, because a reader following it in isolation hit the same three warnings the demo did.

**Revisit if**: the package's checks grow a warning a demonstration genuinely cannot satisfy — at
which point the test needs a named exception, not a weakened assertion.

**ADR:** none — a demo configuration decision, local to this repository.

## Tests written while building

From 013.

### D9 — The two weakened-test flags on US-1's diff are the plan's own instruction
**Ambiguous**: the weakened-test check flags `tests/settings.py` and `tests/urls.py` as pre-existing test
files this branch modified. That is the shape of a suite being bent to fit the code, and it is
checked precisely because a plausible reason is always available.

**Chosen**: both accepted, neither escalated.

**Why defensible**: they are test *configuration*, not assertions, and both changes are the ones
T003 and T006 were written to make — the test project cannot render a page whose app it does not
install or whose routes it does not mount. Read against `main`, the diff on both files is additive:
the ui stack appended to `INSTALLED_APPS`, django-mvp's context processor and settings added, and
one `include()` added under a prefix. No existing assertion, fixture or setting was weakened or
removed, and the full suite that ran against the old configuration still passes — 1395 tests before
US-1's own, and green afterwards. Verified by reading the diff, not by the flag's own explanation.

**ADR:** none — a triage record, not a design decision.

### D11 — `TestVocabularyList.test_page_renders_no_sort_filter_or_create_control` is left red, not edited
**Ambiguous**: that test (T006, US-1) asserts `'name="q"' not in content` — true only because no
search box existed yet. T011 gives the page a search box by design (FR-006, plan.md), so the
assertion is now definitionally false, and the instructions for building the story call this scenario out by
name: "Never modify or delete a test you did not author in this story... If one genuinely must
change, mark the task blocked and say why."

**Chosen**: the assertion is left untouched. T011's own acceptance (its new `TestVocabularySearch`
tests, scoped by `-k Search`) is unaffected and green. The pre-existing test fails in the
full-suite run at the end of the story, reported there rather than fixed here.

**Why defensible**: the instruction is explicit. Editing it
myself — even a one-line, well-justified edit — is exactly the "comply into a known-wrong state"
shape that has gone wrong before. The other two assertions in the same test
(`'name="o"' not in content`, `"Add new" not in content`) are still true and untouched; only the
`q` line is stale, and it is stale because the feature it predates was always going to ship in this
same phase (tasks.md: "T011 rewrites the actions block T006 writes... the same test module").
A disposition by whoever reviews the story is the likely fix: split the assertion out, or delete it, once someone
other than the story that invalidated it signs off.

**Revisit if**: never, from inside this story — this is for whoever reviews the story to reconcile, not for whoever built it.

**ADR:** none — a triage record, not a design decision.

### D12 — D11's stale test is folded away rather than edited
**Ambiguous**: D11 left `TestVocabularyList.test_page_renders_no_sort_filter_or_create_control`
failing, correctly — whoever builds a story may not edit a test another story authored. That left the
disposition open: split the stale assertion out, delete the stale line, or delete the test.

**Chosen**: delete the test. `TestVocabularySearch.test_the_rendered_page_carries_a_search_input_and_nothing_else`
already asserted no sort control and no filter control over the same rendered page, so the only
claim the older test still made on its own was that nothing here creates a vocabulary. That
assertion moved across, and the test it came from is gone.

**Why defensible**: editing the stale line would have left two tests making overlapping claims
about the same block of markup, which drift apart the first time one is updated and the other is
not. The older test's own name and its remaining assertions were both a description of a page that
no longer exists — the empty toolbar US-1 left behind — rather than of anything the finished
feature does. Deleting a test is normally a signal worth stopping for, which is why the decision is
recorded here and named in the pull request rather than folded silently into a commit.

**ADR:** none — a triage record made when the stories were brought together, not a design decision.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The search

- **The search is a django-filter filter run in Python, not django-mvp's `search_fields`** (R3, "`search_fields = ["name", "description"]` … applies `icontains`"; D16, the bound applied "in `setup()`, before anything has read it"). `VocabularyListView` sets `filterset_class = VocabularyFilter` (`controlled_vocabularies/ui/filters.py`), whose `q` is a `VocabularySearch`. The filterset reads every vocabulary once into a `Profile`, whose `text` is the vocabulary's name in the reading language and its descriptions, lower-cased, and keeps a vocabulary when that text holds any word of the lower-cased term. Matching is still OR across the words, as D16 reasoned. The bound is `MAX_SEARCH_WORDS` (100), sliced inside `VocabularySearch.filter()`; django-mvp's `SearchFilter` now bounds its own words too (ten by default), as django-mvp#281 asked. Why: a vocabulary's name and description became entries of its document when ADR 0024 replaced the columns, and the facets read the same `Profile`.
- **Letter case is ignored in every script on the list, on every database** (D15, "on SQLite … `Ökologie` is found by `ÖKOLOGIE` and not by `ökologie`"; 013's FR-006 and Edge Cases). Python's `str.lower()` folds the whole of Unicode, so `tests/test_ui/test_views.py::TestVocabularySearch::test_matching_ignores_case_in_any_script` finds *Ökologie* by *ökologie* and *Гидрология* by *ГИДРОЛОГИЯ*. The database's limit still applies to the concept search on a vocabulary's page (FS-011). `docs/reference/finding-a-vocabulary.md` and ADR 0014's worked example still describe the limit for the list.
- **The search box submits** (R4, D10 and D23: django-mvp's box tied to a `filterForm` only its filter control defined, the override deleted and three tests skipped for django-mvp#282). django-mvp#282 is closed and the floor of the `ui` extra moved past it (`pyproject.toml`, `django-mvp>=0.45.4,<0.53`). The search box and the sort sit in django-mvp's toolbar form, and `tests/test_ui/test_views.py::TestVocabularySearch::test_the_search_input_belongs_to_a_get_form_that_actually_exists` and `TestVocabularyListChosenOrdering::test_the_sort_control_submits_to_the_same_form_as_the_search_box` run unskipped. This repository's tracking issue, #147, is closed. The README's paragraph on the inert box is gone; `docs/how-to/add-the-browsing-pages-to-your-site.md` records the wait.
- **The no-match state is django-mvp's, and the page repeats the term itself** (R3, "`get_empty_state_heading()` and `get_empty_state_message()` … an override that branches on whether `?q=` was given"; D4). `VocabularyListView` sets `empty_state_heading` ("This site holds no vocabularies") and `empty_state_message = None` as class attributes, with no override. A search that matches nothing gets django-mvp's no-match state, which offers **Clear all**; django-mvp 0.52 stopped repeating the term, so `conceptscheme_list.html` adds "You searched for “…”." in its own `page.results` block (#286).
- **The stripped term is written back into the request** (D13, "put the stripped term in the context under its own name"; 014's D17, "overwrite `search_query` in `get_context_data()`"). `StrippedSearchMixin.setup()` (`controlled_vocabularies/ui/views.py`) replaces a `?q=` carrying surrounding whitespace with its stripped value before the filterset or the search box reads it, so there is one value to agree on.

### Order and counts

- **Names sort by the copied `pref_label`, and every chosen sort keeps its tiebreak** (R5, "`Lower("name")` … with `pk` last"; 014's D16, "a declared ordering can be one column and no more"). `VocabularyListView.ordering` is `[Lower("pref_label"), "pk"]`, `pref_label` being the name in the vocabulary's default language copied from its document. The sort is django-mvp's `SortFilter`, which accepts a sequence (django-mvp#290, closed), and each of `VocabularyFilter.o`'s four options ends in `pk`.
- **The counts filter one relation by type** (R5, "`Count("concepts")` … `related_name="concepts"`"). There is no `Concept` model. `get_queryset()` annotates `concept_count` and `collection_count` as `Count("records")` filtered by `Record.Type.CONCEPT` and by `Record.COLLECTION_TYPES`, and `modified` from the document's `dcterms:modified`.
- **The lifecycle D3 waited for is not planned** (D3, "the `draft` → `published` → `deprecated` lifecycle is design intent (`docs/brainstorm.md`)"). `docs/brainstorm.md` is gone. A publisher's `owl:deprecated` is kept as a statement like any other and the package keeps no lifecycle of its own (CONTEXT.md, **Deprecated**), so the count still counts every concept.

### What an entry shows

- **Nothing on the page says whether a vocabulary was imported** (D6, "an entry is shown as imported when its identifier is fixed"; R5, "Origin (FR-003): the only signal in the data is `static_uri`"). There is no `static_uri`: a vocabulary has one `uri` (ADR 0024). 013's own clarification had already settled that the entry does not show it, and `conceptscheme_list_item.html` shows no origin.
- **Every entry links to its vocabulary's page, and every entry shows its identifier** (D1 and R5, "no entry links to the vocabulary it names"; 014's D8, "the publisher's identifier for an imported vocabulary and none for one held here"). The name links to `controlled_vocabularies_ui:vocabulary-detail`, added with a vocabulary's page (FS-011). The identifier is shown for every vocabulary through the `identifier` component (`cotton/controlled_vocabularies/identifier.html`), a link only when it starts `http://` or `https://`, so an identifier in another scheme is never followed (`TestVocabularyListEntry::test_an_identifier_that_is_not_a_web_address_is_shown_but_not_linked`).
- **The name and description are read from the document** (R3's `"name"` and `"description"` fields; 013's Key Entities). `ConceptScheme` holds a `data` document and a copied `pref_label`. The entry shows `display_label()` and the vocabulary's `dcterms:description` in the reading language, else the default language, cut with `truncatewords:30` as D14 decided.

### Installing the pages

- **The tooling is uv, not Poetry** (R2 and R6, `poetry-install-args`, `poetry.lock`; D7's `pyproject.toml`/`poetry.lock`). The lock file is `uv.lock`. CI runs the shared workflow from django-mvp/shared, and the `dev` dependency group carries django-mvp, so the ui suite has its dependency after a plain `uv sync` (`.github/workflows/tests.yml`, `pyproject.toml`). The `ui` extra also declares `django-filter`, which `controlled_vocabularies/ui/filters.py` imports.
- **django-mvp needs more of a project than R6 listed** (R6, "`django_cotton`, `easy_icons`, `flex_menu`, `crispy_forms`, `crispy_tailwind`, `mvp`"). It now needs `object_preferences`, `daisy_cotton`, `mvp_layout`, `mvp_forms` and `django_filters` as well, `CRISPY_TEMPLATE_PACK = "daisyui"`, its preferences middleware and a user model carrying its preferences; `crispy_tailwind` is no longer used. The list is kept in `docs/how-to/add-the-browsing-pages-to-your-site.md`, quoted from `tests/settings.py`.
- **The test project mounts the browsing pages at the base address's path** (D8, the ui mount "under a non-empty prefix"; 014's D13). `tests/urls.py` mounts `controlled_vocabularies.ui.urls` at `vocabularies/` and the core routes at `widget/`, as 014's D13 settled. The demonstration project mounts the pages at `browse/` with `CONTROLLED_VOCABULARIES_BASE_URI` ending `/browse` (`demo/urls.py`, `demo/settings.py`).
- **The demo's wiring note is in the how-to** (D22, "The README gains a sentence"). The README no longer carries the browsing section; the sentence that the section adds to the base configuration opens "Wiring it up" in `docs/how-to/add-the-browsing-pages-to-your-site.md`.

### Tests

- **The tests D11, D12 and D23 name are gone or run** (D11 and D12, `TestVocabularyList.test_page_renders_no_sort_filter_or_create_control` and `TestVocabularySearch.test_the_rendered_page_carries_a_search_input_and_nothing_else`; D23's three skipped tests). Neither named test exists, since the page now carries a sort and facets. No test in `tests/test_ui/test_views.py` is skipped for django-mvp#282.
