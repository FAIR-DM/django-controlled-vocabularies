# FS-009 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/011-choose-concept-by-typing/decisions.md (all of it: the opening and D1 to D16)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/011-choose-concept-by-typing/spec.md (its Clarifications, both sessions, every question and answer)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/012-concept-selection-in-the-admin/decisions.md (all of it: the opening and D1 to D27, with both D24s)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/012-concept-selection-in-the-admin/spec.md (its Clarifications, all three sessions, every question and answer)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/019-choose-concepts-by-vocabulary/decisions.md (all of it: D1 to D8)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/019-choose-concepts-by-vocabulary/spec.md (its Clarifications, both sessions, every question and answer)

Each section below keeps its own numbers. A D-number, an FR-, SC- or US-number, an R-number naming a section of research ("`research.md` R2", "R4 describes") and a "Req n" belong to the old specification named in its section's "From" line; a T-number names a task in that specification's task list, an A-number a section of its plan, and DR-, SEC- and ADMIN- numbers findings of its design or code review. The old specifications are named by their numbers: 011 (choosing a concept by typing), 012 (concept selection in the Django admin) and 019 (choosing concepts from several vocabularies in one field), all now FS-009. 012 has two decisions numbered D24, kept as written. Where an opening says decisions taken with the maintainer live in `spec.md` under Clarifications, those questions and answers are now in this file, each under its topic. An "Article" is an article of `CONSTITUTION.md`, which then lived at `memory/constitution.md`. Where the text names a roadmap item (R3, R4, R5 the curator interface, R6 the browsing interface, R7 scale) it means an item of `docs/ROADMAP.md` as it stood then. A file the text names beside it (`plan.md`, `tasks.md`, `PROTOTYPE.md`) belonged to the old specification's own folder or, for `PROTOTYPE.md`, to the branch `prototype-vocabulary-inputs`. Issue and pull request numbers are this repository's: #88, #89 and #268 are the issues 011, 012 and 019 were written for, #267 the prototype, #86 and #87 the issues for the two concept fields (FS-006), and #131 the pull request that delivered 012. The text of 011 and 012 was written while concepts were rows of a relational `Concept` model with label rows and the field's column held a database id; what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 011.

Rationale too long to inline in `spec.md`, plus every ambiguity resolved without the maintainer.
Each entry names what was unclear, what was chosen, and why the choice is defensible.

### Clarifications, session 2026-08-13 (intake)

Two decisions were taken with the maintainer at intake, because each decides what the feature is rather than how it is built.

### Clarifications, session 2026-08-13 (coverage scan)

Five further ambiguities surfaced by the structured coverage scan over the drafted spec, resolved here against the intake decisions, the delivered fields, `CONTEXT.md` and the constitution. One of them corrects an intake answer.

From 012.

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking the
maintainer. Each entry records what was unclear, what was chosen, and why the choice is defensible.
Decisions taken *with* the maintainer live in `spec.md` under `## Clarifications`.

### Clarifications, session 2026-08-13 (intake)

One decision was taken with the maintainer at intake, because it decides what the feature is rather than how it is built.

### Clarifications, session 2026-08-13 (coverage scan)

Five further ambiguities surfaced by the structured coverage scan over the drafted specification, resolved here against the intake decision, the delivered fields and endpoint, `CONTEXT.md` and the constitution.

From 019.

### Clarifications, session 2026-12-03 (from the prototype)

Decisions the maintainer took while the prototype was built. Each is integrated into the requirement it decides.

### Clarifications, session 2026-12-03 (coverage scan)

Ambiguities the structured scan raised, answered from the prototype and the existing fields.

## The search control is a dependency

From 011.

### D1 — Search-as-you-type comes from an established third-party integration, not from custom code

**Status:** maintainer's recommendation, recorded at intake 2026-08-13 and qualified when the specification was approved the same day. **Not binding — the research step decides.**

The maintainer stated the shape of the solution before specification began and asked that it be
carried into planning rather than discussed at intake:

- the feature calls for a select2-style custom form field, which he supports;
- he does not want custom selection logic written for it;
- he prefers an established third-party integration over anything hand-rolled;
- **`django-select2` is preferred against**, because it depends on select2, which depends on
  jQuery, and he avoids jQuery where he can;
- **`django-tomselect` is the candidate to evaluate first** as a newer alternative offering
  similar functionality.

The maintainer confirmed, when the specification was approved, that this is a recommendation rather than an
instruction, and that research settles it. So the plan stage owes the candidate a real evaluation
against this specification's requirements, alongside the alternatives it is being preferred over — in particular FR-006 (the restriction is derived from
the declaration, never taken from the request), FR-007 (bounded, stable paging) and FR-002 (the
package carries the endpoint and the control resolves the project's chosen address) — plus
Article VII's dependency justification and the dual compatibility contract of Article VIII, which
constrains what Django and Python versions a dependency may drop. The jQuery objection stands whatever the evaluation concludes: it is a
constraint on the answer, not a preference to be traded away.

The research step names the choice with its evidence. If it lands anywhere other than the
recommended candidate, that goes to the maintainer with the reasoning rather than being decided
quietly, because he named a starting point and is owed the result.

**ADR:** none — a record of what the maintainer preferred at intake, not a rule the package abides by. D7 settles it, and carries the ADR.

### D7 — django-tomselect is adopted, and the evaluation was run against the wheel

**Status:** self-resolved at the plan stage, settling D1.

`research.md` evaluated django-tomselect, django-autocomplete-light and vendoring Tom Select behind
a view written here. It lands on django-tomselect, which is also what the maintainer recommended.
The reasons that decided it are not the recommendation:

- **One runtime dependency and nothing transitive.** Its own requirement is `django>=4.2.29`; the
  published metadata declares no other runtime package. Article VII has one thing to justify.
- **No jQuery anywhere.** Tom Select is a vanilla-JavaScript rewrite of Selectize, which is the
  reason it exists. DAL satisfies the constraint only by committing to its newer `dal_alight`
  backend and never touching `dal_select2`, which wraps select2 and therefore jQuery. A constraint
  honoured by remembering to avoid something is not honoured.
- **Closed by default where it matters.** Its view refuses anonymous requests unless told otherwise,
  and fixes the model, the searched fields and the returned fields on the view class where no
  request can reach them. DAL's base view gates nothing on GET and leaves both the filtering and the
  access decision to whoever writes the subclass.
- **A pagination contract that already survives abuse.** Page size is clamped server-side to 200
  regardless of what the request asks for.

**Against it:** effectively one maintainer, three years old, 87 stars against DAL's 1,870. That is
the real cost and it is worth naming plainly. What limits it is that this package's own code is four
method overrides and a `formfield()`. The vocabulary logic — which concepts a declaration allows,
how a concept is matched across three kinds of label, how it is displayed — is written here and
depends on nothing the dependency provides. Leaving would mean replacing the widget layer, not the
feature.

**The evaluation was re-run against the artefact.** `research.md` read the project's default branch
on GitHub. Every API fact the plan depends on was re-checked against the published wheel
`django_tomselect-2026.6.2-py3-none-any.whl`, because a plan built on a default branch is a plan
built on code nobody will install. D8, D9 and D10 are what that re-check changed.

**ADR:** docs/adr/0009-the-search-control-is-a-dependency-the-vocabulary-logic-is-not.md

### D9 — The endpoint-ownership requirement is met, and the research flag is resolved rather than carried

**Status:** self-resolved, closes a flag `research.md` raised.

`research.md` reported FR-002 as unmet by every candidate, on the grounds that neither ships an
includable `urls.py` and the consuming project must write the `path()` entry itself. That reads the
requirement one layer out from where it sits. The consumer of django-tomselect here is **this
package**, which is the party FR-002 requires to own the endpoint. The wheel shipping no URL
configuration of its own is precisely what leaves this package free to ship one.

So this package carries `controlled_vocabularies/urls.py`, a project includes it once under a prefix
of its own choosing, and the control resolves the URL *name* rather than a path. The requirement is
met as written. The flag was a real thing to check and the answer is that it does not bind.

**ADR:** none — resolves a research flag. What it confirms is FR-002 as already written, not a new decision.

## Wiring a project

From 011.

### Clarification, session 2026-08-13 (intake)

- **Q: Outside the admin, what does a project have to do to get this?** → A: Three entries, once per project. The package carries the search endpoint in its own URL configuration, and a project includes it once. It also declares the control's supporting package among its installed applications, and that package's middleware. Everything else is automatic: the form control is the default representation of both consumption fields, so a project declaring `ConceptField` or `MultiConceptField` gets search-as-you-type without knowing the control exists, and it never declares a widget, writes an endpoint, or configures anything per field. The form control passes a parameter to the endpoint identifying which declaration the search is for, so the results honour what that declaration restricts the field to. Integrated into FR-001, FR-002, FR-006 and User Stories 1 and 4.

### D6 — The missing route is reported by the existing system check

**Status:** self-resolved.

The package already contributes a system check that reports vocabularies a declaration names and
the database does not hold. Adding the missing-route report to it rather than inventing a second
mechanism keeps one place a developer looks, and matches how the absent-vocabulary case was handled
for the delivered fields. It stays a warning for the same reason that one is: a project mid-setup,
or one whose forms are not yet wired, is not broken.

**ADR:** none — reuses the mechanism the package already has, so there is no new convention to abide by.

### D10 — A project wires two things, not one, and the spec is amended to say so

**Status:** self-resolved, amends a requirement the maintainer approved. **Raised when the plan was put to the maintainer.**

`spec.md` promised that a project's only obligation outside the admin is including one route. That
promise cannot be kept. The dependency's templates and static assets live inside its own app
directory, and Django's app-directories template loader and static-files finder only look inside
installed apps, so `django_tomselect` has to be in the project's `INSTALLED_APPS` for the control to
render at all. No amount of work in this package moves that: an installed app is the mechanism by
which Django finds another package's templates.

Two honest options existed. Ship copies of the dependency's assets from this package, which trades
one line of a project's settings for a permanent obligation to track someone else's build. Or state
the second step. The second is taken.

What softens it is that the step is discoverable rather than remembered: the system check reports a
missing `INSTALLED_APPS` entry the same way it reports a missing route, so a project that has done
one and not the other is told, at check time, before a page is ever rendered. FR-002, FR-014 and
User Story 4 are amended to describe two steps. This is recorded here rather than absorbed quietly
because the maintainer read and approved the one-step promise.

**ADR:** none — an installation step, carried by the README and a system check. The wiring it describes is stated in docs/adr/0009-the-search-control-is-a-dependency-the-vocabulary-logic-is-not.md.

### D15 — A project wires three things, and the third one fails silently

**Status:** self-resolved during implementation, amends the requirement D10 already amended.
**Raised at US-6.**

D10 corrected one wiring step to two. It is three. The third is
`django_tomselect.middleware.TomSelectMiddleware` in the project's `MIDDLEWARE`.

The dependency's widget builds the context that carries the control — the script that turns the
`<select>` into a search-as-you-type box — only when its own thread-local request is set, and
`TomSelectMiddleware` is the only thing in the package that ever sets it (`middleware.py` holds the
sole assignment to `_request_local`). Without it, `TomSelectModelWidget.get_context()` takes the
early return at `widgets.py:626-629` and hands back its base context.

Measured on this package's own `SampleForm`, against the installed wheel: 36,232 characters
rendered without the middleware against 67,519 with it, and the string `new TomSelect(` — the
instantiation itself — absent from the first and present in the second. A project that wires the
two steps D10 names gets an empty `<select>` and no error of any kind.

This one was found because T009 could not test its own subject without it, not because anything
failed. Nothing fails: no exception, no warning, no log line above debug level. That is what makes
it worth a decision record rather than a line in a commit message. It also means every render
assertion this feature had written until now was made against the degraded context, so none of them
would have noticed the control missing — `tests/test_forms.py` now asserts the instantiation is
present under an ambient request and absent without one, so the two states are distinguished rather
than assumed.

The remedy matches D10's: a third system check (`controlled_vocabularies.W004`) naming the exact
entry to add, so the step is discoverable at check time rather than remembered. `tests/settings.py`
now wires the middleware, so the test project matches a correctly wired real one. FR-002, FR-010,
FR-014 and User Story 4 are amended to describe three steps.

**ADR:** none — the same installation step as D10, corrected. Its durable part is the system check and the README, both of which shipped.

### D14 — A missing route reads the same at render time as at check time

**Status:** self-resolved.

FR-010 reports both wiring steps through the system check. US-4's independent test asks for something
slightly wider: a missing route should fail with a message naming what is missing rather than an
internal error. A project that ignores a check warning still reaches a render, and the library
re-raises `NoReverseMatch` verbatim there (`widgets.py:239-241`), which names a URL pattern and not
the thing to do about it.

This package's widget catches it and raises `ImproperlyConfigured` naming both steps. The alternative
was to narrow the spec's wording to the check path only, which would have been honest and left a
developer reading a traceback about a reverse match they never wrote. One `try`/`except` is cheaper
than that.

**ADR:** none — one try/except that improves a message, sealed inside this package's widget.

## What a typed string matches

From 011.

### Clarification, session 2026-08-13 (intake)

- **Q: What does a typed string match against?** → A: The concept's names, not only the one it displays. Matching runs over the preferred, alternative and hidden labels a concept carries in any language, which a record keeps together in its `search_text` copy, and over its `pref_label`, the preferred label in the vocabulary's default language. Hidden labels exist in SKOS precisely so a misspelling or a retired name still leads to the right concept, and a search that ignored them would throw that away. The list itself only ever shows the preferred label, so two concepts found by different names still read as themselves. Integrated into FR-004, FR-005 and User Story 2.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: Can a typed string match a concept's notation, as agreed at intake?** → A: No. A `skos:notation` is kept in a concept's document like any other statement, but a record's `search_text` holds the three kinds of label only, so matching covers those. Notation joins the search in the feature that gives it a place of its own in what is searched. Integrated into FR-004 and Assumptions.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: How does matching treat case and accents?** → A: Case is ignored. Accents are not folded, and the specification does not promise they are, because whether `é` matches `e` is decided by the database's own collation and this package supports more than one. Promising accent-insensitivity would mean either a portable implementation nobody asked for or a guarantee that quietly holds on one database and not another. Integrated into FR-004 and Assumptions.

### D2 — Matching does not cover notation, though intake agreed it would

**Status:** self-resolved, corrects an intake answer.

At intake the maintainer confirmed that a typed string should match a concept's notation, so
someone who knows a code can type it. That was proposed on the strength of `CONTEXT.md`, which
defines **Notation** as a term of the domain. The model does not implement it: `Concept` has no
notation field, and the importer's own report enumerates a published `skos:notation` as a value
the models "have no place for" and did not store.

A requirement to match on a value no record holds is untestable and would be quietly vacuous. The
specification therefore covers the three kinds of label, and the correction is recorded in
`spec.md`'s clarifications rather than left as a silent narrowing of what was agreed. Notation
joins the search when a concept can carry one, which is the feature that adds it.

**ADR:** none — a correction to one requirement's scope; nothing downstream inherits it. It reopens when a concept can hold a notation.

### D4 — Accent folding is not promised

**Status:** self-resolved.

Whether a search for `e` matches `é` depends on the database's collation. The package supports more
than one database, so a promise of accent-insensitivity either holds on one and not another, or
forces a portable implementation nobody has asked for. Case-insensitivity is portable and is
promised. The specification says which is which rather than staying silent and letting a consumer
infer either.

**ADR:** none — a statement about one search's collation behaviour, sealed inside the endpoint.

## Who may search, and what a result carries

From 011.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: Who may call the search endpoint?** → A: Anyone the project routes to it. The endpoint returns concept preferred labels and identifiers, which is the data R4 will publish at stable public URIs by design, so a permission rule here would guard something the package intends to serve openly. What the endpoint must never do is reveal more than the field it is asked about would offer, which is FR-006's subject rather than an access rule. A project holding vocabularies it does not want read restricts the include, and the README says so rather than leaving it to be discovered. Integrated into FR-006, FR-012 and Assumptions.

### D3 — The search endpoint carries no permission rule by default

**Status:** self-resolved.

The endpoint returns a concept's preferred label, its identifier and its vocabulary. G3 and R4
commit this package to serving concept data at stable public URIs with content negotiation, so a
default permission rule here would guard data the package is being built to publish, and would
mislead anyone who took it for a security boundary.

What the endpoint must not do is return more than the identified field would offer, which is
FR-006, and it must not become a general query surface over the project's models, which is why the
field reference resolves to one of this package's declarations or to nothing at all. A project
holding vocabularies it does not want read has one lever — the include — and the README documents
it rather than leaving it to be discovered.

Article V's rule that auth/authz changes never take a shortened review path is honoured by naming the decision here and
putting it in front of the maintainer when the specification was approved, rather than by inventing a permission
model this package has no basis to define.

**ADR:** docs/adr/0008-the-concept-search-endpoint-carries-no-permission-rule.md

### D16 — The reference check is not timing-safe, and that is accepted

**Status:** self-resolved, raised in code review (SEC-001, low).

FR-006 says a refusal must not disclose whether the named model or field exists. The response bodies
are byte-identical across all four refusal shapes, and a shipped test holds them that way. The work
behind them is not: a reference that fails to resolve, or resolves to something that is not one of
this package's concept fields, returns before any database access, while a resolved one runs the
restricted query the suite bounds at three. The difference is measurable, so a caller who can time
responses can tell a valid `<app_label>.<model>.<field_name>` from an invalid one.

Nothing is done about it, for a reason narrower than "these names are not secret". The widget writes
the reference into the rendered page: `get_autocomplete_params()` puts
`field=<app_label>.<model>.<field_name>` into the control's own configuration, and it appears in the
widget's HTML verbatim — checked against a rendered field, not inferred. Every valid reference is
therefore published to anyone who can load a form carrying one of these fields. A timing oracle over
the same set tells such a caller nothing new.

What remains is the caller who can reach the search endpoint but cannot load any page that renders
the field. There the timing difference does leak which references exist, one guess at a time, over a
name space they must already suspect. Equalising the cost means running a throwaway query on the
failing path — paying for every malformed request in order to hide a set of names the healthy path
gives away for free.

R7 owns the endpoint's behaviour under load, and a project that must not expose concept data at all
restricts the include (D3, ADR 0008). This is written down so the next reader knows the promise in
FR-006 is about response content and not about response time.

**ADR:** none — an accepted residual on a decision ADR 0008 and ADR 0010 already carry.

## Pages and order

From 011.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: What does the control offer before anything is typed?** → A: A first page of the concepts the field allows, in a stable order, rather than an empty list. The problem the issue names is the page loading a whole vocabulary up front, not a person being shown anything at all, and a small vocabulary stays browsable this way. Integrated into FR-003 and Edge Cases.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: What bounds a result set?** → A: A page. The endpoint answers with a bounded number of concepts and says whether more exist, and the control asks for the next page as the person keeps looking. A search for a single common letter across tens of thousands of concepts must cost the same as any other search, and returning every match would reproduce the problem the feature exists to remove one layer down. Integrated into FR-007 and Success Criteria.

### D5 — Ordering of results is stable, not relevance-ranked

**Status:** self-resolved.

FR-007 requires successive pages to neither repeat nor skip a concept, which needs a total order.
Relevance ranking — preferred-label matches before alternative ones, prefix before substring — is a
plausible improvement and is not required here: nothing in the issue asks for it, and it would make
the paging guarantee harder to state and to test. A stable order that a person can page through is
the guarantee this feature makes. If ranking is wanted, it arrives with R6 or R7, where searching
across vocabularies is the subject rather than a means.

**ADR:** none — local to this endpoint's ordering; R6/R7 own ranking if it is ever wanted.

### D13 — `Concept.label` is not indexed for this feature

**Status:** self-resolved, recorded under Article XIII.

A7 puts `ordering = ("label", "pk")` on the endpoint, the first ordering path anything has placed on
`Concept.label`. Article XIII requires the indexing choice to be recorded either way, so: **no index
is added.**

The reasons. Every request that reaches this ordering has already been narrowed by a declaration's
`limit_choices_to` and, in the typing case, by an `icontains` match over a joined label table — the
sort runs over a small remainder, not over the table. US-5's "tens of thousands" is a whole-database
figure, not a per-request one. And an index on `label` alone would not serve the ordering tuple
anyway; matching it needs a composite `(label, pk)`, which is a migration in a package that ships
none in this feature.

What would change it: a measured page-fetch cost on a real vocabulary, or a request path that orders
by `label` without narrowing first. R7 owns the scale work and is where a benchmark belongs. The
composite index is the answer if one is ever needed, not `db_index=True`.

**ADR:** none — an Article XIII record about one column and one ordering path. R7 owns the measurement that would change it.

## The restriction is derived, never received

From 011.

### D8 — Both request-controlled surfaces are closed explicitly, against the library's default

**Status:** self-resolved.

The view accepts `filter_by` and an ordering field from the request. Both are validated against an
allowlist — `allowed_filter_fields` and `allowed_ordering_fields` — and both allowlists default to
`None`, which the library treats as "check that the named field exists on the model" rather than
"refuse". A hand-edited request can therefore filter or order by any field on `Concept`, including
ones outside what the endpoint returns. No value leaks, because the response is built strictly from
the declared fields, but a filter that can be applied and observed is a boolean oracle over the
model.

Both are set to the empty list here. The library checks them with `is not None`, so `[]` genuinely
refuses rather than falling back to the open default — verified in the wheel at
`autocompletes.py:500` and `:696`, not inferred from the documentation. FR-006 says the restriction
comes from the declaration and not from the request, and leaving a second request-supplied filter
open would satisfy that requirement in the letter while breaking it in fact.

**Amended after design review:** the two refuse differently, and the test has to say so. A rejected
`f=` discards the whole result set — `_apply_filter_list()` returns `None`, `apply_filters()` turns
that into `queryset.none()` (`autocompletes.py:597-603`), and it runs before `search()` (`:392-396`),
so the empty set survives the rest of the pipeline. A rejected `ordering` leaves the results in the
view's own order. The original wording asked for both to be "unchanged from the same request without
them", which is true of the second and false of the first, and a test written to it would have failed
on a guard that was working correctly.

**ADR:** none — the concrete closing of this library's two allowlists; the rule it serves is recorded in docs/adr/0010-a-restriction-is-derived-on-every-path-not-carried-on-one.md.

### D11 — The field reference is a plain dotted path, not a signed token

**Status:** self-resolved.

The control tells the endpoint which declaration it is searching for, as
`<app_label>.<model>.<field_name>`. Signing it would make tampering pointless rather than merely
ineffective, and the temptation is real because the parameter is the obvious place for a trusted-input
mistake.

It is not taken. The reference carries no restriction — it names a declaration, and the restriction
is read from that declaration on the server. Altering it can only name a different declaration,
whose own restriction is then applied, or fail to resolve, which returns an empty page identical to
every other failure. There is nothing a signature would protect. It would add key rotation, a longer
address and a second failure mode to explain, in exchange for guarding a value whose alteration
already achieves nothing.

The reason to record this rather than simply not do it is that "the browser sends an identifier, so
sign it" is a reasonable-sounding review comment, and the answer is a property of FR-006's design
rather than an oversight.

**ADR:** none — its substance (the reference names a declaration, carries no restriction, and is deliberately unsigned) is recorded in docs/adr/0010-a-restriction-is-derived-on-every-path-not-carried-on-one.md.

### D12 — The form's validation queryset comes from the widget, not from the endpoint

**Status:** correction, found in design review.

The first draft of A6 carried the field's restriction in one place: a `field=` parameter the control
appends to its own search requests, resolved server-side into `limit_choices_to`. That covers
searching and nothing else, and the gap is not cosmetic — it would have made the feature unusable.

The library's field replaces its own queryset during `clean()` from `self.widget.get_queryset()`
(`forms.py:210-215`). The stock widget walks back to the endpoint through `LazyView`, which builds
its request from `get_current_request()` — the ambient request in thread-local storage
(`lazy_utils.py:117`, `middleware.py:38`) — or, with no middleware installed, from a synthetic proxy
request carrying no parameters at all. During a form POST the ambient request is the page's own
submission, whose `GET` is empty under either branch. A6's fail-closed refusal, written for a
tampered reference, would therefore have been the state on *every* submission, and
`ModelChoiceField.to_python()` raises `invalid_choice` against an empty queryset. Nobody could have
saved a form.

The fix separates the two paths rather than making the reference reach further. This package's widget
overrides `get_queryset()` to build the restriction directly from the model field instance
`formfield()` already holds. Nothing is read from the request on that path, so FR-006 holds there by
construction, and it now holds on the write path as well — which the search-only design never did.
This is also what Django's unmodified `formfield()` does with `limit_choices_to`, so the behaviour
restored is the ordinary one rather than a new rule.

Two consequences are carried, not absorbed. Narrowing the widget's `get_queryset()` also narrows how
already-attached concepts are resolved for display (`widgets.py:965`), so FR-008 now needs an
explicit `_get_selected_options()` override — moved from a contingency in T009 to required work.
And T004 gains the assertion that would have caught this: submit a legitimate concept and confirm
the form saves.

The general shape is worth keeping. A restriction carried on the request path is invisible to every
other path, and a fail-closed default turns that invisibility into a total outage rather than a
quiet hole. The design review found it by reading the library's `clean()` rather than its documentation.

**ADR:** docs/adr/0010-a-restriction-is-derived-on-every-path-not-carried-on-one.md

From 019.

### D6: The test that ignored `vocabulary=` beside a field is rewritten

**Decision:** `TestConceptAutocompleteRestrictionFromDeclaration::test_the_request_naming_a_different_vocabulary_directly_is_ignored` becomes `test_a_vocabulary_the_field_does_not_declare_never_widens_it`. The same request (a field declared for rock types, a mineral vocabulary named) now returns nothing, not the rock concept.

**Why:** FR-014 and ADR 0029 make the endpoint read `vocabulary=` on top of a named field's restriction. The old assertion said the endpoint never reads it, which no longer holds. Its point, that a request can't reach concepts outside the declaration, still holds and is what the rewritten test asserts.

**Revisit if:** the endpoint ever lets a request name a vocabulary in place of a field's restriction, not inside it.

**ADR:** docs/adr/0029-a-search-may-name-a-vocabulary-when-no-field-is-named.md

## The admin offers no way to create, change, delete or view a concept

From 012.

### Clarification, session 2026-08-13 (intake)

- **Q: On a consuming model's admin page, should the concept field offer Django's "create a new related record" affordance?** → A: No. The control is selection-only. Django's admin normally puts an add button beside a foreign-key field, and a change button beside a chosen record, so that a person filling in a form can create or edit the related record in a popup. A controlled vocabulary stops being controlled the moment someone entering a sample record can invent a concept mid-form, and concepts arrive by importing a published vocabulary. The affordance is absent by default because this package registers nothing in the admin, so the requirement is a forward-looking one: it stays absent in a project that registers the package's own models. Integrated into FR-004 and User Story 2.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: Does "selection-only" cover the view and delete affordances as well as add and change?** → A: Yes, all four. Django's related-field wrapper offers add, change, delete and view as one set, and the reasoning that removes the first two removes the second two: deleting a shared concept from the page of a record that merely references it is worse than creating one, and a view affordance points at an admin page for the concept that is not this feature's to design. A person who wants to read a concept's definition is served by the browsing interface R6 brings, not by a popup onto an editing form. Integrated into FR-004 and Edge Cases.

### Clarification, session 2026-08-14 (design review)

- **Q: Does FR-004's refusal of the view affordance reach a field the admin renders read-only?** → A: No, and it cannot. A read-only field is excluded from the form, so no form field and no widget is built for it, and the mechanism that declines the admin's related-object wrapper never runs. Django's `AdminReadonlyField` renders a single-value relation as a link to that record's own admin change page, falling back to plain text only while the model is unregistered. No package can decline that. The requirement is therefore scoped to the editable control, which is what "selection-only" was about: a read-only field offers no selection at all, and following a link to a concept's own page is not authoring one from a data-entry form. A read-only many-to-many field is unaffected either way — Django renders it as plain text. Integrated into FR-004 and FR-008.

### D1 — The related-object affordances are refused, not merely absent
**Ambiguous**: Django's admin wraps a foreign-key or many-to-many field in a wrapper that offers to
add, change, delete and view the related record. It renders those buttons only when the related
model is registered in the admin and the person holds the matching permission, so today the
question is invisible: this package registers nothing, and the buttons never appear. It would have
been possible to write the specification to describe today's behaviour and say nothing.

**Chosen**: the specification requires the affordances to be absent *whatever* is registered, and
tests must prove it with the concept model registered and a superuser signed in.

**Why defensible**: the curator interface (R5) is an Essential goal in the same milestone. When it
registers the concept model, every consuming project's data-entry page would grow a "create a
concept" button, with no code changed anywhere and nobody looking. A requirement that only holds
because a precondition happens to be false is not a requirement, and the failure would arrive
inside an unrelated feature. This is the FR-004 / User Story 2 pair.

**ADR:** docs/adr/0011-a-concept-is-chosen-in-the-admin-never-created-there.md — the standing rule and its mechanism.

### D2 — The scope of "selection-only" covers all four affordances
**Ambiguous**: the maintainer's decision named creating a concept. The wrapper offers four things.

**Chosen**: none of the four render.

**Why defensible**: delete is strictly worse than add — removing a shared concept from the page of
a record that merely references it damages every other record using it, and the package's own
delete protection exists precisely because that must not be easy. Change has the same shape one
step down: editing a shared label from a data-entry form is authoring. View is the only benign one,
and it is refused for a different reason rather than a safety one: it opens the admin's own change
form for the concept, which is R5's to design and does not exist, and reading a concept's
definition is what the browsing interface in R6 is for. Shipping three of four and leaving one
pointing at a page that does not exist yet would be worse than a clean rule.

**ADR:** none — the scope of the rule graduated in docs/adr/0011-a-concept-is-chosen-in-the-admin-never-created-there.md, recorded there rather than as a second ADR.

### D9 — The form field declines the admin's wrapper, rather than a project applying a mixin
**Ambiguous**: FR-004 says a consuming model registered with a `ModelAdmin` that declares nothing
gets no related-object affordances. Django wraps every foreign key and many-to-many field in
`RelatedFieldWidgetWrapper` at `django/contrib/admin/options.py:193`, unconditionally, and offers no
hook to decline it. Three ways out were considered.

**Chosen**: the form field owns its `widget` attribute, so its setter unwraps a
`RelatedFieldWidgetWrapper` back to the widget inside it. Prototyped and measured before this plan
was written (`research.md` R2): both fields come back unwrapped through the admin, and a plain
`ModelForm` outside the admin is unchanged.

**Why defensible**: it satisfies the requirement with no project action, no patch to Django, and no
new public surface. The alternatives each fail something:

- *A `ModelAdmin` mixin the project applies.* Contradicts FR-001, and its failure mode is silence —
  a project that leaves it out gets the affordances back with nothing to notice.
- *Replacing `ModelAdmin.formfield_for_dbfield` at app-ready.* A monkey patch on a core Django
  method, affecting every field on every model in the project, to change the behaviour of two. Fails
  Article II and Article III, and a library that does this is a poor citizen in someone else's
  project.

The cost is honest and recorded in `plan.md` Risks: the setter depends on Django assigning to that
attribute. The tests assert the absence of the four links in rendered output rather than the
mechanism, so a future Django that built the wrapper differently fails a test rather than drifting.

**ADR:** docs/adr/0011-a-concept-is-chosen-in-the-admin-never-created-there.md — the mechanism half of that decision.

### D10 — The conditional admin import lives in `controlled_vocabularies/admin.py`
**Ambiguous**: FR-006 forbids importing `django.contrib.admin` at startup, but the setter in D9 has
to know what a `RelatedFieldWidgetWrapper` is.

**Chosen**: a module named `admin.py` holding one lookup function that resolves the class lazily and
returns `None` when the admin is not installed. It registers nothing.

**Why defensible**: it keeps an admin-only import out of `forms.py`, which otherwise has nothing to
do with the admin, and it gives `tests/test_admin.py` a source module to mirror under testing standard §4.

*Corrected at the design review (DR-005).* The original rationale claimed that Django's
`AdminConfig.ready()` autodiscovery is what makes the module conditional. It is not: `forms.py`
calls the lookup on every render, so any project rendering a concept field imports this module
whether or not the admin is installed. **FR-006 is satisfied by the function importing
`django.contrib.admin` only when it is among the installed applications**, and the test asserts
`django.contrib.admin` is absent from `sys.modules` rather than that this module is. The module is
still the right home; the reason was wrong.

**ADR:** none — module placement in service of 0011-a-concept-is-chosen-in-the-admin-never-created-there and docs/adr/0013-the-django-admin-stays-an-optional-dependency.md; the constraint lives in the ADR, not the file it happens to sit in.

### D14 — FR-004 is scoped to the editable control, not to read-only presentation
**Raised by**: the design review, finding DR-001, verified against Django 5.2.16 before it was
acted on.

**The problem**: FR-004 as gated said no add, change, delete or view affordance "whether or not the
package's own models are registered in the admin and whatever permissions the person holds". A field
the admin renders read-only is excluded from the form, so no form field and no widget is built for
it and the D9 setter never runs. `AdminReadonlyField.contents()`
(`django/contrib/admin/helpers.py:294-298`) routes a read-only single-value relation through
`get_admin_url` (`helpers.py:251-264`), which reverses `admin:<app>_<model>_change` and returns a
link, falling back to plain text only while the model is unregistered. No package can decline that.
Left unnoticed, the requirement would have passed its tests today and started rendering a link the
moment R5 registers `Concept` — precisely the latent activation D1 exists to forbid.

**Chosen**: amend FR-004 to govern the control, and state in FR-008 that read-only presentation is
Django's own, including the link it renders once the model is registered. A read-only many-to-many
field is unaffected either way: `helpers.py:293` renders it as `", ".join(map(str, value.all()))`,
with no link.

**Why defensible**: "selection-only" was a decision about what a person entering a record can do to
the vocabulary from that page. A read-only field offers no selection at all, and following a link to
a concept's own admin page is not authoring one from a data-entry form — what happens on that page
is governed by the concept permissions the project grants. The alternative readings were both worse:
leaving FR-004 as written makes it a requirement no implementation can satisfy, and suppressing the
link would mean overriding admin internals for every consuming project to remove a read-only
hyperlink.

**Status**: this narrows a requirement the maintainer approved, so it is raised explicitly when the
plan was put to the maintainer rather than absorbed quietly, and it is called out again before merging.

**ADR:** none — a boundary of docs/adr/0011-a-concept-is-chosen-in-the-admin-never-created-there.md, stated in that ADR's Decision.

## A read-only field in the admin

From 012.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: What happens where the admin shows the field read-only?** → A: The concept is shown by its preferred label and no control renders, which is what a read-only field means. The feature adds no editing surface where the admin has decided there is none, and the same holds for a person whose permissions give them view access to the page but not change access. Integrated into FR-008 and Edge Cases.

### D6 — Read-only presentation renders no control
**Ambiguous**: what a field in the admin's read-only list, or a page a person may view but not
change, should show.

**Chosen**: the concept's preferred label, no control.

**Why defensible**: it is what read-only means, and the alternative — a disabled control — invites
a person to type into something that cannot accept a change. The label is also the correct value to
show, because the field's readback is already part of the delivered contract.

**ADR:** none — a boundary of docs/adr/0011-a-concept-is-chosen-in-the-admin-never-created-there.md, stated in that ADR's Decision.

## A project's own declaration in the admin

From 012.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: When a project declares `autocomplete_fields`, `raw_id_fields` or a widget of its own for the field, what happens?** → A: The project's declaration wins, silently. This package supplies a default, and a default that argued with an explicit instruction would be a bug rather than a safeguard. No warning is raised, because nothing is wrong: a project that has asked for the admin's own autocomplete has asked for it. The one thing this feature owes such a project is that nothing breaks: the field, its vocabulary constraint and its delete protection are unchanged whichever control renders. Integrated into FR-005 and User Story 4.

### D3 — An explicit `ModelAdmin` declaration wins silently
**Ambiguous**: a project naming the field in `autocomplete_fields` gets the admin's own autocomplete
instead of this package's control. That could be treated as a mistake worth reporting — the project
is passing up the feature — or as an instruction.

**Chosen**: an instruction. It wins, and nothing is reported.

**Why defensible**: Article II. A default that cannot be escaped is not a default, and a project
adopting the package should never have to audit its existing `ModelAdmin` classes first. The admin's
own autocomplete is a legitimate thing to want, and a warning that fired on a correct configuration
would be noise in `manage.py check` — the same channel the package uses for the three wiring
entries that genuinely are missing when it reports them. Diluting that channel costs more than the
warning could return.

**ADR:** docs/adr/0012-an-explicit-declaration-wins-and-nothing-is-reported.md

### D26 — the CHANGELOG's override sentence excludes `readonly_fields` from the no-affordance claim
**Decision**: T017's CHANGELOG entry originally read "`autocomplete_fields`, `raw_id_fields`, a
form's own declared widget, and `readonly_fields` still work as they would for any other related
field, each keeping the same no-affordance and validation guarantees." Corrected in a later wording
pass to attribute those guarantees to the first three only.

**Why**: the sentence contradicted FR-008 and the README's own read-only paragraph. Django renders
a read-only single-value relation as a link to that record's admin change page
(`django/contrib/admin/helpers.py`, `AdminReadonlyField`), which this package neither adds nor
suppresses — so a read-only concept field does carry a view affordance of a kind. A read-only field
is also excluded from the form entirely, so it is not validated at all and "the same validation
guarantees" is wrong for it too. The README already stated both facts correctly; only the CHANGELOG
generalised past them.

**Revisit if**: R5 registers `Concept` behind a curator-only permission and the read-only link
becomes reachable in a way that warrants documenting on its own.

**ADR:** none — a documentation correction restoring what docs/adr/0011-a-concept-is-chosen-in-the-admin-never-created-there.md and docs/adr/0012-an-explicit-declaration-wins-and-nothing-is-reported.md already state.

## Inline rows in the admin

From 012.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: Do inline forms get the control, including rows added after the page loads?** → A: Both, and the second is the load-bearing half. A consuming model is at least as often edited as an inline of something else as it is on its own page, and the admin builds a new inline row in the browser by copying a hidden template row. A control that worked only in the rows rendered by the server would appear to work, then fail on exactly the row someone was adding — a quiet half-feature. Integrated into FR-003 and User Story 3.

### D4 — Inline rows added in the browser are in scope
**Ambiguous**: the issue says "admin add and change pages". An inline row created by clicking "Add
another" is neither, strictly — it is a copy of a hidden template row, made in the browser after
the page was delivered.

**Chosen**: in scope, and called out as a requirement of its own (FR-003).

**Why defensible**: excluding it produces a feature that demonstrates correctly and fails in use.
The rows rendered with the page are the records that already exist; the row someone adds is the one
they are entering. A control that initialises only at page load leaves an inert box in exactly the
place the person is working, and this is the single most common way a search-as-you-type control
integrated into the admin goes wrong. Naming it in the specification makes it a tested behaviour
rather than a discovered defect.

**ADR:** none — a scope call for this feature's user stories; nothing downstream inherits it.

### D12 — The inline script's browser behaviour is a documented manual check, not a test
**Ambiguous**: US-3 requires a row added by "Add another" to carry a working control. That is
browser behaviour, and this package has no browser test harness.

**Chosen**: assert everything provable server-side — the asset ships, both widgets carry it in their
media, the empty-form row renders a select with a registered configuration, the event name and the
id substitution match what Django emits, and a parent POSTed with a new inline row saves its
concept. The click itself is a manual check, written down as one.

**Why defensible**: adding Playwright or Selenium to a Django library for one story is a
runtime-scale dependency against Article VII, and a browser suite is infrastructure that then has to
be maintained and run in CI for every future feature. Recording the gap is honest; claiming coverage
that does not exist is the failure this avoids. If a second browser-dependent story arrives, the
harness becomes justified and this decision is the evidence for it.

**Manual check (T010)**: in a project with the admin installed and a `ModelAdmin` carrying a
`ConceptField`- or `MultiConceptField`-consuming inline (`TabularInline` or `StackedInline`), on the
parent's change page:

1. Click "Add another" below the inline. The new row must render as the search-as-you-type control
   — a text box you can type into and pick a result from — not a bare `<select>` listing every row
   in the vocabulary (the failure `research.md` R4 describes: the browser JS never initialises the
   clone).
2. Type into it and confirm results arrive from the autocomplete endpoint (network tab: a request to
   the field's own autocomplete URL, not a 404 or no request at all), restricted to the row's own
   declared vocabulary.
3. Pick a result, save the parent, and confirm the row persists holding it (the server-side half —
   T011 — proves the save always works; this step proves the browser-added row actually reaches the
   POST with the right value, not just that the control renders).
4. Repeat against an inline whose formset starts with **no saved rows** (`extra = 0`, no existing
   children) — the exact configuration `research.md` R4 measured the library's own fallback failing
   on. The first row added on the page must behave identically to step 1.
5. Confirm no error appears in the browser console on either add, and that adding a second row after
   the first works the same way (the template row `concept-inline.js` reads from is never consumed —
   it stays available for every subsequent "Add another" click).

A failure at step 1 or 4 with no console error most likely means `concept-inline.js` isn't loading —
check the rendered page's `<head>` for a `<script>` tag referencing it (declared on both widgets'
`Media`, T010) before assuming the listener itself is wrong.

**ADR:** none — a test-coverage boundary local to this feature, recorded in plan.md Risks.

### D27 — an added inline row discards the control markup its clone brought with it
**Raised by**: the code review, finding ADMIN-002 — `concept-inline.js` shipped with no executed
verification of any kind, and D12's manual check had never been run. Running it found this.

**The problem**: the empty-form template row is initialised on page load like every other row, so
its rendered `.ts-wrapper` — the visible search control — is part of what Django's `inlines.js`
clones, and Django then rewrites `__prefix__` to the new row number inside it. The added row
therefore arrives already carrying an inert copy of the control, complete with duplicate element
ids, before this script initialises the real one. Measured against Django 5.2.16 and
django_tomselect 2026.6.2: two `.ts-wrapper` elements in the new row's cell, both visible, both
holding an input with `id="id_specimens-1-rock_type-ts-control"`. `initialize`'s own destroy step
does not reach the copy, because there is no TomSelect instance behind it — it is markup only.

**Chosen**: before initialising, remove every `.ts-wrapper` that is a sibling of the select and is
not the wrapper of a live instance, then initialise as before.

**Why defensible**: the clone is markup with no owner, and the row is new, so nothing can be
depending on it. Guarding on the live instance's own wrapper keeps the function correct if
django_tomselect's `MutationObserver` fallback reaches the row first — that wrapper is left alone
and `initialize` destroys it through the library's own path.

**Not tested**: the fault and the fix are both invisible to a server-side test — the double control
exists only in the cloned DOM. D12's boundary is unchanged, and this is the second thing that
boundary has cost. Recorded as evidence toward a browser harness.

**ADR:** none — an implementation detail of FR-003, inside a decision (D12) that already stands.

## The admin stays optional

From 012.

### Clarification, session 2026-08-13 (coverage scan)

- **Q: Does the package now require `django.contrib.admin`?** → A: No. A project consuming vocabularies without ever enabling the admin must be unaffected: nothing this feature adds may be imported at startup in a way that assumes the admin is installed, and the existing system checks must not start reporting on it. The behaviour must also reach a project that runs its own `AdminSite` rather than the default one, because a custom site is ordinary Django and a feature that only worked on the default would fail silently on it. Integrated into FR-006, FR-007 and User Story 5.

### D5 — The admin remains an optional dependency
**Ambiguous**: whether the package may now assume `django.contrib.admin` is installed.

**Chosen**: it may not. Nothing added by this feature may be imported at startup in a way that
requires the admin, no check may report on it in a project that does not have it, and the behaviour
must equally reach a project running its own `AdminSite`.

**Why defensible**: the consumption fields are for any Django project, and the admin is an optional
application in Django's own layering. A package that made it mandatory would break projects that
never asked for the feature, at startup rather than on a page. The custom-site half is the same
argument in the other direction: a feature wired only to `django.contrib.admin.site` would appear
to work in the test project and silently do nothing in a project that runs its own site, which is
common in exactly the research-infrastructure projects this package targets.

**ADR:** docs/adr/0013-the-django-admin-stays-an-optional-dependency.md

### D13 — The test project gains the admin, and the no-admin case is proven out of process
**Ambiguous**: FR-001 through FR-008 need `django.contrib.admin` installed in the test project, and
FR-006 needs a project without it to be unaffected. One settings module cannot be both.

**Chosen**: `tests/settings.py` gains the admin and the five applications and middleware its own
system checks require. FR-006 is proven by `tests/settings_no_admin.py` exercised through
`django-admin check` in a subprocess.

**Why defensible**: `tests/test_checks.py` already runs `django-admin` in a subprocess for exactly
this shape of assertion, so the idiom is the repo's own rather than invented for this feature. The
alternative — running the whole suite twice under two settings modules — doubles CI time to prove
one negative.

**ADR:** none — test-harness structure serving docs/adr/0013-the-django-admin-stays-an-optional-dependency.md.

### D23 — `_run_django_admin` gains a `settings` parameter, and one file joins its list
**Decision**: `tests/test_checks.py:_run_django_admin()` gains a `settings: str = "tests.settings"`
keyword parameter, threaded into `DJANGO_SETTINGS_MODULE`. Every pre-existing call site is
unaffected — the default reproduces exactly what the hardcoded value did. `tasks.md` T014 named this
change explicitly and asked for it to be recorded here (constitution Article I); the task's
own note on the subprocess helper repeats the same instruction.

A second file joins T014's list beyond the two `tasks.md` names (`tests/settings_no_admin.py`,
`tests/test_checks.py`): `tests/urls_no_admin.py`. `tests/settings.py`'s `ROOT_URLCONF` points at
`tests.urls`, which mounts `admin.site.urls` unconditionally — reusing it for the no-admin settings
module resolves that path lazily but still walks it while building `URLResolver.app_dict`, which
constructs `AdminSite`'s default site and imports `django.contrib.admin` regardless of which route is
being reversed. That would fail the FR-006 proof for a reason having nothing to do with the feature.
`tests/urls_no_admin.py` mounts only `controlled_vocabularies.urls` — what a project without the
admin actually has mounted — and `tests/settings_no_admin.py`'s `ROOT_URLCONF` names it instead.

**Why defensible**: both changes are the minimum needed to make the acceptance-named files work at
all; neither widens what T014 proves. The `settings` parameter is additive and backward-compatible
(a `str` default, not a behavior change for any existing caller). The extra urlconf module is a test
fixture, not production code, and follows the same convention `tests/urls.py`'s own docstring already
states — the admin mounted only where a project would actually mount it.

**Revisit if**: a later story needs the no-admin urlconf to carry more than the one route — at that
point `tests/urls_no_admin.py` grows with it, unrelated to this decision.

**ADR:** none — a test-helper signature, backward-compatible and local.

## What the admin work left out

From 012.

### D7 — The changelist is excluded
**Ambiguous**: whether searching or filtering a consuming model's admin list page by concept
belongs here.

**Chosen**: no. The specification says so explicitly rather than leaving it unstated.

**Why defensible**: the issue names the add and change pages. A filter sidebar over a vocabulary of
tens of thousands of concepts is the same problem this feature exists to solve, one page along, and
it would need its own decisions about what a filter offers before anything is typed. Leaving it
unstated would have invited it into the implementation as an obvious extra.

**ADR:** none — a scope boundary of this feature; the changelist is a later question, not a standing constraint.

### D8 — No admin-specific endpoint, and no second copy of the search rules
**Ambiguous**: the admin could plausibly have justified its own search view, closer to the admin's
own autocomplete conventions.

**Chosen**: it reuses the delivered endpoint unchanged.

**Why defensible**: Article III. Every rule about what a typed string matches, what a result shows,
how results are bounded and where the restriction comes from was settled in #88 and is enforced in
one place. A second endpoint would be a second copy of the security-relevant rule that the
restriction is derived from the field declaration rather than taken from the request, which is the
rule Article V cares about most here. One endpoint, one place to get that right.

**ADR:** none — reuses the endpoint and the restriction-derivation rule already recorded in docs/adr/0010-a-restriction-is-derived-on-every-path-not-carried-on-one.md; this feature added no new stance.

## The admin's multi-select help text

From 012.

### D11 — ~~The many-to-many field ignores the admin's appended help text~~ *(superseded by D15)*
**Ambiguous**: `formfield_for_manytomany` appends *Hold down "Control", or "Command" on a Mac, to
select more than one.* to the help text of any `SelectMultiple`. Measured on `Outcrop.minerals`
(`research.md` R3). The instruction is false under this control.

**Chosen**: the multi-value form field keeps the help text it was constructed with and ignores a
value that merely appends to it.

**Superseded by D15 at the design review, before anything was built.** The rule stated here cannot
deliver the behaviour, and the rule that could is worse than the problem. The text is kept as the
record of what was considered.

**Why it looked defensible**: it is the same shape as D9 — the admin mutates an attribute after
`formfield()` returns, and the field owns the attribute. Matching the appended sentence is not needed, and would
be fragile because the string is translated. Rejected: setting `allow_multiple_selected = False` on
the widget, which would suppress the message but also stop `Select.get_context` emitting the
`multiple` attribute, so a real multi-select would stop being one.

**ADR:** none — struck within the feature and never implemented; there is no decision left to abide by.

### D15 — The admin's false multi-select instruction is left alone
**Raised by**: the design review, finding DR-002.

**The problem**: `formfield_for_manytomany` appends *Hold down "Control", or "Command" on a Mac, to
select more than one.* to a many-to-many field's help text. It is false under this control. D11
planned to suppress it. Two things are wrong with that. No FR or SC asks for it — FR-010's
enumerated guarantees are the vocabulary constraint, the delete protection, the required rule and
the readback, none of which is help text. And the rule cannot work: `options.py:337-341` *replaces*
rather than appends when the field has no help text of its own, so ignoring appends leaves the
sentence in place; the rule that would catch both — freezing `help_text` after construction — also
silently ignores the ordinary `self.fields[…].help_text = …` a consuming project writes in its own
`ModelForm.__init__`.

**Chosen**: drop the production change and the task. The sentence stays, as Django's behaviour
rather than this package's.

**Why defensible**: it is a cosmetic defect with no requirement behind it, and every mechanism for
removing it costs a real guarantee or does not work. Dropping it also removes the only reason two
stories had to edit `forms.py`, which is why the design review's own asymmetric bar treats
work-removing findings as cheap. Carried forward as a candidate follow-up issue, where it can
be judged on its own rather than smuggled into a feature about affordances.

**ADR:** none — a dropped task carried as a follow-up, not a standing rule.

## Choosing concepts from several vocabularies in one field

From 019.

### Clarification, session 2026-12-03 (from the prototype)

- **Q: Does the package style the boxes?** → A: No. It draws plain markup and makes the mechanics work: which vocabulary a box searches, what it saves, where its errors go. A project styles the markup or overrides its template, and a form library such as django-mvp-forms supplies styled boxes. Integrated into FR-011.

### Clarification, session 2026-12-03 (from the prototype)

- **Q: How does a developer change one box?** → A: By declaring that box's form field, keyed by its vocabulary, the way Django's `MultiValueField` takes its sub-fields. One way covers how many concepts the box takes, its label, its help text, whether it is required and its widget. A box the developer does not declare takes everything from its vocabulary. Integrated into FR-004 to FR-008.

### Clarification, session 2026-12-03 (from the prototype)

- **Q: What is a box's help text when the developer gives none?** → A: The vocabulary's definition. Django's default help text is the empty string, so the empty string means "use the definition". `help_text=False` shows none. Integrated into FR-006.

### Clarification, session 2026-12-03 (from the prototype)

- **Q: Where does an error about one box show?** → A: Under that box, not at the top of the field, and once. An empty required box names itself: "Choose a concept in Main method." Integrated into FR-008 and FR-009.

### Clarification, session 2026-12-03 (coverage scan)

- **Q: Is the field tied to a model field?** → A: No. A developer declares it on a form under the name of the model field it fills. On a model form it finds that model field by name, saves to it, and reads its existing restriction. On a plain form it returns the chosen concepts. Integrated into FR-001 and FR-003.

### Clarification, session 2026-12-03 (coverage scan)

- **Q: A record already holds concepts no box can show. Does saving the form drop them?** → A: No. A box can only remove what it shows, so concepts from a vocabulary the form does not list, and every concept after the first in a box that takes one, are saved back unchanged. Integrated into FR-010.

### Clarification, session 2026-12-03 (coverage scan)

- **Q: The model field accepts only some vocabularies, and the form lists another. What happens?** → A: The box offers nothing, so no form can fail on save, and `manage.py check` warns the developer, naming the form, the vocabulary and the model field. A warning rather than an error, because the form still works for every other box. Integrated into FR-012.

### Clarification, session 2026-12-03 (coverage scan)

- **Q: Does a required box stop the form in the browser?** → A: No. The search box hides the element the browser would check, so a browser check stops the form with nothing on screen. The field reports the empty box when the form is submitted. Integrated into FR-009.

### Clarification, session 2026-12-03 (coverage scan)

- **Q: Is a vocabulary the database doesn't hold refused?** → A: No. Forms are built when a project's code is imported, before any vocabulary can be, so refusing would stop a fresh install starting. The box is labelled with the URI and offers nothing. Integrated into FR-013.

### Clarification, session 2026-12-03 (coverage scan)

- **Q: When is the whole field required?** → A: When any of its boxes is, unless the developer says otherwise. When every box is empty and the field is required, the field reports it in Django's usual way, at the field. Integrated into FR-007.

### D1: The field is declared, never built by a model field

A model field's form field is built from the model field alone, which cannot know which vocabularies a particular form wants a box for or how each box behaves. The field is therefore declared on the form, the way a developer overrides any model form field. This also leaves every existing form unchanged.

**ADR:** none — the how-to page says how to declare the field, and no other code builds on the choice

### D2: Sub-fields, not sub-widgets

The maintainer chose Django's `MultiValueField` shape: a developer passes a form field per box. A field carries a label, help text, `required`, error messages and a widget, which is everything a box needs, so one argument covers every way a box can be changed. Passing widgets would have needed a separate argument for each.

**ADR:** none — it follows Django's own `MultiValueField` shape, so a reader expects it

### D3: Box errors leave the field's own error list

Django collects a `MultiValueField`'s sub-field errors onto the field, where they read as belonging to the group. The field raises each box's error with its own code, keeps it for the box to draw, and the field's bound field leaves errors with that code out of its own list. `form.errors` still holds them, so the form is invalid and code that reads errors still sees them.

**ADR:** none — local to this feature, nothing downstream inherits it

### D4: No `required` attribute on a box

The search widget hides the `<select>` it fills. A browser refuses to submit a form with an empty required control it cannot show, and shows nothing. The field reports an empty required box on submission instead.

**ADR:** none — local to this feature, nothing downstream inherits it

### D5: Design review outcomes

- The test file is `tests/test_forms.py`, mirroring `forms.py`.
- Screen-reader state reaches the control a person uses through a few lines of script, since Tom Select copies only `aria-label` from the select it hides.
- Searching by vocabulary with no field named is recorded in a new ADR, because it changes ADR 0008's rule for this one case.
- `kept` is worked out at clean time, so drawing a form runs no extra query.
- The definition is read through the existing reading-language helper.
- W006 sees only forms imported by the time checks run. FR-012 doesn't say so. It is a limit of what a check can read, not a change to what the field does, so it is documented in the how-to rather than put back to the maintainer.

**ADR:** docs/adr/0029-a-search-may-name-a-vocabulary-when-no-field-is-named.md

### D7: The reading-language rule lives once, in the core

**Decision:** `entries_in_reading_language` in the private module `controlled_vocabularies/_language.py` chooses the entries by the active language, then the vocabulary's default language, then the entries with no language. `ConceptScheme.definition()` calls it, and `PropertyRows.in_reading_language` delegates to it.

**Why:** `tests/test_ui/test_architecture.py` forbids any core module importing `controlled_vocabularies.ui`, so the rule cannot live in the UI package and be called from the model. Placing it in a private core module lets both callers share it without adding to the package's public surface, and `PropertyRows.in_reading_language` keeps its signature and tests.

**ADR:** none — local to this feature, nothing downstream inherits it

### D8: The demo seeds four vocabularies, and two demo tests say so

**Decision:** `seed_demo` loads the two new vocabularies the dataset pages use, so `tests/test_demo/test_seed.py` expects four vocabularies and `tests/test_demo/test_demo.py` finds the imported one by name. The mistaken form on the methods page is built when the page asks for it, so the demo's own system checks stay silent.

**Why:** Both tests assumed the demo held exactly two vocabularies, which this feature changes by design. No assertion was weakened. A form declared at import would make every start of the demo print W006.

**Revisit if:** the demo's seed is split per page.

**ADR:** none — it concerns the demo only

## Tests and the way the admin work was done

From 012.

### D16 — Stories are built one after another on the feature branch
**Raised by**: the design review, finding DR-003.

**The problem**: the task list had six stories and four shared files. `tests/test_admin.py` is
touched by every story, `controlled_vocabularies/forms.py` by two, `tests/test_forms.py` by two, and
`tests/testapp/admin.py` by three. The dependency section recorded one of those collisions and then
declared the rest independent.

**Chosen**: the stories are built one after another on the feature branch, not in parallel worktrees, and the
full collision list is written into `tasks.md` so the ordering is a stated constraint rather than an
accident.

**Why defensible**: building stories in parallel is not something this feature needs. Four
worktrees each creating their own version of a test module that does not exist at the base is a
four-way conflict at convergence, which costs more than the wall-clock it would have saved.

**ADR:** none — a run-process choice; nothing in the codebase inherits it.

### D17 — One pre-existing test modified: the middleware check no longer empties `MIDDLEWARE`
**Article I requires this to be recorded before the change stands.**

`tests/test_checks.py::TestTheMiddlewareCheckReachesManageCheck::test_the_missing_middleware_is_reported_by_manage_check`
ran `call_command("check")` under `override_settings(MIDDLEWARE=[])`. Once T001 installed
`django.contrib.admin`, an empty middleware list trips the admin's own `admin.E4xx` checks and the
command raises before the assertion is reached.

**Changed to** dropping only `django_tomselect.middleware.TomSelectMiddleware` from the configured
list, leaving the rest in place.

**Why this is not weakening the test**: its stated subject is that `controlled_vocabularies.W004`
is registered and reaches `manage.py check`. Removing exactly the middleware the check is about
proves that more precisely than emptying the list did — the old form could have passed for reasons
other than the one it names. Nothing about the assertion changed, and the test fails if the check is
unregistered or stops firing.

**Not changed**: the sibling tests that call `check_tomselect_middleware_installed()` directly under
`MIDDLEWARE=[]`. They never reach the admin's checks, so they still exercise the empty case.

**ADR:** none — narrowing one test fixture, local to this feature.

### D18 — The test project's setup was written directly rather than built as a story
Foundational, not a story: settings entries, a URL mount and three bare `ModelAdmin` registrations,
with no design content and nothing to decide. The process allows writing work of this shape directly
provided the reason is recorded, and this is the record. Every
story from US-1 onward went through the full story process.

**ADR:** none — a run-process choice; nothing in the codebase inherits it.

### D19 — The refusal tests assert on the errored field, not on message text
**Decision**: `tests/test_admin.py::TestAdminSubmissionSavesAndFieldRulesStillBite`'s two
foreign-vocabulary tests assert `'id="id_rock_type_error"' in content` / `'id="id_minerals_error"'
in content`, not any particular error string.

**Why**: a first draft asserted `"is not a valid concept" in content` — the wording of
`ConceptField.validate()`'s model-level custom message (`fields.py:215`). Run against the real
admin POST, it failed: the actual rendered text is Django's own generic `ModelChoiceField` message,
"Select a valid choice. That choice is not one of the available choices." The refusal happens at
the form field's own level first — the widget's `get_queryset()` is already narrowed to the
declared vocabulary (the same mechanism `tests/test_forms.py::TestConceptFieldSubmissionSurvives`
proves is what lets a *legitimate* concept survive), so `ModelChoiceField.clean()` rejects the
foreign pk before `Model.full_clean()` and the field's own custom message are ever reached. This
matches the existing suite's own restraint: `test_forms.py`'s equivalent tests assert
`"mineral" in form.errors`, never the message text, for the same reason.

**Revisit if**: a future story moves the restriction from the widget's queryset to model-level
validation only (so the custom message becomes reachable from a form submission) — then these
tests' assertions should tighten to match, per the testing rule to assert outcomes.

**ADR:** none — a test-authoring detail sealed inside two test functions.

### D20 — `# type: ignore[misc]` on both field classes, not a restructure
**Decision**: `ConceptChoiceField` and `MultiConceptChoiceField` each carry `# type: ignore[misc]`
on their class line, immediately after adding `_DeclinesAdminRelatedWrapper` as their first
base (T006).

**Why**: mypy validates the full inherited MRO whenever a class lists more than one explicit
base, and doing so here surfaces a pre-existing conflict between `django_tomselect`'s own
`BaseTomSelectModelMixin` and Django's `ModelChoiceField` over `queryset`/`to_field_name` — a
third-party inconsistency with nothing to do with this mixin, invisible before this task only
because both field classes previously listed a single base (`TomSelectModelChoiceField`), which
never triggers the check. Confirmed by reverting the mixin and re-running mypy: the errors
disappear with it, on the unmodified base branch.

**Revisit if**: `django_tomselect` fixes the underlying conflict upstream, or mypy's own
handling of transitively-inherited base conflicts changes — either would make the ignore
comments stale, and `mypy --warn-unused-ignores` would then flag them.

**ADR:** none — a local annotation working around a third-party type conflict.

### D21 — US-3's inline registrations and factory live outside `tasks.md`'s file list
**Decision**: `Locality` (the parent model, with its own `ConceptField`) and the `locality`
foreign key on `Specimen` are declared in `tests/testapp/models.py` as `tasks.md` T008 names, but
the `TabularInline`/`StackedInline` registrations are on dedicated sites in `tests/test_admin.py`,
not in `tests/testapp/admin.py`. `LocalityFactory` was added to `tests/factories.py`, a file
`tasks.md` T008 and the task's note on test-project ownership both omit.

**Why**: `tests/testapp/admin.py`'s own module docstring states the project's convention — bare
registrations only; anything that declares something (an inline is a declaration) belongs on its
own site in `tests/test_admin.py`, the pattern every prior story (`concept_registered_admin_site`,
`bare_admin_site`) already follows. The task's own context named this explicitly and asked
for the departure to be recorded here. `LocalityFactory` follows the one-factory-per-model
structure rule (constitution Article X) — every other model `tests/testapp/models.py` carries has
one in `tests/factories.py`, and `Locality` is exercised by `pytest.mark.django_db` tests that need
a saved instance the same way.

Also decided here: `Locality` carries its own `ConceptField` (`primary_mineral`, vocabulary
`"mineral"`, distinct from `Specimen.rock_type`'s `"rock-type"`) — not required by T008's acceptance
text alone, but by `spec.md` US-3 scenario 4 ("an inline row whose field declares a different
vocabulary **from the parent form's field**"), which presupposes the parent form has a field of its
own to contrast against. Without it, T009's second test would have nothing to prove.

**Revisit if**: a future story needs `Locality` registered on the default site for some other
reason — at that point a bare registration belongs in `tests/testapp/admin.py` alongside
`Specimen`/`Outcrop`/`RockSample`, unrelated to this decision.

**ADR:** none — test-file placement, local to this feature.

### D22 — US-4's registrations also live outside `tasks.md`'s file list
**Decision**: `tasks.md` names `tests/testapp/admin.py` as a file T012 and T013 touch. Neither
task does: every registration each declares — `autocomplete_fields`, `raw_id_fields`, a
form-declared widget, `readonly_fields` — is exactly the kind of declaration
`tests/testapp/admin.py`'s own module docstring reserves for a dedicated site in
`tests/test_admin.py`. All eight new `ModelAdmin`/`ModelForm` classes and the four fixtures both
tasks add (`autocomplete_site`, `raw_id_site`, `declared_widget_site`, `readonly_concept_site`)
live there instead, alongside the equivalent US-1/US-2/US-3 sites already following the same
convention.

**Why**: this is the same departure D21 recorded for T008 — the task's own
context on test-project ownership named it explicitly for this story too and asked for it to be
recorded here rather than reasoned through silently. `tests/testapp/admin.py` stays exactly what
its docstring says it is: three bare registrations proving the default needs nothing declared.

**Revisit if**: a future story needs one of these declarations available to tests outside
`tests/test_admin.py` — at that point it moves to `tests/testapp/admin.py`, unrelated to this
decision.

**ADR:** none — test-file placement, local to this feature.

### D24 — The README assertion lives in `tests/test_standards.py`, not `tests/test_admin.py`
**Decision**: `tasks.md` names `README.md`, `CONTEXT.md` and `CHANGELOG.md` as T017's files. This
story adds one more: a `TestReadmeDocumentsTheAdminSection` class in `tests/test_standards.py`,
checking the shipped README states the four things spec.md's US-6 scenario 1 names.

**Why**: `tests/test_standards.py` already carries `TestReadmeDocumentsTheConceptSearchControlsWiring`
(#88's T011) — the identical technique, for the sibling documentation-only story one feature back:
read the shipped README rather than trust a docs-writing pass to have said everything the
acceptance scenario names. Putting the new class beside it keeps every README-content assertion in
one place and follows the established convention exactly rather than inventing a second one in
`test_admin.py`, which has no other README-reading test.

**Revisit if**: a future feature's documentation assertions grow numerous enough that
`tests/test_standards.py` stops being one module's worth of "does the package meet its written
standards" — at that point a dedicated `tests/test_docs.py` is the fix, unrelated to this decision.

**ADR:** none — test-file placement, local to this feature.

### D25 — The translation-status guard extends the existing sweep; the JS file gets no sweep at all
**Decision**: `tasks.md` names `tests/test_admin.py` (plus source "as needed") for T018's
translation-status half. This story instead adds `admin_module` (`controlled_vocabularies.admin`)
to `tests/test_standards.py`'s `_FIELDS_CHECKS_MODULES` list, so
`TestFieldsChecksI18nSweep::test_module_carries_no_bare_user_visible_literal` now runs against it
alongside `fields.py`, `checks.py`, `forms.py` and `views.py`. No new visitor, no new test class,
and no change to `controlled_vocabularies/admin.py` itself. `concept-inline.js` — the third file
this feature added — gets no automated sweep of any kind, Python or otherwise.

**Why**: enumeration first. `git diff main..HEAD -- controlled_vocabularies/` is the whole surface
this feature added: `admin.py`, `forms.py`, and `concept-inline.js`. `forms.py`'s addition
(`_DeclinesAdminRelatedWrapper`) is already covered — it's one of the four modules
`_FIELDS_CHECKS_MODULES` already swept before this story. `admin.py` was the one gap: a module this
feature added that no sweep reached. `_FieldsChecksI18nVisitor` already recognises the sinks a
module like this could carry (`ValidationError`, `ImproperlyConfigured`, `checks.Warning`/`Error`,
`help_text=`/`verbose_name=`), so extending the parametrize list is the whole fix — duplicating a
second visitor in `test_admin.py` would check the same thing twice by two different mechanisms for
no gain, and this file is already the established home for exactly this question (D24 makes the
identical case for the README assertion). Proved as a real gate before trusting it: with a bare
`error_messages = {"invalid": "boom"}` temporarily spliced into `admin.py` (never committed — `git
diff --stat controlled_vocabularies/` shows nothing after reverting),
`test_module_carries_no_bare_user_visible_literal[controlled_vocabularies.admin]` failed, reporting
`['boom']`; reverted, and the whole `TestFieldsChecksI18nSweep` class passed again, five modules.

`concept-inline.js` carries no equivalent sweep because Article XII's own text (`memory/
constitution.md`) scopes the internationalization requirement to Python (models, forms, views,
admin, validators) and templates (`{% trans %}`/`{% blocktranslate %}`); it says nothing about
JavaScript, and no other feature in this repository's history has swept a JS file either. Read in
full and enumerated by hand: every string literal in it is `'use strict'`, the `-__prefix__-` regex
substitution, the `select[data-tomselect]` CSS selector, or the `formset:added` DOM event name — no
`textContent`/`innerHTML` assignment, no `alert`, nothing a person reads. FR-011 is therefore
satisfied by this file having nothing to wrap, stated here as the enumeration rather than asserted
by a mechanism built to check for something that isn't there.

**Revisit if**: a future feature ships a JavaScript file that does put text in front of a person —
at that point it needs its own translation mechanism and its own test, not a retrofit of the Python
AST sweep this decision extends.

**ADR:** none — test-harness placement; the translatability rule itself is constitution Article XII, not a decision of this feature.

### D24 — Underscore-prefixed class names dropped, on the maintainer's instruction

**Raised by**: the maintainer, reviewing PR #131: "the use of underscores to denote
'private' classes ... is ugly and unpythonic. Please rename these without the underscore."

**Changed**: every underscore-prefixed *class* in the files this pull request touches.

| Was | Now |
|---|---|
| `_ConceptWidgetValidationMixin` | `ConceptWidgetValidationMixin` |
| `_ConceptWidgetReferenceMixin` | `ConceptWidgetReferenceMixin` |
| `_ConceptWidgetRouteMixin` | `ConceptWidgetRouteMixin` |
| `_ConceptWidgetDisplayMixin` | `ConceptWidgetDisplayMixin` |
| `_DeclinesAdminRelatedWrapper` | `DeclinesAdminRelatedWrapperMixin` |
| the twelve test-only helper classes in `tests/test_admin.py` and `tests/test_checks.py` | the same names without the underscore |

The new mixin also gained the `Mixin` suffix its four siblings in the same module already carry —
consistency inside the file, not an extra change of direction.

**Scope**: classes only, and only in files this pull request already touches. Module-level *functions*
keep their underscore (`_config`, `_echoed_uri`, `_prepare_static_uri` and the rest), which is
ordinary Python and was not what the instruction was about. Underscore-prefixed classes elsewhere in
the package — `_DryRun`, `_Fetched`, `_FatalIdentity`, `_DoNothingContentHandler`,
`_ConceptReferenceResolverMixin`, and the two AST visitors in `tests/test_standards.py` — are
untouched here, because renaming them would pull four modules this feature never opened into its
diff. Worth doing as its own small change.

**Consequence worth naming**: the four widget mixins were module-private and are now part of
`controlled_vocabularies.forms`'s public surface. That is consistent with Article XIV, which treats a
class as the extension point a consumer subclasses, and the package is at `0.0.x` before its first
publish, so no compatibility window is owed.

**Verified**: the full check run green — conformance, lint, typecheck, 1353 tests, build.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The search control and its endpoint

- **The endpoint serves `Record`, and the control submits a concept's URI** (011's research, Req 1, "both your FK and M2M fields target the same `Concept` model"; 011's D8 and D13, `Concept`, `Concept.label`). `ConceptAutocompleteView.model` is `Record` (`controlled_vocabularies/views.py`), `value_fields` is `["uri", "display_label"]`, and `tomselect_config()` (`controlled_vocabularies/forms.py`) sets `value_field="uri"`. Why: ADR 0024 stored concepts as `Record` documents, and #225 made a concept field's column hold the concept's URI.
- **The view overrides more than four methods** (011's D7, "four method overrides and a `formfield()`"; ADR 0009). `ConceptAutocompleteView` overrides `search()`, `hook_queryset()`, `order_queryset()` (an ordered collection's sequence, FS-008), `paginate_queryset()` and `prepare_results()`, with `declared_field()`, `restrict_to_declaration()` and `restrict_to_vocabulary()` beside them. The split ADR 0009 chose holds: the vocabulary logic is in these methods and depends on nothing the library provides.
- **The typed text is matched by `search()`, not by `search_lookups`** (011's research, Req 2, "`search_lookups` ... is hardcoded on the view class"). `search()` filters `Q(search_text__icontains=query) | Q(pref_label__icontains=query)`, because `search_lookups` cannot express "either column".

### Wiring a project

- **The README shows the three entries; the rest of the documentation 011 and 012 asked of it is in a how-to page** (011's FR-014 and its README test; 012's D24 on T017, `TestReadmeDocumentsTheAdminSection`). `README.md` (Installation) lists `django_tomselect`, `TomSelectMiddleware` and the `include()`. What the endpoint exposes, how a project restricts it, the browser requirement and the admin behaviour are in `docs/how-to/choose-a-concept.md`. The README tests `TestReadmeDocumentsTheConceptSearchControlsWiring` and `TestReadmeDocumentsTheAdminSection` were removed when the README was cut back to installation and one example (commit bf19dbc), and `tests/test_standards.py` was split into per-module tests (#195).
- **The render-time message names the route and the `INSTALLED_APPS` entry, not the middleware** (011's D14, "raises `ImproperlyConfigured` naming both steps", written when there were two). `MISSING_ROUTE_MESSAGE` (`forms.py`) is as D14 wrote it; a missing middleware raises nothing at render time and is reported by W004 only (011's D15).
- **Neither concept widget draws `required`** (not in 011). `ConceptWidget.use_required_attribute()` and `MultiConceptWidget.use_required_attribute()` return `False`, as 019's D4 decided for the boxes, so a required field left empty is the form's own `required` error rather than a browser refusal pointing at a hidden select (#275, commit bbb6a14).

### What a typed string matches

- **A concept's notation is kept, and still not searched** (011's D2: "`Concept` has no notation field, and the importer's own report enumerates a published `skos:notation` as a value the models 'have no place for'"). Since ADR 0024 a concept's document keeps every published statement, `skos:notation` included, but `Record.save()` copies only preferred, alternative and hidden labels into `search_text` (FS-001), so `ConceptAutocompleteView.search()` still does not match notation, as 011's coverage-scan clarification says.
- **Case is ignored for ASCII letters only on SQLite** (011's coverage-scan clarification and FR-004, "Matching MUST ignore case"; D4, "Case-insensitivity is portable and is promised"). `icontains` compiles to `LIKE` on SQLite, which folds ASCII letters only; PostgreSQL compares `UPPER()` of both sides and folds every letter. ADR 0014, written later for the vocabulary search, settles this as a difference the package states rather than repairs; `docs/how-to/choose-a-concept.md` does not yet state it for concept search.

### Pages and order

- **Results are ordered by `Lower("pref_label")`, and the first page is read off an index** (011's D5; D13, "`Concept.label` is not indexed for this feature", A7's `ordering = ("label", "pk")`). `ConceptAutocompleteView.ordering` is `(Lower("pref_label"), "pk")`. Migration `0002_indexed_concept_search` redefines the composite index `record_scheme_type_label` over `scheme`, `type` and `Lower("pref_label")`, and on PostgreSQL adds trigram indexes over `UPPER(pref_label)` and `UPPER(search_text)` (`add_trigram_indexes()`); `restrict_to_declaration()` also filters by the vocabularies' ids so PostgreSQL can read a page off that index in order. Why: #186 found concept search unindexed and slow on large vocabularies, and #227 added the indexes, the composite index D13 named as "the answer if one is ever needed".
- **A page past the last is empty** (011's Clarifications, "the endpoint answers with a bounded number of concepts and says whether more exist"). `ConceptAutocompleteView.paginate_queryset()` returns an empty page with `has_more` false for a page number past the end, where the library returns page 1.
- **An ordered collection's sequence replaces the name order while nothing is typed** (011's D5, "Ordering of results is stable, not relevance-ranked"). `order_queryset()` does this for a field restricted to a `skos:OrderedCollection`; otherwise D5's order holds. That is FS-008's (ADR 0023).

### The restriction is derived, never received

- **A request may now narrow the search to one vocabulary** (011's intake clarification, "The form control passes a parameter to the endpoint identifying which declaration the search is for"; 011's D11, "Altering it can only name a different declaration"; 011's User Story 3, scenario 2, "the results are still the declared vocabulary's concepts"; ADR 0008, "never from the request's own values"). `restrict_to_vocabulary()` reads `vocabulary=`: with a field it narrows the field's restriction, so a vocabulary the field does not name returns nothing; with no field it returns that vocabulary's concepts, never a collection; with a field reference that does not resolve, nothing. Why: 019's FR-014 and D6, recorded in ADR 0029, which supersedes that one sentence of ADR 0008. The test 019's D6 rewrote is `tests/test_views.py::TestConceptAutocompleteRestrictionFromDeclaration::test_a_vocabulary_the_field_does_not_declare_never_widens_it`.
- **The widget's queryset reads the model field, and a vocabulary when set** (011's D12). `ConceptWidgetValidationMixin.get_queryset()` builds from `model_field.get_limit_choices_to()` as D12 decided, and narrows by `scheme__uri` when a box has set the widget's `vocabulary`; with no model field and no vocabulary it returns no concepts. `ConceptWidgetDisplayMixin._get_selected_options()` is the override D12 made required.

### In the admin

- **The concept model is `Record`, and the mixin lost its underscore** (012's research R1 and R2, "with `Concept` registered", `controlled_vocabularies/fields.py:118-143`; D9, D20, `_DeclinesAdminRelatedWrapper`). The admin tests register `Record` (`tests/test_admin.py::TestConceptFieldOffersNoRelatedObjectAffordance`), and the mixin is `DeclinesAdminRelatedWrapperMixin` (`forms.py`), as the second D24 renamed it. Line numbers into `fields.py` no longer match.
- **The admin module's translation check is its own test** (012's D25: `admin_module` added to `_FIELDS_CHECKS_MODULES` in `tests/test_standards.py`, `TestFieldsChecksI18nSweep`). `tests/test_admin.py::TestAdminModuleI18nSweep` runs `FieldsChecksI18nVisitor` from `tests/i18n_sweep.py` over `controlled_vocabularies/admin.py`, as every other module's sweep now sits in that module's own test file (#195).
- **The subprocess helper is `run_django_admin()`** (012's D23, `tests/test_checks.py:_run_django_admin()`). It is `run_django_admin(*args, settings="tests.settings")`, with the `settings` parameter D23 added; `tests/settings_no_admin.py` and `tests/urls_no_admin.py` are as D13 and D23 describe.
- **The inline script finds the row number from the end of the id** (012's research R4, "substituting `__prefix__` back into the id"). `templateRowId()` in `concept-inline.js` replaces only the last `-<digits>-` segment, so a nested inline's id maps to its own template row; `discardClonedControl()` is D27's fix.
- **The development environment is managed with uv, not Poetry** (012's research R7, "58 Poetry virtualenvs"). The project installs with `uv sync` and runs its tools with `uv run` (`uv.lock`, `AGENTS.md`); there is no Poetry environment left to clean up.

### Choosing concepts from several vocabularies in one field

- **Only a concept widget is narrowed to its box's vocabulary** (019's User Story 2, scenario 8: "a declared field whose widget is the developer's own ... still searches only its vocabulary"; FR-011). `ConceptsByVocabularyField.__init__()` sets `vocabulary` on a box's widget only when it is a `ConceptWidgetValidationMixin`, that is a `ConceptWidget`, a `MultiConceptWidget` or a subclass; any other widget is left as declared, offers no concepts, and every choice in it is refused (`docs/how-to/choose-concepts-from-several-vocabularies.md`, "Change a box's widget"). A developer's own styled box is therefore written as a subclass of one of the two (`tests/test_forms.py::TestConceptsByVocabularyFieldBuilding::test_a_subclass_of_a_concept_widget_is_narrowed`, `::test_a_declared_fields_widget_that_is_not_a_concept_widget_is_left_alone`).
- **The three refusals raise three exception types** (019's FR-013, "Building the field MUST be refused"). A vocabulary listed twice raises `ImproperlyConfigured`, a declared field for an unlisted vocabulary `ValueError`, and a declared field that is not a concept field `TypeError` (`ConceptsByVocabularyField.__init__()`, `box_field()`).
