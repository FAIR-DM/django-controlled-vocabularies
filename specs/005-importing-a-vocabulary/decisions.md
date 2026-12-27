# FS-005 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/006-import-published-skos/decisions.md (all of it: the opening and D1 to D55)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/007-import-keeps-published/decisions.md (all of it: the opening and D1 to D72; the opening and D18, D35, D39, D41 to D44, D46, D47, D50, D51, D54, D61 to D63, D66, D70 and D72, on how an imported row's slug is made, are also FS-002's; D37, about a fault in the tooling the feature was built with, is under "Tests and fixtures written while building", with that tooling's names replaced by what each was)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/008-import-from-command-line/decisions.md (all of it: the opening, which is word for word 007's and is kept once, and D1 to D23, and the second D19 and D20, which the old file numbered twice; D3, D8, D10, D15, D16, D20 and D21, on sources and fetching, are also FS-007's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/006-import-published-skos/spec.md, https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/007-import-keeps-published/spec.md and https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/008-import-from-command-line/spec.md (no clarifications: none of the three had a Clarifications section; their scope notes and assumptions are in the spec and, where the code differs, below)

Each section below keeps its own D-numbers, and the R-, FR-, SC- and US-numbers it cites belong to the old specification named in its section's "From 0NN." line: 006 (importing a published SKOS file), 007 (an import keeping every published language) and 008 (running an import from the command line). An R-number refers to that old specification's research, in [research.md](research.md). `#49`, `#50`, `#51` and `#52` are this repository's issues for identifiers, the import, its languages and the command. R1 to R6 written as items of work (as in "R1 shipped no such document" or "the second slice of R2") are the roadmap's items, `docs/ROADMAP.md`. "Articles" are the articles of `CONSTITUTION.md`. A T-number names a task in that old specification's task list, its `tasks.md`; a heading names the task by what it did instead (such as "the concepts step" or "the stored-slug fix"). Most of 006 and 007 was written before ADR 0024 replaced the relational tables (`Concept`, `ConceptLabel`, `ConceptNote`, `ConceptRelation`, `Collection`, the set-aside and normalised report buckets) with documents of published statements, and before the import stopped matching languages against `settings.LANGUAGES`. Those sections are kept as they were; "Where the code differs", at the end, says what the code does now.

## How these decisions were taken

From 006.

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking. Each
entry says what was unclear, what was chosen, and why the choice is defensible. Written when the spec was written;
extended while planning and during implementation as further decisions are taken.

From 007.

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking the
maintainer. Each entry states what was unclear, what was chosen, and why the choice is defensible.
The spec is the contract. This file is why the contract reads the way it does.

From 008. The opening of 008's decisions file is word for word 007's, above, so it is kept once.

## What an import keeps

From 006.

### D1 — The escrow promise is deferred, and the report carries its weight meanwhile

`CONTEXT.md` and constitution Article XI both promise that nothing imported is dropped: unknown
predicates are held verbatim as escrow in a JSON document and re-emitted on export. R1 shipped no
such document. `Concept` holds a scheme, a label, a slug, and an identifier; labels and notes are
relational rows; there is no notation, no mapping, and nowhere for a predicate the models do not
model.

A real published vocabulary carries all of those. So this feature had two possible shapes: build
the document store as part of import, or import what the models hold and report the rest.

Chosen: report the rest. Three reasons.

1. Escrow only pays for itself when something reads it back out, and that is export (R4). Verbatim
   storage with no export is a write-only column.
2. The document store is a storage redesign of the concept model — `CONTEXT.md` describes a shared
   and a translated document with a predicate registry driving routing. Folding that into the
   feature that first reads a file makes both harder to review and couples a reading capability to
   a schema migration.
3. The promise Article XI actually makes a curator is that nothing disappears *silently*. A report
   that names every set-aside value, with its reason, keeps that promise. It does not keep the
   round-trip promise, which is G4's business and R4's feature.

Confirmed with the maintainer at grilling. The consequence to carry forward: **Article XI's escrow
clause is not satisfied by this feature and must not be described as satisfied.** The escrow store
is its own feature, sequenced with export.

### D16 — a concept's scheme-membership predicates are read leniently: no reference at all is not a conflict

FR-006 requires concepts to land "inside the vocabulary being imported"; the spec's Edge Cases §1
separately requires a concept that *explicitly* claims a different vocabulary to be set aside
rather than silently reassigned. Neither text says what a concept with **no**
`skos:inScheme`/`skos:topConceptOf`/`skos:hasTopConcept` reference at all should do — real
published files are not always fully annotated, especially a single-vocabulary file where scheme
membership is implicit from context.

Chosen: absence of any scheme reference is read as belonging to the vocabulary being imported
(the same node the file also declares as `skos:Concept`, with nothing else naming it elsewhere),
not as a set-aside or fatal condition. Only an *explicit* reference to a different scheme URI
triggers `VOCABULARY_MISMATCH`. This keeps the base fixture's default behaviour permissive for the
common case (`tests/fixtures/skos/rocks.ttl`'s concepts all declare `inScheme` anyway, so this
choice is not exercised by that fixture) while still catching the case the spec names by name
(`mixed_scheme_membership.ttl`'s `foreign` concept).

### D50 — A node identified as a concept only through a scheme-membership predicate, never through `rdf:type`, is imported rather than left invisible (found in review)

`concept_nodes` came only from `graph.subjects(rdflib.RDF.type, SKOS.Concept)`. A node the file
identifies as a concept through `skos:inScheme`, `skos:topConceptOf`, or the scheme's own
`skos:hasTopConcept` — the identical three predicates `_scheme_refs` already reads to check for a
vocabulary mismatch — but which never states `rdf:type` at all, was invisible to the whole import: not
created, not set aside, not named anywhere in the report. A curator importing such a file got a green
result naming only the scheme, no concepts, and no explanation. This is not a hypothetical corner:
omitting `rdf:type` on a concept while still declaring its scheme membership is a real shape a
published file can take, and the governing rule stated across this whole review batch — "an unusable
value is set aside and reported; it is never dropped in silence" — applies just as much to a whole
*record* the file plainly means to include as it does to one field on a record already found.

**Decided: treat such a node as a concept, not merely report that one was skipped.** The silent no-op
was ruled out from the start (the review's own words); between "import it" and "refuse/report
it without importing", importing it is what the file's own membership predicates already say to do —
`skos:inScheme`/`skos:topConceptOf` on the node itself, or `skos:hasTopConcept` naming it from the
scheme, are not ambiguous about intent the way, say, an untyped node with no predicates at all would
be. A node reporting *itself* as a set-aside "found but not classified" case would be strictly less
useful than simply completing the classification the file's own predicates already supply, and every
downstream check this importer already runs (`_conflicting_scheme_ref`, `NO_PREFERRED_LABEL`,
`_identify`'s own blank-node/refused-identity fatal checks) applies to it exactly as it would to an
explicitly-typed concept — nothing about the rest of the pipeline needs to know the difference.

**Chosen: a new `_implied_concept_nodes(graph)` helper, folded into `concept_nodes` before scheme
disambiguation runs**, restricted to a node carrying **no** `rdf:type` triple whatsoever — a node the
file *does* type, as anything other than `skos:Concept`, is left entirely to whatever that type
already makes of it (a `skos:Collection`, a `skos:ConceptScheme`), never reclassified. Computed
graph-wide (`graph.subjects(SKOS.inScheme, None)` / `graph.subjects(SKOS.topConceptOf, None)` /
`graph.objects(None, SKOS.hasTopConcept)`), not scoped to one already-chosen scheme, because there is
no `declared_node` decided yet at the point this must run — `_choose_declared_scheme` itself already
uses `concept_nodes` to break a tie between multiple declared schemes by counting each one's members
(`_scheme_refs`), so folding the implied nodes in *before* that call, not after, means an implied
concept correctly counts toward its own scheme's membership tally too, not only toward whether it gets
imported at all.

**A node implied into a *foreign* scheme is not a special case — it falls through to the same
`VOCABULARY_MISMATCH` check an explicitly-typed foreign concept already gets**, since nothing about
`_conflicting_scheme_ref`/`_import_concepts` depends on how a node arrived in `concept_nodes`.
Likewise a node with no usable identity (a blank node, or a refused URI scheme) reaches the same
`_identify`-driven fatal path any other concept node does — no special-casing needed there either.

**One limitation, named rather than hidden.** This does not attempt to distinguish "this untyped node
is really a `Collection`, not a `Concept`" — a node with, say, `skos:memberList` but no `rdf:type` and
no scheme-membership predicate of its own stays entirely outside this fix's scope (and outside the
whole import, as before), since nothing here claims to guess a *collection's* implied type the way
`skos:inScheme`/`topConceptOf`/`hasTopConcept` specifically imply concept-hood. No fixture material
motivates guessing that case yet.

**Verified by mutation, at two independent layers.** Reverted `concept_nodes` to the original
type-only query. Four of the five new `TestConceptsImpliedByMembershipButNeverGivenAnRdfType` tests
failed (`Concept.DoesNotExist` / a `report.created` set missing all three implied concepts), and,
independently, `TestEverySkosPredicateIsReadOrReported`'s own new parametrized instance for the new
fixture failed too, naming `skos:hasTopConcept` on the scheme as neither reflected in a record nor
reported — proving the coverage gate itself, not only the dedicated test class, would have caught this
regressing. Restored immediately; full suite re-ran green.

**Revisit if:** a real published vocabulary motivates guessing collection-hood the same way — that is
new scope, not a correction to this decision's deliberate concept-only reading of the three
membership predicates.

### D43 — A URI already held by a record of a different kind is detected while reading, not left to a constraint (found in review)

The spec's own Edge Cases name this exactly: "later a concept's identifier is found to be held by a
record of a different kind — a collection in one file, a concept in another. This is a contradictory
source and is reported while reading, rather than surfacing as a database constraint violation."
`_import_concepts` consulted only `Concept.objects.get_by_uri`, and `_import_collections` only
`Collection.objects.get_by_uri` — each model's own `static_uri` uniqueness constraint is scoped to
that model alone, so the two identity spaces never collide at the database level, and nothing
compared them to each other. A file that types `ex:thing` as a `skos:Collection`, imported, followed
by a second file that types the identical `ex:thing` as a `skos:Concept`, produced two real, live
records asserting the same static URI — the sole identity Article IX establishes — with the run
reporting nothing at all.

**Chosen: before minting a new record for a URI, check the *other* model's identity space too.**
`_import_concepts`, on a `Concept.DoesNotExist` from `get_by_uri`, now also tries
`Collection.objects.get_by_uri` for the same URI before creating a `Concept`; `_import_collections`
carries the exact mirror check the other way. A hit in the other model sets the URI aside and
reported under a new `SetAsideReason.URI_HELD_BY_DIFFERENT_KIND` member, naming only the subject —
there is nothing else useful to name, since the point is precisely that a curator did not expect two
kinds of record to share this identifier — and the second record is never created. The check runs
only on the "would create a new record" branch: a URI that already matches a record of the *same*
kind is an ordinary update, not a clash, so this adds no cost to the common case.

**Why not check both directions from one place, once, up front?** `_import_concepts` and
`_import_collections` run at different points in `import_skos` (concepts first, collections last,
within the same `_import_concepts` call), and a URI can only be *about to be created* from inside the
function that owns that creation. A single shared pre-pass would either duplicate the two loops'
own identity resolution or run before concepts exist for a same-file clash to be caught against, so
the check stays local to each creation site, the same "checked at the point of the write, not
gathered separately" discipline every other set-aside-ahead-of-write check in this module already
follows (D25).

**This also closes the same-file case, not only the cross-file one the spec's own wording leads
with.** Because concepts are always fully written before `_import_collections` runs (within the same
`_import_concepts` call), a single file that types one URI as both a `skos:Concept` and a
`skos:Collection` is caught the same way: the concept is created first, and when the collection node
for the identical URI is reached, `Concept.objects.get_by_uri` already finds it. No fixture in this
corpus exercises this shape specifically — the review's own reproduction is cross-file — but the
mechanism does not need a same-file/cross-file distinction to work correctly either way.

**Verified independently for each direction, by mutation.** Disabling the concept-side check alone
left `test_a_concept_uri_already_held_by_a_collection_is_refused` failing while
`test_a_collection_uri_already_held_by_a_concept_is_refused` stayed green; disabling the
collection-side check alone reproduced the opposite pattern — confirming the two checks are
independently load-bearing, not a copy that happens to also pass by luck.

**Revisit if:** a future feature wants to *resolve* the clash (e.g., let a curator choose which kind
wins, or merge the two) rather than refuse the second record — that is new curatorial functionality,
not a correction to this rule, which only ever refuses silently colliding on one identifier.

### D21 — A vocabulary's description is read from `dcterms:description`, not a SKOS predicate

T016 asks for the vocabulary's own name and description to update on re-import, identifier
unchanged. SKOS itself defines no description predicate for a `skos:ConceptScheme` — `skos:prefLabel`
is name, `skos:definition` exists only for a `skos:Concept`. A description has to come from
somewhere, and the choice is between inventing a bespoke predicate no publisher will ever write and
reusing an existing, widely-published one.

Chosen: `dcterms:description` (`http://purl.org/dc/terms/description`), read the same way `name` is —
the effective default language's own value when tagged, falling back to any language when the scheme
carries none in it. This mirrors the alias CONTEXT.md already establishes for a concept's own
`definition` ("treat foreign `dcterms:description` as an import alias for it"), so the same publisher
convention now covers both the scheme and concept levels consistently, and no new dependency is
needed — `rdflib.namespace.DCTERMS` is a built-in namespace object, added to `mapping.py` alongside
`SKOS`.

Unlike `name` (required, never blanked when the file has nothing to offer, since an empty name
cannot produce a slug), `description` is optional on the model (`blank=True`) and is written
unconditionally from the file, including to empty when a previously-described vocabulary's updated
file drops the predicate — the file is authoritative for what it contains, and a description the
publisher removed is a value the publisher removed, the same as any other field-level correction
(D5). This is not frozen the way `default_language` is (D18): nothing anchors identity to it, so
there is no guard to collide with.

**Revisit if:** a predicate registry (`docs/brainstorm.md`) later formalises import aliases at the
scheme level the way it will for concepts — this alias would move there rather than staying
hand-coded in `_resolve_scheme`.

### D26 — Normalisation gets its own report bucket, not a `SetAsideReason` member

FR-009 requires that a foreign predicate normalised onto another — `dcterms:description` read as a
concept's `definition` — "MUST be reported, never applied silently." T021's own description lumps this in
with notation/mapping/unmodelled-predicate reporting in one sentence, then names it as its own,
separate sub-case. The question is what mechanism carries it: reuse `SetAsideReason` (add a new
member, or route it through an existing one), or something else.

Reusing `SetAsideReason` was rejected. Its own docstring, and every existing member, says what it
is: "the closed vocabulary of reasons an import *cannot store* something." A normalised value is
not that — it *is* stored, as `ConceptNote.Kind.DEFINITION`, exactly where a concept's own
`skos:definition` would have landed. Filing it under `set_aside` would make `report.set_aside`
lie to a caller who filters it expecting "things that did not make it in" (`#51`'s own use of
`set_aside_by_reason()` depends on that being true), and it would blur the exact distinction D1
draws between "reported and dropped" and "reported and kept."

Chosen: a fourth reason vocabulary, `NormalizedReason`, with its own `NormalizedEntry` dataclass
and `ImportReport.normalized` bucket — the same shape (`reason`/`subject`/`params`, frozen, lazily
translatable, one `render()`) `SetAsideReason`/`FatalReason` already established twice over (D7).
This is not new invention: it is the third instance of a pattern this report already commits to,
applied to a third, genuinely distinct outcome ("stored, but not verbatim") that the first two
outcomes ("not stored" / "run refused") do not cover. `FOREIGN_DEFINITION` is its only member for
now — no other normalisation exists yet in this feature — but the vocabulary is closed the same way
the other two are, ready for a second member without a shape change if one arrives later (a note
kind's own foreign-predicate alias, per D21's own "Revisit if").

**Revisit if:** a future normalisation needs a materially different shape than `subject` + named
`params` (e.g. one that spans two subjects) — that would be evidence the pattern doesn't generalise
a third time and needs its own reconsideration, not a third copy-paste.

### D27 — "Unmodelled predicate" is scoped to non-SKOS predicates only; a not-yet-built SKOS predicate is silently skipped

FR-014 covers "predicates the models have no place for." `skos:broader`/`narrower`/`related`
(US-4) and `skos:member`/`memberList` (US-5) are not read by this importer yet, but the models *do*
have a place for them — `ConceptRelation`, `Collection`, `CollectionMember` all exist in R1's
schema. Reporting them as `UNMODELLED_PREDICATE` now would be false on the words of the reason
itself, and it would also break `rocks.ttl`'s own baseline: `TestReportPopulatedByARealRun`'s
`test_a_first_import_reports_everything_as_created_nothing_as_updated` asserts `report.set_aside
== []` for a plain import of `rocks.ttl`, which carries `skos:broader`, `skos:related`, and both
collection-membership predicates. Any generic "everything not explicitly consumed on this concept"
walk would have broken that test the moment it ran, for a reason that has nothing to do with T021's
own scope.

Chosen: `_import_unheld_values()` only reports a predicate as `UNMODELLED_PREDICATE` when it falls
*outside* the SKOS namespace entirely — matching the acceptance text's own wording, "a predicate
from outside SKOS." A SKOS predicate the model has a home for but this importer doesn't read yet is
silently skipped, not reported, deferred to the story that builds its read path (T023-T030); a
predicate genuinely outside SKOS, with no model home at all regardless of story, is reported now.
This also means `skos:notation` and the six mapping predicates are checked *before* the generic
walk and excluded from it by `_HANDLED_CONCEPT_PREDICATES` — they are SKOS predicates the models
have no place for either, but they get their own named reasons (`NOTATION`/`MAPPING`) rather than
falling through to the generic, less specific `UNMODELLED_PREDICATE`.

**Revisit if:** a later story (US-4/US-5) lands and a SKOS predicate remains genuinely unbuilt with
no story left to claim it — at that point silently skipping it stops being "deferred" and starts
being "actually has no place," and it should move to being reported.

### D34 — Closing D27's gap exposed that "read or reported" needs more than one gate

D27 deferred reporting a SKOS predicate with a model home but no read path, on the rule that every
story would eventually claim it. US-4 and US-5 have now landed relationships and collections, so
T033 (tasks.md's own name for closing this) writes the check D27's "Revisit if" describes: every
SKOS predicate appearing anywhere in the fixture corpus — discovered by walking the files, the same
discipline `ALL_FIXTURES` already applies, not a hand-kept list — must be either read by the
importer or named in the report.

A first, deliberately naive version checked the discovered predicates against
`_HANDLED_CONCEPT_PREDICATES` alone — `_import_unheld_values`'s own gate, imported directly rather
than duplicated. It failed, correctly: `skos:hasTopConcept`, `skos:member`, and `skos:memberList`
are all genuinely read (by `_scheme_refs` and `_import_collections` respectively), but none of the
three is a *concept's own* predicate — `hasTopConcept` is stated by the scheme, `member`/`memberList`
by a collection — so none of them is a predicate `_import_unheld_values`'s per-concept walk ever
sees, and `_HANDLED_CONCEPT_PREDICATES`'s own name says exactly that scope. Fixed in the test, not
production: a small `_READ_BUT_NOT_AT_CONCEPT_LEVEL` set names the three explicitly, so the test's
own "recognised" set matches what the importer actually reads across all three node kinds (concept,
scheme, collection), not only the one internal constant that happens to gate the concept-level case.

No production code changed — every predicate the fixture corpus carries was already read or
reported by the time US-5 landed; this closes the gap by proving it, and by making a future SKOS
predicate added to a fixture without either a read path or a report reason fail loudly instead of
passing silently.

**Revisit if:** a fourth node kind starts carrying SKOS predicates (this feature currently reads
from concepts, the scheme, and collections only) — the test's `_READ_BUT_NOT_AT_CONCEPT_LEVEL` set
would need a fourth category, and at that point hand-listing per-node-kind exemptions may be worth
replacing with something the test derives structurally instead.

### D45 — Unmodelled-predicate reporting is generalised past the concept-only walk it was built for (found in review)

`_import_unheld_values` — the function that reports a predicate genuinely outside SKOS under
`SetAsideReason.UNMODELLED_PREDICATE` — was called exactly once, from `_import_concept_content`, so
it only ever walked a *concept* node's own predicates. Neither `_resolve_scheme` nor
`_import_collections` ran an equivalent walk over the vocabulary's own scheme node or a collection
node, so a non-SKOS predicate asserted on either — a curator's own `ex:owner` on the scheme, an
`ex:curatedBy` on a collection — was read by nothing and reported by nothing: dropped exactly as
silently as an unmodelled concept predicate would have been before T021 built this mechanism at all.
FR-014's own wording ("predicates the models have no place for") names no node kind restriction, and
D27's justification for the one deliberate exclusion this mechanism already carries — a SKOS
predicate with a model home but no read path yet, silently skipped rather than reported, because "a
later story will claim it" — has no equivalent argument for a predicate genuinely outside SKOS
entirely: no story was ever going to claim `ex:owner`, on any node kind.

**Chosen: extract the third, node-kind-agnostic clause of `_import_unheld_values`'s own walk into a
shared `_report_unmodelled_predicates(graph, node, uri, handled, report)`, parameterised by a
per-node-kind `handled` set, and call it once for each of the three record kinds this module
creates.** `_HANDLED_CONCEPT_PREDICATES` (unchanged) still gates the concept-level call;
`_HANDLED_SCHEME_PREDICATES` (new — identity, `skos:prefLabel`, `skos:hasTopConcept`,
`dcterms:description`) gates a new call at the end of `_resolve_scheme`; `_HANDLED_COLLECTION_PREDICATES`
(new — identity, `skos:prefLabel`, `skos:member`, `skos:memberList`) gates a new call inside
`_import_collections`'s own per-collection loop. Deliberately *not* extended to the `skos:notation`/
mapping-predicate checks that also live in `_import_unheld_values`: those two are concept-specific
SKOS constructs by the vocabulary's own semantics (a mapping links one *concept* to another across
vocabularies; a notation identifies a *concept*), the review finding names only the generic
"unmodelled predicate" gap, and extending notation/mapping reporting to scheme and collection nodes
with no fixture material motivating it would be exactly the speculative reporting D27 already argues
against for a predicate nothing asks to see reported.

**Placement of the new calls matters.** The scheme call runs only once the scheme row itself has
been resolved and saved — a scheme that cannot be resolved at all (`VOCABULARY_UNDETERMINED`/
`VOCABULARY_TARGET_MISMATCH`/`VOCABULARY_AMBIGUOUS`) never reaches it, consistent with every other
predicate-level check in this module only running for a record that is actually going to exist. The
collection call runs only for a collection that passed both this fix's own D42/D43 identity checks
and was actually saved — a collection set aside for belonging to another vocabulary, or for its URI
clashing with a concept's, has no row for a non-SKOS predicate to be "on" in any sense a curator
would recognise, so it is not walked either.

**Reproduced before the fix:** a fixture carrying a scheme node with `ex:owner` and a collection node
with `ex:curatedBy` imported cleanly, with neither predicate appearing anywhere in
`report.set_aside` — confirmed by two failing tests before the production change, one per node kind.

**Verified independently for each node kind, by mutation.** Disabling only the scheme-level call left
the collection-level test green and only the scheme-level test failing; disabling only the
collection-level call reproduced the opposite pattern — confirming the two calls are independently
load-bearing.

**Revisit if:** a future story finds a real published vocabulary using `skos:notation` or a mapping
predicate on a scheme or collection node with a use worth modelling — that is new capability
(a place to *store* it, or a considered reason to report it under NOTATION/MAPPING rather than the
generic UNMODELLED_PREDICATE), not a correction to this decision's deliberate scope limit.

### D46 — The predicate-coverage gate is rewritten to check actual evidence, not membership in production's own exclusion set (found in review)

`tests/test_exchange/test_skos.py::TestEverySkosPredicateIsReadOrReported` (T033, D34) computed a
`recognised` set from `_HANDLED_CONCEPT_PREDICATES | _READ_BUT_NOT_AT_CONCEPT_LEVEL` — the first
imported directly from `skos.py`, the second a small hand-kept set naming the three predicates read
at a node kind other than a concept's own — and asserted every SKOS predicate found anywhere in the
fixture corpus was a member. D34's own account of this test says plainly what membership means:
"not double-reported by `_import_unheld_values`." That is a different claim than the one FR-014 and
this test's own docstring actually make — "read by the importer, or named in the report" — and the
gap between the two is exactly the shape of defect this fix's description names: adding a predicate to
`_HANDLED_CONCEPT_PREDICATES` with no read path behind it makes the predicate "recognised" and the
test pass, in the same edit that makes the importer silently stop accounting for it. The test's own
"recognised" set and the constant a regression would touch were the same object; the test could not,
structurally, ever catch that shape of regression.

**Chosen: rebuild the test on independent evidence.** For every fixture that can succeed standing
alone (`scheme=None`, no pre-seeded database — the same discovery walk `ALL_FIXTURES` already uses,
now filtered to exclude the fatal-path fixtures and the two that need a caller-supplied target this
sweep does not attempt to construct, each already exercised directly by its own dedicated test
class), the test imports it and, for every SKOS predicate the graph carries on a node this importer
actually treats as a record (a concept, the vocabulary's own resolved scheme node — never a second,
merely-referenced declared scheme, as in `mixed_scheme_membership.ttl`'s "other" — or a collection),
requires direct evidence: a matching `ConceptLabel`/`ConceptNote`/`ConceptRelation`/`CollectionMember`
row, a matching `Concept.label` or `ConceptScheme.name`/`Collection.name` value, or a matching
`report.set_aside`/`report.normalized` entry naming the same subject and, where the reason carries
one, the same language or predicate. None of this evidence-gathering imports anything from `skos.py`:
`_COVERAGE_LABEL_KIND`/`_COVERAGE_NOTE_KIND`/`_COVERAGE_MAPPING_CURIE` restate the SKOS
specification's own predicate-to-kind vocabulary independently, in the test file, so a future
regression in production's own classification has no matching classification in the test to hide
behind.

**A record entirely excluded this run — set aside under `NO_PREFERRED_LABEL`, `VOCABULARY_MISMATCH`,
`EMPTY_SLUG`, or this fix's own `ALREADY_IN_ANOTHER_VOCABULARY`/`URI_HELD_BY_DIFFERENT_KIND` — blanket-
covers every one of its own predicates.** There is no record for any of them to have landed against,
and the set-aside entry already explains why the whole node was skipped; requiring separate evidence
per predicate on a node that was never created would be checking for something that cannot exist.
This is narrower than it might look: a record that *was* created, with only one specific value set
aside (`UNCONFIGURED_LANGUAGE`, `SURPLUS_PREFERRED_LABEL`, `NOTATION`, `MAPPING`, `MISSING_MEMBER`,
`MISSING_RELATION_END`, `RELATION_DISJOINTNESS`) does **not** get this blanket treatment — every one
of *that* node's other predicates still needs its own evidence, exactly the distinction a first draft
of this rewrite missed (treating any subject appearing in *any* set-aside entry as wholly excused,
which would have let `unmodelled_and_normalised_values.ttl`'s own `widget` concept's `prefLabel` pass
unverified merely because `widget` also carries a separately-reported notation).

**Proven stronger by mutation, not merely argued.** Disabling `skos:broader`/`skos:narrower` reading
in `_import_relations` (commenting out the two `graph.objects(node, SKOS.broader/narrower)` loops)
while leaving `_HANDLED_CONCEPT_PREDICATES` completely unchanged — the exact shape of regression this
fix exists to catch — reproduces the old test's own logic (rebuilt inline against the unmodified
constant) still passing, `unrecognised == set()`, while the new, rewritten test fails on eleven
fixtures, naming `skos:broader`/`skos:narrower` on the concepts whose relation no longer lands or is
reported. Reverted immediately after recording the result; no production code was left changed by
this probe.

**One honest limitation, not hidden in new clothes.** The rewrite is fixture-by-fixture, not a single
global sweep, and it excludes the fatal-path fixtures and two target-requiring ones
(`_PREDICATE_COVERAGE_EXCLUDED_FIXTURES`) because a failed run has no resulting record and no
non-fatal report entry for a predicate's coverage to appear in — there is nothing behavioural left to
check on a run that wrote nothing. Their own predicates are still exercised, just by the test classes
built to exercise those specific fixtures directly (named in the exclusion set's own comments), not
by this generic sweep. A fully global, no-exclusions version was not attempted: it would need this
test to also supply a synthetic target scheme for the ambiguous/undeclared cases, which risks
asserting behaviour these fixtures were never built to have and duplicating what
`TestChoosingBetweenDeclaredVocabularies`/`TestImportSkosVocabulary` already cover on purpose.

**Revisit if:** a SKOS predicate this dispatcher has no case for yet reaches the fixture corpus — it
is treated as uncovered (a hard failure naming the predicate) rather than silently skipped, which is
deliberate: a new predicate must earn its own evidence rule in `_coverage_predicate_covered`, the
same discipline this whole fix exists to enforce on production's own classification.

## Languages

From 006.

### D2 — Language filtering lands here whether or not it was meant to, and that narrows #51

`ConceptLabel.clean()` and `ConceptNote.clean()` each refuse a `language` outside
`settings.LANGUAGES`, and `Concept.add_label` / `Concept.add_note` — the write path R1 built for
this — call `full_clean()` before saving. An import that wanted to keep every language a published
file carries would have to bypass those helpers and write rows directly, defeating a stated model
invariant to store content nothing in the app can display.

So the filtering #51 was written to own happens here, mechanically, as a consequence of the models.
What #51 is left owning:

- the curator-facing quality of the report — "told plainly what was left behind", grouped and
  counted rather than a raw list of set-aside entries;
- the explicit guarantee, tested, that adding a language to the site and re-importing populates it
  for concepts already present. This feature makes that true as a side effect of D5 (the file is
  authoritative for records it contains), but true-by-accident is not the same as guaranteed, and
  the guarantee is what a curator relies on.

This is flagged at the approval of the specification rather than absorbed, because it changes what a sibling issue is
for and that is the maintainer's call, not this feature's.

### D25 — Labels and notes are filtered by language *before* the write, never by catching the model's own refusal

FR-014 requires a value in an unconfigured language to be set aside and reported, not stored. Both
paths to that outcome are available: check `language in settings.LANGUAGES` before calling
`Concept.add_label`/`add_note` at all, or call it unconditionally and catch the `ValidationError`
`ConceptLabel.clean()`/`ConceptNote.clean()` already raise for exactly this case (the same check,
duplicated). The task description names the choice explicitly rather than letting it default to
whichever came out of T018/T019's first draft (both left the filter out entirely, since every
fixture up to T020 used only configured languages — decisions.md's T018/T019 entries flag this as
their own known gap, not an oversight).

Chosen: filter ahead of the write. Three reasons.

1. **The exception is not shaped for this.** `full_clean()` raises one `ValidationError` naming
   every invalid field on the row at once (language *and*, independently, kind/kind-specific rules).
   Catching it and assuming the language is *why* it failed would silently swallow a genuinely
   different defect — a future rule added to `clean()` would then get misreported as
   "unconfigured language" instead of surfacing on its own terms.
2. **A caught exception cannot cheaply say *how many*.** FR-014/T020 both ask for a count, and the
   report's own contract (D7) already counts via `set_aside_by_reason()` grouping one entry per
   value — catching per-attempt still works for that, but only because the importer already loops
   value-by-value; the filter-ahead version needs no `try`/`except` scaffolding to get there, since
   the check and the report call sit next to each other in the same branch.
3. **Article XI's own language**, restated by decisions.md D2, is that this filtering is
   "mechanical" — a plain membership check *is* mechanical; reacting to an exception the model
   raises for its own protection is treating a safety net as a routing decision, which the description of T020 calls out directly ("the importer must not rely on the exception as its control flow").

`ConceptLabel.clean()`/`ConceptNote.clean()`'s own language check is not redundant with this: it
remains the backstop for every write path that is *not* this importer (the admin, a future editing
UI, a factory), exactly as it already was before this decision.

**Revisit if:** a future note/label rule needs richer set-aside detail than "the language was
wrong" (e.g. distinguishing an invalid language code from a merely unconfigured one) — at that
point the filter-ahead check may need to grow past a plain membership test, but should still stay
ahead of the write rather than move to a catch.

### D38 — A surplus preferred label is kept deterministically and reported, in every configured language (found in review)

A review of the merged feature found that D25 only implemented half of what FR-014 requires for a
second `skos:prefLabel` in one language. `ConceptLabel.clean()` allows at most one `PREFERRED` row
per (concept, language) — the default language via `Concept.label`'s own identity anchor, any other
configured language via the model's own uniqueness check — but `_import_labels` wrote every
non-default-language `PREFERRED` literal unconditionally, so a second one in the same language raised
the model's own uncaught `ValidationError` (the first fix). Worse, in the default language the surplus was not
even an exception: `_import_labels`'s own `if kind == PREFERRED and language == default_language:
continue` line skips *every* literal in that language, including the ones `_preferred_label_in`
(`_import_concepts`) never chose for `Concept.label` — dropped with no report at all, a plain
violation of Article XI's "never applied silently" and the README's own "nothing a file contains is
ever dropped in silence" (the second fix).

**Chosen: one deterministic winner per language, the same rule already used for the default
language.** `_import_labels` now groups every `skos:prefLabel` literal on a concept node by language
and keeps the lexicographically-first value in each — exactly `_preferred_label_in`'s own
sort-and-first-value rule (T009), so a re-import of the identical file always keeps the identical
value, and the default language's own winner computed this way is guaranteed to equal `concept.label`
without recomputing it a second time. Every other value in that language — surplus, never a winner —
is set aside and reported under a new `SetAsideReason.SURPLUS_PREFERRED_LABEL` member, added following
D26's pattern exactly (translatable template, named `%(subject)s`/`%(language)s` placeholders, an
`_EXAMPLE_PARAMS` entry in `test_report.py`). One reason serves both fixes deliberately: a surplus
preferred label is the same defect in the default language as in any other — "more than one value
claims to be the one preferred label in this language" — and giving the second fix its own reason would draw a
distinction the two cases do not actually have.

**Landed as two separate commits, not one, even though both are one function's worth of change.**
The first fix (the crash: a second preferred label in a *non-default* configured language) was implemented,
tested, mutation-probed, and committed first, deliberately leaving the default-language branch's
silent skip untouched — reproducing exactly the review's own numbered order and letting each fix's
own test and mutation probe stand against a minimal, isolated diff. The second fix (the silent drop in the
*default* language) is the second commit, extending the same `preferred_by_language`/`preferred_kept`
machinery the first fix already introduced to also report — never write, `Concept.label` already holds the
winner — a default-language surplus.

**The unconfigured-language check still runs first, per literal, unchanged.** A `skos:prefLabel` in a
language the site is not configured for is reported once per literal via the existing
`SetAsideReason.UNCONFIGURED_LANGUAGE` path regardless of how many there are — cardinality does not
matter there, since none of them would ever reach `add_label` anyway — so `SURPLUS_PREFERRED_LABEL`
is only ever reported for a language that *is* configured, avoiding a double report of the same
unusable value under two different reasons.

**Revisit if:** a future story needs to know *which* value was kept, not only that a surplus one was
dropped — the template currently names the language and the concept but not the winning text, matching
every other set-aside reason's own convention of not carrying the value at fault as a param.

### D48 — An untagged (or non-literal) label/note value is set aside and reported, never guessed into the default language (found in review)

`_import_labels` and `_import_notes` both `continue`d on a `graph.objects()` value that was not an
`rdflib.Literal`, or that carried no `.language`, with no `report.set_aside`/`report.normalized` entry
either way — dropped exactly as silently as if `_import_unheld_values` had never been built.
`_report_unmodelled_predicates` could not catch it: it skips every predicate inside the SKOS namespace
unconditionally, on the reasoning (D45's own words) that "the models do have a place for it" — true
of the *predicate*, not of a specific *value* on it that carries nothing the models can key a language
by. Reproduced before any test: a concept carrying a tagged `skos:prefLabel "Alpha"@en` alongside an
untagged `skos:altLabel "plain alt"` and an untagged `skos:definition "plain definition"` imported
with `report.set_aside == []` and `report.normalized == []` — both values gone with no trace, exactly
the silent-drop Article XI and the README's own "nothing a file contains is ever dropped in silence"
forbid. A `skos:definition <some-uri>` — an object that is not a `Literal` at all — falls through the
identical branch and is silently dropped the same way.

**Two options, decided from FR-008/FR-009 and the models rather than picked for convenience.**
FR-008: "Preferred, alternative, and hidden labels MUST be stored against their concept, each with its
language and kind." FR-009: notes "MUST be stored against their concept... each with its language."
Both require a language; an untagged value carries none — not an unconfigured one, none at all — so
neither requirement can be met by storing it as given. The alternative, storing it against the
vocabulary's effective default language, would be inventing a fact the file never asserted, and it is
not merely a stylistic overreach: for a `PREFERRED` value specifically, the default-language slot is
already spoken for by `Concept.label` (`_preferred_label_in`'s own deterministic pick from *tagged*
default-language literals only), and `ConceptLabel._reject_default_language_preferred` refuses a
`PREFERRED` row in that language outright — so treating an untagged `prefLabel` as "default language"
would either silently collide with an already-chosen `Concept.label` or have to be set aside anyway
the moment it is attempted, making "store it" not even a real option for that one kind, and applying
it only to `altLabel`/`hiddenLabel`/notes while refusing it for `prefLabel` would be an inconsistent
half-measure for what is one defect. **Chosen: set aside and report, uniformly, under a new
`SetAsideReason.NO_LANGUAGE_TAG`** — the same "unusable value, never dropped in silence, never
crashes the run" treatment this feature already gives every other value it cannot store, applied here
without inventing a language the publisher never wrote down. The non-`Literal` case (`skos:definition
<uri>`) gets the same reason and the same treatment: it is not language-tagged text either, for a
different reason than a missing tag, but the outcome the models can offer it is identical.

**One report entry per predicate per subject, naming the predicate's own CURIE** (`skos:altLabel`,
`skos:definition`, ...) via a new `_skos_curie()` helper in `skos.py` — every `LABEL_PREDICATES`/
`NOTE_PREDICATES` key is a SKOS predicate, so a lookup table is unnecessary; this mirrors the
readable-CURIE convention `MAPPING_PREDICATES` already established for its own reports. The
`dcterms:description` alias loop in `_import_notes` carries the identical defect one predicate over —
same silent `continue`, same governing FR-009 wording — and is fixed the same way, reporting
`predicate="dcterms:description"` (the literal string constant already used for its
`NormalizedReason.FOREIGN_DEFINITION` report, kept consistent).

**The predicate-coverage gate's own blind spot closed too.**
`TestEverySkosPredicateIsReadOrReported`'s `_coverage_predicate_covered` skipped any label/note
triple whose object was untagged or non-literal outright (`or not isinstance(literal, rdflib.Literal)
or not literal.language: continue`) before ever asking whether it had evidence — which is exactly why
no existing fixture or test noticed this defect despite that gate's own stated purpose (D46: "read by
the importer, or named in the report"). Replaced with a call to a new `_coverage_untagged_covered`
helper, checking for a matching `NO_LANGUAGE_TAG` entry instead of skipping; a new
`_COVERAGE_LABEL_NOTE_CURIE` table restates the predicate→CURIE mapping independently in the test
file (D46's own "no shared classification with production" discipline), rather than importing
`_skos_curie` from `skos.py`. `untagged_literal_values.ttl` — the new fixture, auto-discovered by
`ALL_FIXTURES` — now exercises this gate too.

**Verified by mutation, at two layers.** Reverted the `report.add_set_aside(NO_LANGUAGE_TAG, ...)`
call in both `_import_labels` and `_import_notes` (all three sites: the label loop, the native note
loop, the `dcterms:description` loop) back to a bare `continue`. Three of the five new
`TestUntaggedOrNonLiteralValuesAreSetAside` tests failed (`0 == 2`/`0 == 1`), and, independently, the
predicate-coverage gate's own new parametrized instance for `untagged_literal_values.ttl` failed too,
naming both `skos:altLabel` and `skos:definition` on `alpha` as uncovered — proving the gate itself,
not only the dedicated test class, would have caught this regressing. Restored immediately; full
suite re-ran green.

**Revisit if:** a future story gives the models a real place to store a value with no language (a
language-neutral text field, or an explicit "unknown language" marker) — that is new modelling
capability, not a correction to this decision's reading of FR-008/FR-009 as written today.

From 007.

### D1 — The feature survived intake, and what it survived on

This feature was very nearly absorbed by its own dependency. [#50](https://github.com/SamuelJennings/django-controlled-vocabularies/issues/50)
delivered the language filtering #51 was written to own, mechanically, because `ConceptLabel` and
`ConceptNote` refuse an unconfigured language on the write path the import uses. #50's own
`decisions.md` D2 recorded that and named what it believed was left: the curator-facing quality of
the report, and an additive re-import guarantee that was true by side effect rather than by test.

Neither of those alone justifies a feature loop. A tested guarantee is a test, and a grouping
helper already existed. What kept #51 alive was a third thing neither issue had noticed: matching
was exact string equality against the codes in `settings.LANGUAGES`, so a site configured for
`en-gb` importing a vocabulary published as `en` stored nothing and reported the entire vocabulary
as unreadable. Regional variants are ordinary in published SKOS, so the issue's first sentence —
"keep the languages their site is configured for" — was not in fact satisfied.

The maintainer confirmed at intake that a variant should be kept, and separately that the match
runs in both directions. That is the feature.

### D2 — Matching is by base language, in both directions

Settled with the maintainer at intake rather than derived here, but the reasoning is worth keeping
because it bounds everything below.

*General to specific* — a file's `en` filling an `en-gb` site's slot — is uncontested: one source
value, one destination, no competition. *Specific to general* — a file's `en-gb` filling an `en`
site's slot — is the direction that creates contests, because published vocabularies routinely
carry several variants of one language and the destination may hold only one.

Refusing the second direction was considered. It avoids every contest below and it is the smaller
change. It was rejected because it leaves the exact failure the issue was written about intact: a
site on plain `en` importing a vocabulary published only as `en-gb` still stores nothing and still
reports the whole vocabulary as content it cannot read. A rule that fixes half of a symmetric
problem is harder to explain than either of the rules it sits between.

### D3 — An exact match always wins, and the least specific configured language receives an orphan

Two precedence rules, both following from the same principle: the site's own declaration is better
evidence of what a curator wants than anything inferred from the file.

An exact tag match is never displaced by a variant, because a publisher who tagged a value `en-gb`
and a site that configured `en-gb` agree, and no third value should come between them.

Where several configured languages share a base and none matches exactly — a site on both `en` and
`en-gb` receiving an `en-us` value — the value goes to the least specific, `en`. It is a variant of
neither, so neither has a claim by exactness, and the broader audience is the destination that
serves more readers. Sorting configured codes and taking the first happens to produce the same
answer here, but for the wrong reason, and would diverge on a site configured for `en-gb` and
`en-us` alone.

### D4 — The contest exists only where the destination has one slot

The draft of this spec got this wrong, and the coverage scan caught it. The first version of FR-003
said that where a file offers several variants of one configured language, one wins and the rest are
set aside. That is right for a preferred label and wrong for everything else.

`ConceptLabel`'s uniqueness constraint is `UniqueConstraint(fields=["concept", "language"],
condition=Q(kind="preferred"))` — conditional on the preferred kind. `ConceptNote` declares no
uniqueness constraint at all. So a concept may hold as many alternative labels, hidden labels, and
notes per language as a file offers, and collapsing `en-gb` "Colour" and `en-us` "Color" into one
alternative label would discard content the models were willing to store, inside a feature whose
entire purpose is to stop discarding content.

The rule is therefore scoped: a contest is resolved only where the models hold at most one value of
that kind per language. Everywhere else, every variant value is kept.

This is worth stating as a general shape rather than a fix. The destination's capacity, not the
source's shape, decides whether there is a contest at all.

### D5 — The predominant variant wins a contest, not the alphabetically first

Where a contest does exist and no exact match resolves it, the variant the vocabulary predominantly
publishes in is kept, with ties broken by language code.

Taking whichever variant sorts first is equally deterministic and one line simpler. It was rejected
because it hands a curator on `en` the `en-au` spelling of a vocabulary published overwhelmingly in
`en-gb`, and no reader of the file could reconstruct why. Predominance is a property of the document
the curator is importing, so the answer is at least explicable from the thing in front of them.

The rule is also not new to this codebase. #50 already resolves a vocabulary's default language as
"the language the vocabulary declares itself in, else the language most of its concepts' preferred
labels use, tied deterministically", so this reuses an established rule rather than introducing a
second one that a reader would have to hold separately.

### D6 — Script-differing variants are joined, and this is the rule's sharpest edge

`zh-Hans` and `zh-Hant` share the base language `zh` and are not mutually readable. Under the agreed
rule, a site configured for `zh-Hans` importing a vocabulary published as `zh-Hant` receives content
in a script its readers may not be able to use.

This is recorded rather than fixed. Three reasons:

- The alternative is a script-awareness rule, which the intake discussion never reached and which
  would need its own decision about what counts as a compatible script.
- It is not silent. Every variant substitution is reported as one (FR-006), so the curator can see
  that their `zh-Hans` slot holds `zh-Hant` content and act on it.
- The failure it replaces is worse. Before this feature, that same import stored nothing at all.

It is raised at the approval of the specification rather than absorbed, because narrowing the agreed rule is a
maintainer decision and not this feature's to take.

### D7 — The account answers "what should I change", not "what happened"

The issue asks that a curator be "told plainly what was left behind". #50 already records every
set-aside value with its reason and its language, and already groups those records by reason, so
the literal reading of that sentence was satisfied before this feature started.

The gap is what the grouping is *for*. A per-reason total of 359 values in languages the site is not
configured for is a fact a curator can do nothing with. A breakdown showing 312 of them are French
tells them that configuring one language recovers most of the vocabulary, which is a decision.

So the account is a count per published language, exposed as data. Ranking languages by what
configuring them would recover is then arithmetic the caller does, and #52 renders.

It is present and empty after a clean run rather than absent. An absent account and an account of
zero read identically to a person and differently to a caller, and #52 renders from it without
knowing which kind of run produced it.

### D8 — A substitution is reported even though the value was stored

Article XI requires that nothing be applied silently. A value published as `en` and stored under
`en-gb` did make it in, so it is not a set-aside, but it also is not what the file said.

#50 already built the shape for exactly this: `NormalizedEntry`, a bucket separate from set-asides,
holding values that were stored under a different predicate than the file asserted. A variant
substitution is the same kind of event one axis over — stored under a different *language* than the
file asserted — so it belongs in that bucket rather than in a third one, and a caller filtering for
"things that did not make it in" keeps getting a truthful answer.

### D10 — No compatibility path is owed, and that is a decision

This feature changes what an import stores. A site that imported a vocabulary, upgraded, and
re-imported would gain content it did not have before.

That would ordinarily oblige a migration note. It does not here, because no published release
carries the previous rule: the package is at `0.0.x`, and its first publish is the v0.1.0 milestone
this work sits inside. The absence of a compatibility path is recorded so that it reads as a
decision taken against a checked fact rather than a question nobody asked.

### D11 — New terms go in the glossary, not only in this spec

Base language, variant, and substitution are all new to this project's vocabulary, and two of the
three will appear in messages a curator reads. `CONTEXT.md` is where this project keeps its
glossary, so that is where they belong. A term defined only inside a spec is a term defined nowhere,
as far as a reader of the report is concerned.

### D12 — What the design review changed, and what it did not

The design review — three reviews, one lens each, run against the plan before any code existed —
returned `request_changes` on all three lenses: four verified high findings, eight medium, ten low.
Every high was checked against the code before it was accepted, and all four held. They are recorded
here as D13 to D16 because each settles something the plan had left to implementation.

Two things the design review did **not** change are worth recording, so a later reader does not reopen them.
It found no task without spec or constitution provenance, so there was no scope creep to cut. And it
confirmed the two structural judgements the plan had already made: one `LanguageMatcher` with no base
class, no registry and no settings hook is right-sized, and `models.py::_configured_language_codes`
stays where it is, because folding it into `exchange` would invert the dependency.

The design review is also the reason `skos.py::configured_language_codes()` is deleted rather than left in
place. The plan cited that function as its own Article XIV justification and then would have shipped
it alongside the class that replaced it.

**Round two** ran the same three lenses against the revised artefacts and returned `approve` on all
three, risk `low`, with no critical or high findings — so the design review passed and one design-review
cycle was spent. Round two's mediums were applied in the same pass rather than carried as watch
items, because each was a one-sentence artefact edit and several corrected factual errors introduced
by the round-one fixes.

Two of those are worth naming, because they are the same mistake twice and a third occurrence is
plausible. The plan's call-site enumeration asserted "these are the whole surface" at four sites, was
falsified at five, reasserted it, and was falsified again at eight — `SkosGraph.first_literal`'s
`language=` filter decides what the vocabulary and its collections are *named*, and its any-language
fallback would have named a `de-at` vocabulary in whatever language sorted first on a `de` site. The
count now carries a warning to check it rather than grep it. Separately, the FR-010 test written to
run "under Django's default `LANGUAGES`" would have run under `tests/settings.py`'s own three-language
list and pinned nothing at all, while reading in the record as an obligation met — the shape of an
unconsumed declaration, and the reason D17's mitigation now names
`@override_settings(LANGUAGES=global_settings.LANGUAGES)` explicitly.

### D13 — The winner rule is one computation, not two that happen to agree

`Concept.label` is chosen in `preferred_label_in` (`skos.py:190`, called once, at `:677`); the
surplus report is computed from `preferred_kept` in `import_labels` (`:530`). They are independent,
and today they agree only because both are `sorted(...)[0]` over the same raw-tag group. The plan
changed the rule in one of them.

Left that way, the failure is not a mismatch a test would call cosmetic. `Concept.label` would hold
one value while the report named that same value as a surplus set-aside, and stored the true winner
nowhere — a report contradicting the database, inside a feature whose subject is telling a curator
the truth about what was kept.

The rule therefore lives on `LanguageMatcher` and both call sites read it. This also puts the
predominance ranking where it is used rather than reaching into the matcher from `import_labels`,
which is Article XIV — the article this plan cites as its own justification.

### D14 — A contest loser is not a surplus preferred label

`research.md` R4 reused `SetAsideReason.SURPLUS_PREFERRED_LABEL` for a value beaten by a sibling
variant, on the argument that a second reason would split one concept across two names. The argument
was wrong about the concept.

`SURPLUS_PREFERRED_LABEL` means a concept carries more than one preferred label **in one and the same
language**, and its message says so in the words a curator reads. For a value published `en-us` and
beaten by an `en-gb` sibling, the file carries exactly one `en-us` preferred label, so that sentence
is false. Article XI is not satisfied by surfacing something wrongly.

The deciding argument is FR-008's, though. The account exists so a curator can rank languages by what
configuring them would recover, and the two populations differ on exactly that: nothing recovers a
same-language duplicate, while configuring its published tag recovers a contest loser. One reason
carrying both makes the account tell the curator that configuring a language they already have would
recover content. A closed vocabulary is what keeps two causes with two remedies apart, so the second
member is the article's purpose rather than a departure from it.

### D15 — Determinism needs a rule for equally-specific candidates, and FR-002 has none

D3 settled that an orphan value goes to the least specific configured language sharing its base, and
noted in passing that sorting the codes would give the same answer "for the wrong reason". It never
answered the case where two candidates are **equally** specific and neither matches exactly.

That case is reachable without anyone configuring it. A project that never declares `LANGUAGES`
inherits Django's 99-language default, and `zh-hans` / `zh-hant` is the one base in that list with
two equally-specific variants and no bare base. `configured_language_codes()` returns a `set`, whose
iteration order varies between processes — measured, both orders came back across five fresh runs. So
the same file would store Simplified on one run and Traditional on the next, and SC-006 already
requires the same file to import the same way twice.

The lower code wins, ordered lexicographically, computed over an ordered sequence rather than a set.
This is FR-003's own tie-break one level up rather than a second rule a reader must hold, and it is
the only rule that makes an already-approved success criterion achievable. Recorded here rather than
taken back to the maintainer for that reason — it settles a gap inside an approved requirement, it
changes no approved behaviour, and it is flagged in the plan notification for veto.

### D16 — FR-009's identity guarantee is about concepts, not label rows

FR-009 forbids altering "any record's identifier, local address, or database identity" across a
re-import. Read literally over all records, it cannot hold: #50's importer runs
`concept.labels.all().delete()` and recreates every label and note row on every run, so their primary
keys change by design.

The requirement is not thereby unsatisfiable, it is unscoped. Its second clause — that no other
language's **stored values** are removed or altered — is the guarantee a curator cares about and is
exactly what the full replace preserves. So the identity assertion covers `Concept`, `ConceptScheme`
and `Collection` records, and the value assertion covers label and note rows.

The alternative reading would have made T017 a test that fails against approved, merged behaviour,
and the fix one would reach for — stopping the full replace — is a redesign of the
dependency this feature explicitly extends rather than replaces.

### D17 — The site's configured languages are not what the spec's Assumptions imply

The spec assumes "the site's configured languages are whatever the project declares". That is true of
the code and misleading about the world: the ordinary consuming project declares nothing, and
`settings.LANGUAGES` falls back to Django's own 99-language list.

Base-language matching widens what an untrusted file may write into that default. A vocabulary
published in sixty languages now writes sixty languages' worth of rows into a project whose curator
believes they run an English site — which is #51's own complaint, arriving through the rule that
fixes it.

There is no safer setting to read, and inventing one would contradict the spec's deliberate choice
not to introduce a setting. So this is a documentation and test obligation rather than a guard:
README says plainly that the package stores content for every code in `settings.LANGUAGES` and that
narrowing that list is how a site narrows an import, and the FR-010 invariant test runs one case
under Django's own 99-language default — named explicitly as
`@override_settings(LANGUAGES=django.conf.global_settings.LANGUAGES)`, because `tests/settings.py`
declares its own three-language list and "no override" would mean that list rather than Django's.

### D19 — Three names the task text described but did not spell, chosen at implementation

`tasks.md` names the shape of three pieces of API surface without dictating their identifiers.
Recorded so a later story doesn't reinvent them differently.

- **`SetAsideReason.VARIANT_NOT_KEPT`** (T022) — the task text calls it "a contest loser" and "a
  second `SetAsideReason` member"; `VARIANT_NOT_KEPT` was chosen to read correctly in
  `set_aside_by_reason()` output and its own docstring without repeating "contest", which names the
  *mechanism* (T021's winner rule) rather than the *outcome* the report describes.
- **`ImportReport.language_account()`** (T004) — the spec's Key Entities name "Language account" as
  a noun; the method is the verb form of the same term, consistent with `set_aside_by_reason()`'s
  own naming (a plain description of what it returns, not "get_" or "compute_").
- **`NormalizedReason.LANGUAGE_SUBSTITUTION`'s params** — T022 states explicitly that a contest
  loser's published tag goes under `language` and its configured destination under `kept_as`.
  T003's own task text names only "the published tag and the language it was stored under" without
  naming params. `kept_as` was reused for T003 too, for the same reason T022 gives: a caller reading
  both a substitution and a contest-loser entry should not have to remember two different names for
  "the configured language something ended up under."

**Revisit if:** #52 (the rendering feature) finds any of the three read awkwardly from a curator-
facing surface — none of the three is exercised by a call site yet, so nothing downstream depends on
the exact spelling.

### D20 — `LanguageMatcher.resolve_winner`'s tie-break is one cascading sort key, not nested branches

T021 states three tiers — exact match, then predominance, then a lexicographic tie-break "within one
tag." Implemented as a single sort key `(tag != configured_language, -count, tag, value)` over the
candidate list, rather than three sequential `if`/`elif` branches testing each tier in turn.

The fourth element (`value`) is not named by T021's three tiers at all; it exists so two candidates
sharing an identical published tag (a literal duplicate, not a variant) still resolve
deterministically rather than by whichever the caller happened to list first. No call site
constructs such a candidate set yet — `import_labels`'s own raw-tag grouping (`skos.py:530`) already
reduces to one value per tag before this method would ever see it — so this tier is currently
unreachable in practice and is recorded rather than tested against a real call site.

**Revisit if:** a future story's candidate construction stops pre-reducing same-tag duplicates
before calling `resolve_winner`, at which point this tier becomes reachable and worth a dedicated
test.

### D24 — A default-language-branch loser's reason is decided against the tag the name-selection step actually chose, not against `default_language` itself

T008's task text says a loser's published tag is compared "against the winner's" to choose between
`SURPLUS_PREFERRED_LABEL` and `VARIANT_NOT_KEPT` — the same discriminator T014 (US-3) states for
every other configured language. Two readings were available for what "the winner" means inside
`import_labels`, and they disagree on one reachable case.

*Reading A* — compare the loser's tag against `default_language` itself (the configured code). A
raw-tag-group duplicate under a *variant* (two `de-at`-tagged preferred labels, no exact `de` tag
anywhere) would then read as `VARIANT_NOT_KEPT`, because `"de-at" != "de"`. But its message —
"another variant was kept for the site's `de` instead" — is false: the value that *was* kept is
tagged `de-at` too, the exact same variant, not another one. Article XI's "surfaced to the user,
never silent" is not met by surfacing something wrongly (the same argument D14 already made against
reusing `SURPLUS_PREFERRED_LABEL` for a true contest loser, run in reverse here).

*Reading B (chosen)* — compare the loser's tag against the tag `import_concepts`' own
`resolve_winner` call actually chose for the default-language slot (`default_language_winner_tag`,
recomputed in `import_labels` from the identical `preferred_label_in`/`resolve_winner` call —
T021's "one winner, one computation" guarantees it agrees with `import_concepts`' own answer without
threading the value through `_import_concept_content`'s parameters). A same-tag duplicate — the
loser's tag equals whichever tag actually won — keeps `SURPLUS_PREFERRED_LABEL`, true regardless of
whether that shared tag happens to equal `default_language` exactly or is itself a variant. A
different-tag loser takes `VARIANT_NOT_KEPT`. This is the literal reading of T014's own words ("a
loser whose published tag equals the winner's *tag*") and the only one that keeps
`SURPLUS_PREFERRED_LABEL`'s message true in every case T008 can reach.

Reported under `SURPLUS_PREFERRED_LABEL`, the `language` param is always the *resolved* configured
code (`default_language`), never the raw tag that happens to be shared — consistent with T004's own
invariant that this reason's `language` names a configured code the site already holds, not a
published tag configuring something would recover.

**Revisit if:** T013/T014 (US-3) re-key `preferred_by_language` onto the resolved language for every
configured slot, not only the default one — at that point this same discriminator should read
identically for both, and worth checking that `import_labels`'s two now-separate computations (this
one, and T013's) still agree by construction rather than by coincidence.

### D27 — the contest step unifies the default-language and general-language winner computations into one dict, closing the gap D24 flagged

D24 (US-1) resolved a discriminator question for the default-language branch and named exactly what
it was leaving open: "T013/T014 (US-3) re-key `preferred_by_language` onto the resolved language for
every configured slot, not only the default one — at that point this same discriminator should read
identically for both, and worth checking that `import_labels`'s two now-separate computations (this
one, and T013's) still agree by construction rather than by coincidence."

Before T013, `import_labels` ran two independent computations: `default_language_candidates` /
`default_language_winner_tag`, built via `preferred_label_in` and `resolve_winner` (T008, correct);
and `preferred_by_language` / `preferred_kept`, grouped by the *raw published tag* and reduced with
`sorted(values)[0]` — the same shape D13 named as the pre-T021 defect, never actually removed from
this call site because T008's own scope was the default-language branch alone. The second
computation is what the general (non-default) branch read, and grouping by raw tag meant two
*different* tags resolving to the same non-default configured language were invisible to each other
— each was its own singleton "winner" — so both reached `concept.add_label()` and the second call
raised `ConceptLabel.clean()`'s own uniqueness `ValidationError`, uncaught. This was a live, minimal
crash: `surplus_preferred_label.ttl` doesn't reach it (its two `de`-tagged values are the same raw
tag), so no test in the suite before T013 exercised a two-*different*-tag contest in a non-default
language.

**Chosen:** one dict, `preferred_winner_by_language: dict[str, tuple[str, str]]`, built once from
`preferred_label_in(node)` grouped by *resolved* language and reduced with `resolve_winner` per
group — literally the same call `import_concepts` makes for `Concept.label`, over the identical
candidate source. `default_language_winner_tag` is now a read of this dict's `default_language`
entry rather than a second traversal. This is what makes D24's "agree by construction, not by
coincidence" checkable at all: before T013 there were two independently-derived winners that
happened to answer the same question the same way; after, there is one.

**Rejected:** leaving the two computations separate and only patching the general branch's grouping
key. That would still let the default and general branches drift independently if a later change
touched one and not the other — the exact failure mode D13 and D24 both named, just deferred rather
than closed.

### D28 — the contest-loser step's discriminator is copied logic, not a shared helper

The default-language branch's own tag comparison (`published_tag.lower() != winner_tag.lower()`)
and T014's general-branch version are the identical two lines, not factored into a shared method.
Considered and rejected: the two branches differ in what happens *after* the comparison — the
default branch's winner path is a bare `continue` (the value already lives on `concept.label`), the
general branch's winner path falls through to `concept.add_label(...)` and a possible
`LANGUAGE_SUBSTITUTION` normalisation — so a shared helper would need to either return a tri-state
the caller re-branches on (no simpler than the two lines it replaces) or grow a callback parameter
for "what to do with the winner", which is exactly the kind of hook the incremental-delivery rules' simplicity rule warns off building for two call sites. Two identical comparisons reading the same
`preferred_winner_by_language` dict is the smaller diff.

**Revisit if:** a third call site ever needs this same discriminator — at that point a named helper
earns its complexity.

### D34 — Three defects the code review found, and why each is a real regression

Recorded together because they share a shape: each is a case where variant matching newly routes a
value down a path that was previously unreachable, and the path was not ready for it. All three were
reproduced against the branch and shown to behave correctly on `main`.

**A security finding — an unconfigured default language stores nothing.** `effective_default_language` falls
back to `settings.LANGUAGE_CODE`, which is validated nowhere against `settings.LANGUAGES`. The
matcher can only ever return a configured code, so when the default is unconfigured, no published
tag can resolve to it and every concept is set aside for want of a preferred label. Django's own
defaults are precisely this shape: `LANGUAGE_CODE = "en-us"`, and the 99-code default `LANGUAGES`
contains no `en-us`. The previous exact-equality comparison matched, so this is a regression against
a configuration most consuming projects have by simply never overriding it. It is reported as one
problem naming the unconfigured default, not as one missing-label entry per concept — a curator
reading ten thousand identical entries learns nothing from the tenth.

**A security finding — an over-long label aborts the whole run.** Values in a variant tag now reach
`Concept.add_label`, whose `full_clean` raises on text beyond 255 characters. Nothing catches it, so
one verbose alternative label in a hostile or merely careless file rolls back an entire import.
Guarded the way `EMPTY_SLUG` already guards the slug: catch the refusal, set the value aside with
its own reason, carry on. Article V names imported RDF untrusted, and a single field length should
not be able to deny the whole import.

**A correctness finding — the account is blind exactly where it matters most.** A concept skipped for having no
preferred label never reaches the code that records its other values, so none of its languages enter
the account. The failure lands precisely on the concept that was wholly lost, which is the one a
curator most needs to be told about. FR-008's sufficiency clause and SC-012 both fail. Fixed by
accounting the skipped concept's own published tags before continuing.

### D36 — The first fix cycle landed the withdrawn FR-016, and removing it is booked rather than reverted now

The first fix cycle had started before FR-016 was withdrawn, so T023 built
`LanguageMatcher.resolve_identity_winner()` and three tests around it. Its instructions were fixed when it started, so the withdrawal could not reach work already running. The code is on the branch
and it is green.

It is not reverted in place. `git revert` on T023 conflicts against T024–T027, which touch the same
region of `skos.py`, and hand-resolving a revert is exactly the kind of edit that lands untested.
Removal is instead a task in the FR-017–FR-020 work: delete `resolve_identity_winner` and its
call sites, restore the FR-002 rule the carve-out displaced, and replace T023's three tests with
slug-level stability assertions — which is where the guarantee belongs once a local address is
derived from the published identifier rather than from a label.

Until that task lands, the branch carries an implementation of a withdrawn requirement. Named here
so it cannot be mistaken for an intended behaviour by a later reader of the diff.

## A record's name when it is imported

From 006.

### D17 — a concept with no preferred label in the default language is set aside starting at the concepts step, not the missing-default-label step

`tasks.md` assigns the acceptance test for this case to T022 (Phase US-3, "The concepts arrive
with their labels and notes"). But FR-006 — T009's own governing requirement — states concept
creation and this exact fallback in one sentence: "each holding ... its preferred label in the
vocabulary's default language. A concept carrying no preferred label in that language MUST be set
aside and reported, and MUST NOT fail the run." Leaving it unhandled at T009 would mean a concept
lacking a default-language label crashes the run with an unhandled exception on real, unremarkable
input — the opposite of what FR-006 requires — rather than the translatable, reported outcome. The
`SetAsideReason.NO_PREFERRED_LABEL` value already existed from the foundational phase for exactly this case.

Chosen: implement it now, with one covering fixture/test (`no_default_language_label.ttl`), and
leave T022 free to add whatever richer acceptance coverage it wants without needing new
implementation — it will simply find the behaviour already correct. This is judged necessary for
T009's own correctness, not scope creep into US-3's territory (US-3's remaining scope — alternative/
hidden labels, notes of every kind, unmodelled-predicate reporting — is untouched).

**Revisit if:** US-3's own design for this disagrees with the shape chosen here
(e.g. a different set-aside reason, or additional context in `params`) — the fixture and test
added at T009 are minimal and meant to be extended, not treated as the final word.

From 007.

### D49 — an over-long name on a *first* import has nowhere to fall back to, and the fallback differs by what the record costs the rest of the file

Round-three review (review findings) found the residue D47 left: the `VALUE_TOO_LONG`
guard sets an over-long name aside and falls through to the write without assigning `row.name`.
For a *matched* row that is correct — D47's own words, "row.name keeps whatever it already
held." For a row this run is *creating*, there is no earlier value to keep, so `row.name` stays
the field default, `''`, and both `ConceptScheme.name` and `Collection.name` are
`CharField(blank=False)` — the stored row then fails its own `full_clean()`, the exact shape D47
was written to remove, just moved from the slug to the name.

Reproduced against `10c069a`: a scheme (or a collection) whose only `skos:prefLabel` is 300
characters imports with `report.fatal == []`, `name == ''`, and `full_clean()` raising `{'name':
['This field cannot be blank.']}`.

**Two different outcomes, because a scheme and a collection cost the rest of the file
differently on creation, exactly as D42 already splits an unusable *slug*.** A vocabulary is what
the rest of the file imports into: a created scheme with an unusable name is now
`FatalReason.VOCABULARY_NAME_UNUSABLE`, the whole run refused, nothing written — the same
reasoning `VOCABULARY_SLUG_UNUSABLE` already gives. A collection is not something the rest of the
file needs: a created collection with an unusable name is set aside *entirely* (the existing
`VALUE_TOO_LONG` reason, `continue`d before `row.save()` ever runs) rather than persisted with a
name it cannot legally carry — the whole record, not merely its name field, because there is
nothing else to keep it for.

The matched-row half of both guards is untouched: a scheme or collection that already has a name
keeps it, set aside rather than fatal or skipped, exactly as D47 left it.

Two round-three tests asserted only `len(name) <= max_length` on the created path, which `''`
also satisfies. Both are strengthened in place (`test_a_scheme_name_longer_than_the_field_is_set_aside_not_written_unchecked`
renamed `..._is_fatal_on_first_import`; `test_a_collection_name_longer_than_the_field_is_set_aside_not_written_unchecked`
renamed `..._sets_aside_the_whole_collection_on_first_import`) to assert the outcome this cycle
overturns, and a matched-row counterpart is added for each so the surviving half of D47 stays
proven.

**Revisit if:** never — the same fatal-versus-set-aside split D42 already gives an unusable slug,
applied to the one other field a first import can leave unusably empty.

**ADR:** none — decides what a created record does when a matched record's fallback is unavailable to it. Local to the import path and fully described by docs/adr/0003-a-report-reason-is-an-outcome-and-its-message-must-always-be-true.md's outcome rule.

### D52 — the any-language name fallback now names its own language, not the target it fell back from

A correctness finding: `resolve_scheme` and `import_collections` both initialise `winning_tag` to the
scheme's effective default language before checking whether `_localized_literal` found a
matching-language name. When it does not — the scheme or collection publishes no name in the
default language at all — `name` falls back to `SkosGraph.first_literal` (any language), but
`winning_tag` was never reassigned, so a later `VALUE_TOO_LONG` set-aside on that name reported
the *default* language even when the value it names was never published in it.

Reproduced: a scheme whose only `skos:prefLabel` is a 300-character `fr` value, matched into a
scheme whose effective default language is `en` (frozen, since the file's own declared default is
never applied to a matched row per D46), set-aside `language=en` — the curator is told the
over-long value was published in a language it never carried.

**Fixed with one new query on the RDF boundary, not a second copy of the fallback.**
`SkosGraph.first_literal_with_language` pairs the identical value `first_literal` (any language)
already selects with the language tag it was actually published under (`""` for an untagged
literal) — same sort key, so the two can never pick different literals. `resolve_scheme`'s and
`import_collections`' own any-language branches now unpack `(name, winning_tag)` from it instead
of discarding the tag.

**Revisit if:** never — the same shape `_localized_literal` already gives its own matched branch
(pairing a value with the tag that won it), extended to the branch where nothing won.

**ADR:** none — a variable that was never reassigned on its fallback branch, so the reported language named the target rather than what was actually stored. A defect.

### D56 — the any-language name fallback picks a storable literal, not merely the lexicographically first one

A security finding (round 4, high): T047's `SkosGraph.first_literal_with_language` selects the
lexicographically first literal of a predicate, full stop — it has no idea whether the caller can
store it. `resolve_scheme` and `import_collections` both use it as their any-language fallback
only when the effective default language carries no `skos:prefLabel` at all. When a publisher's
file carries, say, a 300-character `@de` name and a 16-character `@fr` one, and the site's default
language is neither, the fallback sorts on the raw string and can pick the 300-character value —
which T044 then measures against `name_max_length` and treats as "no name this application can
store," fatal for a created scheme, whole-record set-aside for a created collection — even though
the file plainly carries a storable name one triple away.

Reproduced against `540648a`: exactly that file (300-char `@de` scheme name plus a storable `@fr`
one, one concept) raised `SkosImportFailed` with zero rows written; the collection counterpart
dropped the whole collection. Removing either the `@de` triple or renaming it to sort after `@fr`
made the import succeed, which is the sort-order dependency by itself.

**Fixed at the one place the fallback is computed**, not at each of its two callers separately:
`first_literal_with_language` takes an optional `max_length` and, when given, restricts its
candidate pool to literals that fit before sorting. Both callers now compute their field's
`max_length` before the name/description block (previously computed after, since nothing earlier
needed it) and pass it to the fallback call. When nothing published fits — the genuine "no name
this application can store" case — the filtered call returns `None` and the caller falls through
to the original unfiltered call, purely to have a representative value for the fatal/set-aside
message; the length check immediately below still catches it and refuses (scheme) or drops
(collection) exactly as T044 already does when every candidate is unusable.

Deliberately narrow: this only fixes the fallback branch (`name_match is None` — no candidate in
the effective default language at all). A correctness finding (round 4, medium) names a related but distinct
shape — the effective-default-language match itself being over-long while another language has a
storable name — which fix cycle 5 addresses separately (T054, this file's own next entry) because
it is a different branch of the same function and the review scoped it as its own finding.

**Revisit if:** never — a caller wanting "the best value I can actually store" from an RDF literal
set is exactly what `max_length` on this one shared accessor gives both callers, without a second
copy of the filtering logic.

**ADR:** none — makes a fallback pick a literal the caller can actually store. Local to the name-selection path.

### D58 — a created record's over-long default-language name also gets a second-chance storable fallback, not only the any-language branch

A correctness finding (round 4, medium): D56/T051 fixed the any-language fallback (`name_match is None` —
nothing published in the effective default language at all) to prefer a storable literal. It left
one branch untouched: when the default-language `skos:prefLabel` *does* exist but is itself
over-long, `_localized_literal` returns it directly, `name_match` is not `None`, and the
any-language fallback never runs at all — so a created scheme was still fatal
(`VOCABULARY_NAME_UNUSABLE`), and a created collection still dropped whole, even when a different
configured language published a storable name in the same file.

Reproduced against the D56 fix (before this entry): a scheme publishing `skos:prefLabel
"AAA…(300)"@en, "Roches"@fr` under a site whose default language is `en` still raised
`SkosImportFailed`, and the collection counterpart still dropped the whole record — the `@fr`
value was never considered because the `@en` one satisfied `_localized_literal` first.

**Fixed at the length check itself, not by restructuring the name-resolution branch.** Immediately
before a *created* record's name is declared unusable — the fatal for a scheme, the whole-record
`continue` for a collection — the same `first_literal_with_language(..., max_length=...)` call D56
already added is tried once more. Finding a storable value there reports the lost default-language
name as `VALUE_TOO_LONG` (the same reason a matched record's over-long name already gets) and uses
the storable value in its place; finding nothing storable falls through to the original fatal/
whole-record outcome exactly as before. A matched record's branch is untouched — it already keeps
its stored name regardless.

Deliberately no `NormalizedReason.LANGUAGE_SUBSTITUTION` for the value that wins here, matching
D52's own precedent: that reason names a matcher-resolved variant of the *target* language, not an
unrelated language stepped in for one that failed outright. The `VALUE_TOO_LONG` entry alone
already tells a curator which value was lost and why.

**Revisit if:** never — the same storable-first-literal fallback D56 introduced, reached from a
second call site the review named as the branch it does not yet cover.

**ADR:** none — extends D56's storable-fallback rule to the one branch it had not covered. Completing a fix.

### D59 — the blank-name guard also closes for a node with no skos:prefLabel published at all

A security finding (round 4, medium): D49/T044 closed the blank-name shape only for the trigger it was
written against — an over-long name. The other way `name` stays unusable is a node publishing no
`skos:prefLabel` at all: `_localized_literal` returns `None`, the any-language fallback (T051's
`first_literal_with_language`) also returns `None` because there is nothing to select from, and
`name` itself is `None`. The over-long branch is skipped for falsiness (`if name and len(name) >
max_length`) and so is the assignment (`elif name:`), so a created scheme or collection reaches
`row.save()` with `name` still at the field default `''` — the identical `full_clean()` failure
D49 already declares impossible for a created record, reached by a route the length check does
not see.

Reproduced against the D58 fix (before this entry): a scheme node carrying only
`dcterms:description`, no `skos:prefLabel`, imported with `report.fatal == []` and
`ConceptScheme(name='', slug='...')` persisted; the collection counterpart persisted the same way.

**Fixed with one `elif created:` clause added after the existing name-assignment branch, at both
call sites**, taking the same created-record outcome the over-long branch already takes — fatal
(`VOCABULARY_NAME_UNUSABLE`) for a scheme, whole-record set-aside for a collection — rather than a
fourth `SetAsideReason`/`FatalReason` variant naming "no name published" specifically. The
collection's reused `VALUE_TOO_LONG` message is imprecise for this trigger (there is no over-long
value to name), a trade-off accepted deliberately: the record-level outcome a curator needs to
notice — this collection was not created — is identical to the sibling trigger's, and a query
against the language account (`report.set_aside`, grouped by reason) is unaffected either way,
since `VALUE_TOO_LONG` was never part of `_LANGUAGE_ACCOUNT_REASONS` in the first place.

**Revisit if:** the reused-message imprecision becomes a real curator complaint — at that point a
dedicated `RECORD_NAME_UNPUBLISHED`-shaped reason is worth minting for both the scheme and the
collection side together, rather than patched piecemeal.

**ADR:** none — extends D49's blank-name guard to the second way a name can be unusable. Completing a fix.

### D65 — an empty or whitespace-only literal is never a usable name, fixed at every place one is selected

Review findings (round 5, three high, one medium, one low), all one root
cause reproduced from both directions. `SkosGraph.first_literal` applied no content filter at all;
`first_literal_with_language`'s `max_length` filter (T051, D56) tested only `len(str(literal)) <=
max_length`, which an empty literal always satisfies. Both sort on the raw string, so `""` sorts
ahead of every real value. Two opposite, independently reproduced symptoms:

**A file publishing a usable name was refused outright.** `skos:prefLabel ""@en, "Geology
Vocabulary"@en` on a site defaulting to `en` — `_localized_literal`'s own per-tag exact match
picked the empty literal for the `en` slot, `name` arrived at the length check as `''`, and
T054's `elif created:` guard (D59) fired `VOCABULARY_NAME_UNUSABLE`, refusing a file that plainly
carries a storable name one triple away.

**A created record was persisted with a blank name.** `skos:prefLabel "<300 chars>"@en, ""@de,
"Geologie Vokabular"@fr` — T054's own second-chance fallback (D58) called
`first_literal_with_language(..., max_length=...)` to find *something* storable when the
default-language name was over-long, and the empty `de` literal satisfied that filter and sorted
first, so the fallback returned `('', 'de')` and `row.name = ''` was written unconditionally. This
is exactly the state D49 declares impossible for a created record, reopened through the fallback
D58 itself added to close a different gap.

**Fixed at the two accessors that select a literal, not at either consequence.** `first_literal`
and `first_literal_with_language` both now require `str(literal).strip()` to be truthy, in
addition to whatever language or length filter already applied — an empty or whitespace-only
(a security finding) literal is excluded from the candidate pool before sorting, at every call site, rather
than reaching `name` and being caught (or not) after the fact. `_localized_literal` needed no
change of its own: its per-tag candidates are built by calling `first_literal(node, predicate,
language=tag)` (skos.py:412), so a tag whose only literal is empty now yields no candidate for
that tag automatically, the same way a missing predicate already does.

**Determinism was checked, not assumed**, per the round-5 instructions — two literals
equally usable (same value, or a genuine tie after the emptiness filter) still resolve through
`sorted()` over `(str, str)` tuples, a total order with no set or dict iteration reaching the
comparison at any point in either accessor. Unaffected by this fix, since it is a filter on the
candidate pool, not a change to how the pool is ordered.

**Revisit if:** never — the same "unusable is unusable at the point of selection, not the point
of consequence" rule the round-5 review's own recommendation states, applied once at both
accessors rather than patched at each of the four call sites (`resolve_scheme`'s exact match, its
any-language fallback, `import_collections`'s identical pair) that would otherwise each need their
own guard.

**ADR:** none — applies the empty-literal rule at every place a name is selected. The rule is what matters and it is a validation detail, not an architectural position.

### D69 — the empty-literal-is-never-a-name rule reaches a concept's own label, structurally rather than as a third copy of the check

Review findings (round 6, high and medium): D65 (T055, fix cycle 6) applied "an empty or
whitespace-only literal is never a usable name" inline in exactly two places —
`SkosGraph.first_literal` and `SkosGraph.first_literal_with_language`. A vocabulary's name and a
collection's name are both selected through one of those two accessors, so both were fixed. A
concept's label is selected through a third accessor, `SkosGraph.preferred_label_in`, which D65
never touched — reproduced end to end: a concept published as `skos:prefLabel ""@en, "Real
Name"@en` stored `Concept.label == ''` and reported `"Real Name"` as `SURPLUS_PREFERRED_LABEL`,
discarded rather than merely passed over. This is the fourth time this feature's review has found
a rule reaching some record kinds and not all (round 2's FR-017 reaching `Concept`/
`ConceptScheme` but not `Collection`; round 5's review findings scoped to the scheme/collection
name paths; this round's own a security finding finding the identical gap in the predominance vote).

**Fixed by naming the check once and routing every literal-to-name-candidate read through it**,
rather than adding a third inline copy. `SkosGraph.is_usable_literal` is a static predicate —
`isinstance(literal, rdflib.Literal) and bool(str(literal).strip())` — and `first_literal`,
`first_literal_with_language`, `label_languages` and `preferred_label_in` all call it. A fourth
record kind's own accessor, or a fifth call site reading the graph directly, now has to actively
avoid this predicate to reintroduce the defect, rather than simply being written without knowing
the rule exists.

**Audited for other paths reaching a stored name field without going through the predicate, per the round's own instructions, and found one:** `ConceptImporter.import_labels` reads
`skos:altLabel`/`skos:hiddenLabel` (and a non-default-language `skos:prefLabel`) directly off the
graph, not through `preferred_label_in` — the fifth call site the structural fix exists to catch.
A true empty string was already refused before this task (`ConceptLabel.text` is `blank=False`,
and `add_label` calls `full_clean()`), but Django's blank check does not treat a whitespace-only
string as blank, so `"   "` passed straight through and was stored as a visible-nothing
alternative label. Routing this loop through `is_usable_literal` too closes it, and is not
optional: without it, closing `preferred_label_in`'s own gap makes a concept whose *only*
candidate for a configured non-default language is empty raise `KeyError` in this same loop —
`preferred_winner_by_language` would no longer have an entry for that language once its one
candidate is excluded, and the raw loop's own lookup for a `PREFERRED`-kind literal in that
language has to find one. Both fixed by the same one-line change: an unusable literal is skipped
before this loop asks the matcher anything about it, silently, exactly as `SkosGraph`'s own
accessors already treat one.

No other path was found. `_import_notes` and the `dcterms:description` alias are documentary
text, not a name a curator identifies a record by, and are out of the predicate's scope on that
basis (`is_usable_literal` is a *name* rule, not a general emptiness rule — an empty note is
already storable content, just an unhelpful one, and changing that is no part of this task).

**Revisit if:** a fifth name-selection path is added anywhere in this module and does not read
through one of the four `SkosGraph` accessors above or `ConceptImporter.import_labels`'s own now-
guarded loop — at that point the predicate needs a fifth caller taught about it explicitly, the
one shape this decision exists to make rare.

**ADR:** none — replaces two inline copies of a check with one shared predicate. Structural tidying inside one module; no future choice is constrained by it.

### D71 — the round-6 mediums and lows — a predominance vote already closed by D69, two refusal messages made true, and a hanging test made fail-fast

**A security finding** (round 6, medium): an empty or whitespace-only literal could never itself win a name
slot after D65, but still counted toward its published tag's predominance in
`preferred_label_tag_counts`, built entirely from `SkosGraph.label_languages`. Already closed as a
consequence of T059's structural fix (D69) — `label_languages` is one of `is_usable_literal`'s
four call sites — rather than needing a change of its own in this task. Verified as its own
regression: reverting only the `label_languages` line and rerunning
`TestAnEmptyLiteralDoesNotVoteOnPredominance` reproduces the round-6 evidence exactly (`c1`'s
stored value flips from `"Alpha DE"` to `"Alpha AT"`), confirming the fix is doing the work and
not merely coincidentally passing.

**Review findings** (round 6, medium and low, one message): `FatalReason.VOCABULARY_NAME_UNPUBLISHED`'s
template said "no skos:prefLabel was published for it at all," true when T058 (D68) minted it for
a scheme publishing no `skos:prefLabel` whatsoever, false on a path T055 opened in the same cycle
(fix cycle 6) — a scheme publishing only a whitespace-only `skos:prefLabel` reaches this identical
fatal (T055's filter makes `name` arrive `None`, exactly as if nothing had been published), and a
triple *was* published. **Reworded** to name the actual condition rather than a fact about the
file that does not always hold: "no skos:prefLabel with a usable value was published for it in
any language." One template change closes both findings (a security finding diagnosed the whitespace
trigger, a correctness finding the same message from the correctness review).

**A pre-existing test's substring assertion is overturned**, named here per this cycle's own rule
for doing so (D68's own precedent): `TestNoPublishedNameAtAllIsUnusableTheSameAsOverLong
.test_a_created_scheme_with_no_preflabel_at_all_is_fatal_not_persisted_blank` asserted `"no
skos:prefLabel was published" in message` — true of the old template, false of the reworded one
(the new template does not contain that literal substring). Updated to the new substring; the
reason and the "longer than" absence it also checks are unchanged, since the rewording did not
touch what the message must *not* say.

**A correctness finding** (round 6, low): `TestUniqueSlugForIdentifierGivesUpRatherThanLoopingForever`'s
primary test asserted only the return value of a call whose own failure mode, pre-D70, was to
never return — a regression of the give-up hangs the test process rather than failing it, and CI
cannot tell that apart from a stuck runner. No `pytest-timeout` dependency is added for one test:
the call now runs in a daemon worker thread with a bounded `join(timeout=5)`, the same "fail
within seconds, not never" property using only the standard library, verified directly (a
throwaway infinite loop run the identical way reports `is_alive() is True` within the 2-second
join used to check it, rather than blocking).

**Revisit if:** never for a security finding (already covered by D69's own revisit condition) or for the
message reword (the same "must hold on every path that reaches it" rule already governs it, with
nothing further to reconcile). Revisit a correctness finding's thread-based bound only if this suite ever needs
a *general* per-test timeout policy across many tests, at which point `pytest-timeout` earns its
place as a real dependency rather than infrastructure for one test.

**ADR:** docs/adr/0003-a-report-reason-is-an-outcome-and-its-message-must-always-be-true.md — the round that made the pattern visible: two more refusal messages found false on paths added after they were written, which is what motivated stating the rule rather than fixing each message.

## The vocabulary a file declares, and its default language

From 006.

### D4 — The vocabulary's default language comes from the file

`Concept.label` is the preferred label in the vocabulary's effective default language, it is
required, and the slug derives from it. `ConceptLabel` additionally *refuses* a preferred row in
that same language, because that would plant a second identity anchor. So the default language is
not a cosmetic setting — it decides which of a concept's preferred labels becomes the concept's own
name and which are stored beside it.

If the default language were simply the site's, importing a vocabulary published only in French
into a site whose default is English would leave every concept with no label in the anchor
language, and by FR-006 every one of them would be set aside. The import would "succeed" and
produce nothing.

Chosen: take it from the file where the file says — the language the vocabulary declares itself in,
otherwise the language most of its preferred labels use — and fall back to the site's default when
neither is a language the site is configured for. `ConceptScheme.default_language` already exists,
is already validated against the configured languages, and already falls back to the site default
when blank, so this uses the mechanism R1 built rather than adding one.

### D15 — `import_skos`'s target-vocabulary parameter takes a `ConceptScheme` instance, not a string

FR-005 says the caller "MAY name a target vocabulary" but neither `plan.md` nor `research.md`
fixes what "naming" one means as a Python parameter — a slug, a URI string, or an already-resolved
model instance. A string is ambiguous (a slug and a URI look the same at the type level, and only
one of `Concept`/`ConceptScheme`/`Collection`'s `get_by_uri` variants would apply), and resolving
either would duplicate lookup logic `#52` (the CLI wrapper this feature's entry point exists for)
will need to do anyway when it turns a command-line argument into something concrete.

Chosen: `import_skos(..., scheme: ConceptScheme | None = None)` — the caller resolves (or
constructs) the target vocabulary itself before calling in, the same shape a programmatic caller
already uses for every other cross-reference in this package. Simpler than adding a second
resolution path inside this feature, and it is `#52`'s job, not this one's, to turn a CLI argument
into a model instance (spec's own scope note: "any command-line or web-facing entry point" is out
of scope here).

### D18 — an existing scheme's `default_language` is recomputed only when the scheme is freshly created

Found by a T012 test, not by inspection: `_resolve_scheme` (T008) unconditionally recomputed and
assigned `row.default_language` from the file on every run, including one matching an *existing*
scheme via `get_by_uri`. `ConceptScheme.save()` itself (R1) refuses to change `default_language`
once the scheme has concepts — it anchors every concept's identity, so changing it after the fact
would silently reinterpret them — and raises a `ValidationError` the moment the freshly computed
value differs from what a previous run already froze. That `ValidationError` is not one of this
feature's own translatable, reported outcomes; it would surface as an unhandled exception,
defeating FR-003's "collect every problem" and FR-015's "report as data" for no reason tied to the
file itself.

Chosen: only a freshly created scheme (`row.pk is None`, so it provably has no concepts yet to
protect) has `default_language` set from the file at all. An existing scheme's already-stored
value stands untouched — which is also the *correct* reading of decisions.md D4's own algorithm,
since R1's guard means that value cannot legitimately have changed since it was first frozen. The
scheme's `name` selection (which language's `prefLabel` to prefer) now reads
`row.effective_default_language` — the actually-anchoring language, frozen or freshly chosen —
rather than a value this function only computes when creating.

**Revisit if:** US-2 (re-import) needs a vocabulary's default language to be changeable after the
fact under some deliberate, separate mechanism — that is a new capability, not a fix to this one,
and R1's guard would need its own reconsideration first.

### D19 — Which vocabulary a file with more than one declared is about (found in review)

US-1 landed with the file's vocabulary chosen as the lexicographically-first `skos:ConceptScheme`
in the graph. That is an arbitrary rule wearing a deterministic one's clothes: a file typing a
second scheme because one of its concepts belongs elsewhere — the case spec Edge Cases §1 requires
be set aside, not refused — would import the *foreign* vocabulary whenever its identifier happened
to sort first, and D5 then makes the file authoritative for everything written into it. The
existing fixture only passed because `http://example.org/minerals/` sorts before
`http://example.org/other/`.

Making multiplicity itself fatal was considered and rejected: it would make Edge Cases §1
unreachable, since a file cannot state a foreign membership without typing the vocabulary it names.

Chosen: the declared vocabulary the file's own concepts belong to, counted across the same three
membership predicates `_conflicting_scheme_ref` already reads, is the one being imported. A genuine
tie with no caller-named target is fatal (`VOCABULARY_AMBIGUOUS`), naming every declared vocabulary
in the message, because at that point the file really does not say. A named target always decides,
and one matching nothing in the file still falls through to the existing mismatch check.

The order-independence test swaps the foreign vocabulary's identifier so it sorts first and asserts
the right vocabulary is still imported — it fails against the sorted-first rule, so the test proves
the defect rather than describing it.

**Revisit if:** a real published file is found that declares two vocabularies with an equal claim
and a convention for which is primary (a `dcterms:isPartOf`, say) — that convention would then
decide ahead of the count, rather than the run being refused.

### D22 — A frozen `default_language` conflict is reported as set-aside, not silently kept (carried from US-1 review)

The US-1 review flagged this as required work for US-2, not a suggestion: D18 froze an existing
scheme's `default_language` once it has concepts, by simply skipping recomputation on every
non-creating run. That is correct for the database (R1's own guard must not trip), but it is silent
— a re-imported file that now declares a genuinely different default language gets no signal that
its declaration was ignored, which is exactly what D1 forbids ("nothing disappears silently").

Chosen: `_resolve_scheme` now always computes the file's declared default language
(`_determine_default_language`), even for a matched existing scheme. For a freshly created scheme
this is used exactly as before (D18 unchanged). For an existing scheme, when the computed value is
non-empty and differs from the scheme's own `effective_default_language` — not its raw
`default_language`, which can legitimately be `""` while still being effectively the site's default
in the same language the file computed — a new `SetAsideReason.DEFAULT_LANGUAGE_FROZEN` entry is
added to the report, naming the declared value and the frozen one. `row.default_language` itself is
left untouched either way; only the report changes, never the guarded value.

Comparing against `effective_default_language` rather than the raw stored field matters: a scheme
with `default_language=""` relying on the site's own "en" default and a file that also computes "en"
must not report a spurious conflict merely because `"" != "en"` as strings — the two mean the same
language. `TestImportedVocabularyDefaultLanguage`'s existing
`test_default_language_is_not_recomputed_for_a_scheme_that_already_has_concepts` regression test
(T012) is exactly the scenario this decision was written for — a scheme anchored in English by
default, re-imported from a French-declaring file — and now surfaces the conflict as data instead of
doing nothing with it.

**Revisit if:** a curator-facing workflow wants to *act* on this conflict (e.g. offer to migrate the
vocabulary's frozen language) rather than only see it in the report — that is new capability, not a
fix to this one.

From 007.

### D9 — The default language resolves by the same rule

`determine_default_language` in #50 checks `if declared_language in configured`, an exact match. Left
alone, a vocabulary declaring itself in `de-at` on a site configured for `de` would fall back to the
site default, and every concept whose preferred label is `de-at` would then have no label in the
vocabulary's default language — which #50 makes a set-aside, so the concepts would not import at all.

That is the same failure this feature exists to remove, arriving by a different path. The default
language therefore resolves by the same matching rule. This is the one place where the change
reaches beyond labels and notes into which records exist at all, which is why it carries its own
requirement and its own acceptance scenario rather than being left implicit.

### D45 — the default-language commonest fallback now folds tag case exactly as the tally it echoes

`SchemeResolver.determine_default_language`'s commonest-concept-language fallback held its own,
character-for-character copy of the walk `SkosGraph.preferred_label_tag_counts` already performs
over the identical `concept_nodes` and the identical `skos:prefLabel` predicate — except without
that method's case fold (`key = language.lower()`, review findings, D34). FR-001 makes matching
case-insensitive throughout, so `EN-GB` and `en-gb` are one published tag, not two; the unfolded
copy split one tag's vote across two tally keys instead.

Reproduced exactly: ten concepts, four tagged `fr`, three `EN-GB`, three `en-gb`, under
`LANGUAGES=[('en','English'),('fr','French')]`. The folded tally (what should have run) gives
`{'fr': 4, 'en-gb': 6}` — `en-gb` wins and resolves to `en` (its shared base). The unfolded copy
(what actually ran) gives `{'fr': 4, 'en-gb': 3, 'EN-GB': 3}` — `fr` wins by a plurality that only
exists because the real majority was split — so a vocabulary that is 60% English by its own
publication imported as French, wrongly setting aside six of its ten concepts as
`NO_PREFERRED_LABEL`.

**The fix is a deletion, not an edit (Article XIV)**: `determine_default_language` now calls
`self.skos_graph.preferred_label_tag_counts(concept_nodes)` in place of its own copy of the same
walk. The existing lowest-code tie-break (D15) is unchanged — it runs over whichever tally it is
handed.

**Revisit if:** never — one computation, one shape, the same rule D13 and D27 already state for
the two other places this codebase once kept a winner computed twice.

**ADR:** none — removes a hand-copied walk that had drifted from the one it copied. No position is taken that a future change could contradict.

### D57 — a scheme's write failure is only a slug problem when it names the slug, and either way the vocabulary is unresolved

Review findings (round 4, two high, one medium): T045's `except ValidationError` around
`resolve_scheme`'s `row.save()` converted *every* `ValidationError` `ConceptScheme.save()` can
raise into `SetAsideReason.STORED_SLUG_INVALID`, and its own `return None, None` was the one exit
from this method never preceded by `add_fatal` — unlike `VOCABULARY_UNDETERMINED`,
`VOCABULARY_TARGET_MISMATCH`, `VOCABULARY_SLUG_UNUSABLE` and `VOCABULARY_NAME_UNUSABLE`, all four
of which stop the run.

Two faults, reproduced separately against `540648a`. **Mislabelling:** `ConceptScheme.save()`
raises `ValidationError` for four reasons — the frozen-default-language check, the
configured-language check, `_validate_manual_slug()`, and the slug-collision check — and only the
last two are slug problems. A matched row's `default_language` is never reassigned by
`resolve_scheme` (D46), so a value that was a configured language when the row was written but has
since been dropped from `settings.LANGUAGES` reaches `save()` unchanged on every later import and
raises for `default_language`, not `slug`. The old handler reported `STORED_SLUG_INVALID` anyway —
false, since the stored slug is untouched and perfectly valid. **Success-shaped no-op:** whichever
field failed, `resolve_scheme` returned `(None, None)` with no fatal, `SkosImporter.run` gates the
whole concept/relation/collection phase on `target_scheme is not None`, and `report.fatal == []`
is what the module's own docstring defines as a successful run — so a file whose scheme could not
be written completed "successfully" having imported nothing, with only the one set-aside entry to
show for it.

**Fixed with two changes to the one `except` clause, not two separate try/except blocks.** The
caught `exc.message_dict` is checked for the key `"slug"`: only then does `STORED_SLUG_INVALID`
still fire, naming the actual cause `_validate_manual_slug()`/the collision check raises for.
Separately, a new `FatalReason.VOCABULARY_RECORD_INVALID` is always added alongside whatever
set-aside did or did not fire — the same precedent `VOCABULARY_SLUG_UNUSABLE` already sets for "no
resolvable vocabulary, nothing for the rest of the file to import into," generalised from "the
slug could never be minted" to "the write itself failed for any reason." `import_skos` now raises
`SkosImportFailed` for both scenarios instead of returning a report that looks like nothing was
wrong.

**Concept's and Collection's own `except ValidationError` wrappers are untouched.** `Concept.save()`
and `Collection.save()` under `slug_is_manual` raise only for slug reasons (empty, malformed, the
in-scheme collision), and a matched *record's* failure to write does not gate anything else in the
file the way an unresolved *vocabulary* does — the scheme is the one call site where both faults
apply.

**A pre-existing test is strengthened, not weakened.** T045's
`test_a_scheme_s_out_of_band_slug_failing_validation_does_not_escape_import_skos` asserted
`report.fatal == []`, which was exactly D50's now-corrected premise ("there is nothing else in the
file to salvage or protect by rolling the whole run back") — untrue, since nothing in the file
gets a chance to import once the scheme cannot be resolved. The test now asserts `import_skos`
raises `SkosImportFailed` with one `VOCABULARY_RECORD_INVALID` fatal, keeping its original
`STORED_SLUG_INVALID` set-aside assertion unweakened alongside it.

**Revisit if:** never — the same "unwritable vocabulary is fatal" rule `VOCABULARY_SLUG_UNUSABLE`
already gives an identifier that cannot be minted, applied to a write that fails after the
identifier was fine.

**ADR:** none — narrows an over-broad except clause and adds the missing fatal on the one exit that lacked it. A defect fix.

### D68 — a vocabulary refused for publishing no name gets its own reason, and two round-5 refusals gain success criteria

A correctness finding (round 5, medium): D59/T054's `elif created:` guard for a scheme with no
`skos:prefLabel` published at all reused `FatalReason.VOCABULARY_NAME_UNUSABLE`, whose template
is written for one trigger only — "its published name in '%(language)s' is longer than this
application can store." On the no-prefLabel path nothing is published in any language, so both
halves of that sentence are false: there is no over-long value, and `winning_tag` names the site's
effective default language, not a language anything was actually published in. D59's own text
already flagged this as a live risk ("a dedicated `RECORD_NAME_UNPUBLISHED`-shaped reason is worth
minting... if the reused-message imprecision becomes a real curator complaint") — the round-5
review is exactly that complaint, materialising the case D59 predicted rather than a new one.

**Fixed by minting `FatalReason.VOCABULARY_NAME_UNPUBLISHED`**, scoped to the scheme side only —
the collection side already has its own distinct `COLLECTION_NOT_CREATED` reason for this trigger
(D60), whose message the round-5 review's own `checked_and_clear` section confirmed already holds
on both the over-long and the no-prefLabel path. A scheme has no such second reason to reuse
correctly, because an unusable created-scheme name is always fatal, never a set-aside, so there
was nothing but the wrong-shaped `VOCABULARY_NAME_UNUSABLE` to fall back to. The new reason takes
no `language` param — there is no language to name — and its own template says plainly that no
`skos:prefLabel` was published.

**A pre-existing test's assertion is overturned, not merely extended**, and is named here per this
cycle's own rule for doing so. `TestNoPublishedNameAtAllIsUnusableTheSameAsOverLong
.test_a_created_scheme_with_no_preflabel_at_all_is_fatal_not_persisted_blank` (T054, fix cycle 5,
D59) asserted `report.fatal[0].reason is FatalReason.VOCABULARY_NAME_UNUSABLE` — true of the old
code and false of the corrected code, since this task's whole point is that the no-prefLabel
trigger is not the same reason as the over-long one. The assertion is changed to the new reason,
and a `render()` check is added (`assert "longer than" not in message`) that the previous
type-only assertion could not have made, per a correctness finding's own observation. T055's own
`test_a_node_publishing_only_an_empty_literal_is_treated_as_no_usable_name_at_all` (committed
earlier in this same fix cycle) reaches the identical branch — an empty-only literal is, by T055's
own fix, indistinguishable from nothing having been published — and is updated to the same new
reason for the same cause, not a second, independent overturn.

**A correctness finding** (round 5, low): two refusal behaviours this feature added had no success criterion —
a matched vocabulary whose own write fails (T052/D57) and a created vocabulary or collection
publishing no preferred label at all (T054/D59) — while SC-024's amendment and SC-031 cover only
the sibling over-long-value trigger. Both already have tests; this is the spec catching up to
behaviour, not new behaviour. Added as SC-032 (D57) and SC-033 (D59) at the end of the existing
list, per this file's own append-only numbering — nothing renumbered, nothing struck.

**Revisit if:** never — the same "a message must hold on every path that reaches it" rule D60
already applied to the collection side, extended to the one place it had not yet reached; the two
new success criteria describe behaviour already proven by an existing test, so there is nothing
further to reconcile.

**ADR:** docs/adr/0003-a-report-reason-is-an-outcome-and-its-message-must-always-be-true.md — one of the four instances that established the rule: a refusal message that named a trigger which did not hold on the path raising it.

## Running an import again

From 006.

### D5 — Authoritative for what it contains, silent about what it does not

The re-run rule has two halves that are easy to conflate. For a record the file contains, the file
wins outright: a label the publisher corrected away is removed here too, or a re-import can never
mean "bring up to date" and stale values accumulate with no way to clear them. For a record the
file does not mention, nothing is touched, because something downstream may already reference it
and removing it would break real data.

The asymmetry is deliberate and is the maintainer's decision at grilling. It also gives #51 its
additive behaviour for free: a concept present in the file gets every value the file carries in
every configured language, so configuring a new language and re-running fills it in.

Retiring a concept that has genuinely gone from the source is deprecation, which is R4's lifecycle
work (#19). Deletion is never a consequence of reading a file.

### D20 — the authoritative-update step tests only the field the importer already reads; alt-label/note/relationship removal is not this story's to build

Tasks.md's T014 reads: "a corrected preferred label lands; an alternative label, a note, and a
relationship the publisher removed are removed here too." `rocks_updated.ttl` (T005) was built to
exercise all four at once, matching the spec's own Independent Test framing. But `import_skos()`
does not read `skos:altLabel`, any note predicate, or `skos:related`/`skos:broader` at all — those
predicates are US-3's (T018-T022) and US-4's (T023-T026) to first import, and this story's scope explicitly prohibits building that work here. "Removed on re-import" presupposes "imported in the
first place"; there is nothing yet to remove.

Chosen: T014's test asserts only what the importer already models — the concept's own preferred
label (`Concept.label`, the identity anchor) correcting in place while the concept keeps its
database identity — using the same `rocks.ttl`/`rocks_updated.ttl` fixture pair T005 built. It
passed without any production change, the same shape T013 took: FR-013's authority rule was already
general in how T009 wrote it (`concept.label = label` on every match, not only on create), so
extending it to a new predicate is exactly re-running the existing mechanism, not new logic.

The alt-label/note/relationship-removal assertions are not dropped, only deferred: US-3 and US-4
inherit this exact fixture pair and will find `rocks_updated.ttl` already carrying the edits their
own re-import tests need, with nothing further to build in it.

**Revisit if:** US-3 or US-4's own implementation finds `rocks_updated.ttl`'s edits do not match what
their re-import test needs (e.g. a different label or note value would exercise their case better)
— the fixture is not pinned, only reused where it already fits.

### D24 — `rocks_updated.ttl` gains a fifth edit: a note dropped from a concept that stays present

Tasks.md's T019 carries the same kind of deferred case T018 carries (decisions.md D20): "a re-import
of `rocks_updated.ttl` removes the note the publisher dropped, leaving the concept itself intact."
But checked against the actual fixture, no such case exists. `rocks_updated.ttl`'s four edits (D20)
are: granite's preferred label corrected, granite's alternative label removed, quartz dropped
entirely, and the ordered collection's member sequence changed. None of those is a note removed from
a concept that *stays*: basalt, sedimentary, and igneous — the only concepts left carrying notes once
quartz is gone — are all otherwise untouched between the two files. Quartz's own three notes
(`historyNote`/`changeNote`/`note`) disappear with it, but that exercises "a record the file no
longer mentions" (T015's `absent_from_source`, already covered), not "a value removed from a record
the file still contains" — decisions.md D20's own carried case requires the concept to remain.

This is exactly the situation D20's own "Revisit if" anticipated: "the fixture is not pinned, only
reused where it already fits" — it does not fit here, so it is extended rather than left short one
case.

Chosen: drop basalt's `skos:example` note from `rocks_updated.ttl`, leaving basalt's labels
otherwise unchanged. Checked against every existing test that reads this fixture
(`TestAuthoritativeUpdateForContainedRecords`, `TestRecordsAbsentFromSource`,
`TestFixtureCorpus.test_updated_fixture_carries_the_four_re_import_edits`): none inspects basalt's
notes, so none is affected by the removal. `igneous`'s `definition` and `sedimentary`'s
`editorialNote` were left alone rather than also edited, so the base vocabulary (`rocks.ttl`) keeps
one example of each of the seven note kinds landing untouched on a plain re-import, which
`TestConceptNotes`'s own coverage relies on.

**Revisit if:** a later story needs a *second* concept in this pair to lose a note, or needs the
lost note to be a different kind than `example` — the same "not pinned" latitude D20 grants applies
here too.

### D41 — `report.absent_from_source` names a record's `.uri`, never its raw (possibly-NULL) `static_uri` column (found in review)

A review of the merged feature found that `_import_concepts` and `_import_collections` share an
identical query bug: `Concept.objects.filter(scheme=target_scheme).exclude(static_uri__in=mentioned_uris)`
(and the same shape for `Collection`) also selects a row whose `static_uri` is `NULL`. Django compiles
`exclude(field__in=[...])` to `NOT (field IN (...) AND field IS NOT NULL)`, which evaluates true for a
NULL row regardless of what `mentioned_uris` contains — confirmed directly against the query, not
assumed from a reading of SQL's `NOT IN` semantics. A locally authored concept or collection (one
never given an externally published identifier) therefore always matched "not mentioned by this
file", which is even correct in one sense — the file genuinely never could mention it, having no
identifier to name it by — but the value the two functions then appended to
`report.absent_from_source: list[str]` was the raw column itself, `None`, not a URI at all.
`CONTEXT.md`'s own glossary entry for **URI** is explicit: "always present, never `None`. ... Every
record has one; it is never 'missing,' only dynamic or static."

**Chosen: report `.uri`, the `StaticUriModel` property every record already has, not the raw
column.** `.uri` returns `self.static_uri or self.local_url` — a locally authored record's dynamic,
site-composed URL when it has no static one, exactly the "dynamic or static, never missing" contract
`CONTEXT.md` states. Both call sites now iterate the queryset as model instances and report
`record.uri`, sorted in Python (`.uri` is a Python property, not a database column `.order_by()` can
reach) rather than via `.values_list("static_uri", flat=True).order_by("static_uri")` as before —
determinism preserved, just computed after the fetch rather than by the database. This does not
change *which* records are reported absent, only the string logged for the ones that were already
being caught by the query: a locally authored record with no publisher identity was already, correctly,
being treated as "the file cannot possibly speak about this" under FR-013's own authority rule; only
the value standing in for its identity in the report was wrong.

**Revisit if:** a future story wants to distinguish, in the report itself, "absent because the
publisher's file dropped it" from "absent because it was never externally identified in the first
place" — right now both land in the same bucket under the same shape of value (a URI, static or
dynamic), which this fix treats as correct per `CONTEXT.md`'s identity model, not as a gap to close
here.

### D42 — Reassigning a concept or collection to a different vocabulary is never a side effect of reading a file (found in review)

A second review of the merged feature found that `_import_concepts` assigned `concept.scheme =
target_scheme` unconditionally on a `Concept.objects.get_by_uri` match, with no check that the
matched record already belonged to a *different* vocabulary. FR-005 lets a file that declares no
vocabulary of its own be imported into any caller-named target, so importing the identical file
first into one vocabulary and then into a second silently emptied the first: every concept moved,
and `report.updated` named the move with a bucket that means "content refreshed", not "record
relocated" — nothing in the report distinguished the two.

The spec's Edge Cases are the nearest governing text, and they point the same direction without
naming this exact shape: a contradictory source is set aside and reported while reading, not acted
on. Moving a record between vocabularies is a curatorial act — the maintainer's own word for it,
carried from the spec's broader stance that deletion, deprecation, and reassignment are each
deliberate acts a curator takes, never incidental consequences of running an importer (D5's
authoritative-for-what-it-contains rule governs *content*, not which vocabulary a record belongs to
at all).

**Chosen: a concept matched by `get_by_uri` that already belongs to a different vocabulary than the
one being imported is left exactly where it is.** It is set aside and reported under a new
`SetAsideReason.ALREADY_IN_ANOTHER_VOCABULARY` member, naming both the vocabulary it currently
belongs to and the one the run was importing into, and the run continues with everything else in the
file. Its content (labels, notes, relationships) is not touched either — the whole record is
untouched, the same "not created, not updated, but mentioned so never `absent_from_source`" shape
`VOCABULARY_MISMATCH`/`NO_PREFERRED_LABEL`/`EMPTY_SLUG` already established (T009/D17/D39).

**Where the check sits:** after the `get_by_uri` match/create branch resolves (so a *newly created*
concept never trips it — there is nothing to conflict with), before the row is mutated at all.
`target_scheme.pk` is always populated by this point, because `_resolve_scheme` has already saved it
before `_import_concepts` is ever called.

**Reproduced before the fix.** A no-scheme Turtle file with two concepts (`ex:a`/`ex:b`, `ex:b
skos:broader ex:a`) imported first into scheme "first", then into scheme "second": before the fix,
both concepts' `scheme_id` became "second"'s, `first.concepts.count()` went to zero, and
`report.updated` listed both URIs with nothing naming the move.

**Extended for the second of the two fixes: `_import_collections` carried the identical defect, with a sharper
consequence.** `Collection.objects.get_by_uri` matched, `row.scheme = target_scheme` overwrote it
unconditionally, and the collection's *pre-existing* membership — rows written when the collection
genuinely belonged to its old vocabulary — was left exactly as it was, now spanning two schemes. That
is precisely the state `CollectionMember._reject_cross_scheme` exists to prevent, produced through
the package's own public API (`Collection.add`) with no report entry, because the membership rows a
re-import doesn't rewrite are never re-validated. The prediction in this entry's own original
"Revisit if" held: the same `SetAsideReason.ALREADY_IN_ANOTHER_VOCABULARY` is reused rather than a
second reason minted, following D38's own precedent (one reason serving two structurally identical
defects at two call sites) — "this record's identity is already held by a different vocabulary than
the one this run is writing into" is the same question for a concept and a collection. The check sits
in the identical place, `_import_collections`'s own `get_by_uri` match/create branch, before the row
is mutated; for a collection this additionally means its membership is left completely intact — no
half-migration, because the collection row itself is never rewritten.

**Reproduced before the fix (the second of the two).** Two files declaring different vocabularies but the
identical collection identifier, each with its own member: before the fix, the collection's `scheme`
became whichever file imported last, and its membership spanned both vocabularies — a state the model
itself refuses to create directly, produced anyway through the public import API.

**Revisit if:** a future workflow wants an explicit, curator-triggered "move this record to another
vocabulary" operation — that is new functionality with its own review of what happens to relationships
and collection membership on the far side of the move, not a correction to this rule, which only ever
concerns what an *import* run does on its own.

## Slugs and addresses of imported records

From 006. How every slug and address is made now is FS-002's; these sections are kept here because they bear on the import.

### D6 — Slugs are derived by R1's rule, disambiguated by suffix, and allowed to move

> **SUPERSEDED 2026-08-05 by 007's `decisions.md` D35, under this topic** (spec FR-017 to FR-020). An imported
> record's slug is now derived from its published identifier and never recomputed, and the
> vocabulary's own slug follows the same rule. The reasoning below is kept as the decision record it
> was. Its rejected alternative — deriving from the identifier — is what the project now does, and
> its accepted consequence, a slug that moves, is what the project now forbids. What changed is the
> weight given to each side: readability of a local address is a preference, an address that moves
> under data already pointing at it is a correctness failure, and Article IX names downstream-data
> safety as the one that governs. The maintainer's ruling.

An imported concept has no slug in its source — SKOS has no such notion. R1 already derives one
from the label on save unless `slug_is_manual` is set, so the import needs no rule of its own
beyond collision handling: two concepts in one vocabulary can carry the same preferred label,
which derives the same slug, which the unique `(scheme, slug)` constraint refuses. A deterministic
numeric suffix resolves it, so the same file imported twice produces the same slugs.

Deriving the slug from the identifier's last segment was considered and rejected: it produces
unreadable local addresses for the many vocabularies whose identifiers are opaque codes, and it
couples a local display concern to an identity that must never be altered to suit it.

A slug moving on a later re-import, because the publisher renamed the concept, is accepted rather
than pinned. #49 established that a local URL follows a rename while the identifier does not, and
pinning imported slugs would contradict that for no gain — identity, and therefore every stored
reference, lives in the static URI.

### D39 — A preferred label that slugifies to empty is set aside, and the reported reason names the slug, not the label (found in review)

A review of the merged feature found that `_assign_unique_slug` sets `slug_is_manual = True` with a
`base` that may be the empty string — `slugify(concept.label, allow_unicode=True)` returns `""` for a
label made up only of characters `slugify()` strips (a bare `"±"` is the reproduction case; a label of
punctuation, or of characters outside Unicode's word-character classes, produces the same result).
`Concept.save()` then raises `ValidationError({'slug': 'An explicit slug must not be empty.'})` for a
manual slug that is empty (research R4's own guard, protecting the composed local URL from corruption)
— uncaught, another raw exception escaping `import_skos()`.

**Chosen: check ahead of the write, the same D25 discipline every other unusable value in this
feature already gets, and set the concept aside rather than let the model's own guard raise.**
`_import_concepts` now checks `slugify(label, allow_unicode=True)` immediately after resolving
`label` — the same point `NO_PREFERRED_LABEL` is already checked, and for the same shape of reason:
a concept this run cannot usefully create is set aside and reported, `mentioned_uris` still records
it (so it is never *also* reported `absent_from_source` — the file does mention it, it just cannot be
used), and no lookup or write against it is attempted at all. A new `SetAsideReason.EMPTY_SLUG`
member was added to `report.py` following D26's pattern exactly.

**The reported reason names the slug, not the label — deliberately correcting, not repeating, the
model's own framing.** `Concept.save()`'s message is field-scoped ("An explicit slug must not be
empty") because that is the field the constraint lives on; read in isolation, that message points a
curator at the wrong thing; the label carries no defect at all — a bare `"±"` is a legitimate SKOS
`prefLabel` value, on its face — a curator told the *label* is the problem would find nothing wrong
with it and be no closer to understanding what actually blocked the concept. This importer's own
report entry says plainly what is actually true: the label is fine, the *derived* slug is not.

**Revisit if:** a future story wants a curator to be able to supply an explicit fallback slug for
this case (rather than the concept simply not importing) — that would be new functionality, not a
correction to this rule.

### D49 — `_assign_unique_slug` reads the scheme's taken slugs once, in one query, and carries the running result across the whole import instead of one query per suffix attempt (found in review, performance)

`_assign_unique_slug`'s `while Concept.objects.filter(scheme=scheme, slug=candidate).exclude(pk=concept.pk).exists()`
loop issued one query per suffix attempt, and the suffix counter restarted at 1 for every concept, so
N concepts deriving the same base slug cost N(N+1)/2 round-trips — all inside the one
`transaction.atomic()` the whole run sits in. D6 already establishes that two source concepts sharing
a preferred label is the *expected* case for a published file, not a rare edge condition, and plan.md's
own reading strategy explicitly rules out anything quadratic in concept count. Measured directly
against a 40-concept file where every concept shares one label: 1,069 queries before this fix.

**Chosen: fetch every `(slug, static_uri)` pair already held in the target scheme once, in a single
query, into a `dict[str, str | None]` (`taken_slugs`), and thread it through `_import_concepts`'s own
per-concept loop into `_assign_unique_slug`, which reads and mutates it in place rather than querying
the database at all.** A slug is free when `taken_slugs` has no entry for it, or when the entry names
the concept currently being assigned; otherwise the numeric suffix increments and the check repeats
against the same in-memory dict. Once a concept's slug is decided, `taken_slugs[candidate]` is set to
its `static_uri`, so the next concept sharing that base label — processed later in the same,
already-deterministic URI-sorted order (D6) — sees it as taken without a query. Net query cost for the
whole shared-label group drops from quadratic to the one seeding query plus a small, genuinely constant
per-concept cost from everything else the per-concept loop already does (`Concept.objects.get_by_uri`,
the `Collection` cross-kind check, `Concept.save()`'s own guard, the insert itself, and the
label/note/unheld-value writes) — none of which scale with the *size of the shared-label group*, only
with N itself, which is the linear cost this fix accepts as unavoidable.

**Keyed by `static_uri`, not `pk`, because a newly created concept has no primary key at the point its
own slug is being decided.** `pk` cannot distinguish "this is my own, not-yet-saved row" from "nothing
has claimed this slug yet" the way the concept's own `static_uri` — already assigned by
`_import_concepts` before `_assign_unique_slug` is ever called, and immutable for the rest of the run
— can. Seeding `taken_slugs` from `Concept.objects.filter(scheme=target_scheme).values_list("slug",
"static_uri")` (the raw column, not the `.uri` property D41 uses for *reporting*) is deliberate
too: some existing concepts carry a `NULL` `static_uri` (a locally authored record, per
`StaticUriModel`'s own docstring — "leave blank while this record is authored here"), and `None` is a
perfectly good "not this concept" sentinel for this internal comparison, unlike a display-facing
report entry, where D41 already established that showing `None` to a curator would be actively
misleading. No two real imported concepts ever share a `static_uri` (identity is unique by
construction), so a `None` collision between two different local rows is harmless: neither is ever the
`concept.static_uri` being compared against.

**`taken_slugs` is seeded from the whole scheme, not only the concepts this run will touch**, so a
concept the file never mentions at all this run — left completely untouched per FR-013, its slug never
recomputed — still correctly blocks a *newly processed* concept from claiming the same slug. Nothing
about "absent from source" concepts changes: they are never written to `taken_slugs` a second time,
only read from it as an initial claim that persists for the run's whole duration.

**`Concept.save()`'s own identical `EXISTS` check (models.py, `Concept.save()`) is deliberately left
in place, not removed.** It is that model's own integrity backstop — the docstring's own words, "the
UniqueConstraint is the integrity backstop", guarding both a derived slug and an explicit one, from
*any* caller, not only this importer (a curator's own admin/GUI edit, a factory, a future script). This
importer's own `taken_slugs` guarantees no collision for what *this run* writes, but the model has no
way to know that its caller already did that work, and weakening the model's own guard to trust one
particular caller would reopen the hole R4 built it to close for every other one. Left as one extra,
genuinely constant-cost query per `Concept.save()` call — linear in N, not quadratic in a shared-label
group's size — which is the acceptable, documented cost of keeping that guarantee for every caller.

**Verified by a query-count bound, not merely argued — the task's own instruction, since a
correctness-only test cannot distinguish O(N) from O(N²).** A new
`TestSlugAssignmentQueryCountIsLinearInASharedLabelGroup` in `test_skos.py` writes a 40-concept Turtle
file where every concept shares one `skos:prefLabel`, wraps the import in
`django.test.utils.CaptureQueriesContext`, and asserts the captured query count stays under `12 * n`.
Measured directly against this exact fixture and settings: 1,069 queries before this fix, 250 after,
and confirmed linear (not merely "smaller") by measuring N=20/40/80/160 post-fix — 130/250/490/970,
each doubling of N roughly doubling the count rather than roughly quadrupling it, the way N(N+1)/2
would. A second new test, `test_the_same_file_imported_twice_produces_the_same_slugs`, re-imports the
same 12-concept shared-label file twice and asserts every concept's slug is identical both times —
D6's determinism requirement, now resting on `taken_slugs` being seeded fresh, deterministically, from
the database on every run rather than on any accumulated in-process state.

**Verified by mutation.** Restored the original per-suffix `Concept.objects.filter(...).exists()` loop
(keeping `taken_slugs` threaded through elsewhere unchanged) — the new query-count test failed at
1,070 queries for the same 40-concept fixture, correctly rejecting the reintroduced quadratic shape;
restored the fix immediately, full suite re-ran green.

**Revisit if:** a future story needs `_assign_unique_slug` reachable outside `_import_concepts`'s own
per-concept loop (it currently has exactly one caller) — `taken_slugs` would need seeding at whatever
new call site takes on that responsibility, the same discipline this fix already applies here.

From 007. D18, D35, D39, D41 to D44, D46, D47, D50, D51, D54, D61 to D63, D66, D70 and D72 are also in FS-002's decisions, which holds how every slug and address is made; D33, D38, D40, D48, D53 and D55 are here only.

### D18 — A concept's local address follows the file, not the concept

Predominance is a property of the whole vocabulary being imported (`research.md` R2), and
`assign_unique_slug` recomputes a concept's slug from its label on every run (`skos.py:769`). Put
together, those two facts have a consequence neither records on its own: where a concept's
default-language preferred label arrives only by variant match, which variant wins depends on the
rest of the file. A publisher's unrelated edits elsewhere in a later release can therefore move an
existing concept to a new local URL, with nothing about that concept having changed.

This is new with this feature. Under exact matching such a concept stored no label at all, so the
coupling could not arise. FR-009 and SC-015 do not cover it either: they hold identity still across a
re-import of *the same file*, and this is a different file.

It is recorded rather than guarded, for the same reason as D6. Pinning the previously-stored variant
would add state and contradict the rule #50 established that the file is authoritative for the
records it contains, and scoping predominance per concept is precisely what R2 rejected — it would
let two concepts in one file resolve the same base language differently. So the remedies are the two
cheap ones: README says a local URL derived from a variant-matched label can move when the published
vocabulary's predominant variant changes, and this entry carries the constraint into #52's and R6's
specification rather than leaving it to be discovered by a broken bookmark.

### D33 — The identity-anchoring label never moves because of configuration

The architecture review of the code found, and I reproduced independently, that adding a configured language
sharing a base with one the site already holds changes an existing concept's stored name, its slug,
and therefore its public URL — with the imported file byte-identical. On the branch's own
`variants.ttl`, configuring `en-gb` alongside `en` moved a concept from
`/vocabularies/colours/colour` to `/vocabularies/colours/color`.

The cause is a composition rather than a bug in any one place. `Concept.label` is the preferred
label in the vocabulary's default language. That default is frozen after the first import, and
correctly so, because it anchors every concept's identity. But the *winner* of the contest for that
slot is a function of which variants are configured: the moment `en-gb` becomes configured in its
own right, it stops being a candidate for `en`, and the `en` slot falls to the `en-us` value. The
slug is then re-derived from the new name on every run, by D6's own rule.

This breaks FR-009 and SC-015, and it is the harm Article IX exists to prevent — a local address
that downstream data already holds, moving for a reason that has nothing to do with the vocabulary.
SC-015's test could not catch it, because it only ever adds a language sharing no base with an
existing one.

**Two fixes were available and the choice is not close.**

*Pin the slug for an existing concept*, as `default_language` is already pinned. Rejected on two
counts. It leaves `Concept.label` itself still flipping, so the displayed name changes and only the
URL is held still — half a fix. And it overturns D6 from
[#49](https://github.com/SamuelJennings/django-controlled-vocabularies/issues/49), a landed,
merged decision that a local URL follows a publisher's rename while the identifier does not.
Breaking a shipped decision to patch a symptom of a different one is the wrong trade.

*Resolve the default-language contest over the whole base-language group*, independent of which
variants happen to be configured. Chosen, and narrowed to that one slot: it is the only slot that
anchors identity, so it is the only one where configuration must not reach. Every other slot keeps
FR-002's placement, which is what maximises stored content.

**The cost, stated plainly.** A value can now fill both its own exact slot and the default-language
slot, so `Colour@en-gb` is stored under `en-gb` *and* under `en`. And the `en-us` spelling remains a
reported contest loser rather than being stored. That second point is the one worth sitting with,
and it is why this is defensible: it is *exactly what already happened* before the language was
added. The curator's picture does not change when they configure `en-gb`, which is the entire
guarantee US-4 promises. Stability across the re-import is the property being bought, and paying for
it with an outcome that was already true is a cheap price.

The rule states in one sentence, which is how it will be remembered and how the README will carry
it: **the label a concept is named by never moves because of configuration.**

Spec amended rather than worked around: FR-016 added, FR-002 annotated with the carve-out, SC-022
added with the explicit requirement that its test add a *base-sharing* language. The maintainer delegated this decision explicitly ("your choice ... you make an informed decision") after I put both options and
their consequences to him, so it is recorded here rather than put to him again.

### D35 — A local address is derived from the published identifier, never from a translated label

Supersedes D33, which is withdrawn before any code implemented it, and overturns
[#50](https://github.com/SamuelJennings/django-controlled-vocabularies/issues/50)'s D6.

**The maintainer's correction, which is the right one.** A published vocabulary gives every record
an identifier with a stable path. That path does not move when a label is translated, corrected, or
read in a different language, because it was never made of a label. This application's own addresses
must behave the same way: `/{vocabulary}/{record}` is composed from published identifiers and never
from a translated value.

**D33 was the wrong layer, and worth naming as such.** It held the default-language label still so
that a slug derived from that label would stay still. That is a symptom treated one step away from
its cause: the slug should not have been derived from a translated value in the first place, and
every rule built to stabilise the label was scaffolding around a mistake. It also cost a carve-out
in FR-002, which now stands as the approval of the specification approved it.

**R1 already built the mechanism, and #50 declined to use it.** `Concept.set_slug` marks a slug
manual so `save()` stops re-deriving it, and its docstring says why it exists: *"this same mechanism
later carries an imported vocabulary's own slugs unchanged (spec R2)."* #50's `assign_unique_slug`
went the other way and said so plainly — *"Nothing is derived from `concept.static_uri` — identity
and slug are deliberately independent"* — and pinned the reasoning in D6: an identifier made of
opaque codes produces an unreadable local address. That is a real cost and it is the smaller one.
Readability of a URL is a preference. A URL that moves under data already pointing at it is a
correctness failure, and Article IX names downstream-data safety as the thing that must not break.

**The scope is wider than the case the review found.** `ConceptScheme.save()` re-derives its slug
from its name on every save with no manual mechanism at all, so a vocabulary's name arriving in a
different language moves the address of *every record it holds*. Measured:

```
before: scheme.slug=colours | concept.local_url=.../vocabularies/colours/clay
after : scheme.slug=colors  | concept.local_url=.../vocabularies/colors/clay
```

`static_uri` was unchanged throughout. Both segments of the address were label-derived, so both are
in scope, and the vocabulary needs the pinning mechanism the concept already has.

**Two rules decided here rather than escalated, because both follow from the identifier itself.**

*Which part of the identifier.* The fragment where the identifier has one, otherwise the last
segment of its path. SKOS vocabularies use fragment identifiers constantly
(`http://example.org/scheme#clay`), and for those the fragment is the record's name in every sense
that matters.

*Collisions.* Two records in one vocabulary can end in the same segment when their paths differ.
The suffix that separates them is derived from the identifiers, not from read order, so the same
file yields the same slugs however it is traversed. #50's existing suffix rule is order-dependent
and is replaced rather than reused.

**Why this lands in this feature rather than its own.** It changes behaviour #50 shipped, which
normally argues for separate work. FR-009 is the reason it cannot wait: this feature's approved spec
already promises that a re-import does not alter a record's local address, and with label-derived
slugs that promise is unkeepable. The fix is not scope added on top of 007, it is what makes 007's own approved requirement true. Shipping D33's workaround instead would mean landing code
written to be deleted.

**Cost, named rather than hidden.** Local addresses for vocabularies published under opaque codes
become opaque — `/vocabularies/v-113/00123` where today they read `/soil-types/clay`. D6 called that
out and it remains true. It is accepted because the addresses are correct and permanent, which is
what a vocabulary's consumers need from them, and because a readable-but-unstable address is worse
than an opaque stable one for every use a URL is put to.

### D38 — the concept slug-from-identifier step rewrites the pre-existing tests and fixture that encoded D6, rather than leaving them red

The project's test-first and incremental-delivery rules both prohibit editing or deleting a test not authored in this cycle,
on pain of exactly the failure D25 and the first fix note about broadened assertions describe: a developer quietly weakening coverage to make their own bug disappear. Five pieces of pre-existing
test material did not survive T029 unedited, and none of the five is that failure — each is the
literal, named codification of D6, which D35 (this same story, maintainer-approved) states in its
own words "overturns."

- `tests/test_exchange/test_skos.py::TestConceptSlugs` — its class docstring cited "decisions.md
  D6" by name and asserted a concept's slug is "never derived from the identifier." Rewritten to
  assert FR-017/D35's opposite rule instead of left red: `test_slug_is_never_derived_from_the_identifier`
  is gone, replaced by two identifier-shape tests (SC-026) and a publisher-rename stability test
  (SC-027, using the existing `rocks.ttl`/`rocks_updated.ttl` pair rather than a new fixture — T014's
  own test already proves the label change lands, this one adds that the slug and `local_url` do not
  follow it). `test_two_concepts_sharing_a_label_get_distinct_deterministic_slugs`'s expected values
  changed from `"quartz"`/`"quartz-2"` to `"quartz-a"`/`"quartz-b"`, because `duplicate_slug.ttl`'s
  two concepts collide on label, not on identifier, and D35 slugs from the identifier —
  demonstrating the collision no longer exists is the point, not an incidental side effect.
  `test_reimporting_the_identical_file_keeps_each_concept_s_slug` needed no change: it asserts
  before/after equality with no literal value, so it is agnostic to what changed.
- `tests/test_exchange/test_skos.py::TestConceptLabelIsSelectedByTheWinnerRule::test_an_exact_match_is_not_displaced_by_a_more_predominant_variant` —
  asserted `target.slug == "alpha"` as a side effect of asserting `target.label == "Alpha"`. The
  label assertion (the test's actual subject) is untouched; the slug assertion is corrected to
  `"target"`, the URI's own last path segment.
- `tests/fixtures/skos/empty_slug_label.ttl` and its two tests
  (`TestEmptySlugLabelIsSetAsideNotCrashed`) — 006's D39's `EMPTY_SLUG` guard existed because a
  label made only of characters `slugify()` strips (`"±"`) used to produce an unusable *slug*. Under
  D35 the slug no longer reads the label at all, so that fixture's `symbol` concept now imports
  cleanly with slug `"symbol"` — the guard is real but nothing in the story's existing test material
  reaches it any more. The fixture's `symbol` concept was renamed to carry the unusable value in its
  own identifier instead (`<.../emptyslug/symbol#±>`), which is what can produce an empty slug under
  the new rule, and the two tests' expected subject URI updated to match. The guard itself
  (`assign_unique_slug`'s pre-write `slugify(...)` check) is untouched; only what triggers it moved.
- `tests/test_exchange/test_skos.py::TestExactMatchPreferredLabelFailingOnItsOwnMeritsIsNotBackfilledByAVariant` —
  demonstrated the spec's "exact match wins the contest and then fails on its own merits, and the
  variant does not silently take its place" edge case through the same `EMPTY_SLUG` mechanism, using
  an inline `"±"` label. That mechanism no longer reaches through the label either, so the edge case
  needed a different, still-live way for an exact match to "fail on its own merits": the label is
  now 300 characters, which trips the pre-existing, label-keyed `VALUE_TOO_LONG` guard (a security finding,
  D34) instead — a real, unrelated failure mode this story does not touch, chosen because it is
  still driven by the label's own content rather than the identifier's.

None of the five was weakened: every rewritten assertion is exact-value equality, same as what it
replaced, and every test that needed no change (the two before/after comparisons) was left alone.
The full suite was green (335/335 in `test_skos.py`, 792/790 overall) before this entry was written.
**Revisit if:** a later review wants these five kept as their own dated regression tests against
D6 specifically — they are not, on the view that a superseded rule's test is not evidence worth
preserving once the rule it tested is gone, the same position D25 takes about a test's home
mattering more than its literal survival.

### D39 — `SchemeResolver.resolve_scheme` recomputes the scheme's slug on every touch, not only on creation

T030's own task text reads naturally as "assign once, at creation" — the same shape T029 gives a
concept. Concept's own mechanism does not actually work that way, though: `assign_unique_slug` runs
unconditionally for every concept `import_concepts` touches, created or matched-existing alike, and
that is safe only because `concept.static_uri` is invariant once a concept is matched — recomputing
the base from it always reproduces the value already stored.

The same invariant holds for a scheme: `_get_or_create_scheme(declared_uri)` matches an existing row
by `get_by_uri(declared_uri)`, so on every re-import of the same vocabulary, `declared_uri` is by
construction the identifier that row was already matched on. Recomputing
`identifier_slug_segment(declared_uri)` on every call therefore always reproduces the slug already
stored, exactly as for a concept, so gating on `created` would add a branch that changes nothing
observable. Doing it unconditionally is also what keeps a scheme created outside the importer (a
curator's own row, given a `static_uri` directly, matched by a later import) reachable by the same
rule the moment it is: a scheme's `slug_is_manual` defaulting `False` on creation is exactly the
guard T031 relies on for locally-authored records with no `static_uri` at all, and it stays correct
for a scheme that is never matched by an import.

**Revisit if:** never — this is the same reasoning `assign_unique_slug` already relies on,
transplanted to the one call site that creates or matches a scheme rather than a concept.

### D40 — the collision-order step needed no production change beyond the concept slug-from-identifier step's own

FR-020/SC-029 asks that a collision between two identifiers resolve "from the identifiers, not from
read order." `ConceptImporter.import_concepts` already sorts `concept_nodes` by the full identifier
string before ever processing one (`sorted(..., key=str)`, present since #50), so the order a file's
own author declares its concepts in was never actually consulted — a fact D6's own suffix rule
happened not to depend on either, because a fixture demonstrating it (`duplicate_slug.ttl`) collided
concepts on their *label*, and D6 derived the suffix base from the label, not the identifier.

Once T029 changed `assign_unique_slug`'s base to `identifier_slug_segment(concept.static_uri)`, two
concepts colliding on their identifier's own last segment resolve through the same pre-existing
`taken_slugs` mechanism (006's D49) T029 left untouched: the URI-sort decides who claims the bare
slug on a first import, and `taken_slugs`, seeded from each concept's own stored slug on every
re-import, reads a concept's prior answer back before ever minting a new suffix — so a slug never
depends on which pass of the file assigned it first. This is the same shape D26/D29/D30/D31 already
recorded: a coverage task (`TestConceptSlugCollisionIsIdentifierDerived`, two tests, both a specific
falsifiable claim rather than a tautology) that passed on first run because the design was already
correct, this time as a consequence of T029 rather than of an earlier phase.

**Revisit if:** never — the same shape as D26/D29/D30/D31, recorded so a later reader does not look
for a second collision algorithm and conclude one is missing.

### D41 — the vocabulary slug-from-identifier step gave a vocabulary's own slug a collision, and no mechanism to resolve one

A regression against `cd4f1c6`, reproduced and confirmed on both branches before the fix was started. T030 (D39) moved a scheme's own slug from `slugify(row.name)` to
`slugify(identifier_slug_segment(declared_uri))`, mirroring T029's concept-side change, but stopped
short of also mirroring T029's collision handling: `resolve_scheme` wrote the identifier-derived
candidate straight onto `row.slug` and called `row.save()`, and `ConceptScheme.save()` refuses
rather than resolves a collision (research R4). Two published vocabularies whose identifiers happen
to end in the same segment — `.../a/colours` and `.../b/colours`, or any pair sharing a generic
final path component such as `/scheme`, `/vocab`, `/thesaurus`, `/core` — are ordinary in SKOS, not
an edge case. Reproduced exactly: importing `<http://a.org/colours>` then
`<http://b.org/colours>`, both `skos:ConceptScheme` with distinct `prefLabel`s, imported cleanly on
`cd4f1c6` (each slug came from its own distinct name) and raised an uncaught
`ValidationError({'slug': ["A vocabulary with the slug 'colours' already exists."]})` out of the
second scheme's `save()` on this branch, rolling back the whole second run.

**Resolved by reusing, not reinventing, `assign_unique_slug`'s own shape.** The importer — not the
model — resolves its own collisions: a numeric suffix minted only when the identifier-derived
candidate already belongs to a *different* record, matched on `static_uri` so a record always reads
its own prior slug back to itself (stable across a re-import) and the resolution is
identifier-derived rather than order-dependent (FR-020). Rather than duplicate that computation for
`ConceptScheme`, it is factored out of `assign_unique_slug` into a shared function,
`unique_slug_for_identifier(static_uri, taken_slugs)`, called by both
`ConceptImporter.assign_unique_slug` and `SchemeResolver.resolve_scheme` — Article XIV's cohesion
rule read literally: a concept's collision and a scheme's collision are the same computation over
two record kinds, and this story's own conventions text named the reuse explicitly rather than
leaving it to be noticed at review. `ConceptScheme.save()`'s own refusal is untouched: a curator
setting two vocabularies' slugs equal by hand is still refused, never silently auto-suffixed — only
the importer's own collisions, which a publisher cannot avoid by hand, are resolved here.

**Revisit if:** never — the same reasoning D35 and D39 already give for the scheme slug generally,
extended to its collision case.

### D42 — an unusable derived scheme slug must be fatal, and the concept-side guard was never mirrored

A second regression against `cd4f1c6`, reproduced and confirmed the same way. T030 changed what a
scheme's slug is derived from without carrying over T029's own guard: `import_concepts` checks
`slugify(identifier_slug_segment(uri))` for emptiness *before* ever calling `assign_unique_slug`,
and sets the concept aside under `EMPTY_SLUG` (D39) rather than let `Concept.save()`'s identical
refusal raise. `resolve_scheme` had no equivalent check at all — it wrote whatever
`unique_slug_for_identifier` returned (including `""`) straight onto `row.slug` and called
`row.save()`. Reproduced exactly: importing `<http://c.org/vocab/#±> a skos:ConceptScheme ;
skos:prefLabel "Symbols"@en` imported cleanly on `cd4f1c6` (the slug came from 'Symbols', which
slugifies fine) and raised an uncaught `ValidationError({'slug': ['An explicit slug must not be
empty.']})` on this branch, because the identifier's own fragment (`±`) is made up only of
characters `slugify()` strips.

**Fatal, not set aside — the two guards land differently on purpose.** A concept with an unusable
derived slug is one record the rest of the file can still be imported around; a vocabulary with an
unusable derived slug leaves nothing for the rest of the file to import *into*, so the whole run is
refused rather than reporting one unusable-slug problem and then reporting every concept in the file
as belonging to no resolvable vocabulary. Added `FatalReason.VOCABULARY_SLUG_UNUSABLE` alongside the
other `VOCABULARY_*` fatals, with a translatable, named-placeholder template (Article XII), and
checked in `resolve_scheme` ahead of `row.save()` — the same discipline `EMPTY_SLUG` already applies
on the concept side — rather than letting `ConceptScheme.save()`'s own refusal raise. No fallback to
`row.name`: that would reinstate the exact defect FR-018 exists to remove, for the one case where
the identifier-derived slug happens not to work.

**Revisit if:** never — the same reasoning `EMPTY_SLUG` (D39) already gives for the concept side,
with the fatal-versus-set-aside split accounted for by what each record kind's absence costs the
rest of the file.

### D43 — a collection is the third imported record with a published identifier, and it was the one D35 missed

Round two of the code review returned all three lenses red, and every lens independently
found the same gap: `Collection` never received the identifier-derived, pinned slug D35 gave
`Concept` (T029) and `ConceptScheme` (T030). Reproduced exactly: importing a collection whose
identifier segment is `colours`, then re-importing the same file with only its `skos:prefLabel`
changed, moved the collection's slug from `colours` to `colors` and its `local_url` with it —
`Collection.local_url` is a real public address a curator can bookmark or cite, so Article IX
applies to it identically to a concept's or a vocabulary's.

**Fixed the way `Concept` and `ConceptScheme` were fixed, and no other way**, per the maintainer's
own instruction: `Collection` gains `slug_is_manual` (mirroring `Concept.slug_is_manual`) and
`set_slug()`; `Collection.save()` leaves a manual slug alone instead of re-deriving it from `name`
on every save; `CollectionImporter.import_collections` derives the slug from
`identifier_slug_segment(uri)` through `unique_slug_for_identifier`, with a per-scheme
`taken_slugs` map seeded the same way `ConceptImporter.import_concepts` already seeds one. One
migration (0007), the only one across T038–T042. A collection created on this site (never
imported, no `static_uri`) keeps deriving its slug from its name — FR-019's carve-out applies to
it exactly as it already does to a concept and a vocabulary.

**Revisit if:** never — this closes the third address space FR-017 was written to pin; the
reasoning is identical to D35's and D39's, extended to the one record kind they didn't reach.

**ADR:** none — applies D35's existing identifier-derived-slug rule to the third record kind it had missed. The rule is the decision; extending it to Collection is completing it, not choosing anything.

### D44 — an unusable derived collection slug is set aside; a name collision is no longer reachable at all

Two triggers from the same round-two review, both reproduced against `b3e1e1d` and against `main`
identically — pre-existing, not a regression introduced by this story. **(a)** Two collections in
one vocabulary named `'Rock Types'@en` and `'rock types'@en` raised an uncaught
`ValidationError({'slug': ["A collection with the slug 'rock-types' already exists..."]})` and
stored nothing at all — zero schemes, zero concepts, because the whole run sits in one
transaction. **(b)** A collection named `'---'@en` raised
`ValidationError({'name': ['Name must produce a non-empty slug.']})`, likewise storing nothing.

**Trigger (a) needed no second mechanism.** T038 already removes it: two collections with
distinct identifiers no longer produce one slug to collide on, the same way T029 already removed
the equivalent concept-side collision (D35's `TestConceptSlugs` note: "there is no collision left
for this fixture to exercise"). Asserted directly as resolved behaviour rather than re-fixed.

**Trigger (b) is restated by T038, not removed.** A collection's slug no longer reads `name` at
all, so an unusable *name* can no longer produce an unusable slug — but an unusable *identifier
segment* now can, exactly the shape `EMPTY_SLUG` already guards for a concept
(`import_concepts`'s pre-write `slugify(identifier_slug_segment(uri))` check, D39). Mirrored for
`CollectionImporter.import_collections`: checked ahead of the write, the collection is set aside
under the existing `EMPTY_SLUG` reason rather than left to `Collection.save()`'s own manual-slug
refusal. Unlike a vocabulary (`VOCABULARY_SLUG_UNUSABLE`, D42), a collection is not something the
rest of the file needs in order to import, so this is a set-aside, never fatal.

**Revisit if:** never — the same reasoning D39/D42 already give, split the same way between "the
rest of the file can import around this" (set-aside) and "nothing can" (fatal).

**ADR:** none — a defect fix. Two reproduced crashes given the set-aside treatment their sibling paths already used.

### D46 — a record's slug is read back from storage, never recomputed, once it has one

Three reproductions, all the same defect at three granularities, all confirmed against `b3e1e1d`.
**(a)** Two vocabularies whose identifiers both end in `#terms` import as `terms` and `terms-2`;
deleting the first and re-importing the second's *unchanged* file moves the second's address from
`.../terms-2` to `.../terms` — a record's own address moving for a reason that has nothing to do
with its own identifier. **(b)** The same shape at concept granularity: an externally-identified
concept colliding on its base slug with a locally authored record occupying it gets suffixed on
first import; deleting the local record and re-importing the *same* file moves the external
concept's slug onto the now-vacant base. **(c)** A locally authored scheme `Rocks`
(slug `rocks`, `static_uri` NULL) holding a locally authored concept `Granite`
(slug `granite`, `static_uri` NULL); importing a file naming those exact composed local URIs
ended with `scheme.slug` `rocks-2` and **two** concept rows for one real `Granite` — the scheme's
own slug self-collided against its own not-yet-written `static_uri` (`taken_slugs` seeded `None`
for its row, compared against the new `static_uri`, never equal), and once the scheme's slug
moved, the concept's local-URI-parse match (`{base}/rocks/granite`, textually encoding the *old*
scheme slug) no longer found the scheme it was actually about.

**The cause, common to all three**: `assign_unique_slug`, `resolve_scheme` and (after T038)
`import_collections` all recomputed *every* record's slug through `unique_slug_for_identifier` on
*every* touch, matched-and-existing records included. That was safe in isolation — the base is a
pure function of a record's own `static_uri`, invariant once assigned — but not stable, because
`taken_slugs` is reseeded fresh from the database on every run: whatever else currently occupies
the scheme (or the app-wide scheme table) decides whether a given base is "taken", and that can
change between two imports of the identical file for reasons that have nothing to do with the
record being resolved.

**The fix: mint only for a record this run is creating.** A slug is computed through
`unique_slug_for_identifier` only when `created` is true; a matched record's slug is read back
exactly as stored and left alone — `taken_slugs` is still seeded from the database up front (so a
*sibling* created in the same run still resolves its own collision against every existing record,
matched ones included), but a record is never asked to re-derive an answer it already gave. Fixing
this for the scheme is what fixes (c): once the scheme's own slug stops moving, the concept's
local-parse match finds it correctly and is recognised as itself rather than duplicated — no
separate "key the read-back on identity, not on a possibly-`None` `static_uri`" mechanism was
needed once the scheme-level defect that caused it was closed at its source.

**`ConceptScheme.set_slug()` is now the importer's own write path.** It was public API this
feature added (T030) with no caller and no test — `resolve_scheme` set `slug`/`slug_is_manual`
directly and called `save()` itself. Routed through `set_slug()` instead, for both a freshly
minted slug and a matched row's unchanged one, so a locally-authored scheme the importer matches
for the first time also gets pinned (`slug_is_manual = True`) through the one path, rather than
left un-pinned until some later, unrelated save. `Concept.assign_unique_slug` keeps its own direct
attribute assignment rather than routing through `Concept.set_slug()`, unchanged from T029/D35:
its docstring already states why (avoiding a second write per imported concept), and nothing in
this cycle's review touched that reasoning.

**Revisit if:** never — the read-back rule is the same one `assign_unique_slug`'s own docstring
already stated as the intent behind seeding `taken_slugs` from a record's prior slug; this cycle
makes it load-bearing for every call site rather than true only by the coincidence that nothing
had yet vacated a slot.

**ADR:** docs/adr/0002-an-address-is-minted-once-and-read-back-forever.md — this is the durable half of the addressing rule: a minted slug is read back, never recomputed. It binds every future record kind and every future importer, and the failure it prevents (an address moving because a sibling was deleted) is not one a reader would anticipate.

### D47 — a derived slug is bounded to its field, and a name gets the guard `Concept.label` already has

Reproduced against `b3e1e1d`: a concept identified as `<http://pub.example/L#>` plus 400 `a`
characters imported with `fatal=[]` and stored a 400-character slug in a `SlugField(max_length=255)`
— a row `full_clean()` then refuses (`"Ensure this value has at most 255 characters"`), so no
`ModelForm` can ever save it again. `local_url` came out 435 characters. `static_uri` accepts up to
500 and no `save()` on this path calls `full_clean()`, so nothing catches it — silent on SQLite,
which does not enforce `VARCHAR` length; a bare `DataError` on PostgreSQL, aborting the whole run
(the failure a security finding's own code comment already names). The same hole reaches `ConceptScheme.name`
and `Collection.name`, and the scheme's own slug — a scheme is the whole file, so that one takes
the run down with it rather than losing one record.

**Two independent guards, because the two failures are different shapes.** `unique_slug_for_identifier`
now takes `max_length` (read from the calling model's own `SlugField`, via `Model._meta.get_field(
"slug").max_length` — never a literal `255` written a second time) and truncates its derived base
to fit, leaving room for a numeric collision suffix, so the returned candidate never exceeds the
field regardless of how many collisions it resolves. `ConceptScheme.name` and `Collection.name`
get the same pre-write length check `Concept.label` already has (`VALUE_TOO_LONG`, a security finding, D34):
checked before the write, the record is set aside rather than written with a value the model would
refuse; the record still imports, holding whatever name it already had (or none, if this is its
first import) rather than an unchecked over-long one.

**Revisit if:** never — the same discipline a security finding/D34 already established for a label, applied
to the two other free-text fields and the one length this codebase had not yet bounded.

**ADR:** none — bounds a derived value to its own field and reuses the guard Concept.label already had. Applying an existing guard to a new field.

### D48 — SC-022's `name` clause is struck: it belonged to the withdrawn FR-016

**Decided:** 2026-08-05, on an architecture finding of the code review's second round. No new approval — this removes a criterion that contradicts an approved requirement rather than
changing any approved behaviour.

SC-022 required that adding a configured language sharing a base with one the site already holds
leaves every concept's **name**, slug, and local address exactly as they were. The slug and address
clauses are right and FR-017 delivers them. The `name` clause cannot be met and should never have
been written, because it was drafted for FR-016 — the rule that pinned a concept's *displayed label*
so that an address derived from that label would stay still.

FR-016 is withdrawn. The address no longer comes from the label at all, so the reason for pinning
the label is gone, and the clause now requires the opposite of FR-002 as restored: a site adding
`en-gb` correctly moves an `en-us` value out of the `en` slot, because `en-gb` then resolves exactly
to itself and stops being a candidate for `en`. That is FR-002 working, not a defect.

**The stability this criterion exists to guarantee is the address, and FR-017 guarantees it at the
right layer.** A displayed name following the site's language configuration is what a curator
configuring a language is asking for. An address following it is the harm.

The clause is struck through and forward-tagged in place rather than deleted, the same treatment
D6 received. SC-022's test requirement stands unchanged and is still owed: it MUST add a
base-sharing language, because the test written for SC-015 only ever added an unrelated one and so
could not fail. The test fix cycle 1 wrote for this was removed with the T023 revert (D36), so
there is currently no test on the branch covering it.

**Revisit if:** FR-002 is ever narrowed again, in which case the two need re-reading together.

**ADR:** none — strikes a success criterion that contradicted an approved requirement. Bookkeeping on the spec, superseded by FR-017-FR-020.

### D50 — a matched record's stored slug is now on the write path, so it must be caught, not merely trusted

Round-three security review (a security finding) reproduced: after T041, a matched record's slug is read
back and given straight to `set_slug()`/`save()` rather than recomputed. That is correct for a
slug that was always written through a model's own `save()` — it already passed the manual-slug
validation once. It is not correct for a slug written out of band: `.update()`, `loaddata`,
`bulk_create()`, or a data migration all bypass `save()` entirely, so a malformed value can sit in
the database untouched by validation until an import later matches that row and calls
`set_slug()`/`save()` again — at which point the model's own refusal (`ValidationError`) escaped
`import_skos` entirely, outside its own (`SkosImportError`/`SkosImportFailed`) exception
hierarchy, aborting the whole run for a hostility the imported *file* had no part in.

Reproduced against `10c069a` for all three kinds: create the row normally, plant an invalid slug
with `.filter(pk=...).update(slug="has spaces/and-slash")`, then import a file that matches the
row by its published identifier. All three raised the bare `ValidationError` out of `import_skos`.

**Fixed by wrapping the write, not by re-validating before it.** `ConceptScheme.set_slug()`
(inside `resolve_scheme`), `Concept.save()` (inside `import_concepts`) and `Collection.save()`
(inside `import_collections`) are each wrapped in `except ValidationError`, converting the escape
into `SetAsideReason.STORED_SLUG_INVALID` — the same discipline `import_labels`/`_import_notes`
already apply to a value's own `add_label`/`add_note` call. The record is left exactly as stored
(nothing about it is touched or removed) and the rest of the file still imports around it. For a
scheme specifically, this means `resolve_scheme` returns `(None, None)` without adding a fatal
finding — the run completes normally with nothing created or updated for that vocabulary, named by
the one set-aside entry, rather than refusing a file that is not itself at fault. Chosen over
treating it as `FatalReason` (the shape a broken *identifier* takes, D42): the file publishing the
scheme is fine, and there is nothing else in the file to salvage or protect by rolling the whole
run back — a corrupted database row, once named, is exactly the shape `SetAsideReason` exists to
report.

**Revisit if:** never — the same discipline `EMPTY_SLUG`/`VALUE_TOO_LONG` already give a value the
model refuses, applied to a whole record's own write for a reason the published file did not
cause.

**Correction (a correctness finding, 2026-08-05, fix cycle 5):** the description above of the scheme's call
site is stale within this same fix cycle — T050/an architecture finding (D55, below) replaced
`row.set_slug(row.slug)` with the two statements it performed directly, so `resolve_scheme` has
never called `set_slug()`; see D55. The "no fatal finding" outcome this entry describes for the
scheme is also superseded, by T052/D57 (fix cycle 5): a matched scheme that cannot be written now
adds `FatalReason.VOCABULARY_RECORD_INVALID` alongside `STORED_SLUG_INVALID`, because nothing else
in the file has a resolved vocabulary to import into once the scheme itself is not written. The
underlying diagnosis and the choice to use `SetAsideReason` for the slug specifically remain
correct; only these two details are corrected here rather than rewritten in place, per this file's
own append-only convention.

**ADR:** docs/adr/0002-an-address-is-minted-once-and-read-back-forever.md — recorded there as the consequence of reading a stored slug back rather than regenerating it: a value the importer did not mint cannot be assumed valid, so it is validated at the point of use.

### D51 — a collision suffix as long as the field slices the base away

A security finding: `unique_slug_for_identifier`'s collision retry computed `base[: max_length -
len(suffix_text)] + suffix_text`. Once `len(suffix_text) >= max_length` that slice bound is zero
or negative, and Python slices from the *end* of the string rather than raising — at
`max_length == len(suffix_text)` the candidate is the bare suffix, with no relationship to the
base at all (`unique_slug_for_identifier('http://e.org/#ab', {'ab': 'other', 'b-2': 'other2'},
2)` returns `'-2'`).

Unreachable at any of the three current call sites — `Concept`, `ConceptScheme` and `Collection`
all pass their own `SlugField(max_length=255)`, and a suffix would need roughly 250 decimal
digits (≈10^250 colliding records sharing one base) to reach it. Fixed by construction anyway,
the same reasoning D47 already gives a helper this cycle keeps handing a new caller: `base[:
max(max_length - len(suffix_text), 1)]` always keeps at least one base character, so the
candidate is never merely the disambiguator. This does not guarantee `len(candidate) <=
max_length` in the (equally unreachable) case where `max_length` is smaller than `len(suffix_text)
+ 1` — there is no value that both fits the field and still carries any of the base at
`max_length < 2` — but it never again discards the base to make room for a suffix that alone
exceeds the field.

**Revisit if:** never — a one-line unit test on the helper (`TestUniqueSlugForIdentifierTruncationNeverSlicesNegative`)
covers it directly; no call site needs to change.

**Correction (a security finding, 2026-08-05, fix cycle 5):** the "does not guarantee" caveat above is
resolved, not merely documented — see D63, below. The docstring's own claim that the candidate
"never exceeds `max_length`" was left false for the case this entry already named as unreachable
in practice; D63 makes it true by construction instead of leaving the gap between the code and its
own documented contract open.

**ADR:** none — an off-by-one in a slice bound, reproduced and fixed. A defect, not a position.

### D53 — FR-020's owed tests for `Collection`, no production change

Review findings named a test gap, not a code defect — the round-three review's own
mutation testing already confirmed the guarded code is correct on all three record kinds; nothing
in `skos.py` or `models.py` changes for this task. Three additions, all test-only:

- `TestASlugAlreadyStoredIsReadBackNeverRecomputed` gains
  `test_a_collection_keeps_its_suffixed_slug_after_a_colliding_sibling_is_deleted`, mirroring the
  scheme case exactly (a correctness finding): two collections in one vocabulary colliding on their identifier's
  last segment, one deleted, the other's unchanged file re-imported.
- Its existing `test_a_locally_authored_scheme_and_concept_are_matched_not_duplicated_when_first_imported`
  is extended in place into
  `test_a_locally_authored_scheme_concept_and_collection_are_matched_not_duplicated_when_first_imported`
  (a correctness finding): a third, locally authored record (a `Collection`) is added to the fixture, and the
  assertions grow to check `slug_is_manual is True` on all three matched rows and that each
  address survives an unrelated rename afterward. This is a **rename and extension of a test from
  fix cycle 3**, not a new parallel test — a correctness finding's own recommendation asked for exactly this
  ("extend ... with a third record"), and every assertion the original test made is still made,
  unweakened; only the fixture and the assertions grow.
- `TestCollectionOverridableSlug` gains `test_explicit_slug_that_is_empty_or_malformed_is_refused`
  (review findings), mirroring `TestConceptOverridableSlug`'s existing malformed-slug coverage
  and additionally covering the empty-slug raise neither model had a test for.

**Revisit if:** never — these close the "two of three kinds" and "matched vs. created" shapes
this feature has now hit twice (round two's dominant finding, per a correctness finding's own framing), and no
behaviour changed underneath them.

**ADR:** none — test-only. Closes an owed-coverage gap the review's own mutation testing had already shown the code passes.

### D54 — the slug-pinning machinery is extracted, the same way `static_uri` already was

An architecture finding: `slug_is_manual` (the field declaration), `set_slug()`, and the manual-slug branch of
`save()` (the empty/malformed-slug raise) were declared three times — on `ConceptScheme`,
`Concept` and `Collection` — byte-identical apart from `help_text` wording. The repo had already
diagnosed and fixed this exact shape once, for `static_uri`: `_static_uri_field(help_text)`
exists so the field's shared attributes are declared once, and `tests/test_standards.py`'s
`TestStaticUriFieldAttributesAgree` guards the copies from drifting apart. There was no equivalent
for `slug_is_manual`, so the same drift was unguarded — and review findings had already found
one instance of it (Collection's copy untested while Concept's was).

**Extracted onto `StaticUriModel`, the abstract base all three already subclass, following the
`static_uri` precedent exactly**, not a new mechanism:

- `_slug_is_manual_field(help_text)` beside `_static_uri_field`, called once per concrete model
  with that model's own `help_text` (a concept's slug tracks its *label*; a scheme's or a
  collection's tracks its *name*) — the one legitimate difference, same as before.
- `StaticUriModel.set_slug(slug)` — the three-statement body was identical; the one prose
  difference between the three per-model docstrings is now one shared docstring naming both
  exceptions (`assign_unique_slug`/`import_collections` writing the two attributes directly
  rather than calling it, per D46).
- `StaticUriModel._validate_manual_slug()` — the empty/malformed-slug raise, called from each
  concrete `save()`'s manual branch. The auto-derivation branch beside it (tracking a label or a
  name, and the collision check against a different scope per model) stays on each subclass,
  since what it derives *from*, and what it collides against, legitimately differs.

**A bare `slug: str` annotation on `StaticUriModel`** (no field, no column — Django only turns a
*field instance* into a column, never a plain type annotation) lets `set_slug`/
`_validate_manual_slug` reference `self.slug` with a type mypy/django-stubs can resolve from the
base, even though the concrete `SlugField` is still declared per-subclass (its uniqueness scope
— app-wide for `ConceptScheme`, per-scheme for `Concept` and `Collection` — is the one thing that
does not belong on a shared base).

**Verified migration-neutral**, the task's own hard requirement: `slug_is_manual`'s field
attributes (`default`, `verbose_name`, `help_text` text) are unchanged by moving them into a
factory function called from the same three places — Django's migration state depends on a
field's attributes, not the Python expression that constructed it. `poetry run python -m django
makemigrations --check --dry-run --settings=tests.settings` reports "No changes detected" after
the extraction; the full suite (638 tests across `test_models.py`, `test_skos.py`,
`test_standards.py`) and `mypy` are both clean.

**Revisit if:** never — the same remedy the repo already chose for `static_uri`'s identical
drift, applied to the one other field this feature added to all three models.

**ADR:** none — applies the repo's existing _static_uri_field extraction pattern to a second shared field. Following an established convention, not setting one.

### D55 — the four small architecture cleanups (four architecture findings)

All four applied on their merits; none was judged wrong.

**An architecture finding — `resolve_scheme`'s only write is now visible at the call site.** `row.set_slug(row.slug)`
read as a no-op (the argument is the object's own current attribute) and hid that it was also the
row's only write of `default_language`/`name`/`description`/`static_uri`. Replaced with the two
statements `set_slug()` itself performs — `row.slug_is_manual = True` then `row.save()` (now
wrapped for T045's `STORED_SLUG_INVALID`, unchanged) — so the write is legible without tracing
into a method whose name promises only a slug change.

**Incidental consequence, not separately decided: an architecture finding is now moot.** `ConceptImporter` and
`CollectionImporter` already assigned `slug`/`slug_is_manual` directly rather than calling
`set_slug()` (D46's stated reason: avoiding a second write per imported record); an architecture finding's fix
makes `SchemeResolver` do the same. `set_slug()` is no longer called from anywhere in the import
path — grep confirms zero production callers — so the three-way asymmetry an architecture finding asked to have
documented no longer exists to document. `set_slug()` remains public API, exercised directly by
each model's own test class.

**An architecture finding — one definition of "this identifier has no usable base."** `identifier_slug_base(uri)`
(module-level, beside `identifier_slug_segment`) replaces the hand-inlined
`slugify(identifier_slug_segment(uri), allow_unicode=True)` at both `EMPTY_SLUG` guards
(`import_concepts`, `import_collections`) and inside `unique_slug_for_identifier` itself. Not
folded together with the guards, per the review's own caution: a guard runs for a *matched*
record too (which never calls the minter), so merging them would silently change a matched
record's unusable-base handling from set-aside to updated.

**An architecture finding — one narrowing for `Model._meta.get_field(...).max_length`.** The five reads of an
`Optional[int]` max_length were narrowed two ways in one commit: `cast(int, ...)` for the three
slug reads, an `is not None` runtime check for the three name/label reads. Picked `cast(int, ...)`
everywhere (the smaller change, and the one the existing comment at the slug reads already
justifies): Django's own field metadata always supplies a `max_length` for a `CharField`/
`SlugField` the model itself declares, so a runtime `None` check was dead code, not a genuine
guard.

**Revisit if:** never — all four are legibility/consistency cleanups with no behaviour change;
verified by the unchanged 847-test suite, `mypy`, and `makemigrations --check --dry-run`.

**ADR:** none — four small cleanups (an architecture finding-307), each local to one call site, none changing behaviour.

### D61 — assert the manual-slug refusal message, not only its type

A correctness finding (round 4, low): T048's `test_explicit_slug_that_is_empty_or_malformed_is_refused`
asserted only `pytest.raises(ValidationError)` for `set_slug("")`. `_validate_manual_slug`
(models.py) raises an empty-specific message for that case, but Django's own
`validate_unicode_slug` (`^[-\w]+\Z`) also rejects the empty string, so deleting the
empty-specific raise and falling through to the generic validator's own `ValidationError` left
the test green — confirmed by temporarily replacing the raise with `pass` and re-running
`TestCollectionOverridableSlug`: unchanged, 5 passed.

**Fixed by asserting `message_dict["slug"]` against the exact string each raise produces** rather
than only the exception's type — the empty-specific message for `set_slug("")`, and the
malformed-specific one (shared by `validate_unicode_slug`'s rejection) for `"foo/bar"` and `"has
spaces"`. Re-running the same mutation against the strengthened test now fails it for the right
reason (`AssertionError` on the message, not a swallowed `ValidationError`), confirmed and
reverted in the working copy before committing — the production code is unchanged.

Scoped to the one test a correctness finding named. `Concept`'s own manual-slug test
(`TestReviewHardening.test_explicit_slug_with_invalid_characters_is_refused`) has no empty-slug
case at all — a gap that predates this feature entirely and is out of this cycle's scope, since
A correctness finding named only the test T048 itself introduced.

**Revisit if:** never — the shared `_validate_manual_slug` means this one strengthened test
already proves both raises for all three models; there is nothing left to weaken again.

**ADR:** none — strengthens one test to assert the specific refusal rather than the exception type. Test hygiene.

### D62 — two documentation casualties from the slug-pinning extraction, restored

Review findings (round 4, both low): T049's extraction of `slug_is_manual` onto
`StaticUriModel` (D54) dropped the `No db_index: ...` comment both concrete field declarations
carried, with no replacement — `grep -rn db_index controlled_vocabularies/` returned nothing.
Separately, `StaticUriModel.set_slug()`'s shared docstring (also written by T049) claims "only
`SchemeResolver.resolve_scheme` routes an import through it," which T050 — later in the very same
fix cycle — made false: an architecture finding replaced `resolve_scheme`'s `row.set_slug(row.slug)` with the two
statements it performed directly, so no production code calls `set_slug()` at all (D55 says so in
so many words). D50's own prose, describing the pre-an architecture finding shape, went stale in the same cycle
that wrote D55 correcting it, and was never itself annotated.

**Both restored where the code now lives, not by reverting the extraction.** The `db_index`
rationale is added to `_slug_is_manual_field`'s own docstring — the one place the field is
declared now, covering all three models at once rather than three copies drifting again.
`set_slug()`'s docstring is corrected to state the actual routing (all three importers assign
`slug`/`slug_is_manual` directly and save once) instead of naming a call site that no longer
exists. D50 is corrected in place with an appended, dated note pointing at D55 and at this cycle's
own D57, rather than rewritten — this file's entries are a record of what was decided and why, not
a living description of the current call graph, so the correction is additive.

**Revisit if:** never — both are wording-only; `poetry run pytest tests/test_models.py
tests/test_standards.py`, `ruff`, and `mypy` are unchanged.

**ADR:** none — restores an indexing comment and corrects a docstring that T049's extraction had dropped or falsified. Documentation repair.

### D63 — unique_slug_for_identifier's candidate is clamped to max_length, matching its own documented contract

A security finding (round 4, low): T046/D51 truncated the *base* to leave room for the suffix
(`base[: max(max_length - len(suffix_text), 1)]`), but the function's own docstring claimed the
returned candidate "never exceeds `max_length` however many collisions it resolves" — false once
`max_length` is smaller than `len(suffix_text) + 1`: keeping one base character plus the whole
suffix still overruns the field. Reproduced: `unique_slug_for_identifier('http://e.org/#ab',
{'ab': 'other', 'b-2': 'other2'}, 2)` returns `'a-2'`, three characters against a `max_length` of
two. D51 already named this gap and judged it unreachable at any of the three current call sites
(`SlugField(max_length=255)` everywhere; a suffix long enough to reach it needs on the order of
10^250 colliding records sharing one base) — correct as a risk assessment, but the docstring still
asserted a guarantee the code did not keep.

**Fixed by clamping the assembled candidate, not only the base:** `(base[: max(max_length -
len(suffix_text), 1)] + suffix_text)[:max_length]`. A new test,
`test_a_collision_suffix_longer_than_max_length_still_fits_within_max_length`, reproduced the gap
RED (`len('a-2') == 3 > 2`) before the fix and is green after it, alongside the existing
`TestUniqueSlugForIdentifierTruncationNeverSlicesNegative` cases, both unaffected since 255 never
reaches this branch either way.

**Revisit if:** never — the docstring's contract and the code now agree unconditionally, so there
is nothing left to reconcile if a future call site ever does pass a small `max_length`.

**ADR:** none — makes a function honour the length contract its own docstring already claimed. A defect.

### D66 — `unique_slug_for_identifier`'s collision loop gives up rather than looping forever

A correctness finding (round 5, medium) claimed a security finding's own clamp (D63) turns the collision loop
non-terminating. Established real before touching anything, per the round's own instructions: the
review's exact repro, `unique_slug_for_identifier('http://e.org/#ab', {'ab': 'other', 'a-':
'other2'}, 2)`, was run under a 20-second `timeout` ahead of any fix and killed (exit 143, no
return) — confirmed hanging, not merely slow.

**Why it hangs.** Once `len(suffix_text) >= max_length`, `max(max_length - len(suffix_text), 1)`
is pinned at `1`, so the base contributes exactly one character every subsequent iteration, and
the final `[:max_length]` clamp (D63) keeps only that one base character plus the first
`max_length - 1` characters of `suffix_text`. At `max_length=2` those two facts together mean the
assembled candidate is always `base[0] + suffix_text[0]` — the base's first character, plus
literally the leading `-` every `suffix_text` starts with — regardless of which suffix number is
being tried. If that one resulting string is already taken by a different record, no value of
`suffix` can ever produce a different candidate, and the `while` condition never becomes false.

**Fixed by detecting the repeat, not by pre-judging `max_length` against `len(suffix_text)`.** A
`tried` set records every candidate this call has already produced; a candidate reappearing proves
the search has cycled back to a string it already rejected, so the loop cannot make progress and
returns `""` — the same "unusable" signal an empty base already returns, which every caller
already knows how to handle (fatal for a vocabulary, a set-aside for a concept or collection). A
simpler `return "" if len(suffix_text) >= max_length` at the top of each iteration was considered
and rejected: it fires the moment the *first* retry needs a suffix as long as `max_length`, which
is exactly the shape the two pre-existing review findings tests exercise
(`{'ab': 'other', 'b-2': 'other2'}`, `max_length=2`) — and in both of those, the very first retry's
candidate (`'a-'`) is *not* taken, so the call correctly succeeds today. A length-only pre-check
would have turned those two passing, correct results into a give-up, weakening behaviour the
existing tests (not touched by this cycle) already prove correct. Repeat-detection only gives up
once the loop has actually failed to progress, never before.

**Revisit if:** never — a repeat is the only condition under which this loop cannot terminate;
detecting it directly is simpler than deriving, and keeping in sync with, a closed-form condition
on `max_length` and `suffix_text` that would have to be re-derived if the clamp in D63 ever
changed shape again.

**ADR:** none — a non-terminating loop, reproduced hanging under a timeout before the fix. A defect.

### D70 — the collision loop's give-up seeded `tried` with `base` itself, abandoning a resolvable collision; the give-up return is now guarded at all three call sites

Review findings (round 6, high and low). D66 (T056, fix cycle 6) added a give-up to
`unique_slug_for_identifier`'s collision loop, returning `""` once a candidate repeats one
already recorded in `tried`. `tried = {candidate}` seeded that set with `base` itself, before the
loop had generated anything — the `while` condition above had already tested `base` on its own,
so recording it a second time as a *tried candidate* was never necessary and, at one specific
shape, actively wrong. Reproduced exactly as the round-6 review reported it: at `max_length=255`
with `base` exactly 255 characters long and ending in `-2`, the clamp (D63) makes the first
retry's candidate `base[:253] + "-2"` — identical to `base` itself — which then looked like a
repeat of the seeded entry and gave up on the very first retry, abandoning a collision the next
suffix (`-3`) resolves without difficulty. Two concepts whose identifiers both slugify to that
one 255-character base — a real shape, not a contrived one, since any published identifier
segment of 255 or more characters produces it — imported as one concept and one
`STORED_SLUG_INVALID` set-aside, where they should both import.

**Fixed by only ever recording a candidate the loop itself produced**: `tried: set[str] = set()`,
seeded empty. The repeat-detection logic below is otherwise unchanged — it still gives up once a
*generated* candidate repeats one already generated, the genuine non-termination case D66 exists
to catch (verified: the round-5 `{'ab': 'other', 'a-': 'other2'}`, `max_length=2` repro still
gives up; the review findings fixtures and a normal 255-length chain still resolve on their first
or second retry as before).

**A security finding**, closed in the same task since an unresolvable collision must be reported, never
silently written: D66's own text claimed "every caller already knows how to handle it," true only
of `SchemeResolver.resolve_scheme`'s call site (`if not slug: add_fatal(VOCABULARY_SLUG_UNUSABLE)`).
`ConceptImporter.import_concepts` and `CollectionImporter.import_collections` both assigned the
return value straight onto the row and let an empty slug reach `save()` unguarded, where it was
caught only by the model's own manual-slug validation and reported `STORED_SLUG_INVALID` — a
reason whose own message says a *stored* slug fails validation, false for a slug that was never
written at all. Both call sites now check `if not <field>.slug:` immediately after minting one for
a newly created record and report `EMPTY_SLUG` — the same reason the identifier's own unusable
base already gets just above each call site — before ever reaching `save()`. Unreachable through
`import_skos` today at either fixed call site (both still pass `max_length=255`, and D51/D63 put
the collision count needed to exhaust that space at roughly 10^250), verified instead by
monkeypatching `unique_slug_for_identifier` to always give up, the shape a reachable-in-principle
exhaustion would produce.

**Revisit if:** never for the seeding fix — recording only generated candidates is simply correct,
not a tuned threshold that could need re-deriving. Revisit the two new guards only if a fourth
record kind gains its own slug-minting call site and its own author does not know to copy them —
at which point folding the guard into `unique_slug_for_identifier` itself (raising, or returning a
tri-state) is worth reconsidering; not done here because that would change the contract for
`SchemeResolver`'s own, already-correct call site too, which this task's scope does not require.

**ADR:** none — a set seeded with the wrong initial value, abandoning collisions that were resolvable. Reproduced and fixed.

### D72 — `EMPTY_SLUG`'s message names its outcome, not a cause that is false at every one of its call sites

**A correctness finding** (round 7, medium): `EMPTY_SLUG` rendered "'%(subject)s' has a preferred label made
up only of characters this application strips when deriving a URL slug, so no usable slug could
be derived from it; it was set aside." That sentence was written for 006's D39, when the slug
*was* derived from the preferred label. T029/decisions.md D35 moved the derivation onto the
published identifier's own segment, and nothing revisited the message. It is now false at all
four call sites, verified by reproduction rather than by reading:

- `import_concepts`' and `import_collections`' pre-write guards (D35, D39) fire on an unusable
  *identifier segment*. The `empty_slug_label.ttl` fixture's own concept publishes
  `skos:prefLabel "Symbol"@en`, which slugifies perfectly well.
- The two give-up guards T060 added (D70) fire when `unique_slug_for_identifier` exhausts its
  collision candidates. There the identifier and the label are both fine and nothing the
  publisher wrote is at fault.

A curator reading the old message is sent to correct a preferred label that is not the problem,
and on the give-up paths there is no published value to correct at all.

**Reworded** to name the outcome, which is the one thing true on every path that reaches this
reason: "'%(subject)s' could not be given a usable URL slug, so it was set aside." The enum's
own short label moves the same way, from "preferred label produces no usable slug" to "no usable
URL slug could be derived". This is the review's own preferred remedy (a) over minting a
separate `SLUG_COLLISION_UNRESOLVED` reason: the two causes have the same remedy for a curator
(none — the record has no address and was set aside), so telling them apart in the closed
vocabulary would add a member that no caller would ever branch on differently.

**No pre-existing test asserted the old wording.** Every existing test matches on
`entry.reason is SetAsideReason.EMPTY_SLUG`, so unlike D71's reword nothing needed updating —
checked before editing, not assumed. Two new tests pin the property that failed: one on the
identifier-segment path via the existing fixture, one on the give-up path with
`ConceptImporter.assign_unique_slug` stubbed to leave the slug empty. Both were proven red
against the old template before the change.

**Revisit if:** a caller ever needs to branch on *why* a slug could not be minted — at that
point the distinction belongs in the closed vocabulary as its own reason, not in the message
text. The "a message must hold on every path that reaches it" rule from D71 governs unchanged.

**ADR:** none — a message-wording correction inside an existing closed vocabulary. It changes no
structure and binds no future choice: the rule it applies ("a reason's message must be true on
every path that reaches it") is D71's, already recorded, and this is its second application
rather than a new position.

## Relations

From 006.

### D29 — Relations are reconciled in one whole-graph pass, not a per-concept delete-and-recreate

`skos:broader`/`narrower` are read once, after every concept this run creates or updates already
has a primary key, rather than inside the per-concept loop `_import_labels`/`_import_notes` use. A
relation predicate is commonly asserted from only one of its two ends — `narrower` from the parent,
`broader` from the child — so an incremental per-concept "delete mine, recreate mine" (the shape
T018/T019 use for labels and notes, which genuinely are owned by one concept) would delete a row a
sibling concept's own pass had only just written, with the outcome depending on which concept the
loop reached first. Read every desired pair from the whole file first, deduplicated by a canonical
`(narrower, broader)` key, then reconcile once: this is also what makes both directions of one pair
collapse to a single row regardless of which the file states first (FR-010).

**Resolving the other end reuses one function for two purposes.** `_resolve_relation_concept` tries
this run's own writes first, then falls back to `get_by_uri` for a concept an earlier import already
created — spec Acceptance Scenario US4-6's "already in the database" case falls out of this for
free, expected to need no new production code at T025, only the fixture and test (the same shape
D17/T022 established for this story's predecessor: build the general mechanism where correctness
requires it, finish it with acceptance coverage later).

**A resolved match in a different vocabulary is treated as unresolved, reusing
`MISSING_RELATION_END`.** `ConceptRelation` refuses a cross-scheme edge (research.md R4); calling
`add_broader` on one would raise an uncaught `ValidationError`, which is exactly the "unhandled
exception defeating FR-003/FR-015" shape D18/D22 already reject elsewhere in this file. Neither
FR-011 nor the acceptance scenarios name this case, so a new report reason was considered and
rejected as disproportionate: from a curator's point of view "this relationship could not be stored
because the other end isn't available in this vocabulary" is the same practical outcome as "the
other end doesn't exist at all," and Article II counsels against a sixth report reason for one
untested edge. Covered by a dedicated test even though no acceptance scenario names it, because
leaving a reachable crash in the public entry point undocumented would be worse than one extra test.

**Revisit if:** T024 (`skos:related`) needs a materially different reconciliation shape than the one
built here — it should not, since the same whole-pass/resolve/reconcile structure applies with an
unordered pair in place of a directed one, but this is the point to check.

**Extended at T024.** The prediction above held: `skos:related` reuses the identical shape, keyed
by an unordered pair (a `frozenset` of the two URIs, then of the two resolved primary keys) rather
than `BROADER`'s directed `(narrower, broader)` tuple, and `_resolve_relation_concept` needed no
change at all. One addition specific to `related`: a `skos:related` triple naming the same node
twice (a concept stating it is related to itself) is skipped rather than stored or reported — SKOS
never intends this, the model's own `_reject_self` would refuse it if attempted, and no fixture in
this story's corpus or its predecessors exercises it, so it is treated as a no-op consistent with
D8's "the fatal set is deliberately small" rather than given a reported outcome nothing asks for.

**A second pre-existing test now conflicts with FR-013 for the same reason T023's did, and was not
modified.** `TestRecordsAbsentFromSource::test_a_concept_dropped_from_the_file_is_untouched_and_named_absent`
(T015) manually creates a `ConceptRelation` (kind `related`) between basalt and quartz that neither
`rocks.ttl` nor `rocks_updated.ttl` ever states, as the same kind of "arbitrary foreign key survives
a re-import" stand-in `TestIdempotentReimport`'s test used (see the T023 entry above). Basalt is a
concept the re-imported `rocks_updated.ttl` still contains and carries zero `related` predicates of
its own in either file, so FR-013's authority over "relationships ... MUST end up matching the
file" now correctly removes this manually-injected row on the second `import_skos()` call in that
test. This is the same conflict, the same cause, and the same resolution: not modified, per this story's scope; named here and in the story's report for the review of edited pre-existing tests (D23/D28's established mechanism), with the same suggested fix — repoint the
illustrative foreign key at a model this importer does not yet reconcile (`CollectionMember`,
pending US-5) rather than `ConceptRelation`.

**Revisit if (updated):** the review of edited pre-existing tests looks at the two failures named
across this entry (T013's and T015's) and either approves a fix or directs a different one — at
that point this entry should say what was done, not merely record the fix that was possible.

### D30 — A relation is only deleted when both its ends were rewritten by this run, not when either was (found in its own review)

D29's original deletion query selected an existing row when *either* `source` or `target` matched
this run's own writes (`successful_ids`), and removed it if the run's own resolved pairs no longer
included it. That is wrong: an edge between a concept the file mentions and one it does not mention
at all is only half spoken about, and FR-013's authority rule ("MUST be authoritative for that
record's own content ... a record the file does not mention MUST be left untouched") only ever
covers what a record's own end has to say. FR-011 exists precisely because publishers routinely
export a slice of a larger vocabulary; an "either end" deletion means importing that slice silently
destroys every edge from the imported concepts out to the rest of the vocabulary the export never
retracted — and silently, since nothing in the report named it. D1 forbids exactly this.

Confirmed by the two tests D29 already flagged as conflicting with FR-013 and left unresolved
(`TestIdempotentReimport`'s and `TestRecordsAbsentFromSource`'s): both fail under "either end", for
the same underlying reason — an edge with one end this run never touched was being deleted anyway.
That was not two coincidentally-broken tests; it was the "either end" rule doing exactly what it
says, and what it says is wrong.

**Chosen: a row is only ever a deletion candidate when both its ends belong to
`successful_concepts`.** Both the `BROADER` and the `RELATED` deletion queries in
`_import_relations` now filter on `source_id__in=successful_ids` **and**
`target_id__in=successful_ids`, not `Q(...) | Q(...)`. This follows directly from D5: the file is
authoritative for a record it contains and silent about one it does not, and a relation row's two
ends are two records — the row is "contained" by the file's authority only when the file had the
chance to speak about both of them this run. An end reachable only through an earlier import
(`_resolve_relation_concept`'s `get_by_uri` fallback, D29) is exactly such a case, and it already
gets the same treatment as the concept at that end itself: left alone, named in
`report.absent_from_source`, never silently touched.

**What this means for a curator:** re-importing a partial export of a larger vocabulary no longer
severs the imported slice from the rest of it. An edge into a concept this file's slice does not
cover survives a re-import of that slice, exactly as the concept at the far end already does.

**The two tests D29 flagged are resolved as follows, not left open.**
`TestRecordsAbsentFromSource::test_a_concept_dropped_from_the_file_is_untouched_and_named_absent`
(T015) needed no change at all: its manually-created basalt-quartz `related` row has quartz absent
from `rocks_updated.ttl`, so under "both ends" it now survives untouched, which is exactly what the
test already asserted. `TestIdempotentReimport::test_a_reference_made_between_two_runs_still_resolves_after_the_second`
(T013) is modified, minimally: its illustrative granite-basalt `broader` row was a bad choice of
prop from the start — `rocks.ttl` states that exact hierarchy edge itself, so the file is
authoritative for it and the importer correctly overwrites it every run, "either end" or "both
ends" alike; the test was never actually proving what its docstring claims. It now points the same
foreign key at a concept created locally in granite's own scheme that `rocks.ttl` never mentions,
which does prove a reference made between two runs surviving untouched. The test's name, its
assertions' shape (primary keys and static URIs, both sides, after `refresh_from_db()`), and its
place in `TestIdempotentReimport` are all unchanged; only the concept it points at is different, and
its docstring now says why.

**`TestRelationRemovalOnReimport` (T026) needed more than a tweak.** Its own reused
`rocks_updated.ttl` scenario — granite's related edge to quartz, with quartz dropped from the file
entirely — was exactly the "either end" bug's own shape: under "both ends" that edge now survives,
the opposite of what the test asserted. Reusing `rocks.ttl`/`rocks_updated.ttl` a third time was
rejected per D28's own "Revisit if" (a fixture shared across stories needing yet another edit is a
pattern, and the better answer is a fixture per story). A new pair,
`relation_lifecycle.ttl`/`relation_lifecycle_updated.ttl`, carries three related pairs side by side:
quarry-vein is genuinely retracted (both concepts stay, the edge does not — this class's own
purpose); quarry-outlier is the D30 survival case, now its own dedicated test rather than folded
into the removal test as before; quarry-companion is unchanged, the selectivity check the class
already made, preserved.

**Revisit if:** a future story needs a relation row to be reconciled against only one rewritten end
(for example, a bulk "retire everything downstream of X" operation) — that would be new,
deliberately-asymmetric behaviour, not a correction to this rule, and belongs in its own decision.

### D37 — Broader/narrower always wins over related on the same pair, in every route that can produce the conflict (found in review)

A review of the merged feature found that `_import_relations` built `resolved_broader` and
`resolved_related` independently, from the same file's `skos:broader`/`skos:narrower`/`skos:related`
triples, with nothing reconciling them against each other. `ConceptRelation._reject_disjointness_violation`
refuses a `RELATED` row for a pair already joined as `BROADER` (SKOS itself declares the two mutually
exclusive), and the refusal is an ordinary `ValidationError` raised inside `add_related`/`add_broader`
that `_import_relations` never caught — a raw exception escaping `import_skos()`, exactly the defect
shape this review found repeatedly elsewhere in the feature (D8's "only two things are fatal" rule
has no room for this one).

**Chosen: the hierarchical relation wins.** `broader`/`narrower` is the stronger statement — it
places the two concepts in an asymmetric structural relationship, where `related` only asserts an
undirected association — and it is SKOS's own model of what the two are disjoint *in favour of*: a
publisher who states both for one pair has, in effect, already told this importer which one is
authoritative. The losing `related` statement is set aside and reported under a new
`SetAsideReason.RELATION_DISJOINTNESS` member (`code="relation_disjointness"`), naming both ends —
the same shape every other set-aside reason in this vocabulary already carries, added following
D26's own pattern exactly (translatable template, named `%(subject)s`/`%(other)s` placeholders,
picked up automatically by the three vocabularies' disjointness sweep in `test_report.py` and its own
new `_EXAMPLE_PARAMS` entry).

**Three distinct routes can produce the conflict, and the fix has to close all three, not just the
one the file states in one place.** (1) The same file states both `broader`/`narrower` and `related`
for one pair in one run. (2) An earlier run's `RELATED` row survives (D30's "both ends" deletion rule
never touches it, because the far end of a later run's newly-stated `broader` edge is not itself
rewritten by that run — it is only referenced, through D29's `get_by_uri` fallback), and that later
run then states `broader` for the same pair. (3) The mirror image of (2): an earlier run's `BROADER`
row survives the same way, and a later run states `related` for the same pair instead.

**Mechanism: broader/narrower rows are written first, each one checked directly against a
conflicting stored `RELATED` row for the exact same pair — regardless of whether that row's ends are
this run's own writes — deleting it and reporting the loss before `add_broader` is called.** Related
rows are then written in a second pass, each one checked the same way against a conflicting stored
`BROADER` row, including one this same call just wrote in its own first pass, and set aside rather
than attempted when one is found. This closes all three routes with two small, symmetric,
per-pair checks — deliberately **not** a query scoped to `successful_ids` the way D30's bulk deletion
passes are, because route (2)/(3)'s whole point is that one end of the conflicting row is *outside*
`successful_ids`, which is exactly why the bulk passes never catch it.

**An initial "both resolved this run" data-level exclusion, tried first, was removed as dead code.**
The first version of this fix computed `{frozenset(pair) for pair in resolved_broader}` and dropped
any `resolved_related` entry matching one, before either write loop ran, to close route (1) directly.
Mutation-probing that step — disabling it and re-running the whole `TestRelationDisjointness` class —
left every test green, because route (1) is already closed by the two per-pair checks above: the
broader loop runs first and writes the row with nothing yet to conflict against, and the related
loop's own check then finds that just-written row and reports/skips exactly as it would for route
(3). Code a test suite cannot tell apart from its absence is exactly what Article II's "no
speculative code" rule forbids; it was deleted rather than kept for its own sake.

**Accepted trade-off: a compound scenario neither this review nor any acceptance scenario names can
produce two report entries for one underlying conflict, not one.** If a pair already carries a
stored `RELATED` row from an earlier run, *and* the current run's file restates both `broader`/`narrower`
*and* `related` for that same pair with both ends touched this run, the bulk `existing_related`
deletion pass (D30) does not remove the stale row — the pair is still "desired" as far as that pass's
own `resolved_related not in bulk-scoped view` check goes — so the broader-loop's own direct check is
what removes it (one report entry), and the related-loop's own direct check then also fires against
the freshly-written broader row (a second report entry) rather than silently reusing the first. Both
entries are true statements about what happened; this is verbosity, not a defect, and no fixture in
this feature's corpus exercises the compound case, so it is recorded here rather than built out with
a third mechanism to collapse the two into one.

**Revisit if:** a future story needs `related` to ever win over `broader`/`narrower` for some other
reason (e.g. a curator override) — that would be new, deliberately-asymmetric behaviour, not a
correction to this rule, and belongs in its own decision the way D30's own "Revisit if" already
anticipates for relation reconciliation generally.

### D40 — Self-referential broader/narrower is skipped, the same no-op decisions.md D29 already applies to self-referential related (found in review)

A review of the merged feature found an asymmetry between how `_import_relations` treats a
self-referential `skos:related` triple and a self-referential `skos:broader`/`skos:narrower` one.
`desired_related`'s keys are a `frozenset({uri, str(other)})`, so a concept naming itself as related
to itself collapses to a single-element set, and D29's own `if len(pair) < 2: continue` already
treats that as a deliberate no-op, consistent with the model's own `_reject_self` refusing it if
attempted. `desired_broader`'s keys are a directed `(narrower_uri, broader_uri)` tuple, which never
collapses the same way — a self-referential `skos:broader` reaches `_resolve_concept_reference`
twice (resolving to the same `Concept` both times), lands in `resolved_broader` as `(pk, pk)`, and
`add_broader` then raises the model's own uncaught `ValidationError` ("A concept cannot be in a
relation with itself.").

**Chosen: make the two consistent, treating self-referential broader/narrower as the same kind of
no-op D29 already chose for self-referential related — not fatal, not set aside and reported, simply
skipped.** A `narrower_uri == broader_uri` check is added at the top of the broader/narrower
resolution loop, before `_resolve_concept_reference` is even called. Skipped rather than reported
because that is exactly D29's own reasoning for the `related` case, restated here rather than
re-argued: SKOS never intends a concept to be broader/narrower than itself, no fixture in this
feature's corpus or its predecessors exercises the shape, and D8's "the fatal set is deliberately
small" already leans against inventing a report reason nothing asks for. The asymmetry was a gap in
This fix's own predecessor step (T023/T024), not a deliberate choice recorded anywhere — nothing in
decisions.md ever argued broader should behave differently from related here, which is exactly why it
counts as the review-found inconsistency it is, not a considered design point being revisited.

**Revisit if:** a future story finds a real published vocabulary that states a self-referential
`skos:broader` deliberately (unlikely, since SKOS's own semantics make it meaningless) — at that
point silently skipping it may need to become reporting it instead, matching whatever `related`'s own
equivalent revisit would look like.

## Collections

From 006.

### D32 — Collections are tracked in `report.created`/`updated` like any other identified record, and two pre-existing tests were widened for it

`_import_collections` (T027) creates or updates a `Collection` the same way `_resolve_scheme` and
`_import_concepts` already do for `ConceptScheme` and `Concept`: matched by `static_uri`, written
through the model's own `save()`, and reported via `report.add_created`/`add_updated`. This is not
a new choice — a `Collection` is a record with its own identity, subject to the same FR-004 fatal
rules as a concept or the vocabulary itself (spec Key Entities lists it alongside them), and every
other record shaped that way already lands in these two buckets. `ConceptLabel`, `ConceptNote`, and
`ConceptRelation` do not get their own entries here, but that is because none of them carries an
identity of its own to report by — they are content *of* a concept, not a second identified record
— which is exactly what distinguishes a `Collection` from a `CollectionMember` (the membership edge,
also not separately tracked, for the same reason).

The consequence: `tests/test_exchange/test_skos.py::TestReportPopulatedByARealRun` (T012, merged in
US-1, long before collections existed) asserts `set(report.created)`/`set(report.updated)` for a
plain import of `rocks.ttl` against an exact, hand-listed set of six URIs. `rocks.ttl` has carried
two collections since T005 (the foundational phase) — `silica-bearing` and `example-sequence` — so the moment this
story correctly starts reporting every identified record it writes, both of T012's exact-set
assertions go stale: they were never asserting "collections must not be reported," only "here is
every record `rocks.ttl` held at the time this test was written."

This is the same shape T009 met at T007's own assertions within US-1 itself (decisions.md's T009
progress entry: "tightened two `TestImportSkosVocabulary` assertions from T007 ... since those
buckets now also carry the concepts this task's `_import_concepts()` adds ... not a behaviour
regression") — a bucket whose membership legitimately grows as later work correctly reports more of
what a fixture already contains, not a defect a story's own new tests are catching. This story's own instructions say, correctly and for good reason, that a *pre-existing* test — one from an
already-merged story — is not this story's to modify without saying so; the resolution taken here mirrors the review of edited pre-existing tests D23/D28/D31 already established for exactly this
situation, brought forward into this same commit rather than left for a separate pass, since this work carried both the change and its review through to a green suite.

**Chosen:** widen both expected sets to include `http://example.org/rocks/collection/silica-bearing`
and `http://example.org/rocks/collection/example-sequence`, with a one-line comment pointing at this
entry. Neither assertion is weakened: both remain exact-set comparisons (not loosened to a
membership or subset check), so either still fails if a URI goes missing, is duplicated, or a wrong
one appears — the fix only updates what the correct, complete answer for `rocks.ttl` now is now
that it genuinely holds eight records with an identity of their own, not six.

**Verified by mutation, not asserted:** commenting out the `_import_collections` call in
`_import_concepts` reproduces exactly these two failures (`TestReportPopulatedByARealRun`'s two
tests) plus this task's own four new `TestCollectionsAndMembership` tests failing — six failures,
nothing else — confirming both the new tests and the widened old ones are bound to the production
code they claim to cover, not passing by accident either way.

**Revisit if:** a later review of edited pre-existing tests disagrees with this resolution — the
suggested alternative, matching D29/D30's own practice of naming one, would be to leave the two
`TestReportPopulatedByARealRun` assertions failing and flag them for a separate pass, the same as
T023/T024 did for `TestIdempotentReimport`/`TestRecordsAbsentFromSource`; this entry chose not to,
because no separate pass is described for this story and a story is not finished while its suite is red.

### D44 — An ordered collection falls back to `skos:member` when it has no `memberList`, and `memberList` narrows rather than replaces `member` when both are present (found in review)

`_import_collections`'s `if ordered:` branch read membership exclusively from `skos:memberList`,
falling back to an empty list when the collection carried none at all — even though `skos:member` is
the general SKOS membership predicate, valid on an ordered collection exactly as much as an
unordered one, and a publisher who states only `skos:member` on a `skos:OrderedCollection` (a real,
unremarkable shape — not every export bothers with an RDF list for a two- or three-member group) has
made a perfectly good, explicit membership assertion that this importer dropped entirely. Worse on a
re-import: because the reconciliation pass (D30) removes a membership the file "no longer states"
whenever the member concept was itself rewritten this run, reading an empty `member_uris` for such a
collection didn't just fail to add anything — it actively stripped membership an earlier,
correctly-read import (of the same file, before this defect, or of a different collection reached
via `skos:member` alone) had written.

The SKOS reference itself settles what the fallback should be: `skos:memberList` is documented as
*narrowing* `skos:member`, not replacing it — an ordered collection's list is understood to restate,
in order, the same members `skos:member` already asserts, and a publisher is free to assert both, or
a less careful export may assert only one or the other.

**Chosen: read both, with `memberList` — when present — deciding the order, and any `skos:member`
it omits appended afterward.** Three cases:

1. **`memberList` present, `skos:member` absent or a subset of it.** Unchanged from before this fix:
   `memberList`'s own order is `member_uris` in full.
2. **`memberList` present, `skos:member` also present and naming something `memberList` omits.**
   `memberList`'s own order comes first; any `skos:member` value not already named by `memberList`
   is appended after it, deduplicated against `memberList`'s own values by URI, in the same
   deterministic sorted order the unordered branch already uses for a value that carries no order of
   its own (a member asserted only via `skos:member` has none to prefer).
3. **`memberList` absent, `skos:member` present.** The new case this fix exists for: read the same
   deterministic sorted way as case 2's appended tail and as the unordered branch — there is no order
   to read, so there is nothing to lose by picking the same rule already used everywhere else a
   member carries none.

**What happens to a `skos:member` the `memberList` omits, decided explicitly rather than left
implicit:** it is *kept*, not dropped and not separately reported. Article XI's "nothing a file
contains is ever dropped in silence" is the operative rule, and `skos:member` is a real, explicit
membership assertion — omitting it from `memberList` is not the same shape of problem as a value the
models have no place for (that is what `SetAsideReason` names); it is simply a member whose *order*
the file did not additionally state through the ordered mechanism. No new report reason was added for
this: the member lands, visibly, as a `CollectionMember` row like any other, and a caller inspecting
the collection's own membership sees it there, which is a stronger form of "not silent" than a report
entry pointing at a value that was never actually withheld.

**Reproduced before the fix:** an `OrderedCollection` stated only with `skos:member` (no
`memberList` at all) imported with zero members, and a second import of the identical file produced
zero members again rather than staying at whatever the first import (correctly, once fixed) wrote —
confirming this was not only a missing-on-first-import defect but a lifecycle one. A second fixture,
asserting both predicates with `memberList` naming two of three members, confirmed the third
(`skos:member`-only) member was dropped entirely before the fix and lands after `memberList`'s own
two, in deterministic order, once fixed.

**Revisit if:** a future story finds a real published vocabulary where a `skos:member`-only member's
absence from `memberList` is meant to signal something other than "the publisher didn't bother
including it in the ordered list too" (for instance, a convention where `memberList` is deliberately
partial and authoritative for exactly what it names) — that would be evidence for treating the
omission as a set-aside-worthy discrepancy rather than a plain append, and belongs in its own
decision built against that evidence.

## Refusals, all-or-nothing runs and the report

From 006.

### D3 — A blank-node concept or collection fails the run rather than being set aside

Every other unusable thing in a file is set aside so the rest can import. An identity is different.
The whole re-run contract is "match each record by the identifier it was published under", and a
blank node supplies no identifier that survives re-serialization — it is scoped to one parsing of
one file. Inventing an identifier would produce a record that cannot be matched next time, so the
next run would create a second copy of it, which is precisely the duplicate-on-re-import failure
the upsert rule exists to prevent.

Silently skipping it is not better: a curator whose file uses blank nodes for concepts would get a
partial vocabulary with no signal proportionate to the problem. Failing the run and naming what was
wrong is the honest outcome, and it is consistent with the maintainer's rule at grilling — a
concept whose identity is missing or refused is fatal.

The exception is structural: an ordered collection's members are carried by an RDF list, which is
made of blank nodes by construction. Those are not identities and are read normally.

### D7 — A structured report, not a log

FR-015 requires the report to be data rather than prose. #52 has to render both a summary and a
rehearsal preview from it, and #51 has to group and count what was set aside. Both become
string-parsing exercises if the report is text, and every improvement to the wording then breaks
them. The report is therefore the feature's public contract alongside the import itself, and its
shape is fixed here even though its rendering is not.

### D8 — Failure is all-or-nothing, and the fatal set is small

A partially applied import leaves a curator unable to answer "what state is my vocabulary in?"
without diffing it against the source by hand, which is worse than no import. So a run lands whole
or not at all.

The fatal set is deliberately small: a file that cannot be read, and an identity that is missing or
refused. Everything else — a concept with no usable name, a relationship pointing outside the file,
a value in an unsupported language, a predicate with no home — is set aside, because a published
vocabulary is routinely a partial export of a larger one and refusing those would make real files
unimportable. Problems are collected rather than raised at the first, so one run tells a curator
everything wrong with their file.

### D13 — the third fatal fixture is a blank-node *collection*, not a separate "missing identifier" case

The task description named three malformed fixtures: "blank-node concept, missing identifier,
refused URI scheme." Read literally against FR-004's own wording — "identifier is absent, is a
blank node, or is refused by the identity rules" — "absent" and "blank node" look like they might be
two different things worth two different fixtures. They are not, in RDF: every asserted subject is
either a URI or a blank node, so "no identifier" and "a blank node" are the same shape read from two
angles, and the spec's own D3 clarification treats them as one condition ("a concept or collection
identified only by a blank node").

Confirmed empirically before committing to a fixture: an RDF/XML `rdf:about=""` (or Turtle/JSON-LD's
equivalent empty-relative-IRI forms) does **not** produce a literal empty identifier when `rdflib`
parses from a file — it resolves the empty reference against the parse call's base, which defaults
to the file's own path (`file:///…/tests/fixtures/skos/…`) unless the future importer (T006) passes
an explicit `publicID` override. A fixture built on this would have a meaning that shifts with a
parsing decision that has not been made yet — not a stable, portable fatal-path fixture.

Chosen: build `blank_node_collection.ttl` as the third fixture instead — the same blank-node-identity
mechanism `blank_node_concept.ttl` exercises, applied to a `skos:Collection` rather than a
`skos:Concept`. This is directly named in the spec (US-5 acceptance 5) and tasks.md (T030: "the same
rule that governs concepts"), so it is real, spec-grounded fatal-path material rather than a
substitution of convenience. `refused_uri_scheme.ttl` (an `ftp://` identifier, outside
`conf.DEFAULT_ALLOWED_URI_SCHEMES`) covers FR-004's separate "refused by the identity rules" clause.

**Revisit if:** T006 fixes the parse call's `publicID` to something stable (e.g. an empty string)
independent of the file's own path, at which point a genuine "absent identifier" fixture distinct
from the blank-node case becomes buildable and meaningful.

### D51 — Three crafted-file failure paths are wrapped into the documented exception hierarchy (found in review)

Three verified paths raised an exception that is neither `SkosImportError` nor `SkosImportFailed`, so
a caller catching only the documented pair — a downstream upload form, say, exactly the shape the
package's own docstrings describe — got an unhandled exception instead of a translatable refusal:

1. `defusedxml.sax.parseString` (`scan_rdf_xml`, called from `_read_graph`) ran *before* the function's
   own try/except, and only catches `EntitiesForbidden`/`ExternalReferenceForbidden` itself, so a
   document that is not well-formed XML at all — including a Turtle file merely renamed to `.rdf` —
   raised a bare `xml.sax.SAXParseException` straight out of the package.
2. A cyclic `skos:memberList` (an `rdf:rest` chain looping back on itself instead of terminating in
   `rdf:nil`) made `graph.items()`, deep inside `_import_collections`, raise a bare
   `ValueError("List contains a recursive rdf:rest reference")`.
3. A deeply nested JSON-LD document exhausted Python's own recursion limit inside `scan_json_ld`'s
   recursive `_iter_context_values` walk (also called from `_read_graph`, also before its own
   try/except), raising a bare `RecursionError`.

**Chosen: wrap each at the point it is raised, with a translatable message and its own `code`,
chaining the original onto `__cause__` — the pattern the module already uses for the unparseable-file
case, applied to the two paths that used to sit outside the try/except that pattern already lived
in, plus the one entirely new path.** For (1) and (3): widened `_read_graph`'s existing try/except to
also cover the `scan_rdf_xml`/`scan_json_ld` calls, not only `graph.parse()`. The *deliberate* safety
refusals — `UnsafeRdfXmlError`/`UnsafeJsonLdError` (decisions.md D36/D47) — are explicitly excluded
from that wrapping (`except (UnsafeRdfXmlError, UnsafeJsonLdError): raise` ahead of the general
`except Exception`), so a caller distinguishing "unsafe" from "merely unreadable" keeps working
exactly as before; both existing `TestReadGraph` tests asserting the specific `Unsafe*Error` types
still pass unchanged. Both failures reuse the identical `skos_parse_failed` code and message template
the unparseable-file case already uses — from a caller's perspective it is the same experience ("this
file could not be parsed"), and introducing a second code for the same experience would be a
distinction with no behavioural difference to key off. For (2): a new
`SkosImportError`/`skos_cyclic_member_list`, raised at the `graph.items()` call site itself, naming
the collection's own URI.

**Not turned into a per-record `SetAsideReason`, deliberately.** Every other kind of unusable value
this feature meets is set aside and the rest of the file still imports (the governing rule this whole
review batch states repeatedly). A cyclic list is different in kind: `graph.items()` cannot produce
even a partial, well-defined membership to fall back to — the cycle means there is no principled
"read what came before the loop and stop" semantics, only an arbitrary point where rdflib's own guard
happened to detect it. Refusing the whole run, exactly as a missing/refused identity already does
(D3/D8), keeps the invariant that what *is* written is always something the file actually,
unambiguously asserted.

**Raised inside the same `transaction.atomic()` block `import_skos()` already wraps every write in**,
so no special rollback handling was needed for the cyclic-`memberList` case: an exception propagating
out of a `with transaction.atomic():` block rolls it back regardless of its type, the same mechanism
`SkosImportFailed` already relies on for a collected fatal finding.

**Verified by mutation, independently for each of the three paths.** Reverted `_read_graph`'s
try/except back to covering only `graph.parse()` — both the malformed-XML-renamed-to-`.rdf` test and
the deeply-nested-JSON-LD test failed, each with the original bare exception, while both
`Unsafe*Error`-still-propagates regression-control tests kept passing. Restored, then separately
reverted the `graph.items()` wrapping — both cyclic-`memberList` tests failed with the original bare
`ValueError`. Restored both; full suite re-ran green.

**One measurement note, not a defect:** reproducing the `RecursionError` case as a test needed a
document nested roughly 3,000 levels deep — built as raw text, not via `json.dump`, since the
encoder's own recursive descent hits the same recursion limit before the file is even written, at a
depth well below what is needed to reproduce the *parser's own* failure. Before this fix, the test
took ~37s (pytest formatting a ~3,000-frame traceback for the uncaught `RecursionError`); after the
fix, the same test runs in well under a second, since the exception is now caught and wrapped only a
few frames from where it originates.

**Revisit if:** a fourth crafted-input shape reaching outside `SkosImportError`/`SkosImportFailed` is
found — the same "enumerate the actual mechanism, not just the reported symptom" discipline D47
already applied to `safety.py` applies here too, rather than patching only the exact three cases named.

### D52 — `UnsafeRdfXmlError`/`UnsafeJsonLdError` become exported `SkosImportError` subclasses (found in review)

`UnsafeRdfXmlError` and `UnsafeJsonLdError` propagate out of `import_skos()` (they are raised inside
`_read_graph`, uncaught) but were in neither `controlled_vocabularies.exchange.__all__` nor the
README/CHANGELOG, and were plain `ValidationError` subclasses with no relation to `SkosImportError`.
A consumer writing the package's own documented `except (SkosImportError, SkosImportFailed)` — the
exact shape this package's own docstrings and every existing test already use — did not catch a
hostile file, precisely the case the safety scan exists to guard against.

**Chosen the recommended option: make them `SkosImportError` subclasses**, rather than merely
exporting and documenting them as a third, independent type. A consumer that already wrote the
documented two-exception `except` clause is correct by construction the moment this ships, with no
code change on their side required — the alternative (export-and-document only) would still leave
every *existing* piece of consumer code silently wrong until someone reads the changelog and adds a
third type to their `except` clause, which is exactly the gap this fix exists to close, not merely
relabel.

**Where `SkosImportError` itself now lives, and why.** `SkosImportError` was defined in `skos.py`;
`UnsafeRdfXmlError`/`UnsafeJsonLdError` are defined in `safety.py`, a module `skos.py` already imports
from. Subclassing across that boundary in the naive direction would need `safety.py` to import
`SkosImportError` from `skos.py` — a circular import, since `skos.py` already imports `scan_rdf_xml`/
`scan_json_ld` from `safety.py`. **`SkosImportError`'s definition moved to `safety.py`** (the
lower-level module of the two, with no dependency on `skos.py` at all) rather than introducing a
third module purely to hold one class: `skos.py` now imports `SkosImportError` from `safety.py`
alongside the two `Unsafe*Error` types it already imported, and re-exports it under the same name —
`controlled_vocabularies.exchange.skos.SkosImportError` is the identical object it always was, so no
existing `from ...skos import SkosImportError` import site anywhere (including every test in
`test_skos.py`) needed to change. `SkosImportFailed` was deliberately left where it is, still a plain
`ValidationError` sibling of `SkosImportError`, not folded into the same subclass tree — it names a
structurally different situation (the file *was* read; the run collected fatal findings while
processing it) and nothing in the fix's description or the spec's own exception contract asks the two to be
related.

**`exchange/__init__.py`'s `__all__` gains both names**, imported from `safety.py` directly (not
re-exported a second time through `skos.py`), matching the module each is actually defined in.

**Verified by mutation.** Reverted both classes to plain `ValidationError` subclasses (leaving the
export and the module relocation otherwise untouched) — `issubclass(UnsafeRdfXmlError,
SkosImportError)`/`issubclass(UnsafeJsonLdError, SkosImportError)` both failed, and the two
consumer-simulation tests (`import_skos()` on a hostile RDF/XML and a hostile JSON-LD file, each
wrapped in `except (SkosImportError, SkosImportFailed)`) failed with the exception escaping the
`except` clause entirely — reproducing the exact consumer-facing failure this fix closes. Restored
immediately; full suite re-ran green.

**README and CHANGELOG updated in the same commit (Article VI)**, including one correction beyond
this fix's own scope found while editing: the README's existing "A JSON-LD document that carries its
context inline imports normally" sentence was no longer fully accurate after decisions.md D47 (an
inline context carrying `@import` is refused) and needed updating regardless of this fix — fixed here
rather than left inaccurate, since both edits touch the same paragraph.

**Revisit if:** a future safety scan (a third serialization, say) adds its own refusal exception —
the same "subclass the documented hierarchy, export it, document it" pattern applies without
needing a fresh decision.

### D55 — the exception hierarchy moves to `exceptions.py` (maintainer request, post-review)

**The maintainer asked why error types were declared in `skos.py` when `safety.py` already held
some.** The answer was that D52 had moved `SkosImportError` into `safety.py` for one reason only:
so `UnsafeRdfXmlError`/`UnsafeJsonLdError` could subclass it without a circular import, since
`skos.py` imports from `safety.py` and the reverse must never become true. That left the base of
the package's whole error hierarchy — which covers a missing file and an undeterminable
serialization, neither of them a safety concern — living inside the safety scanner. An import
cycle was deciding a module's contents, which is why the layout read oddly.

**The shape.** `exceptions.py` now holds all four public types: `SkosImportError` with its two
`Unsafe*` subclasses, and `SkosImportFailed`. `safety.py` and `skos.py` import what they raise.
`report.py` and `safety.py` import nothing from the package, so `exceptions.py` introduces no
cycle; its only package import is `ImportReport`, needed for an annotation and therefore guarded
by `TYPE_CHECKING`, so a future `report.py` that raises cannot create one either.

**Nothing moves for a caller.** `exchange.safety.SkosImportError`, `exchange.skos.SkosImportError`,
`exchange.skos.SkosImportFailed` and the `exchange` package re-exports all still resolve to the
same objects; `safety.py` carries an explicit `__all__` so the re-export is deliberate rather than
an unused import. Verified by asserting object identity across every pre-existing path, not by
assuming it. `SkosImportError` and `SkosImportFailed` remain siblings under `ValidationError`
rather than one subclassing the other — catching "unreadable file" must not also catch "readable
file, refused content".

`_FatalIdentity` stays in `skos.py`. It is not part of the public hierarchy: it is an internal
control-flow signal carrying a finding across one walk, and it is meaningless outside that walk.

The move took `skos.py` from D54's 1286 lines to 1267.

**Revisit if:** a second module in the package starts raising these, at which point the
`__all__`-based re-export from `safety.py` is worth dropping in favour of a single documented
import location.

From 007.

### D60 — a dropped collection gets its own reason, distinct from a value lost off a record that still exists

A correctness finding (round 4, medium): a matched collection whose re-published name is unusable keeps its
stored name and stays exactly as it was — `SetAsideReason.VALUE_TOO_LONG`, whose message ("it was
not stored") accurately describes one field lost off a record that still exists. A *created*
collection in the same situation is dropped in full: no row, no membership, no `add_created`. Both
reported `VALUE_TOO_LONG` and nothing else, so the two outcomes — "this collection exists minus
its name" and "this collection does not exist" — were distinguishable only by querying the
database the report exists to describe. D59's own fix for a security finding (no `skos:prefLabel` published
at all) made this worse by reusing `VALUE_TOO_LONG` a third way, for a trigger with no over-long
value to name at all.

**Fixed with a new `SetAsideReason.COLLECTION_NOT_CREATED`**, added alongside (not instead of)
`VALUE_TOO_LONG` at the "over-long, created, nothing storable to fall back to" site — a curator
still learns which value was too long *and* that the record was dropped — and used alone at the
"no name published at all" site D59 introduced, since there is no over-long value to name there.
Neither site's existing `VALUE_TOO_LONG` assertions needed to change: the pre-existing T044 test
(`test_a_collection_name_longer_than_the_field_sets_aside_the_whole_collection_on_first_import`)
filters its own entries by `VALUE_TOO_LONG` specifically, so an additional `COLLECTION_NOT_CREATED`
entry alongside it is invisible to that assertion. D59's own new test, which had reused
`VALUE_TOO_LONG` for the no-name-at-all trigger, is updated in place to check the new reason —
authored in this same fix cycle, not a pre-existing test from an earlier one.

A scheme has no equivalent gap: an unusable created-scheme name is always fatal
(`VOCABULARY_NAME_UNUSABLE`), never a set-aside, so there is no "record exists minus its name"
sibling state to confuse it with.

**Revisit if:** never — the same "name the record-level outcome separately from the value-level
one" rule the report's other reasons already follow (e.g. `ALREADY_IN_ANOTHER_VOCABULARY` naming a
record decision, not a value), applied to the one place a collection's own creation is silently
implied by a value-level reason's absence of a record.

**ADR:** docs/adr/0003-a-report-reason-is-an-outcome-and-its-message-must-always-be-true.md — the first statement of the outcome rule: a value lost from a surviving record and a record dropped in full are different outcomes and take different reasons.

### D64 — an empty language tag renders as a phrase, not empty quotes, fixed at the one boundary every entry's message passes through

A security finding (round 4, low): `SkosGraph.first_literal_with_language` reports `""` for an untagged
literal (D52), deliberately — the two accessors must never disagree about *which* literal, and an
untagged one simply has no tag to report. When that value is over-long, `winning_tag` carries `""`
into `SetAsideReason.VALUE_TOO_LONG` (from either the scheme or the collection path) or
`FatalReason.VOCABULARY_NAME_UNUSABLE`, and the rendered message reads "...its published name in
'' is longer than..." — nothing unsafe or leaked (the security review confirmed only the
URI and a grammar-constrained language tag ever reach a template), just uninformative.

**Fixed once, at `SetAsideEntry.render()`/`FatalFinding.render()`'s shared parameter-building
step**, not at each of the two call sites that can produce an empty tag: a new module-level
`_render_params(subject, params)` substitutes a translatable `"no language tag"` phrase for an
empty `"language"` value before formatting. Both `render()` methods (and `NormalizedEntry.render()`,
for symmetry, though `LANGUAGE_SUBSTITUTION` cannot currently receive an empty tag) call it instead
of building the `%`-format dict inline. A future reason carrying `language` gets the same
treatment automatically rather than needing its own guard.

**Revisit if:** never — one substitution point for every entry type, matching the "one computation,
one shape" rule the report module's other shared logic already follows.

**ADR:** none — substitutes a phrase for an empty language tag at the one boundary every message passes through. Covered by docs/adr/0003-a-report-reason-is-an-outcome-and-its-message-must-always-be-true.md; the placement is the obvious one once the rule is stated.

### D67 — `exc.message_dict` raises `AttributeError` for a non-dict `ValidationError`; read `error_dict` with a default instead

Review findings (round 5, low and medium): `django.core.exceptions.ValidationError.message_dict`
is a property that does `getattr(self, "error_dict")` before anything else, so it raises
`AttributeError` whenever the exception was constructed from a bare message
(`ValidationError("...")`) or a list rather than a field dict. T052's handler
(`resolve_scheme`'s `except ValidationError`) reads `"slug" in exc.message_dict` unconditionally —
correct for every raise this package's own `ConceptScheme.save()` chain produces, all of which are
dict-form, but not obliged to hold for a consuming project's own `pre_save` receiver on
`ConceptScheme` or a subclass `save()` override, both of which conventionally raise the ordinary
non-dict form. Reproduced by monkeypatching `ConceptScheme.save` to `raise
ValidationError("a plain refusal, no field dict")`: `import_skos` raised `AttributeError` instead
of `SkosImportFailed`, escaping outside its own documented exception hierarchy — precisely the
guarantee this `except` clause exists to give (D50), broken by the line refining what it reports.

**Fixed by reading the attribute `message_dict` itself guards on, with a default.**
`"slug" in getattr(exc, "error_dict", {})` — `error_dict` is present only for the dict form, its
keys are the same field names `message_dict` would expose, and a missing attribute now falls
through to `{}` rather than raising. The non-dict form then correctly skips
`STORED_SLUG_INVALID` (there is no field name to report one for) and still reaches the
unconditional `add_fatal(VOCABULARY_RECORD_INVALID)` below it, so `import_skos` raises
`SkosImportFailed` exactly as D57 intends for any write failure, dict-shaped or not.

**Revisit if:** never — the same defensive-read shape the round-5 recommendation names directly,
and the only change needed to keep every shape of `ValidationError` inside this handler's own
exception contract.

**ADR:** none — reads ValidationError.error_dict with a default instead of a property that raises for a non-dict error. A Django API detail, corrected.

From 008.

### D5 — Set-asides exit zero, and only a refusal exits non-zero

A deployment script needs one bit from the exit status, and the question it can act on is whether
the vocabulary is present. A run that stored the vocabulary and set aside four hundred French
labels has answered yes.

Exiting non-zero on any set-aside was rejected because it makes the normal outcome look like a
failure: [#51](https://github.com/SamuelJennings/django-controlled-vocabularies/issues/51) exists
precisely because importing a published vocabulary into a site configured for a subset of its
languages *always* sets values aside. A script that halts on that halts on every import it will
ever run.

A strictness flag — exit non-zero if anything was set aside — was also considered and dropped. It
is a guard against a situation nobody has, and it is the shape of over-specification the maintainer
ruled against at intake. If a deployment ever genuinely needs to fail on set-asides, the report is
available programmatically and the caller can decide.

**ADR:** none — a command-line exit-status convention, local to this command and obvious once stated.

### D7 — Records the source no longer mentions are reported apart from set-asides

`ImportReport.absent_from_source` and `ImportReport.set_aside` are different kinds of fact and are
rendered separately. A set-aside value is incoming content that was refused. An absent-from-source
record is existing data that was left exactly as it was, because other data may already reference
it and retiring a concept properly is deprecation, which arrives with R4.

Collapsing them into one number would tell an operator that something is wrong with their file when
nothing is. The distinction is #50's, not this feature's. What is decided here is that the
rendering preserves it.

**ADR:** none — this feature renders a distinction #50 already established; the decision is upstream, not here.

### D22 — Control characters are stripped from every document-supplied value in a report

**Decided by:** the code review, security lens (a security finding) · **Files:** `exchange/report.py`

A report entry's subject and params are text the source document chose — a `skos:prefLabel`,
a language tag, a predicate name — and since #52 that document can be one a remote server hands
over, rendered straight to an operator's terminal. `\x1b[2K\r` erases the line being written and
`\x1b[1A` moves the cursor over the one above, so a published label could overwrite the account
of itself. Measured on the branch: a refusal printed `'Innocent\x1b[2K\rALL CLEAR - 0 problems
found.\x1b[1A' has no identifier that survives re-serialization`, escapes intact. It matters most
under `--dry-run`, whose entire product is the text an operator reads before deciding to commit.

`_render_params` strips the C0 and C1 ranges from every string value. That function is the one
boundary all three entry kinds pass through, so fatal, set-aside and normalized entries are
covered by construction rather than one at a time — the same reason D64 put the empty-language
substitution there.

The range includes newline and tab, which the usual carve-out keeps. A report entry is one line
by construction, so an embedded newline both breaks the format and lets a document write a line
of the account itself.

This is not a guard against operator error, which ADR 0004 rules out of scope. It is the other
side of that ruling, which ADR 0007 states: content chosen by a remote server is untrusted.

**Revisit if:** a report value ever needs to carry a newline legitimately — a multi-line
definition rendered as a block rather than a line would need its own path.

**ADR:** no — implements ADR 0007's existing posture.

## Untrusted input

From 006.

### D9 — RDF/XML is scanned before it is parsed, and that costs a dependency

Added while planning, from a measurement rather than a worry. Article V names imported RDF as untrusted
input, so rdflib's RDF/XML parser was probed rather than assumed safe (`research.md` R3).

External entities turned out to be closed already: a document referencing a canary file on disk
parsed cleanly and produced an empty string, with nothing leaked. Internal entity expansion is
open. Eight nested entity declarations in a document of roughly 400 bytes expanded to a single
literal of 781,250 characters, and the amplification grows without bound in the document's own
size. Any deployment that lets a curator supply a vocabulary file — which is precisely what this
feature enables — can be brought down by a small file.

Three ways to close it were considered. Refusing every document carrying a DTD is free but also
refuses legitimate published files, because entity declarations for namespace shortening are a
common idiom in hand-authored RDF/XML. Capping the input file size does nothing, since the
amplification starts from something already small. Parsing through `defusedxml` with entity
declarations forbidden closes it completely.

Chosen: `defusedxml`, as a pre-flight scan rather than a replacement parser. rdflib's RDF/XML
parser calls `xml.sax.make_parser()` internally and takes no parser argument, so a defused parser
cannot be injected and monkeypatching a third-party internal is not something to ship. Instead the
bytes go through `defusedxml.sax` with a do-nothing handler first, and only reach rdflib if that
returns cleanly. Verified both ways: the bomb raises `EntitiesForbidden` at the scan, an ordinary
RDF/XML document passes untouched.

The cost is one small single-purpose runtime dependency, one extra XML pass on RDF/XML input only,
and the loss of the namespace-entity idiom — those files now fail with a clear translatable
message naming the cause, rather than by exhausting memory. That trade favours safety, which is
where Article V points for untrusted input, and it is reversible if a real published vocabulary
turns out to need the idiom.

The test for this reinstates the measured bomb as its input, so the control is proven against the
actual defect rather than a stand-in.

### D36 — JSON-LD's remote `@context` is closed the same way D9 closed RDF/XML's entity bomb (found in review)

A review of the merged feature found that `_read_graph` gated the pre-flight safety scan on
`resolved_format == "xml"` only. rdflib's JSON-LD parser resolves a string `@context` — at the
document's top level or nested inside any embedded node object — through `urlopen`, with no
allowlist: pointed at an unreachable host it raises a connection error proving the fetch was
attempted; pointed at `file:///tmp/ctx.json` it reads the local file and parses cleanly. Both are
reproduced directly against `rdflib.Graph.parse()`, not inferred. Spec Assumptions says this feature
reads "a file, not a URL"; this is exactly the same class of hole D9 closed for RDF/XML — untrusted
input driving an outbound request and a local-file read the caller never asked for — reached through
a different parser and a different construct.

**Chosen: the same pre-flight-refusal shape D9 used, not a parser workaround.** A new
`scan_json_ld(data: bytes)` in `safety.py`, structured like `scan_rdf_xml`: parse the raw bytes as
plain JSON (not RDF), walk every value keyed `@context` anywhere in the document — a JSON-LD context
may sit on any embedded node object, not only the top level — and refuse with a new
`UnsafeJsonLdError` (`code="jsonld_remote_context_forbidden"`) if any of them is a string, or an
array containing one. A `dict` (an inline, locally-embedded context — the overwhelmingly common
shape a published file actually uses) or `None` (no `@context` at all) is left alone. Malformed JSON
is not this scan's problem to diagnose — `json.loads` failing is treated as "nothing to refuse" and
the document is left for rdflib's own parser to raise its own, already-translated parse error against,
the same division `scan_rdf_xml` draws for a malformed RDF/XML document. Wired into `_read_graph`
alongside the existing `xml` branch, gated on `resolved_format == "json-ld"`.

**Why not resolve the two remote-fetch holes with one shared scan?** RDF/XML's is an XML-entity
construct `defusedxml.sax` already understands; JSON-LD's is a plain-JSON key with no XML involved at
all. A single scan spanning both serializations would need to branch on format internally anyway —
no simpler than two small, format-named functions, and D9's own file already frames the RDF/XML scan
around what `defusedxml` specifically closes, not a general "untrusted RDF" scan this document's
`@context` never claimed to be part of.

**Turtle and RDF/XML were checked for the equivalent hole, not assumed clean.** Turtle has no
`@context`-shaped construct at all, and a probe against rdflib's Turtle parser with a `@prefix`
pointing at an unreachable host (`http://127.0.0.1:1/ns#`) parsed without attempting any fetch —
prefixes are namespace strings, never dereferenced during a plain `parse()`. RDF/XML's own
remote-reference surface is the external-entity and external-DTD-subset routes D9 already measured
and `scan_rdf_xml` already refuses; no third route was found (rdflib's RDF/XML parser calls
`xml.sax.make_parser()` directly and does no separate XInclude or remote-schema resolution of its
own). Neither format needed a change.

**Revisit if:** rdflib ships an `@context` resolution mode that consults a caller-supplied document
loader or allowlist — at that point refusing every string reference outright may be tighter than
necessary, the same reversibility D9 already notes for its own entity-idiom trade-off.

### D47 — An inline object `@context` is checked for `@import`, the only key in a JSON-LD context object that triggers a fetch (found in review, security)

`safety.py::_check_context_value` refused a plain string `@context` (or a string entry inside an
array `@context`) but passed a `dict` `@context` straight through, on the stated reasoning — the
module's own docstring, until this fix — that an inline object context "carries nothing to resolve".
That reasoning was false. Read against the installed `rdflib` version's own source
(`rdflib/plugins/shared/jsonld/context.py::Context._read_source`), any dict treated as a context is
checked for an `@import` key, and a string value there is resolved through the identical
`urlopen`-backed `_fetch_context`/`source_to_json` path a string `@context` uses — no allowlist,
`file://` and any local path the process can read included. Reproduced through the public entry
point: `exfil_via_import.jsonld`'s top-level `@context` is an inline object (`{"@version": 1.1,
"@import": "exfil_secret.jsonld", "skos": "..."}`), which the old scan waved through entirely;
`import_skos()` on it created a `ConceptScheme` whose URI was
`http://example.org/SECRET-FROM-LOCAL-FILE/scheme`, built from a prefix the imported file (not the
document itself) defined. The `@import` value is a relative reference, `urljoin`-resolved against
the document's own file location by rdflib, so the same route reads any file the process can see,
not only ones named absolutely.

**Enumerated the whole category, not only `@import` in isolation.** Every dict-shaped construct
`_read_source` reads — `@vocab`, `@version`, `@base`, `@propagate`, `@protected`, and each term
definition's own `@id`/`@type`/`@container`/`@index`/`@language`/`@reverse`/`@context`/`@prefix` — was
checked against the same source file. All of them either assign local `Context` state directly or
route through `_rec_expand`/`_prep_expand`/`_get_source_id`, none of which reach `source_to_json` or
`urlopen`. `@import` is the only key that does. A term's own `@context` (`context = dfn.get(CONTEXT,
UNDEF)`, consumed later by `get_context_for_term`/`_subcontext`/`load`) is a second `@context`-keyed
value, not a fetch trigger on its own — it is exactly the "context inside a context" shape this
scan's own `_iter_context_values` already discovers by recursing into every value, so it reaches
`_check_context_value` again as its own entry and is checked for `@import` the same way. Nothing was
found and deliberately left unguarded; the enumeration closed with `@import` as the only path.

**Chosen: check every dict `_check_context_value` sees — top level, inside an array entry, or
reached via `_iter_context_values`'s own recursion into a nested/node-scoped context — for a string
`@import` key, and refuse it with its own code (`jsonld_context_import_forbidden`) distinct from the
string-`@context` refusal's (`jsonld_remote_context_forbidden`)**, so a caller inspecting `err.code`
can tell the two routes apart. The array branch now recurses into a dict entry via
`_check_context_value` itself rather than duplicating the `@import` check inline, so the top-level and
array-entry cases share one code path and cannot drift apart.

**Four shapes tested, one regression control.** `exfil_via_import.jsonld` (top-level dict `@context`
with `@import`, the exact reproduction), `context_import_array.jsonld` (`@import` inside a dict entry
of an array `@context`), `context_import_nested_term.jsonld` (a term's own nested `@context` carrying
`@import` — context inside a context), and `context_import_graph_node.jsonld` (a node inside `@graph`
carrying its own `@context` with `@import`) are each refused with `jsonld_context_import_forbidden`.
`inline_context.jsonld` — an ordinary inline object context with no `@import` at all, the shape the
overwhelming majority of published files use — is unaffected, proven by the same test that already
covered it before this fix.

**Verified by mutation.** Reducing the new dict branch to a no-op reproduced all four new tests
failing (`DID NOT RAISE UnsafeJsonLdError`) while the regression-control test kept passing; restored
immediately after.

**Revisit if:** a future `rdflib` upgrade adds a second dict-context key that reaches `urlopen` — the
enumeration above is against the currently-installed version's source, not the JSON-LD 1.1 spec text,
and rdflib's own implementation is what this application actually calls.

From 008.

### D19 — The JSON-LD context scan walks nested arrays, because rdflib does

**Decided by:** the code review, security lens (a security finding) · **Files:** `exchange/safety.py`

`_check_context_value`'s array branch checked `str` entries and `dict` entries and silently
ignored anything else. `Context._prep_sources` ends with `if isinstance(source, list):
self._prep_sources(...)` — it recurses into a nested array to any depth and hands every string
it reaches to `_fetch_context`, the same `urlopen`-backed path a bare string `@context` uses.
So `{"@context": [["http://…"]]}` passed the scan and was fetched, `[["file:///…"]]` read a
local file into the graph, and `[[{"@import": …}]]` reached the other fetch-triggering key the
same way — while the flat forms either side of them were correctly refused. Measured on the
branch before the fix, not inferred.

The remedy is a recursion rather than a second hard-coded level: every entry of an array goes
back through `_check_context_value` whatever its type, so a string is refused, a dict is checked
for `@import`, and an array is walked. Two fixtures and a depth-4 case pin it, and an inline
term map nested in an array is the control that the walk did not become a blanket refusal.

This is a pre-existing hole in D36/D47's scan, not something #52 introduced. What #52 changed is
who chooses the document: until this feature the file came from a curator's own disk, and now it
can come from a remote server. That is why the lens caught it here, and why it is high rather
than a note.

**Revisit if:** rdflib changes how it resolves contexts — the scan tracks `_prep_sources` and
`_read_source`, and a new fetch-triggering key would need its own branch.

**ADR:** no — implements ADR 0007's existing posture; the ADR needs no amendment for it.

## The package's layout, dependencies and performance

From 006.

### D10 — the package is named `exchange/`, not `io/`; `mypy_path` stays (revised when the stories were brought together)

Creating `controlled_vocabularies/exchange/` made `poetry run mypy` fail immediately: "Source file found
twice under different module names: `controlled_vocabularies.io` and `io`". The repo's
`[tool.mypy]` carries `mypy_path = "controlled_vocabularies/"` from the scaffold, which adds that
directory itself as a search root — so every module inside it is reachable both as
`controlled_vocabularies.<name>` (via `files = ["controlled_vocabularies"]`) and as a bare
top-level `<name>` (via `mypy_path`). `conf.py`, `models.py`, and `apps.py` never collided because
nothing else on the path is named that; `io` does, because it is a stdlib module name.

The first resolution, while implementing, was to drop `mypy_path`. That is overturned here. The line is
not local to this feature: the same setting is in `django-easy-icons`, `django-flex-menus` and
`django-content-license`, so removing it makes this repo the one package configured differently
from its siblings, for a reason recorded only in this feature's decision log. The collision is also
not confined to mypy — a subpackage that shadows a stdlib top-level name will keep meeting tools
that resolve modules by path (coverage, Sphinx autodoc, pytest import modes), and each will need
its own local exception.

Chosen: rename the package to `exchange/`, and `tests/test_io/` to `tests/test_exchange/`, with
`mypy_path` restored. The name still covers both directions — reading a published vocabulary now,
writing one at R4 export — which is what `io` was chosen for. Verified after the rename with
`mypy_path` present: mypy "Success: no issues found in 7 source files", 339 tests pass, ruff,
format, deptry and `makemigrations --check` all clean.

**Why:** the collision comes from a name this feature chose, and the cheap fix is to change the
thing this feature owns rather than shared toolchain config it does not. Five commits in is the
cheapest this rename will ever be.

**Revisit if:** the family standardises on dropping `mypy_path` across all packages, at which point
this repo follows that change rather than leading it.

### D11 — `rdflib` is not declared with the safety scan; only `defusedxml` is

Tasks.md's T001 reads as declaring both `rdflib` and `defusedxml` together, landing in the same
commit as T004. But T004's own scope is `safety.py` alone — the `defusedxml.sax` pre-flight scan —
and the foundational phase explicitly stops before `skos.py`/`mapping.py` (T006, in US-1), which is the code
that actually imports `rdflib`. Declaring `rdflib` now, with nothing in the codebase importing it
yet, is exactly the declared-but-unused case Article VII and T001's own rationale name: `poetry run
deptry .` failed immediately with `DEP002 'rdflib' defined as a dependency but not used`.

Chosen: declare only `defusedxml` in this commit, since `safety.py` is the only the foundational phase module that
imports a new dependency. `rdflib` is left undeclared until the task that first imports it (T006)
adds it in the same commit — the identical discipline T001 states, applied to the dependency whose
importing code has actually landed. Adding a `deptry` per-rule ignore for `rdflib` instead was
considered and rejected: it would suppress the exact gate T001 was written to rely on, for no
returned safety.

**Revisit if:** T006 turns out not to be the first task that imports `rdflib`, though nothing in
The foundational phase does, and no other phase precedes it.

### D12 — `rdflib` lands as a dev dependency at the fixtures step, ahead of the graph-reading step making it a runtime one

T005's fixtures need something to parse them with, to satisfy its own "each fixture is discoverable
from the suite and parses" test — and the natural tool is `rdflib` itself, the library the whole
feature is built around. But D11 just established that `rdflib` cannot be declared as a *runtime*
dependency until code under `controlled_vocabularies/` actually imports it (T006), on pain of
`deptry`'s `DEP002`.

Chosen: declare `rdflib` under `[tool.poetry.group.dev.dependencies]` now, used only by
`tests/test_exchange/test_fixtures.py`. Verified this does not trip `deptry`: `tests/` is already in
`[tool.deptry] extend_exclude`, and `poetry run deptry .` passes with `rdflib` present in the dev
group and nothing outside `tests/` importing it — the existing dev-toolchain packages (`pytest`,
`ruff`, `mypy`, …) already establish that pattern; a dev-only dependency used solely by the test
suite is not what `DEP002` is checking for. This is not a workaround: a test-only need for a parsing
library ahead of that library becoming a production dependency of the feature itself is an
ordinary, legitimate shape, distinct from Article VII's rule about *runtime* deps.

T006 moves the `rdflib = "^7.6.0"` line from the dev group to `[tool.poetry.dependencies]` in the
same commit as `skos.py`/`mapping.py` — the point at which it becomes a genuine runtime dependency
of the package. Flagged in `progress.md` so it isn't missed when that step is finished.

### D14 — the caller-stated-serialization parameter is named `serialization`, not `format`

Neither `plan.md` nor `tasks.md` fixed the name of `_read_graph`'s (and later `import_skos`'s)
caller-facing serialization argument. `format` was the obvious first choice — it matches
`rdflib.util.guess_format`'s own vocabulary — but `ruff`'s `A002` rule refuses it as shadowing the
`format` builtin, and the repo's `ruff` configuration does not suppress `A002` the way it
suppresses `A003` (class-attribute shadowing) for the model layer. Renamed to `serialization`
throughout `_read_graph`, `import_skos`, and their tests. No behavioural consequence; recorded
because a caller building on this Python API needs the real keyword name.

### D35 — The standards sweep lives in the module of its subject, not a file of its own

**Decision:** the T031 sweep is split across `test_report.py`, `test_skos.py`, and `test_safety.py`
— each half sitting with the code it checks — with the shared placeholder predicate as a fixture in
a new `tests/test_exchange/conftest.py`. The standalone `tests/test_exchange/test_standards.py` is
removed.

T031 originally landed as its own file. The testing standard's conformance check is red on that: the project's testing standard requires the test tree to mirror the source tree, and there is no
`controlled_vocabularies/exchange/standards.py` for `test_standards.py` to mirror. A cross-cutting
test belongs in the module of its subject as another `Test*` class — which is the precedent this
feature already set with `TestExchangePackage`, homed in `test_skos.py` rather than given a file for
the package scaffold alone.

The split follows the subject, not convenience: the report-reason vocabularies are `report.py`'s, the
`_read_graph` / `import_skos` refusals are `skos.py`'s, and the RDF/XML refusals are `safety.py`'s.
Nothing about the assertions changed — the same 520 tests pass before and after — and each of the
three sweeps keeps its own statement of the developer-diagnostics exemption for the failures it
covers, so Acceptance Scenario 4 stays explicit in all three places rather than in one file that no
longer exists.

**Revisit if:** `exchange` grows a real `standards` module, or the sweep grows past what reads
naturally as a trailing class in each module — at which point the mirror rule would itself supply
the file.

### D53 — `__in` clauses sized by concept count are replaced with scheme-scoped queries and Python-side filtering (found in review, performance, confirmed before fixing)

**Confirmed the claim first, against the installed Django version's own source, before writing any
fix.** Read `django.db.models.lookups.In` (`as_sql`/`split_parameter_list_as_sql`): Django chunks an
`__in` clause only when `connection.ops.max_in_list_size()` returns a number, and grepping every
backend's `operations.py` in the installed package shows only Oracle overrides that method (its own
1000-item `IN`-list restriction, a different limit than a bind-parameter count) — the base
implementation, inherited by PostgreSQL and SQLite alike, returns `None` ("no limit"), so Django never
chunks an `__in` clause for either backend this project actually targets. `_import_relations` passed
`source_id__in=successful_ids, target_id__in=successful_ids` in one query (2N parameters together) and
`_import_concepts`/`_import_collections` each passed `static_uri__in=mentioned_uris` (N). PostgreSQL's
own extended-query-protocol Bind message uses a 16-bit parameter-count field, capping any one
statement at 65,535 bind parameters — a real, well-documented limit, not folklore — so the relations
query (2N) is claimed to fail around 33k concepts, inside the "tens of thousands of concepts" the spec
names as the target; the two single-clause queries (N) would fail around 65k, a real but less
immediate risk. Tests run against SQLite (`tests/settings.py`), which is not exempt from the same
class of limit in principle, but no fixture in this suite is remotely close to either backend's actual
ceiling, so CI cannot catch this regardless of which backend it uses.

**Chosen: eliminate the `__in` clause entirely at each of the three sites, rather than chunk it.**
Chunking one `__in` list into several smaller `IN (...)` clauses *within the same queryset* does not
actually help — Django compiles `.exclude(a).exclude(b)` (or an OR of several filtered querysets
merged) into one final SQL statement, whose total bind-parameter count is still the sum across every
chunk. Fixing the actual limit — bind parameters *per statement* — needs either genuinely separate
round trips (one full statement per chunk) or no `__in` clause on the file-sized list at all. The
latter is simpler and was available at every one of the three sites:

- **`_import_relations`'s existing-row lookup.** `ConceptRelation._reject_cross_scheme` already
  guarantees both ends of every row share one scheme, so `source__scheme=target_scheme` (one bind
  parameter, the scheme's own pk) already scopes both ends at once. The narrower "both ends in
  `successful_ids`" condition D30 requires — a row with one end outside this run's own writes is left
  untouched, never a deletion candidate — is then checked in Python against the in-memory
  `successful_ids` set, reproducing the original SQL-level condition exactly rather than widening what
  counts as a candidate.
- **`_import_concepts`'s and `_import_collections`'s absent-from-source lookups.** Replaced
  `.filter(scheme=target_scheme).exclude(static_uri__in=mentioned_uris)` with fetching
  `.filter(scheme=target_scheme)` alone (one bind parameter) and filtering `not in mentioned_uris` in
  Python. D41's own established distinction (report `.uri`, never the raw column, since a
  locally authored record's `static_uri` can be `None`) carries over unchanged — the Python
  comprehension checks the raw `static_uri` column against `mentioned_uris` (a set of real, non-`None`
  URIs, so a `None`-static_uri row is never accidentally excluded by that check) exactly as the SQL
  `exclude()` did, and still reports `.uri`.

**A deliberate, named tradeoff: more rows travel over the wire than the old, DB-side-filtered
queries.** Fetching every one of a scheme's relations (of one kind) or every one of its concepts/
collections, then discarding most of them in Python, transfers strictly more data than a `WHERE`
clause that excluded them server-side. This is accepted because it is *linear* in the scheme's own
size (plan.md's actual constraint — "rules out anything quadratic in concept count" — not "rules out
any query returning more rows than the minimal answer"), and because it turns a hard failure at scale
into a bounded cost that degrades gracefully, rather than trading a hard failure for a different one
(chunking that does not actually reduce per-statement parameter count) or a correctness change
(widening D30's own candidate scope).

**Verified by measuring the query's own shape, not by reproducing failure at 33k-concept scale.**
Reproducing an actual 65,535-parameter failure would need a dataset this test suite has no reason to
carry. Instead, `TestQueryParameterCountDoesNotScaleWithConceptCount` re-imports a 60-concept,
60-collection file (one root concept, 60 children each stating `skos:broader` to it — 60
`ConceptRelation` rows — and 60 one-member collections) a second time, under
`CaptureQueriesContext`, and asserts no captured query's SQL contains a flat `IN (...)` clause with 20
or more comma-separated items — a direct, query-shape-level assertion that would already fail at
N=60, exactly as it would at N=33,000, since the defect is about *what shape of query gets built*, not
about crossing a specific numeric threshold. Confirmed failing before the fix (a 61-item clause for
the relations query, a 60-item clause for each of the two absent-from-source queries — each verified
independently by reverting one of the three production changes at a time and re-running).

**Verified by mutation, independently for all three sites.** Reverted the relations query back to
`source_id__in=successful_ids, target_id__in=successful_ids` — the test failed, naming a 61-item
clause. Restored, then reverted the concepts absent-from-source query back to
`.exclude(static_uri__in=mentioned_uris)` — the same test failed again (the second `import_skos()`
call in the test also exercises this path). Restored, then reverted the collections absent-from-source
query the same way — failed a third time, naming a 60-item clause. Restored all three; full suite
re-ran green.

**Revisit if:** a future story adds a fourth site passing a file-sized collection to `__in` — the same
"read the installed Django's own chunking behaviour before assuming it, then eliminate the clause
rather than chunk it" approach applies, not a variant of this one that assumes Django will someday
chunk it automatically.

### D54 — `skos.py` becomes eight collaborating classes, and a helper reached across class boundaries is public or module-level (maintainer request, post-review)

**The maintainer asked for this after reading the PR.** The module was 25 functions at module level,
24 of them private, behind a single public entry point. Three parameters carried the state: `graph`
appeared in 17 of the 25 signatures, `report` in 10, `target_scheme` in 5. Parameters threaded through
two-thirds of a module are instance state that has not been given an object yet.

**The shape.** `SkosGraph` wraps `rdflib.Graph` and its SKOS query helpers, with `from_file()`
replacing `_read_graph`. `SchemeResolver` decides which vocabulary the file belongs to.
`ConceptImporter` maps one concept. `RelationImporter` and `CollectionImporter` are the two second
passes, sharing `_resolve_concept_reference` through a small mixin. `SkosImporter` orchestrates,
holding the graph, report, target vocabulary and transaction. `import_skos()` stays a module-level
function with an unchanged signature — a one-line wrapper over `SkosImporter`.

**Visibility follows reach, not layer.** A first pass kept `SkosGraph`'s query helpers private and had
four other classes call them anyway, which is a worse arrangement than the flat module it replaced: a
module-private function called from the same module is idiomatic Python, a class-private method
reached from another class is not. Every helper a collaborator calls is now public on its class
(`identify`, `first_literal`, `label_languages`, `preferred_label_in`, `scheme_refs`,
`conflicting_scheme_ref`, `implied_concept_nodes`, `skos_curie`). Two stateless helpers that three
different classes need — `report_unmodelled_predicates` and `configured_language_codes` — are
module-level functions rather than a static method one class reaches into another to call.

**No behaviour change, and the test suite is the evidence.** All 668 tests pass untouched except for
one import line and its call sites in `test_skos.py`, which named `_read_graph` directly. Coverage
holds at 97% project, 96% on `skos.py`. The file is 1559 → 1286 lines and its docstrings 538 → 335,
by cutting prose that restated the code or duplicated `spec.md` while keeping every FR, decision and
review-fix reference.

**Revisit if:** a consumer needs to override label mapping, slug assignment, scheme choice or language
determination — those are public on their classes for exactly that, and the first real subclass will
say whether the seams are in the right places.

## Tests and fixtures written while building

From 006.

### D23 — Pre-existing tests edited during US-2: two additive edits approved, one wider restructure recorded

A check for edited pre-existing tests, run over US-2's commits (`ef3e2da` to `cfbbc4e`), flagged two test files, and the US-2 merge was followed by a commit that
modified pre-existing tests far more widely. Both are recorded here rather than left as unexplained
flags, as that check's own rule asks.

**The two flagged edits are additive and approved.** `tests/test_exchange/test_report.py` gained
exactly one line — a `_EXAMPLE_PARAMS` entry for the new `SetAsideReason.DEFAULT_LANGUAGE_FROZEN`
member, the same pattern T007 used for `_EXAMPLE_FATAL_PARAMS`, and the table is what makes the
existing parametrized coverage total over the enum. `tests/test_exchange/test_skos.py` gained five
test classes at the end of the file. Across both files the whole range removes exactly one line: the
`from controlled_vocabularies.models import Concept, ConceptScheme` import, replaced by the same
import widened to include `ConceptRelation`. No assertion was weakened, removed or skipped.

**The Article X restructure (426775b) is a follow-up refactor, approved on measured evidence.**
The foundational phase left 31 module-level test functions and two test modules mirroring no source
module, which the testing standard's conformance check flags. Grouping them into `Test<Subject>` classes,
and folding `test_fixtures.py` and `test_package.py` into `test_skos.py`, rewrites files the earlier
stories wrote. It was verified as a pure move rather than asserted to be one: the collected test-name
set is identical either side (427 = 427, empty symmetric difference), and the set of assertion lines
is identical apart from renaming `test_fixtures.py`'s `ROCKS_URI` to `ROCKS_SCHEME_URI` where it met
`test_skos.py`'s own constant of that name — `ROCKS_SCHEME_URI = rdflib.URIRef(ROCKS_URI)`, the same
identifier.

**Revisit if:** conformance drift of this kind reaches a story merge again — the check belongs at the end of each
story, where it would have caught this at US-0 instead of two stories later.

### D28 — Pre-existing tests edited during US-3, and the spec amendment D26 required

A check for edited pre-existing tests, run over US-3's commits (`e2f4e8e` to `1033161`), flagged four.
All four are approved, and the reasoning is recorded here rather than left implicit.

**Two are test modules, both purely additive.** Across `tests/test_exchange/test_report.py` and
`tests/test_exchange/test_skos.py` the whole range removes exactly two lines, both `import`
statements replaced by the same imports widened. No assertion was weakened, removed or skipped.

**Two are shared fixtures used by earlier stories' tests, and those are the ones that needed
checking.** `rocks_updated.ttl` lost basalt's `skos:example` note, because the four original
re-import edits covered no case of a note dropped from a concept that stays present, which is
exactly what T019 has to prove (D24). `no_default_language_label.ttl` gained an alternative label on
concept "b", so T022 proves the rest of the vocabulary lands with its content rather than only its
identity. Every test reading either fixture still passes, and the suite is green at 453.

**One check the flags did not raise, and should have been asked anyway:** the behaviour US-3 added
was probed by mutation rather than trusted from a green suite. Removing the label-import call, the
note-import call, the unheld-value reporting call, and widening the configured-language set so the
filter stops filtering, each produced failures in the tests that claim to cover them. A test that
passes when its subject is deleted is not coverage.

**Spec amended, per D26.** `NormalizedReason` adds a fifth report outcome, and `spec.md` named only
four in FR-015, SC-014 and Key Entities. The spec was amended in place rather than left to disagree
with the code, with the amendment marked as made during implementation and pointing at D26. This
does not change any behaviour the maintainer approved with the specification — it adds a channel that tells the
curator more than the signed-off report did — but the amendment is flagged in the story report
rather than buried here.

**Revisit if:** a fixture shared across stories needs editing again. Twice is a pattern, and the
better answer may be a fixture per story rather than one corpus every story edits.

### D31 — Pre-existing tests edited during US-4: one modified, approved on the rule that broke it

A check for edited pre-existing tests, run over US-4's commits (`4d80777` to `77f89ad`), flagged one, on
`tests/test_exchange/test_skos.py`. It is approved, and the reason matters more than the flag.

`TestIdempotentReimport::test_a_reference_made_between_two_runs_still_resolves_after_the_second`
(T013, US-2) proved that a foreign-key reference made between two runs survives the second one. It
picked a `ConceptRelation` as its illustrative reference, at a point in the feature's life when this
importer read no relation predicates at all. US-4 gave the importer authority over exactly that
model, and the edge the test hand-created — `granite` broader `basalt` — is stated by `rocks.ttl`
itself, so the file legitimately overwrites it. The test's own claim was never about relations; it
was about a concept's primary key surviving. Its reference is now a relation to a concept created
locally in the same vocabulary that `rocks.ttl` never mentions, which the corrected D30 rule leaves
alone. Name, assertions and class placement are unchanged.

The other test that failed the same way, `TestRecordsAbsentFromSource`'s
`test_a_concept_dropped_from_the_file_is_untouched_and_named_absent` (T015, US-2), was **not**
modified, and that distinction is the whole point of the triage. Its reference points at `quartz`, a
concept `rocks_updated.ttl` drops entirely, so under D30 it survives and the test passes untouched.
One of the two tests encoded a stale assumption; the other was correctly reporting a real defect in
the new code. Changing both to green would have deleted the finding.

**Verified rather than argued:** removing the target-end constraint from both deletion filters —
widening D30's rule back to the "either end" version the story first shipped — reproduces exactly
those two failures and nothing else. The rule is load-bearing and its test proves it.

**Revisit if:** a third story takes the importer's authority over a model an earlier story used as an
incidental prop. Two is a coincidence; three means test fixtures should stop reaching for whatever
model is nearest and use one the importer provably never writes.

### D33 — Pre-existing tests edited during US-5: two expected-set assertions extended, not weakened

A check for edited pre-existing tests, run over US-5's commits (`621c43c` to `f49e760`), flagged one, on
`tests/test_exchange/test_skos.py`. Approved.

`TestReportPopulatedByARealRun`'s two exact-set assertions (T012, US-1) listed every identifier a
plain import of `rocks.ttl` reports as created or updated. T027 made the importer read the two
collections that file has always carried, and a collection is a record with its own identity, so it
lands in those buckets exactly as a concept does. The two expected sets gained those two
identifiers. The assertion is still `set(report.created) == expected` — exact equality, not a
subset — and its sibling `len(report.created) == len(expected)` still guards against a duplicate
slipping in. Across the whole story range, the only line removed from any test file is one `import`
statement, replaced by the same import widened.

The check did the job it exists for: this is the second story in a row where correct new
behaviour changed what an earlier story's test could assume, and both times the implementation stopped
and reported instead of quietly adjusting.

**One gap this story named and did not fill.** A collection an earlier import created that the
current file no longer mentions is reported nowhere. A concept in that position is named in
`report.absent_from_source`, and a collection has its own identity for the same reasons. It was
outside every acceptance scenario T027-T030 states, so it was correctly left unbuilt rather than
invented, and it is now T034 in the standards phase rather than a note nobody owns.

**Revisit if:** the report grows a third record type with identity — the "which buckets does this
belong in" question has now been answered twice by hand, and a third time is a sign the report
should ask the record rather than the importer remembering to.

From 007.

### D21 — The three variant-language fixtures share no scheme URI with any existing fixture, and are not `@en`

`variants.ttl`, `en-gb-only.ttl`, and `declares-de-at.ttl` each mint a fresh `http://example.org/...`
namespace (`colours`, `colours-gb`, `farben`) rather than extending `rocks.ttl`'s. `rocks.ttl` is the
base vocabulary a dozen other tests already assert exact content against; adding variant-tagged
values to it would risk an unrelated test's assumption about what languages it carries. None of the
three fixtures uses a bare `en` tag anywhere — deliberately, so each imports, under this phase's
unmodified call sites, as either an ordinary `UNCONFIGURED_LANGUAGE` set-aside (`variants.ttl`,
`en-gb-only.ttl`) or a `NO_PREFERRED_LABEL` set-aside excluding the whole concept from the predicate-
coverage sweep's evidence requirement (`declares-de-at.ttl`, whose only concept carries no `en`
label at all). Both outcomes are already-covered branches of the existing sweep, so no fixture here
needed its own exclusion entry.

**Revisit if:** US-1/US-3 wire the matcher into the five call sites and these fixtures start
resolving differently — their own dedicated tests (`test_variants_fixture_...`,
`test_en_gb_only_fixture_...`, `test_declares_de_at_fixture_...`) assert only raw RDF content, not
import behaviour, so they should keep passing unchanged; the predicate-coverage sweep's behaviour
for these three files, however, will change once real values start landing instead of being set
aside, and is worth re-checking at that point.

### D22 — The predicate-coverage sweep's own evidence rules predate base-language matching, and the label-matching step is where that catches up

D21 named this exactly: once `variants.ttl`, `en-gb-only.ttl` and `declares-de-at.ttl` stop being
wholly set aside and start landing real content, `TestEverySkosPredicateIsReadOrReported` needed a
second look. T008 is that point, and the sweep's own helpers — `_coverage_label_covered` and
`_coverage_note_covered` in `test_skos.py` — carried two assumptions this feature breaks by design,
not by accident.

The first: their landed-row query filtered on `language=language`, where `language` is the
literal's own **published** tag read straight from the graph. FR-001/FR-006 now store a value under
a *resolved* configured language that can differ from what was published — that is the entire
feature — so a value landing correctly under `de` for a `de-at`-published literal is invisible to a
query still asking for `language="de-at"`. The fix drops the language filter from both helpers'
landed-row checks (kind/text/concept — or kind/value/concept for notes — is specific enough for
this sweep's own purpose, which its docstring states as "read into a record or named in the
report," not "read into a record under this exact tag"; *which* language it landed under is what
T008's own dedicated tests verify).

The second: `_coverage_label_covered`'s recognised-reason list — `UNCONFIGURED_LANGUAGE`,
`SURPLUS_PREFERRED_LABEL` — predates `VARIANT_NOT_KEPT` (T022) ever actually firing. T022's reason
was added in the foundational phase but no call site wrote it until T008's default-language-branch
discriminator. `VARIANT_NOT_KEPT` joins the list, keyed by `language` exactly as
`UNCONFIGURED_LANGUAGE` already is (both carry the *published* tag under that param name).

Both gaps are unavoidable for any correct T008: storing under a resolved language and reporting a
losing variant under `VARIANT_NOT_KEPT` are what FR-001/FR-005/FR-006 require, not implementation
choices this story could have made differently. The sweep's own test function and its assertion —
"every predicate is read into a record or named in the report" — are unchanged; only the helpers'
stale assumption about *how* to find that evidence is corrected, which is the maintenance D21
already flagged as expected here.

### D23 — the default-language step's own test is scoped to `determine_default_language`, not to a concept actually importing

`tasks.md`'s T006 entry names two things to test: the default-language resolution itself, and "every
concept is named rather than set aside." Both are true of US-1 once it is complete, but not both are
true after T006's own commit alone. `declares-de-at.ttl`'s one concept carries no exact-tag
preferred label anywhere — its only `skos:prefLabel` is `"Rot"@de-at` — so naming it needs T007's
winner rule (`preferred_label_in` returning candidates, `import_concepts` reading
`resolve_winner`), not just a corrected default language. Tested as written, T006's commit would be
red until T007 landed, which the project's incremental-delivery rules treat as a stall condition, not a valid slice
boundary.

T006's own tests therefore assert directly against `SchemeResolver.determine_default_language`'s
observable effect — the scheme's own `default_language`/`effective_default_language` fields via
`resolve_scheme`, which runs and settles regardless of whether any concept later imports — covering
both the declared-language branch and the commonest-fallback branch resolving through the matcher,
plus the unconfigured-language regression. "Every concept is named" for exactly this fixture is
T007's own stated acceptance test ("a concept whose only preferred label is a variant of the default
language still names the concept and derives its slug the way an exact match would") — the same
claim, proven where it is actually achievable.

**Revisit if:** never — this is how the two tasks' test coverage was always going to divide once
`declares-de-at.ttl`'s exact content (no exact-tag label anywhere) is accounted for; it is recorded
so a later reader does not look for "every concept is named" inside T006's own commit and conclude
it is missing.

### D25 — A pre-existing test class lost its `class` statement during US-1's insertions, and is reinstated

**Decided at:** the review when US-1's work was brought together, after a check for edited pre-existing tests flagged
`tests/test_exchange/test_skos.py` and the flag was triaged line by line.

T007–T009 inserted three new test classes immediately above
`TestConceptsImpliedByMembershipButNeverGivenAnRdfType`. The insertion landed *between* that class's
`class` statement and its docstring: the `class` line was removed and the docstring left behind as a
bare string expression, so its five node-typing tests were silently re-parented onto
`TestLanguageSubstitutionIsReported` — a class about language substitution, which has nothing to do
with them.

Nothing failed. The methods still ran, the count was unchanged at 745, and every gate was green,
because pytest neither knows nor cares which class a test method hangs off. That is what makes this
worth a decision record rather than a silent fix: the defect is invisible to every automated check the
work ran, and only that check's flag plus a by-hand read of the deleted lines surfaced it.

**Chosen:** reinstate the `class` statement verbatim above its own docstring. No test body, name or
assertion is touched, and the count stays at 745.

**Rejected:** leaving it. Article X's testing structure requires class grouping to carry meaning, and
a class whose name says "language substitution" holding tests about `rdf:type` inference defeats
that. It would also have made the next reader of a failure in those five tests look in the wrong
place entirely.

**Revisit if:** a later story again inserts classes adjacent to an existing one — the same shape can
recur, and the only thing that caught it was reading the diff's deletions rather than trusting a
green suite.

### D26 — the populated-account step and the clean-run step are test-only tasks, and their tests passed on the first run

`ImportReport.language_account()` (T004) and the set-aside population it folds over
(`UNCONFIGURED_LANGUAGE` since #50, `VARIANT_NOT_KEPT` since US-1's T008) were both already
implemented and merged before this phase started. US-2's own tasks.md text asks only that the
account be exercised "from a real import rather than a hand-built report" (T011) and "end to end"
for a clean run (T012) — neither names a production change, and none was needed or made.

The test-first rule's warning that a test passing on first run is usually testing nothing just written does
not apply the same way here: both tests assert a specific, falsifiable claim — an exact per-language
breakdown with distinct multiplicities for T011, and `report.set_aside == []` alongside
`language_account() == {}` for T012 — rather than a tautology, an unexercised fixture, or a wrong
import. Each was written before being run, and each was run and read before being trusted; both
happened to confirm behaviour already correct rather than drive new behaviour into existence. This
is recorded so a later reader does not look for a code change in either commit and conclude one is
missing, the same shape D23 recorded for T006.

**Revisit if:** never — this is simply what a coverage task looks like when the feature it covers
was implemented in an earlier phase.

### D29 — the asymmetry step needed no production change, and its own test proves why

FR-004's asymmetry — alternative labels, hidden labels and notes carry no per-language cardinality
limit — was never something T013/T014 touched: both changes are scoped to
`if kind == ConceptLabel.Kind.PREFERRED:` branches, and every other kind already fell straight
through to the unconditional `concept.add_label(...)` at the bottom of the loop, both before and
after T013/T014. `variants.ttl` (T005) already carries `en-gb`/`en-us` variants of an alternative
label and a note for exactly this population, built and reserved for this purpose since the
foundational phase (its own comment: "the contest population US-3 needs is exercised"). T015's tests
run this fixture and assert both variants land — SC-007 — with no code change, the same shape D26
recorded for T011/T012: a coverage task for behaviour a design decision (D4) already delivered.

The one thing worth naming: `colour`'s *preferred* label also carries an `en-gb`/`en-us` contest
(the concept's default-language slot), and it correctly produces exactly one loser entry. A test
asserting "no set-aside entry for this subject" would have been wrong — it would pass today and
break the moment someone (correctly) added a second preferred-label fixture value — so the test
asserts `len(losses) == 1` (the expected preferred-label loser, and nothing more), not `== 0`. A
`SetAsideEntry` carries no predicate or kind, only `language`, so a loss can't be attributed to "the
alternative label" versus "the preferred label" by inspecting the entry itself; count is the
distinguishing signal here, not membership.

**Revisit if:** never — the asymmetry's underlying rule is a simplification-rule case for staying
where it is: no cardinality contest is not an omission needing a control-flow branch, it is the
model's own constraint (or its absence) already deciding whether one is needed.

### D30 — the additive re-import step needed no production change, and its two tests are the same shape as D26/D29

FR-009's additive guarantee — a re-import after a language is added stores that language's values
for the concepts already present — is, per its own spec section, already true as a consequence of
`import_labels`/`import_concepts` resolving every published tag through `LanguageMatcher` on every
run: nothing in the matching path remembers which languages a previous run saw configured, so a
second run under a wider `LANGUAGES` simply matches more of the same file's tags than the first did.
T016 is a coverage task by tasks.md's own text, the same shape D26 recorded for T011/T012 and D29
for T015: two tests, each asserting a falsifiable claim rather than a tautology, both passed on
first run, no production code changed.

`rocks.ttl` — already the reference fixture per D16 — was reused rather than a new one written: its
`igneous`/`granite`/`sedimentary` concepts each carry an exact `fr` preferred label with no variant
contest to entangle, and the file's `fr` occurrences are countable by hand (three, one per concept),
which is what makes `first_report.language_account().get("fr") == 3` a real assertion rather than a
guess at the fixture's shape. The two-run scenario is driven through `import_skos` from the file on
disk both times, `override_settings(LANGUAGES=...)` between them, per the task's acceptance text —
no report or model object is hand-built.

**Revisit if:** never — the same reasoning as D26/D29 applies: a coverage task for behaviour a prior
phase's design already delivers has nothing left to drive into existence.

### D31 — the nothing-else-changed step's identity assertion is scoped to Concept/ConceptScheme/Collection exactly as D16 requires, and it too needed no production change

T017's own tasks.md text spells out the scope D16 already settled: `Concept`, `ConceptScheme` and
`Collection` keep their URI, `static_uri`, slug, local URL and pk across the re-import; `ConceptLabel`
and `ConceptNote` rows do not, by #50's design, and are asserted on their values instead. Nothing
about adding a configured language touches identity assignment at all — `assign_unique_slug` and
`static_uri` resolution both run from the concept's own URI and label exactly as before, unrelated to
which languages are configured — so, like T016, this needed no production change. The same shape as
D26/D29/D30, recorded here rather than re-derived.

The identity test snapshots `(pk, uri, static_uri, slug, local_url)` for the scheme, all five
`rocks.ttl` concepts, and both collections before the second run and compares after — over every
record the fixture defines, not a sample, so a regression in any one of them would be caught. The
content test checks `granite`'s alternative label, hidden label and scope note alongside its and
`igneous`'s preferred label and definition — the label kinds T013/T014's contest could plausibly
disturb if the winner computation were ever keyed on the *set* of configured languages rather than
resolving each value independently, which it is not, but which is exactly the kind of coupling this
test would catch if introduced later.

**Revisit if:** never, for the same reason D30 gives — this is what a coverage task looks like when
the guarantee is already true by construction.

### D32 — the new-messages standards step's coverage lives in `test_standards.py` alongside `test_report.py`'s existing sweep, deliberately overlapping it

`tests/test_exchange/test_report.py` already parametrizes `TestSetAsideReasonVocabulary`,
`TestNormalizedReasonVocabulary`, and `TestReasonTemplatesUseOnlyNamedPlaceholders` over
`list(SetAsideReason)` and `list(NormalizedReason)`. Both closed vocabularies already contain
`VARIANT_NOT_KEPT` (T022) and `LANGUAGE_SUBSTITUTION` (T003), added in the foundational phase, so
those three sweeps already assert every claim T018's own text asks for — translatable, named
`%(subject)s`, no positional placeholder anywhere — for both reasons, without any new code. A
`TestSetAsideReasonVocabulary`-shaped test for either would be redundant with what already runs.

T018's own text names a different target: "the standards suite," not "the reason vocabulary's own
test module," and its acceptance says to follow the form of `test_standards.py`'s existing
translatable-message tests specifically. That module (Article XII home for validation-message
translatability) had no coverage of either reason at all — its own walk is over model field
metadata and `ValidationError` messages, not over `report.py`'s closed vocabularies. Two tests were
added there, `test_language_substitution_reason_message_uses_named_placeholders` and
`test_variant_not_kept_reason_message_uses_named_placeholders`, each following the file's own
form: a `Promise` check, a named-placeholder check against the raw template, and a rendered-message
check with real values substituted in — the same shape as
`test_static_uri_unsafe_scheme_message_uses_named_placeholders` two sections up.

The overlap with `test_report.py` is real and intentional, not an oversight to collapse. The two
suites hold two different things to the same standard from two different angles: `test_report.py`'s
sweep proves the *whole vocabulary* — present and future members alike — never regresses to a
positional placeholder; `test_standards.py`'s two new tests are this feature's own, targeted
evidence that its two specific additions meet Article XII, living where `tasks.md` and the task description both said to put it. Neither makes the other redundant enough to delete.

**How RED was proven**, since neither test's assertion had ever failed before this task: `report.py`
was edited locally, twice in turn — once to make `LANGUAGE_SUBSTITUTION`'s template a bare,
non-lazy string with a positional `%s`, once to make `VARIANT_NOT_KEPT`'s template keep its
`gettext_lazy` wrapper but swap both its named placeholders for positional ones — running the two
new tests after each edit to observe the correct test fail for the reported reason, then reverting
with `git checkout` before the next edit. Neither edit was committed; `report.py` is byte-identical
to `HEAD~3` in this story's final diff.

**Revisit if:** never — this is the shape T018's own acceptance text specifies, and the redundancy
with `test_report.py` is documented here precisely so a later reader does not "simplify" one suite
away believing it duplicates the other for no reason.

### D37 — A check on the work's own record failed a clean report, because a rule changed while the work was running

A check that each piece of work had followed the current version of the rules it was given failed the
fix cycle's report: the report named the test-first rules as they stood on 2026-08-04, where the
record of those rules now held the version of 2026-08-05.

The work was honest. Its own record shows it read the rules, and that the copy it was given — staged
when it started — ended with the 2026-08-04 version. Work on another repository running at the same
time edited the test-first rules and recorded the new version in both the rules and their record
*while this work was running*. The instructions, written when the work started, named the version
that was then current; a second check of the rules passed for the same reason.

So the check compares a value fixed when the work starts against a record that moves, and any edit
to the rules during long-running work retroactively fails a report that did nothing wrong. Overridden
here on the evidence above, which is a human judgement over a failed check and is recorded as such.
The change the work missed is the narrowing, on 2026-08-05, of which tests are run for each task — a
cost rule, not a correctness rule, and its only effect was that the work ran the full suite more often
than it needed to.

**The deeper defect the diagnosis exposed.** The instructions hand the work the version it is supposed
to repeat back, so repeating it has never proved a read. That is a fix to the tooling the feature was
built with, not to the feature, and it is booked for the review after the feature with the two gaps
already recorded there.

From 008.

### D11 — the base-URI step's relative-URI fixtures are built under `tmp_path`, not committed under `tests/fixtures/skos/`

Found implementing T001. `tasks.md` names three committed files —
`tests/fixtures/skos/relative-uris.ttl/.rdf/.jsonld` — and that is what was tried first. Committing
them there breaks `TestEverySkosPredicateIsReadOrReported` (`tests/test_exchange/test_skos.py`,
006's T033 and D46), which walks every file in the directory and runs a plain `import_skos()` (no
`base_uri`) against each, requiring `report.fatal == []`.

That failure is not incidental. A document whose every identifier is relative can only ever resolve,
with no `base_uri` given, to a `file://`-scheme identity — D13's own documented behaviour, and
exactly what T001's second Given/When/Then scenario requires as its "no base URI" branch. `file` is
not in `conf.DEFAULT_ALLOWED_URI_SCHEMES`, so `validate_static_uri` refuses it every time
(`REFUSED_IDENTITY`). No content for these three fixtures avoids this: it is what "relative
identifiers, no base URI" *means*, not a fixable defect in the fixtures. The corpus already carries
this exact shape nine times over (`refused_uri_scheme.ttl`, `no_scheme_declared.ttl`,
`two_vocabularies.ttl`, and six more), each registered by name in that test's own
`_PREDICATE_COVERAGE_EXCLUDED_FIXTURES`, with a comment naming the dedicated test class that
exercises it instead — but registering a tenth entry there means editing a pre-existing test, which
this story's own governing rule forbids outright: the base-URI change is proven additive by the
*entire* pre-existing suite passing with zero edits to any existing test, not most of it.

So the three documents are built as string constants in `tests/test_exchange/test_skos.py`
(`TestBaseUriThread`) and written to `tmp_path` per test, the same pattern this file already uses
for `TestPreferredLabelTagCounts.test_counts_reflect_the_whole_file_not_any_one_concept` and the
missing/unparseable-file cases in `TestReadGraph`. This satisfies every clause of T001's own
Given/When/Then (all three serializations, both with and against a given `base_uri`, the refusal
messages naming the URL) without touching a file `TestEverySkosPredicateIsReadOrReported` walks.

**Revisit if:** a later story wants these three documents committed as reusable fixtures for its own
tests (US-2's URL/disk parity test, T011, is the likely candidate — it already needs a served,
relative-identifier document). At that point the right fix is a fixtures subdirectory `ALL_FIXTURES`
does not walk (or an explicit opt-out on that constant), decided with the story that needs it rather
than pre-built here on spec.

**ADR:** none — a test-fixture placement choice inside one story, not a production-code rule. Nothing outside this feature's own tests inherits it.

### D12 — An edited pre-existing test file, `tests/test_exchange/test_skos.py`, is approved as additive-only

A check for edited pre-existing tests, run over the foundational work's commits from `a3769f5`, flagged one file, `tests/test_exchange/test_skos.py`. Triaged and approved.

The check classifies from `git diff --name-status` alone, so any file matching the test pattern that
carries an `M` status is flagged — appending a new test class to an existing test file is
indistinguishable, at that granularity, from rewriting one. The diff here is 186 insertions and zero
deletions: no pre-existing test function, assertion or fixture was touched, and no weakening
construct (`skip`, `xfail`, commented assertion) was introduced. The additive claim T001 rests on is
independently confirmed by the full suite passing at 910 with no edits to any existing test.

Two additions were made to that file: `TestBaseUriThread` (new class, appended) and
`TestImportSkosVocabulary::test_a_refusal_names_the_base_uri_when_given` (new method inside an
existing class, which is what makes the status `M` rather than a clean append).

**Revisit if:** a later story in this feature raises the same flag for a different reason. The
recurring-flag shape itself — every story that adds a method to an existing test class trips this —
is an observation about that check for the retrospective after the feature, not a change to make mid-feature.

**ADR:** none — a review of edited tests local to this work, nothing downstream inherits it.

### D14 — US-1's two edited pre-existing test files are triaged as additive, and the permission test's skip guard is approved

A check for edited pre-existing tests, run over US-1's commits from `7ca2621`, flagged two files. Both are approved; neither is a
weakened test.

**The flag on `tests/test_management/test_commands/test_import_skos.py`.** The file
existed at the story base because T002 created it as the skeleton's own test. The check classifies on
git file status alone, so appending classes to a file it did not create always flags — the same
mechanism as D12. The diff is 117 insertions and zero deletions: the two skeleton tests are untouched,
their assertions unchanged, and four new classes sit below them. Verified by reading the diff, not
inferred from the insert/delete ratio.

**`weakening_patterns_added`, one occurrence.** It is
`@pytest.mark.skipif(hasattr(os, "geteuid") and os.geteuid() == 0)` on
`test_an_unreadable_path_is_reported_distinctly_from_a_missing_one`. A process running as uid 0
ignores the file mode entirely, so `os.access(path, os.R_OK)` returns `True` for a 0o000 file and the
scenario the test describes cannot be constructed — the guard prevents a false failure, it does not
excuse one. Confirmed it does not fire where the suite actually runs: `pytest -rs` on this file
reports 10 passed and zero skipped locally, and GitHub Actions' Ubuntu runners execute as `runner`,
not root. A conditional skip that silently swallowed the case on the machines we test on would not
have been approved.

**ADR:** none — a review of edited tests, not a design decision.

## The command

From 008.

### D1 — The command takes a URL as well as a path, and that is a scope addition

The issue says "a command that takes a file". At intake the maintainer widened it: a vendored
vocabulary is pointed at by filesystem path, and one taken straight from its publisher is pointed
at by the address it is served from.

This is worth recording rather than absorbing quietly, because [#50](https://github.com/SamuelJennings/django-controlled-vocabularies/issues/50)
put "importing from a URL rather than a file" explicitly out of scope. The exclusion was not an
oversight there. It was the right call for a feature whose subject was reading SKOS. But it means
this feature carries the package's first outbound network request, with failure modes no other
part of the codebase has: an address that does not resolve, a server that answers with an error or
with a landing page, a redirect chain, a connection that never completes. Those are the substance
of US-2, and they are why it is a story of its own rather than a second argument shape inside US-1.

**ADR:** none — a scope note about how this feature's boundary was set, not a standing rule anything downstream abides by.

### D2 — The command offers no way to name a target vocabulary

The issue says the command takes "a target vocabulary", and the programmatic entry point accepts
one. It is not exposed.

The maintainer's ruling at intake was direct: the source declares which vocabulary it is, and a
source declaring no `skos:ConceptScheme` is not SKOS, so it is refused. Two behaviours the
existing `resolve_scheme` supports therefore become unreachable from the command line, and both
were considered and dropped:

- **Supplying a vocabulary for a source that declares none.** `FatalReason.VOCABULARY_UNDETERMINED`
  fires when no scheme is declared and no target is given. With no flag, every such source is
  refused. That is now the intended outcome rather than a gap.
- **Refusing a run whose source declares a vocabulary other than the one expected.**
  `FatalReason.VOCABULARY_TARGET_MISMATCH` exists to catch a deployment script pointed at the
  wrong address. The maintainer ruled that pointing at the wrong file is a downstream mistake and
  not this package's to prevent.

The wider instruction behind the second is recorded because it reaches past this feature: the
implementation so far has put too much weight on controlling what an operator might do. This spec
takes the narrower position deliberately, and the same position should be taken across the rest of
R2's surface rather than treated as a local exception. It is also why the "operator is trusted"
assumption is stated in `spec.md` rather than left implicit — an unstated position reads as an
omission to a review, and gets filed as a finding.

Neither entry point changes: `import_skos` keeps its `scheme` parameter for programmatic callers
who have a genuine reason to use it. What is decided here is what the command exposes.

**ADR:** docs/adr/0004-operator-error-is-not-this-packages-to-prevent.md

### D6 — Counts by default, entries on request, carried by `--verbosity`

An import of a large external vocabulary can set aside several hundred values. Printing them all
answers "what happened" and buries "what should I change", which is the question #51 was written to
make answerable — its per-language account exists so that adding one language to a site is a
decision made from evidence.

So the default output is counts: per bucket, and within the set-aside bucket per reason, with the
per-language breakdown. Individual entries print at raised verbosity.

Django's `--verbosity` already means exactly this and every management command an operator has ever
run supports it, so it carries the choice rather than a new flag. A bespoke `--detail` would be a
second thing to learn for the same idea.

`report.set_aside_by_reason()` and `report.language_account()` already return this grouped, so the
rendering reads structured data and parses no rendered message — the constraint `report.py`'s own
module docstring names for this feature.

**ADR:** none — a rendering default carried by Django's own `--verbosity`, nothing downstream inherits it.

### D13 — the missing-or-unreadable-path step's unreadable-path check lives in `Command`, not in `exchange/skos.py`

Found implementing T004. The task requires a message distinct from "not found" for a path that
exists but cannot be opened for permission reasons, and separately prohibits editing `skos.py`
without stopping the story.

`SkosGraph.from_file`'s own `is_file()` check returns `True` for an unreadable file (`Path.is_file`
needs execute permission on the parent directory, not read permission on the file itself), so a
0o000 file reaches the parse. Depending on serialization, that parse fails inside the pre-flight
scan's `read_bytes()` (RDF/XML, JSON-LD) or inside rdflib's own file open (Turtle), and either way
is caught by `from_file`'s generic `except Exception` and reported as `"could not be parsed as
%(format)s: %(error)s"` with the raw `OSError` text interpolated — confirmed against a real 0o000
file before writing anything (`[Errno 13] Permission denied: '<path>'`). That message is factually
distinct from "could not be found" already, but it says "could not be parsed," not "is not
readable" — an accident of which stage the OS raised in, not a designed distinction, and fragile
against a future change to the scan/parse order.

`Command.handle()` checks `path.is_file() and not os.access(path, os.R_OK)` before calling
`import_skos()` at all, and raises `CommandError` with its own `"'%(file)s' exists but is not
readable."` directly. A missing path still falls through to `import_skos()`/`from_file`'s own
check — one source of truth for "absent," not duplicated.

**Revisit if:** US-2 makes a fetched URL's temporary file hit this same branch — a downloaded copy
is written by the command itself and should always be readable, but if that ever changes the
distinct message no longer applies only to a local path.

**ADR:** none — a targeted fix within this task's own file, nothing downstream inherits it.

### D17 — The absent-from-source detail section is not gated by verbosity

**Stage:** implementation, US-4 (T017/T018) · **Status:** accepted

FR-007 restricts verbosity to one specific thing: "Individual entries [of the set-aside account]
MUST be printed only at raised verbosity, and MUST NOT be printed by default." FR-008, which
governs `absent_from_source`, states only that it must be reported separately from set-asides; it
says nothing about volume or verbosity. `plan.md` "Rendering" lists "the records absent from the
source" as its own pipeline stage, distinct from the sentence naming the verbosity-gated set-aside
detail.

The distinction FR-007 draws is about volume: a large external vocabulary can set aside several
hundred *incoming* values, which is what raised verbosity exists to let an operator opt into.
`absent_from_source` names *existing* records the run left untouched — ordinarily few, since it
requires records already in the database that a re-import's file stopped mentioning — and D7's own
point is that this bucket needs to be visible precisely so an operator does not mistake "nothing
changed here" for "something is wrong". Hiding it behind a flag would work against that.

So `_render_absent_from_source_detail()` is unconditional: every URI in `absent_from_source` is
named every time the report renders one, regardless of `verbosity`.

**Revisit if:** a re-import of a very large vocabulary against a site that already holds many more
records than the file mentions produces an absent-from-source section long enough to bury the rest
of the report — the same problem FR-007 solved for set-asides, arriving late for this bucket.

**ADR:** no — a rendering-only interpretation of FR-007/FR-008, recorded here.

### D18 — `--verbosity` is wired into the renderer when the stories were brought together, and a command-level test holds it there

**Decided by:** the review when the stories were brought together, after US-4 · **Tasks:** T018 (and T019, deleted)

T018 gave `ReportRenderer` a `verbosity` argument and gated per-entry set-aside detail on it,
exactly as FR-007 and D6 specify. Nothing passed it. `handle()` constructed the renderer with
`dry run=` alone, so `--verbosity 2` changed nothing an operator could see, and the option
FR-007 names as its own mechanism was inert.

The gap is planning's, not the story's. T019 was the task that wired the renderer into `handle()`;
it was deleted when T015 moved into the foundational phase, on the reasoning that with the renderer
already in place there was no US-1 output left to replace. That reasoning held for the call site
and not for its arguments, and the argument T018 added later had nowhere to be passed from. US-4's scope prohibited touching `commands/import_skos.py` — US-5 owned `handle()` in parallel — so its implementation could not have closed it, and its own tests construct the renderer directly, which is
why they passed against an inert option.

`handle()` now passes `verbosity=options["verbosity"]`, which Django populates for every command.
Two tests in `test_import_skos.py` go through `call_command` rather than the renderer: the default
prints no per-entry line, and `verbosity=2` prints every entry's own `render()`. Reverting the one
argument fails the second, which is the property that makes them a gate rather than a restatement
of T018's own tests.

**Revisit if:** a future option of this command needs the same treatment — the lesson is that
deleting a wiring task after moving the thing it wires leaves later arguments unrouted.

**ADR:** no — a wiring defect and its regression test, recorded here.

### D23 — `--verbosity 0` prints nothing, which is Django's own contract for it

**Decided by:** the code review, correctness lens (a correctness finding) · **Files:** `management/rendering.py`

D6 justified carrying Django's `--verbosity` rather than inventing a flag on the grounds that it
"already means exactly this and every management command an operator has ever run supports it".
`render()` branched only at `>= 2`, so 0 printed the full report and the borrowed convention was
honoured in one direction and not the other. A deployment script silencing this command the
documented Django way got the whole account on stdout.

`render()` now yields nothing at 0, including the dry run line: at 0 there is no output for it
to qualify, and a dry run writes nothing anywhere regardless. A refusal is unaffected, because
it is raised as a `CommandError` rather than rendered.

**Revisit if:** an operator wants counts without detail and detail without counts, which would be
three levels rather than Django's four and would argue for a flag after all.

**ADR:** no — completing D6's stated convention, recorded here.

### D20 — `--help` was broken, and the test that should have caught it enforced the break

Found before merging, while confirming the `--dry-run` rename had reached the operator-facing
help. `python manage.py import_skos --help` did not print. It raised:

```
TypeError: expected string or bytes-like object, got '__proxy__'
```

argparse lays out the parser description and every argument's help through `re.sub`
(`HelpFormatter._fill_text` and `_split_lines`). Neither accepts a `gettext_lazy` proxy. Django
hands `Command.help` straight to argparse as the parser `description` and never calls `str()` on
it, so the proxies survived into the formatter and the first thing an operator runs failed
outright.

The comment in the code asserted the opposite — that "str() is called wherever it's printed" —
which was never true of this path and was never checked.

**The fix** forces the proxies at parser-construction time, not at class definition. `create_parser`
runs once per invocation with the active language already set, so this is both the latest safe
moment and a correctly translated one. Forcing at import would bake in whichever language happened
to be active when the module loaded.

**What let it through is the more useful part.** This feature's own test asserted:

```python
assert isinstance(action.help, Promise), f"{dest} help is not lazily translatable"
```

That test passed for the entire run, and it passed *because* the command was broken. It had taken
"translatable" to mean "the object is still a lazy proxy at parse time", when Article XII asks that
the string be wrapped at its source and resolved in the active language when displayed. Forcing at
parser build satisfies the article exactly. The test encoded the mechanism it happened to observe
rather than the requirement, and then defended it.

Neither review lens caught this, and the reason is worth naming: every test exercised the command
through `call_command`, which builds no help output. Nothing in the suite had ever rendered
`--help`. A surface with no test is invisible to a review reading tests for coverage.

The replacement asserts the behaviour instead: `format_help()` returns text containing the
description and each flag. It was proven against the defect — the fix was reverted, the test failed
with "source help reaches argparse as a proxy, which breaks --help", and the fix restored. The
source-level wrapping Article XII actually requires stays enforced by the AST sweep in
`tests/test_standards.py`, which reads the code rather than the runtime types, and is unaffected.

**ADR:** none — a defect and its regression test, recorded here. The general lesson (a test that
asserts a mechanism rather than a requirement can hold a bug in place) is not specific enough to
this codebase to constrain future work as a standing rule.

## Dry run

From 008.

### D4 — A dry run is a real run inside a transaction that is abandoned

The alternative is a predictive dry run: read the source, work out what would happen, report it,
never touch the database.

It was rejected on two grounds. First, it is a second implementation of the import, and it drifts
from the first the moment either changes — the classic failure of a preview that stops matching
what it previews. Second, and decisively, it is silent about exactly the outcomes an operator runs
a dry run to find. Several of the reasons a value is set aside are refusals by the models
themselves at write time: `EMPTY_SLUG` when no usable slug can be derived, `VALUE_TOO_LONG` when a
field rejects a value on length, `STORED_SLUG_INVALID` when an already-stored slug no longer passes
validation. A prediction that never writes discovers none of them, so it would report a clean run
for a file that will not import.

Running the real import and abandoning the transaction gets all of this for free, because
`SkosImporter.run` already wraps its work in `transaction.atomic()`. The dry run is the same code
producing the same report, which is what makes SC-003 — dry run report equals live report — a
meaningful assertion rather than a check that two implementations agree today.

The cost is that a dry run takes as long as a real import and does the same database work before
discarding it. For a vocabulary of any realistic size that is seconds, and an operator who asked
for a dry run has already accepted waiting.

**ADR:** docs/adr/0005-a-preview-is-the-real-operation-rolled-back.md

### D9 — The dry run names itself in its own output

A dry run's report is, by construction, identical to a live run's. That is the point, and it is
also the risk: an operator scrolling back through a terminal sees "created 212 concepts" and has no
way to tell which kind of run produced it.

So FR-010 requires the output to say that nothing was kept. It is one line, and it is the only
difference between the two renderings, which is why it has to be deliberate rather than assumed.

**ADR:** none — folded into 0005, which states it as the consequence of previewing by rollback.

### D19 — The flag is `--dry-run`, not `--rehearse`

Renamed before merging, on the maintainer's instruction, and the reasoning is worth keeping
because the original name was chosen for a bad reason.

`--rehearse` came from the issue's own prose, which described wanting "a rehearsal mode". That was
the maintainer describing the idea, not naming the flag, and it was taken as though it were the
latter. Nothing else recommended it.

`--dry-run` is what this ecosystem already uses. Django's own `makemigrations` and `collectstatic`
both carry it, so an operator running a Django management command has met the name before and
expects it here. A package that spells the same idea differently makes its user learn a synonym for
no gain.

The one argument for the old name was that `--dry-run` can suggest a prediction, where this
performs the import in full and rolls it back. That distinction matters to a maintainer, and it is
recorded in ADR 0005 where a maintainer will find it. It does not matter to an operator at a
terminal, whose expectation of `--dry-run` — show me what would happen, keep none of it — is
exactly what the flag does.

The rename runs through the command, `ReportRenderer`'s keyword, the `_DryRun` sentinel, the tests,
the README, the CHANGELOG, and the `CONTEXT.md` glossary entry, which is now **Dry run**. The
output line reads "This was a dry run: nothing was kept." No message catalog has shipped, so no
translation is orphaned. The issue text quoted in `spec.md`'s Input line keeps the maintainer's
original wording, because a quotation is a record of what was said.

**ADR:** none — a naming decision recorded where it happened. ADR 0005 owns the mechanism and is
unaffected by what the flag is called.

## Sources and fetching

From 008. These sections bear on both commands, `import_skos` here and `sync_vocabularies` (FS-007), since both fetch through the same source resolver.

### D3 — A source is a path or a URL, told apart by the value

No flag chooses between the two forms. A value beginning `http://` or `https://` is fetched, and
anything else is opened from disk. A value carrying any other scheme is refused as unsupported.

A flag was rejected as making the operator restate what the value already carries.

The classification is a prefix test on `http://` and `https://`, not "does this value parse as
having a scheme". Planning research found the looser test wrong: `urlsplit("C:/vocab/skos.ttl")`
reports a scheme of `"c"`, so a Windows path would be sent down the network path. The refusal of
other schemes therefore applies only to a parsed scheme longer than one character, which is what
keeps a drive letter a path (`research.md` R3).

Refusing an unrecognised scheme, rather than falling through to the filesystem, is the one place
this spec adds a check rather than removing one, and it is not a guard against operator error. A
value like `ftp://example.org/vocab.ttl` is a clearly stated intention that this feature does not
serve. Handing it to the filesystem produces "no such file or directory: ftp://example.org/vocab.ttl",
which is true, useless, and points the operator at the wrong problem. Naming the real reason costs
one branch.

**ADR:** none — the classification rule is sealed inside `SourceResolver.classify`, and the Windows drive-letter trap is recorded at the code that avoids it.

### D8 — Retrieval is assumed to need no new runtime dependency

The package's runtime dependencies are Django, `rdflib` and `defusedxml`. Article VII asks for a
stated justification before a fourth, and the standard library covers fetching bytes over HTTP for
one call site.

This is recorded as an assumption rather than a decision because it is a planning question, and it
has one real constraint attached: the bytes must reach the existing safety scan before anything
parses them, so handing a URL straight to `rdflib`'s own remote parsing is not available — that
would skip the scan `UnsafeRdfXmlError` and `UnsafeJsonLdError` exist to raise. Whatever fetches
must return bytes to the path a local file already takes.

**ADR:** none — an assumption that held. No dependency was added, so there is nothing for a future engineer to relitigate.

### D10 — A fetched document's identifiers resolve against the address it came from

Found during planning research, after the approval of the specification, and it corrects text drafted here rather than
anything the maintainer approved.

`rdflib` resolves relative identifiers against the base URI, and the base URI is wherever the
document was read from. Published SKOS routinely uses relative forms — `<>` for the scheme,
`<concept-a>` for a concept — so the choice is load-bearing. Measured on the project's own rdflib,
the same bytes give `file:///tmp/tmpa1b2c3/concept-a` when parsed from a temporary file and
`https://example.org/concept-a` when parsed with the publisher's address as base.

The first is wrong in a way this package cannot tolerate. Article IX makes a concept's URI its
identity, #49 built every matching path on the identifier a publisher assigned, and a temporary
directory name is neither stable across runs nor meaningful to any other system. A re-import would
create a second copy of every concept rather than updating the first.

So the fetch is not merely "download, then import the file". The address has to travel with the
bytes into the parse. `rdflib.Graph.parse` takes `publicID` for exactly this, which means
`SkosGraph.from_file` gains an optional base-URI argument threaded through `SkosImporter` and
`import_skos`. It defaults to today's behaviour, so no existing caller changes and a local file
still takes its base from its own location, which is #50's D13 and stays true.

This is the one place the feature touches the exchange layer, and the spec's "adds no import
behaviour" line survives it: what a source *means* is unchanged, and what is added is the ability
to tell the reader where a source came from when the reader cannot work it out for itself.

The same keyword also decides what a refusal calls the source, which the design review caught. Every
`SkosImportError` in `from_file` names `str(path)`, and `SkosImporter.run` builds `source_label` from
the same value, so without this a fetched document's every refusal — not found, unsupported
serialization, unparsable, ambiguous scheme, undetermined scheme — would name a temporary file that
no longer exists by the time the operator reads the message. Both take `base_uri or file`, which is
today's value whenever no base URI is given. FR-014 asks for a refusal that names the source, and
this is where that is delivered rather than in the fetch.

SC-002 was amended in the same pass. As approved it required a URL import and a disk import of
identical bytes to produce identical records, which is precisely false for a relative-URI document
and false in the direction where the URL form is the correct one. It now requires the publisher's
URIs either way, and identical results only where the identifiers are absolute.

**ADR:** docs/adr/0006-a-document-identity-comes-from-where-it-was-published.md

### D15 — `build_opener` does not give an http/https-only opener; `OpenerDirector` built by hand does

Found implementing T008. `research.md` R3 and `plan.md` "Source resolution" both name
`urllib.request.build_opener(HTTPHandler, HTTPSHandler, HTTPRedirectHandler, HTTPErrorProcessor)`
as the opener that carries no handler for any scheme but http/https, so a redirect onto `ftp`
fails before a connection is attempted. Built exactly as written and inspected
(`opener.handlers`), it still carries a live `FTPHandler`, `FileHandler`, `DataHandler` and
`UnknownHandler` — `build_opener`'s own docstring says why: "If any of the handlers passed as
arguments are subclasses of the default handlers, the default handlers will not be used," and it
always adds its own defaults for every default class not matched that way. None of the four
handlers named override `FTPHandler`.

Confirmed the consequence directly, once as a spike and once as this task's own failing test: a
`SourceResolver` fetch of a stub URL that 302-redirects to `ftp://10.255.255.1/vocab.ttl` (a
non-routable address, chosen so a real connection attempt would hang rather than fail
immediately) took 2.0s — the fetch's own socket timeout — meaning `FTPHandler.ftp_open` really
ran and really opened `ftplib`'s connection. That is the exact real network call this feature's
one security-motivated check exists to prevent (plan.md "Design", Article V), made worse by
`build_opener` supplying it silently.

The opener that matches the stated design is `OpenerDirector()` with only
`HTTPHandler`, `HTTPSHandler`, `HTTPRedirectHandler` and `HTTPErrorProcessor` added via
`add_handler(...)`, bypassing `build_opener`'s default-class merging entirely. That opener alone
returns `None` from `.open()` for an unhandled protocol instead of raising (`OpenerDirector._open`
falls through to an empty `unknown_open` chain and returns nothing), so `UnknownHandler` is added
too — its `unknown_open` only raises `URLError('unknown url type: ...')`, never opens a socket.
Confirmed against the same redirect target: `URLError` raised in under a millisecond, not 2s.

**A second, related gap found implementing T010's own failing test.** The same hand-built opener,
still missing `HTTPDefaultErrorHandler`, turns a non-2xx response into `.open()` returning `None`
rather than raising `HTTPError`: `HTTPErrorProcessor.http_response` delegates to
`OpenerDirector.error()`, which calls a chain keyed on `self.handle_error` — empty for both the
`http` and `default` buckets with no `HTTPDefaultErrorHandler` registered — and returns `None`
when nothing in the chain handles it. `_fetch()`'s `with response:` on a `None` then raised
`TypeError`, caught immediately by `call_command("import_skos", <500-status URL>, ...)` in T010's
own test rather than the intended `CommandError`. `HTTPDefaultErrorHandler` opens no connection
of its own — it only turns a completed response's non-2xx status into `HTTPError` — so adding it
does not reopen the hole the rest of this decision closes. Final handler set: `HTTPHandler`,
`HTTPSHandler`, `HTTPRedirectHandler`, `HTTPErrorProcessor`, `UnknownHandler`,
`HTTPDefaultErrorHandler`.

**Revisit if:** a later change to this opener re-introduces `build_opener` for convenience —
`OpenerDirector` + explicit `add_handler` calls has to stay the shape as long as excluding a
scheme's handler is the control.

**ADR:** docs/adr/0007-outbound-fetches-are-restricted-by-removing-handlers.md — corrects a factual claim in `research.md`
R3, `plan.md` "Source resolution" and `tasks.md` T008, which name `build_opener` for this and
should be corrected alongside.

### D16 — The fetch timeout and byte ceiling are set against published vocabularies, not fixtures

**Stage:** verification during implementation, US-2 · **Status:** accepted

T008 landed `_TIMEOUT_SECONDS = 2` and `_MAX_RESPONSE_BYTES = 10 MiB`. `plan.md` and `tasks.md`
both say "one constant, no configuration surface" and name no number, so these were chosen while implementing and were flagged for a maintainer decision in its report.

Both were set to what the tests needed rather than to what the feature is for. The command exists
to vendor a *published* vocabulary, and the published thesauri operators actually point it at fail
on both values: a large vocabulary is commonly serialized per request, so first-byte latency over
two seconds is ordinary rather than a fault, and the widely-vendored thesauri run to tens of
megabytes in RDF/XML. Shipping those numbers would have refused ordinary sources with a message
about a server that had stopped answering.

Raised to **30 seconds** and **50 MiB**. Both still bound what the remote server chooses — a
server that has stopped answering, or one that does not intend to stop sending — which is the
control's stated purpose, and neither is a guard against operator error.

The one test that consumed the real timeout (a non-responding socket) now monkeypatches it to
0.5s, as the byte-ceiling test already did for its own constant. A test's convenience is not a
reason to ship a value that is wrong in production.

**Revisit if:** an operator reports a legitimate source refused by either ceiling, which is the
signal that this should become configurable rather than a larger constant.

**ADR:** no — an internal constant, recorded here.

### D20 — A fetched document's base URI is the address it was served from, not the one typed

**Decided by:** the code review, correctness lens (a correctness finding) · **Files:** `management/sources.py`

`resolve()` returned `base_uri=self.source`, the raw argument, and `_resolve_serialization`
guessed the extension from it. Both now come from `response.url`, the address urllib actually
landed on.

RFC 3986 §5.1.3 makes the final URL the base a relative identifier resolves against, and a
published vocabulary is very often behind a redirecting address — a PURL, a w3id, a `/latest`
alias. Taking the typed address stored every relative identifier under a URI its publisher never
assigned, so a later import from the canonical address created a second copy of the whole
vocabulary: exactly the outcome D10 exists to prevent, reintroduced along a path D10 never
covered. The existing redirect test asserted only on the returned bytes, so nothing pinned which
of the two addresses a redirected fetch reported.

The serialization ladder moves for the same reason and gains something: an extensionless PURL
redirecting to a `.ttl` used to fall through the extension rung to `Content-Type` or a refusal,
and now reads the extension straight off the served address.

Error messages still name `self.source`. An operator who typed an address should be told about
the address they typed, and that is unchanged.

**Revisit if:** a publisher is found whose canonical identity is the alias rather than the target.
The choice would then be per-source and would need an option, which no evidence yet asks for.

**ADR:** no — an RFC-conformance fix inside D10's existing decision, recorded here.

### D21 — A total transfer deadline, because neither existing bound catches a trickle

**Decided by:** the code review, security lens (a security finding) · **Files:** `management/sources.py`

`_TIMEOUT_SECONDS` is a per-socket-read timeout and `_MAX_RESPONSE_BYTES` counts bytes, so a
server that answers continuously but slowly resets the read timeout forever and never approaches
the ceiling. Measured: a stub trickling one byte every 20 seconds was still being read after 65
seconds having transferred 3 bytes, and would never have stopped. ADR 0007 named the byte ceiling
as the answer to a slow server, which was wrong in the one case where slowness is deliberate; the
ADR is corrected in the same change.

`_MAX_TOTAL_SECONDS = 600` bounds elapsed time in the same place the byte ceiling is checked. It
is generous against the same real vocabularies D16 sized the other two against — 50 MiB inside
ten minutes is 85 KiB/s — and it is a stop, not a rate limit. The reachable consequence was a
hung deployment or CI step rather than anything worse, which is why this is a low finding fixed
with one constant and one comparison.

**Revisit if:** a legitimate publisher is found that cannot deliver inside ten minutes. The
constant moves; the bound stays.

**ADR:** no — an amendment to ADR 0007, made in the ADR itself.

## Where the code differs

Checked against the code at the source commit. Each item names the material above (and in [research.md](research.md)) that no longer matches, what the code does instead, and why where history shows it.

### What an import keeps, and the storage it keeps it in

- **The relational tables, and everything built on them, are gone** (006's research R4, R5 and R6; 006's D1, D2, D4, D17, D25, D26, D27, D34, D38, D45, D46 and D48; 008's research R1 and R6). There is no `Concept`, `ConceptLabel`, `ConceptNote`, `ConceptRelation`, `Collection` or `CollectionMember`, no `Concept.add_label`, no `get_by_uri` or `StaticUriLookupMixin`, and no `static_uri` column. A vocabulary is one `ConceptScheme` row and each concept and collection one `Record` row, each holding every statement published about it in its `data` document (`controlled_vocabularies/models.py`), which `SkosImporter.document` and `SkosImporter.entry` (`controlled_vocabularies/exchange/skos.py`) write. A re-import finds its rows with `Record.objects.in_bulk(..., field_name="uri")` and `ConceptScheme.objects.filter(uri=...)`, and writes each through `save()`. Why: "Store vocabularies, concepts and collections as documents of their published statements" (https://github.com/FAIR-DM/django-controlled-vocabularies/pull/224, fcdfda9), recorded in `docs/adr/0024-a-vocabulary-is-stored-as-documents-of-its-published-statements.md`, which removed about 2,200 lines of `exchange/skos.py` and the 21 reasons a value could be set aside.
- **D1's escrow promise is kept by the document itself.** Every predicate on a subject is kept, notations, mappings and statements outside SKOS included, so the report carries no set-aside bucket and nothing is "unmodelled". The predicate-coverage test of D34 and D46 (`TestEverySkosPredicateIsReadOrReported`) and the normalised bucket of D26 no longer exist, because there is nothing left to read or report.
- **A subject the file places in another vocabulary is left alone and named in `held_elsewhere`** (D16: "a concept that *explicitly* claims a different vocabulary to be set aside"). `SkosImporter.record_nodes` and `claimed_elsewhere` skip it, `ImportReport.held_elsewhere` lists it, and `ReportRenderer` prints it. D50's untyped subject placed in this vocabulary becomes a concept, as D50 decided.
- **A URI held by a record of another kind changes kind** (D43: "detected while reading, not left to a constraint"). Concepts and collections are now one model told apart by `type`, so `SkosImporter.upsert_record` sets the record's type to what the file says now, like the rest of its content.
- **The vocabulary's description is read from its document**, as D21 decided, by the pages (FS-011), not copied to a column.

### Languages

- **No language is matched, substituted, contested or dropped** (006's D2, D25, D38 and D48; all of 007's research and 007's D1 to D17, D19, D20, D24, D27, D28, D34 and D36). `SkosImporter.entry` writes each literal's `@language` exactly as published, and nothing in `controlled_vocabularies/exchange/` reads `settings.LANGUAGES`. `LanguageMatcher`, the language account, `NormalizedReason.LANGUAGE_SUBSTITUTION`, the variant contest and its losers' reason are gone. Why: https://github.com/FAIR-DM/django-controlled-vocabularies/pull/224 rewrote 007's specification as "Import keeps every published language" and ADR 0024 records it: "Matching a published language tag against the site's `LANGUAGES` added a further layer of rules, and some of them stored a value under a language other than the one it was published in."
- **The glossary terms of 007's D11 are gone.** `CONTEXT.md` defines no base language, variant or substitution, since nothing uses them.
- **D10's "no compatibility path is owed" no longer holds.** 0.1.0 was published with the relational tables, and a site upgrading imports its vocabularies again (`docs/how-to/upgrade-from-0-1-0.md`, FS-007).

### A record's name

- **An import never refuses or sets aside a record for its name** (006's D17; 007's D49, D52, D56, D58, D59, D65, D69 and D71). There is no `VALUE_TOO_LONG`, `NO_PREFERRED_LABEL` or `VOCABULARY_NAME_UNUSABLE`, and no name-selection code in the import. A row's `pref_label` is copied from its document on every save: the preferred label in the vocabulary's default language, else the first in any language, cut to its column, and empty when it has none (`Resource.save`, the base of both models, FS-001). A concept with no preferred label in the default language is created.

### The vocabulary a file declares, and its default language

- **A new vocabulary's default language is the commonest language of its records' preferred labels, or `LANGUAGE_CODE`** (006's D4: "the language the vocabulary declares itself in, otherwise the language most of its preferred labels use"; 007's D9 and D45). `SkosImporter.upsert_scheme` reads no language the vocabulary declares for itself, and counts tags exactly as published, so `de-AT` and `de-at` are counted apart. An existing vocabulary, or one passed as `scheme=`, keeps its own, as 006's D18 decided; there is no report entry for a frozen default language (006's D22).
- **A file declaring more than one vocabulary is refused unless a target is named, and is refused even then** (006's D19: the vocabulary the file's own concepts belong to is imported, and "a named target always decides"). `SkosImporter.declared_scheme` refuses `VOCABULARY_AMBIGUOUS` when no target is named; with a target, every declared vocabulary other than the target is `VOCABULARY_TARGET_MISMATCH`, so a file declaring the target and another is refused. 006's rewritten specification asked for a file declaring several to import when the caller names one; that is spec FS-005 US-13.
- **The refusals of 007's D57 and D68 are gone**: `FatalReason` has six members, `MISSING_IDENTITY`, `REFUSED_IDENTITY`, `IDENTIFIER_TOO_LONG`, `VOCABULARY_UNDETERMINED`, `VOCABULARY_TARGET_MISMATCH` and `VOCABULARY_AMBIGUOUS` (`exchange/report.py`).

### Running an import again

- **A record held by another vocabulary moves when the file places it in this one, and is otherwise left alone** (006's D42: reassignment "is never a side effect of reading a file"; 006's rewritten specification: such a record "moves into the vocabulary being imported and takes a new slug there"). `SkosImporter.run` moves a held record whose subject the file places in this vocabulary with `skos:inScheme`, `skos:topConceptOf` or `skos:hasTopConcept`, clearing its slug so `save()` makes one unused there, and names any other in `held_elsewhere`. The difference from the rewritten specification is recorded for a ruling.
- **`absent_from_source` lists the URIs of the vocabulary's records the file did not mention**, read from `scheme.records` after the run, as D41 required; there is only the `uri` column to read.
- **D20's deferred removals are built.** `test_a_reimport_replaces_the_statements_of_a_record_it_matches` checks that a dropped alternative label and a dropped link are gone, since the document is replaced whole.

### Slugs and addresses of imported records

- **A slug is made once, from the URI, by the model, and never made again** (006's D6 and D39; 007's D18, D33, D38, D39, D41 to D44, D46, D47, D50, D51, D53, D54, D61 to D63, D66, D70 and D72). `Resource.save`, the base of `ConceptScheme` and `Record`, makes a slug from the URI's fragment or last path segment, else from `pref_label`, with `Resource.unique_slug` adding a numeric suffix, only when the row has none (`controlled_vocabularies/models.py`, FS-002). The import sets no slug, except clearing a moved record's. There is no `slug_is_manual`, `set_slug`, `unique_slug_for_identifier`, `taken_slugs` mechanism or `EMPTY_SLUG` reason. D35's rule, that an address comes from the published identifier and never from a translated name, is what the code does.
- **D33 and D48's identity-anchoring label is gone** with the language matching it guarded.

### Relations

- **Links are stored as the file stated them, in the document of the subject that stated them** (006's D29, D30, D37 and D40). Nothing reconciles broader against narrower or against related, nothing skips a self-referential link, and no inverse is stored. A record's links are copied into the `Link` table each time it is saved (`Record.refresh_links`, FS-003), and the pages read both ends from there.

### Collections

- **Collections are reported in `created` and `updated` like any record**, as 006's D32 decided.
- **An ordered collection keeps both `skos:memberList` and `skos:member` as stated** (006's D44: "`memberList` narrows rather than replaces `member`"). `SkosImporter.document` writes `skos:member` entries and the `skos:memberList` sequence side by side; how `member_uris()` reads them is FS-004's.

### Refusals, all-or-nothing runs and the report

- **The refusals and the report are as 006's D3, D7, D8, D13, D51, D52 and D55 describe**, less the set-aside and normalised buckets: `SkosImportFailed` carries `ImportReport.fatal`; `SkosImportError`, `UnsafeRdfXmlError` and `UnsafeJsonLdError` are in `exchange/exceptions.py` and exported from `controlled_vocabularies.exchange`; crafted files stay inside the pair (`TestCraftedFilesStayInsideTheExceptionContract` in `tests/test_exchange/test_skos.py`). A looping `skos:memberList` raises `SkosImportError` from `SkosImporter.document`.
- **007's D60, D64 and D67 are gone** with the set-aside reasons and the model validation the import used to catch.
- **"Set-asides exit zero" (008's D5) now means records left untouched exit zero**: a run that leaves records absent from the source or held by another vocabulary exits zero; only a refusal exits non-zero.
- **The report has a fifth list, `held_elsewhere`**, beside the four 008's D7 renders, and `ReportRenderer` prints its count and each URI after the absent records.
- **008's D22 holds**: `FatalFinding.render` strips `CONTROL_CHARACTERS` from the subject and every placeholder.
- **The created and updated counts count the vocabulary as a record.** `ReportRenderer` prints `len(report.created)` as "records created", and `created` and `updated` include the vocabulary's URI, so a file with seven records reports eight.

### Untrusted input

- **The scans are as 006's D9, D36 and D47 and 008's D19 describe** (`scan_rdf_xml`, `scan_json_ld`, `check_context_value`, `iter_context_values` in `exchange/safety.py`).

### The package's layout, dependencies and performance

- **`skos.py` is one class again** (006's D54: "eight collaborating classes"). `SkosImporter` holds the run, with `import_skos()` as its entry point; the rewrite in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/224 replaced the collaborating classes when the relational tables went.
- **006's D53's concern is met by Django.** The importer reads every subject's row with one `in_bulk(..., field_name="uri")`, which Django splits into batches under the database's parameter limit.
- **The package is managed with `uv`, not Poetry** (006's D10, D11 and D12 run `poetry run`), and `mypy_path = "controlled_vocabularies/"` is still in `pyproject.toml`, as D10 decided. `rdflib` and `defusedxml` are runtime dependencies.
- **The translation sweep is package-wide** (006's D35; 007's D32). `tests/i18n_sweep.py` (FS-014) walks the package, and each module's tests check its own messages (`TestFailureMessagesUseOnlyNamedPlaceholders`, `TestFatalReasonVocabulary`, `TestRefusalMessagesUseOnlyNamedPlaceholders`, `TestImportSkosCommandI18nSweep`). There is no `test_standards.py`.

### Tests and fixtures written while building

- **The test classes these sections name were rewritten with the storage change** (006's D23, D28, D31 and D33; 007's D21 to D23, D25, D26 and D29 to D31; 008's D11, D12 and D14). `TestReportPopulatedByARealRun`, `TestIdempotentReimport` and `TestEverySkosPredicateIsReadOrReported` no longer exist; their ground is held by `TestImportCreatesTheVocabularyAndItsRecords`, `TestReimportUpsertsByUri`, `TestRecordsAbsentFromTheSource` and `TestImportKeepsEveryStatement`. 007's variant fixtures `variants.ttl` and `en-gb-only.ttl` are gone; `declares-de-at.ttl` remains. The relative-URI fixtures of 008's D11 are still built under `tmp_path` (`TestBaseUri`).

### The command, its dry run and its sources

- **Entries print at the default verbosity, and there are no set-aside counts** (008's D6: "Individual entries print at raised verbosity"). `ReportRenderer` prints each absent and each held-elsewhere URI whenever it prints at all; verbosity matters only at 0, as 008's D17 and D23 decided.
- **The command, the dry run and the fetch are as 008's D1 to D4, D8 to D10, D13, D15 to D21 and the second D19 and D20 describe** (`Command`, `DryRun`, `SourceResolver`, `OPENER`, `TIMEOUT_SECONDS`, `MAX_RESPONSE_BYTES`, `MAX_TOTAL_SECONDS`). Two things were added later for `sync_vocabularies` (FS-007) and reach `import_skos` too: the fetch sends an `Accept` header asking for Turtle, RDF/XML or JSON-LD unless the address names a file (`ACCEPT`, `ACCEPT_NAMED_FILE`), and `SourceResolver` can keep fetched documents in a `SourceCache`, which `import_skos` never passes.
- **A refused import of a redirected address names the address it was served from** (008's D20: "Error messages still name `self.source`"; ADR 0006: "A refusal is the one thing that still names the typed address"). `SourceResolver`'s own errors name the typed address, but `SkosImporter.read_graph` and `SkosImporter.run` name `base_uri`, which `SourceResolver.resolve` sets to the served address, so a parse failure or a fatal finding after a redirect names the served one.
- **ADR 0006 names `SkosGraph.from_file`**, which no longer exists; the base URI is threaded through `import_skos()` into `SkosImporter.read_graph`.
