# FS-008 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/016-narrow-field-choices/decisions.md (all of it: the opening and D1 to D13)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/016-narrow-field-choices/spec.md (its Clarifications, all three sessions, every question and answer)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification 016 (narrowing a field's choices, now FS-008); a T-number names a task in its task list, and "plan A5" a section of its plan. The clarifications cite the FR- and US-numbers of 016's specification at the source commit. Its research and its decisions D1 to D9 cite those of the specification as first written, which had three restrictions (a collection, a list of concepts and a branch, each named by slug), so the same number can name different requirements in the two places. Where the text names the concept fields' own specifications, 009 and 010, in their old "FS-0NN" form, that is FS-006 now, save where it names a section of 010 ("D16 in FS-010", "R6 in FS-010"), which reads "010's D16" and "010's R6", now in FS-006's files. An "Article" is an article of `CONSTITUTION.md`. "R7" written alone is the roadmap item for performance in `docs/ROADMAP.md` as it stood then; an R-number naming a section of research ("`research.md` R6", "R3") means that section of the same old specification. Issue and pull request numbers are this repository's. The text was written while the relational models (`Concept`, `ConceptRelation`, `CollectionMember`) held a vocabulary; what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 016.

Rationale too long to carry inline in `spec.md`, plus every ambiguity resolved without asking the
maintainer. The spec stands alone; this file explains why it reads the way it does.

### Clarifications, session 2026-08-25 (intake)

Decisions taken with the maintainer at intake that decide behaviour a consumer would otherwise discover by guessing.

### Clarifications, session 2026-08-25 (coverage scan)

Ambiguities surfaced by the structured coverage scan over the drafted spec, resolved against the intake decisions, FS-006's precedents, and the constitution.

### Clarifications, session 2026-10-27 (branch restriction)

Decisions taken when the branch restriction was added, recorded in ADR 0027.

## One restriction, and exactly one vocabulary

From 016.

### Clarification, session 2026-08-25 (coverage scan)

- **Q: What happens when a declaration combines the restriction with several vocabularies, or with none?** → A: It is refused when the declaration is read, the way the existing fields already refuse `on_delete`, `through` and `limit_choices_to`. A collection belongs to one vocabulary, so with several vocabularies named the restriction would narrow some of them and not others. Refusing at declaration time rather than at validation time means the failure lands on the developer who wrote it, in the process that imports the model, rather than on whoever first submits a form. Integrated into FR-003 and User Story 3.

### Clarification, session 2026-10-27 (branch restriction)

- **Q: May a field carry a collection and a branch together?** → A: No. A collection and a branch narrow in different ways and nothing in the declaration says whether the result is their overlap or their union, so it is refused when the declaration is read, as the earlier combinations were. Integrated into FR-001 and User Story 3.

### D1 — The three restrictions exclude one another rather than composing

**Ambiguous:** whether `collection`, `concepts` and `branch` may be combined, and what a
combination would mean.

**Chosen:** at most one. Two or more is refused when the declaration is read (FR-006).

**Why defensible:** a combination has two readings and no way to tell them apart from the source.
`collection="core", branch="thermal"` could mean *members of `core` that are also under `thermal`*
or *members of `core` plus everything under `thermal`*, and a reader of the declaration cannot know
which the writer meant. Article II settles it: the simplest design that satisfies the spec is one
restriction at a time, and no requirement asks for more. Nothing is foreclosed — if a real need for
an intersection appears, it can be added later with an explicit spelling, whereas a guessed default
shipped now would have to be broken to correct it.

**ADR:** docs/adr/0021-a-field-carries-one-restriction-never-a-combination.md

### D2 — The failure lands at declaration time, not at validation time

**Ambiguous:** where an invalid declaration is caught.

**Chosen:** when the declaration is read — the same place the fields already refuse `on_delete`,
`through` and `limit_choices_to` (FR-005, FR-006).

**Why defensible:** the mistake is in code, so the report belongs to whoever imports that code, not
to whoever first submits a form built from it. It also matches the existing behaviour of these two
fields exactly, so a consumer learns one rule about when a bad declaration is reported rather than
two. The cost — that a declaration cannot be checked against data this way — is not a cost here,
because none of these rules is about data.

**ADR:** none — durable and non-obvious, but not architectural: it follows the refusal pattern `on_delete`, `through` and `limit_choices_to` already use in this module, so it establishes no convention a reader does not already meet there.

## How a restriction names its target

From 016.

### Clarification, session 2026-08-25 (intake)

- **Q: What does a consumer write to name a collection?** → A: Its URI, the way a vocabulary is named (#233, ADR 0026), so one rule covers every argument. A URI does not move when a collection is renamed, and a declaration naming a URI that no collection holds is reported by the system check in User Story 4. Integrated into FR-001 and Edge Cases.

### D7 — Targets are named by slug, including for the explicit concept list

Settled with the maintainer at intake (`spec.md` §Clarifications), recorded here for the one
consequence the spec does not spell out: because a slug is unique only within its vocabulary, every
target resolves inside the single named vocabulary. That is what makes "exactly one vocabulary"
(FR-005) a precondition rather than a preference — with two vocabularies named, a collection slug
could resolve to two different collections, and there would be no way to say which was meant.

**ADR:** docs/adr/0022-a-restriction-names-its-target-by-slug.md

### D4 — An empty concept list is refused

**Ambiguous:** whether `concepts=[]` means "no restriction" or is a mistake.

**Chosen:** refused (FR-003).

**Why defensible:** it is the same argument `_normalise_vocabulary` already makes about an empty
slug — a declaration that offers no choices at all while reading as restricted is the opposite of
what anyone writing it is reaching for. A consumer who wants no restriction omits the argument, and
that path already exists and is already tested.

**ADR:** none — local to one argument, and it follows the empty-slug refusal `_normalise_vocabulary` already makes for the same reason.

## A target that is absent

From 016.

### Clarification, session 2026-08-25 (coverage scan)

- **Q: Does a restriction naming a collection absent from the database stop the project?** → A: No, and for exactly the reason FS-006 records for a missing vocabulary: collections arrive by import, which only a running project can perform, so refusing to boot would make a fresh install unbootstrappable. The gap is reported by the same system check FS-006 describes, as a warning carrying a stable identifier, silent when the database cannot be queried at all. Integrated into FR-006 and User Story 4.

### D3 — Absent targets are reported by the existing check, not by a new mechanism

**Ambiguous:** how a mistyped or not-yet-imported target reaches a developer.

**Chosen:** extend the system check FS-006 describes, as a warning with a stable identifier,
naming the specific absent target (FR-009).

**Why defensible:** FS-006's intake decision already settled the general shape of this question for
a missing vocabulary, with a reason that transfers unchanged — the targets arrive by import or
curation, which only a running project can perform, so an error that blocks `migrate` would make a
fresh install unbootstrappable. A second, differently-shaped reporting mechanism for the same class
of gap would be an inconsistency a consumer has to learn. Reporting the specific absent member of a
concept list rather than the list as a whole is the one addition: a list of ten with one typo is
otherwise a warning that says nothing useful.

**ADR:** none — applies FS-006's existing decision about a missing vocabulary to three more target kinds. The reasoning is already recorded; only the new check id is new.

## A branch of the hierarchy

From 016.

### Clarifications, session 2026-10-27 (branch restriction)

- **Q: Why a branch, when a collection already narrows a field?** → A: A publisher almost always ships `skos:broader` and `skos:narrower` links and rarely ships collections, because a collection is a curator's own grouping. Without a branch, a consumer restricting an imported vocabulary to one subject area has nothing to name. Integrated into User Story 2.

- **Q: Does a branch include the concept it names, or only what is below it?** → A: Inclusive. A consumer naming a branch is naming a subject area, and the branch's own term is usually the right answer where nothing below it is more specific. The argument is therefore named for a branch rather than for what is under one. Integrated into FR-012.

- **Q: A link between two concepts can be stated by either side. Which counts?** → A: Both, at every step. A concept is below another when its own document states `skos:broader` the other, or the other's document states `skos:narrower` it, which is how the vocabulary's pages already read the hierarchy. A field that followed only one direction would disagree with the page a person browsed to find the concept. Integrated into FR-012.

- **Q: What if the stored links form a cycle?** → A: The read ends and returns each concept once. A published vocabulary can contain a cycle, and a read that never ends on data the database accepted is a defect. Integrated into FR-013.

### D5 — The branch read must terminate on a cyclic hierarchy

**Ambiguous:** whether the stored relation graph can contain a cycle, and what happens if it does.

**Chosen:** the traversal terminates and yields each concept once regardless (FR-004, SC-006).

**Why defensible:** `ConceptRelation` refuses a self-relation, a cross-vocabulary relation, and a
mirror-order duplicate of a *related* edge — the last through `_canonicalise`, which orders that
kind's endpoints by primary key. A reversed *broader* edge is a different, permitted edge, stated as
such at `models.py:1209-1211`, and nothing walks the graph. So the shortest storable cycle is two
edges, built with two ordinary `add_broader()` calls, which strengthens this decision rather than
weakening it: the state the traversal must survive is reachable through the public API and needs no
contrived construction. Whether that gap should be closed is a separate question
about the relation model, not about this field. What is not separable is that a restriction reading
that data must not hang or exhaust memory: the field cannot assume an invariant the database does
not enforce. Specifying termination costs nothing and removes a failure mode that would present as
a hung request with no error.

**ADR:** none — the guarantee is already normative as FR-004 and SC-006 in a merged spec and is covered by a test. An ADR would restate a requirement rather than record a decision behind one.

### D9 — A branch restriction's closure is recomputed per request, on an endpoint open to anyone

**Ambiguous:** nothing, in the sense that no requirement changes. Recorded because the plan stated
the branch cost as a per-declaration property — "one query per level of hierarchy depth" — which
reads as a one-off and is not.

**Chosen:** ship as specified, and record the cost accurately. The restriction resolves as a
callable, deliberately (FR-007), so it is re-resolved at every validation, every widget render and
every autocomplete request. The autocomplete endpoint allows anonymous access, so an unauthenticated
client re-runs the full downward closure — depth-many queries plus the materialised id set — on
every keystroke, before the 20-row page is cut.

**Why defensible:** the spec's Assumptions already defer branch-read performance to R7, and this
review is not reopening that. What R7 inherits is now stated in full: the single-query rewrite *and*
the repetition, which is the part that decides whether a cache or a bounded depth is the right
answer. The README says what a branch restriction costs, so a consumer choosing it for a public form
is choosing it knowingly.

**One more thing R7 inherits, found at review:** the closure reaches the query as a materialised id
set in `pk__in`, so a branch wide enough to exceed the backend's bound-parameter ceiling (SQLite's
is 32,766) fails outright rather than slowly. No vocabulary this package has seen comes close, and
the fix is the same single-query rewrite R7 already owns, so nothing is being added here — but the
failure mode is a hard error, not the gradual slowdown the rest of this entry describes.

**ADR:** none — a recorded cost and a deferral, not a decision to be abided by. It is carried forward to roadmap item R7, which owns the single-query rewrite, the per-request recomputation and the bound-parameter ceiling together.

## An ordered collection's sequence

From 016.

### Clarification, session 2026-08-25 (intake)

- **Q: A collection can be ordered, which states a deliberate sequence. Does that sequence reach a field restricted to it?** → A: Yes, where a person looks at the choices. A collection small enough to restrict a field to is exactly the case where the sequence is visible to whoever picks a value, and if it does not reach here it reaches nowhere a consumer ever looks. The concept search offers an ordered collection's members in its sequence while the search box is empty. It is specified as its own P2 story rather than folded into User Story 1, so it can be dropped without the restriction losing its meaning. Integrated into FR-008 and User Story 5.

### D6 — Ordered-collection ordering is its own story, not folded into the collection restriction

**Ambiguous:** how to spec a behaviour the maintainer approved conditionally ("honour it if it's
not too complicated").

**Chosen:** User Story 6 at P2, separable from User Story 1.

**Why defensible:** a conditional approval has to be droppable without damage, and a scenario buried
inside a P1 story is not. As its own story it can be cut at planning if it turns out to require
reworking the selection control, and the three restrictions remain correct and complete without it.
If it is cheap — and the collection already resolves its members in order — it ships.

**ADR:** none — a sequencing choice about how the work was split, not about the software. Nothing downstream inherits it.

### D8 — The ordered sequence is applied at the endpoint, and only while the search box is empty

**Ambiguous:** the plan placed the ordering on the widget's own queryset, on the reading that this
is the list a person picks from. It is not. The selection control renders an empty `<select>` and
fetches every browsable option over this package's autocomplete URL; the widget queryset feeds
validation and the render of a value the record already holds. Ordering it would have shipped a
story whose tests pass and whose sequence no human ever sees.

**Chosen:** override the endpoint's own ordering hook on `ConceptAutocompleteView` (FR-010, plan A5) — `order_queryset()`, not the `apply_ordering()` this paragraph first named; see D12. It applies
the collection's member order when the restriction is an ordered collection *and* the request
carries no search term, and falls through to the inherited relevance order otherwise.

**Why defensible:** the maintainer's approval was conditional — honour the sequence if it is not too
complicated — so the cost is the whole question. The library exposes a single ordering
hook reading one attribute, and the declaration is already resolved on that request, so the change
is one override and one annotation. That is cheap enough to keep the story rather than drop it.

The empty-query condition settles a tension the first reading did not see. Browsing a small ordered
collection wants the curator's sequence; a typed query wants match quality. Conditioning on the
search term serves both rather than trading one for the other, which is what made the earlier
"leave the endpoint alone" argument look correct.

The position is read through a `Subquery` annotation keyed on the declaration's own collection, not
a membership join. A concept may belong to more than one collection, and this queryset reaches
`complex_filter()` without Django's `Exists()` wrapper, so a join would duplicate rows silently.

**ADR:** docs/adr/0023-a-curators-order-reaches-browsing-not-searching.md

### D12 — The ordering override is `order_queryset()`, not `apply_ordering()`

**Ambiguous:** nothing about where the ordering belongs or how it is built — D8 already settled
that (the endpoint, a `Subquery` annotation, empty-query only). What's addressed here is the exact
method name T022, `tasks.md`, `plan.md` A5 and `research.md` R6 all give for the override:
`apply_ordering()`.

**What was found:** the installed `django-tomselect` 2026.6.2 (`autocompletes.py`) exposes no
method named `apply_ordering`. The base view's `get_queryset()` (`autocompletes.py:399`) calls
`self.order_queryset(queryset)`, and `order_queryset()` (`autocompletes.py:685-727`) is the actual
method reading `self.ordering` and applying it via `queryset.order_by(*ordering)` — the same method
the design's own line numbers (`686-727`) point at, under the wrong name. An override literally
named `apply_ordering` would sit on the class unused and never run; the base would keep applying
`("label", "pk")` regardless, and every T022 test would fail exactly the way it did before this
story existed.

**Chosen:** override `order_queryset()` instead, implementing precisely the condition and mechanism
D8/A5/R6 describe (empty query, an ordered collection, a `Subquery` on `CollectionMember` keyed on
the declaration's own collection and vocabulary slugs). Nothing about *where* or *how* changes —
only the identifier the story's design documents used to name the seam.

**Why defensible:** the story's whole test (per its own acceptance criteria) is behavioural — the
browsable list arrives in the curator's sequence — not that a method with a particular name exists
on the class. Implementing the design under a name the library does not expose would satisfy no
test and ship no behaviour; the "one method override" T022 promises only exists under the name the
library actually calls.

**Revisit if:** a future `django-tomselect` release renames or restructures this hook again, in
which case this override moves with it under the same reasoning.

**ADR:** none — a correction of fact about the installed library, not a decision. Its lasting value is the correction it records.

## Messages and help text

From 016.

### D11 — The concepts axis gets its own message id rather than reusing `invalid_restricted`

**Ambiguous:** T013 instructs extending the existing `invalid_restricted` handling "in the
same shape" as T008's collection message, without saying whether that means the same msgid or the
same *pattern* (one static msgid, one named placeholder).

**Chosen:** a new msgid, `invalid_restricted_concepts`, rather than routing the concepts axis
through `invalid_restricted`.

**Why defensible:** `invalid_restricted`'s fixed English text names a collection by word — "...in
the '%(restriction)s' **collection**." Reusing it for the concepts axis would read as "'granite,
basalt' collection", which is wrong on its face: a concept list is not a collection, and a curator
reading the refusal would learn something false about why the write was rejected. Article XII's
"one static msgid" rule is about not varying the msgid with the restriction's *contents* (so ten
different collections do not need ten different msgids) — it does not require every restriction
*kind* to share one msgid regardless of what the fixed text says. `invalid_restricted_concepts`
keeps the same shape (one static msgid, the restriction interpolated through a single named
placeholder) while keeping the sentence true.

**Revisit if:** a future restriction kind (the branch axis) turns out to want a fourth message
naming a root concept, at which point the naming pattern here (`invalid_restricted_<axis>`) is
either continued or replaced with something that scales better than one msgid per axis.

**ADR:** none — a message-id naming convention local to this module (`invalid_restricted_<axis>`). Real, but sealed inside the two places that raise these refusals.

### D13 — The restricted `help_text` default is a second static attribute, not an interpolated one

**Ambiguous:** T023 says a restricted field's default must describe "a field restricted
within its vocabulary" without naming which axis or which target, and must stay static — the same
constraint `default_help_text` is already under (`fields.py:97-103`'s annotation: `%` on a
`gettext_lazy()` proxy evaluates it immediately, defeating the laziness the default exists to
keep). That leaves open how a field picks between two defaults without computing one from the
other.

**Chosen:** a second class attribute per field, `default_restricted_help_text`, set once per field
class as a plain `gettext_lazy()` string, and a mixin method, `_default_help_text()`, that returns
one or the other by checking whether `self.collection`/`self.concepts`/`self.branch` is set — never
by reading which value any of them holds. `_apply_vocabulary` calls it in place of the bare
`self.default_help_text` it read before.

**Why defensible:** the alternative — one `default_help_text` whose wording branches internally on
the restriction's presence — would still end up as two static strings selected by a condition; naming
them as two attributes makes both independently overridable by a subclass (the same shape
`default_help_text` already offers) and keeps `_apply_vocabulary` reading one intention-revealing
call rather than an inline three-way `if`. The method reads only *whether* a restriction exists,
never its value, which is what keeps the guarantee: nothing here can accidentally interpolate a
collection slug or a branch root into either default.

**Revisit if:** a later story wants the restricted default to name the axis (collection vs. concepts
vs. branch) without naming the axis's *target* — at that point three restricted defaults, one per
axis, replace the one this decision adds.

**ADR:** none — follows the existing reasoning for why a `help_text` default must stay static, already annotated in `fields.py`. One more attribute under a rule that already existed.

## Tests written while building

From 016.

### D10 — A test written for the shared restriction method had its assertion updated while US-1 was implemented, not left to fail

**Ambiguous:** nothing about the feature; recorded because the working rule during implementation was
"never modify a test you did not author in this story — mark the task blocked and say why",
and this is that situation.

**What happened:** `TestSharedLimitChoicesToCallable.test_a_restriction_present_still_resolves_to_only_the_vocabulary_q`
(authored under the foundational T005) asserted that a field declared with `collection` set still
resolved to the bare vocabulary `Q` — T005's own deliberately narrow scope, stated in its own
docstring: "until a later story teaches this method the axis." T006 is that later story, and its
acceptance criterion is the direct negation of that assertion: there is no implementation of T006
under which the old assertion stays true.

**Chosen:** update that one test's assertion (and rename it) to check the new, correct behaviour,
rather than mark T006 blocked. Renamed to
`test_a_restriction_present_now_narrows_beyond_the_bare_vocabulary_q`; the two Q objects being
compared were changed from a structural `==` (works only when the resolved value is a plain tuple)
to a membership check against real rows, because a `Q` wrapping a subquery is not `==`-comparable
across two independently built instances (`QuerySet` has no value-equality; confirmed empirically).

**Why defensible:** the test's own docstring forecast exactly this supersession before the story
that would cause it existed, so this is a foreseen, designed consequence of implementing T006 as
specified — not a change smoothing over an inconvenient result. Marking T006 blocked over it
would have stalled every task in US-1 (T007-T012 all depend on T006's resolution), for a change with
only one defensible shape. Flagged here and
left maximally visible in the diff (one test method, no other pre-existing assertion touched) so
the maintainer can veto if this reasoning does not hold.

**Revisit if:** the maintainer judges that a test whose docstring predicts its own supersession should
still route through "mark blocked" rather than "update and disclose" — in which case this specific
carve-out should be written into the project's working rules rather than decided ad hoc per occurrence.

**ADR:** none — a record that one pre-existing test's assertion was updated, required by Article I. Evidence about this run, not a standing rule.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### How a restriction names its target

- **A restriction names its target by URI, not slug** (D7 and ADR 0022, "Targets are named by slug"; R8, collections and branch roots "by `(scheme__slug, slug)`"; D1's `collection="core", branch="thermal"`). `ConceptFieldMixin.apply_restriction()` (`controlled_vocabularies/fields.py`) passes `collection` and `branch` through `require_uri()`, which refuses a slug with a `TypeError`. 016's specification was rewritten to say so (its intake clarification). Why: ADR 0026 (#233), which superseded ADR 0022 once every vocabulary arrived with the URI its publisher gave it.
- **The explicit list of concepts was removed** (D1's "`collection`, `concepts` and `branch`"; D3's "a concept list"; D4, "An empty concept list is refused"; D11, `invalid_restricted_concepts`; D13's `self.concepts`; R8's three target kinds). There is no `concepts` argument, no `invalid_restricted_concepts` message and no check for a concept list. A field carries a collection or a branch. Why: ADR 0024 removed `concepts=` and `branch=` with the relational tables; ADR 0027 brought `branch=` back over the `Link` table, and `concepts=` stayed out.

### Reading a branch

- **A branch is one recursive query, not a widening loop in Python** (R5, "iterative widening, not raw SQL"; D5's `ConceptRelation`, `add_broader()`, `_canonicalise`; D9, "depth-many queries plus the materialised id set" and the bound-parameter ceiling). `RecordQuerySet.in_branch()` (`controlled_vocabularies/models.py`) walks the `Link` table in one `WITH RECURSIVE` query, following `skos:broader` and `skos:narrower` from either side at every step, inside the one vocabulary, combined with `UNION` so a cycle ends the walk. The field puts it inside its `Q` as a subquery (`uri__in=…values("uri")`), so no id set is materialised and the bound-parameter ceiling D9 described no longer applies to a branch. There is no `ConceptRelation`; links are copied from each record's document into `Link` (FS-003). Why: ADR 0024 removed the relation tables, ADR 0025 added `Link`, and ADR 0027 measured the recursive query at 10 to 240 milliseconds on 37,840 concepts, fast enough for every read.
- **The branch reads links stated from either side** (R5, "The hierarchy is stored one direction only … `narrower` is a reverse read"). A publisher's `skos:narrower` statements are kept as published (FS-005) and followed as they are (`tests/test_models.py::TestRecordQuerySetInBranch::test_in_branch_follows_a_link_stated_from_either_side_at_every_step`).

### Resolving a collection

- **A collection's members are read from its document as a list of URIs** (R3, "`Q(pk__in=<queryset of concept ids>)`", a subquery). `resolve_restriction()` fetches the collection, then filters on `uri__in=collection.member_uris()` (FS-004): one query to find the collection, and its members sent as bound parameters. The duplicate rows R3 guarded against cannot arise, because the filter is on the record's own column. A collection with more members than the database accepts bound parameters (32,766 on SQLite) would fail as D9 describes for a branch; no published collection comes near it.

### The several-concept field's write guard

- **The write guard reads the restriction, and is connected for every field** (R4: `_refuse_concepts_outside_vocabulary` "hard-code[s] the vocabulary test" and "is connected only `if self.vocabulary`"). `refuse_concepts_the_restriction_does_not_admit()` filters the incoming concepts by `field.get_limit_choices_to()` on a forward write and the concept itself on a reverse one, so the collection and branch need nothing of their own. `MultiConceptField.contribute_to_class()` connects it for every concrete declaration, so even a field naming no vocabulary refuses a collection (FS-006).

### An ordered collection's sequence

- **The position is a `Case` over the collection's member list, and the order a typed search returns to is by name** (R6 and D8: a `Subquery` annotation on `CollectionMember.position`; "the inherited `("label", "pk")` ordering"; "relevance order"). `ConceptAutocompleteView.order_queryset()` (`controlled_vocabularies/views.py`) annotates each record with its index in `collection.linked_uris("skos:memberList")` and orders by it and `pk`, only while the request carries no search term and only for a `skos:OrderedCollection`. Otherwise it keeps the view's own `ordering`, `(Lower("pref_label"), "pk")`: a typed search comes back in name order, not ranked by relevance (`tests/test_views.py::TestConceptAutocompleteOrderedCollectionSequence::test_a_typed_search_term_returns_to_relevance_order` asserts name order). There is no `CollectionMember`. The method is `order_queryset()`, as D12 found.
- **The form field's queryset is built from `Record`** (R1 and R6: `Concept.objects.complex_filter(...)` in `ConceptWidgetValidationMixin.get_queryset()`). It is `Record.objects.complex_filter(...)` (`controlled_vocabularies/forms.py`), and the endpoint narrows through `ConceptAutocompleteView.restrict_to_declaration()`.

### Declaration rules and messages

- **The helpers were renamed** (R7's `_normalise_vocabulary` and `_apply_vocabulary`; D13's `_default_help_text()`). The rules live in `normalise_vocabulary()`, `apply_restriction()` and `apply_vocabulary()`, and `require_uri()` refuses a value that is not a URI. `apply_vocabulary()` picks `default_restricted_help_text` or `default_help_text` inline, by whether `collection` or `branch` is set and never by its value, as D13 decided.
- **The branch has its own message, `invalid_branch`** (D11's "`invalid_restricted_<axis>`" pattern). `default_error_messages` holds `invalid_restricted` for a collection and `invalid_branch` for a branch, each with the named placeholders `value` and `restriction`.

### The check for an absent target

- **One query serves both restrictions** (R8, "Three target kinds, resolved in three queries"). `check_concept_field_restriction_targets()` (`controlled_vocabularies/checks.py`) reads the `(scheme__uri, uri, type)` triples of every target in one query and warns under `controlled_vocabularies.W005`, as R8 decided, for a collection missing from the named vocabulary or a branch root that is not a concept of it. Like W001 it stays quiet on `DatabaseError` and on `ImproperlyConfigured`.

### Tests

- **The test D10 renamed is gone** (D10, `TestSharedLimitChoicesToCallable.test_a_restriction_present_now_narrows_beyond_the_bare_vocabulary_q`). `tests/test_fields.py::TestSharedLimitChoicesToCallable` holds one test, `test_limit_choices_to_is_a_callable_resolved_on_demand`; what a restriction admits is tested by `TestCollectionRestrictionResolves` and `TestBranchRestrictionResolves`. A test in `TestSharedCollectionArgument` is still named `test_collection_stores_the_slug` though it stores a URI.
