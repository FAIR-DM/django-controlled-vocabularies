# FS-003 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/003-relationships-between-concepts/decisions.md (all of it: the opening, the points settled with the maintainer, the self-resolved points while specifying and planning, how the work was built, the points before review and the escalations)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line. The old specifications are named by their numbers: 001 (a vocabulary and its concepts), 002 (names and descriptions in several languages), 003 (relations between concepts) and 004 (collections). 001 and 002 are now FS-001, 003 is FS-003 and 004 is FS-004; where the text names one of them in its old "FS-0NN" form, the prefix is dropped so it cannot be read as a new number. The FR numbers are those of 003's specification as it was first written, before it was rewritten to the storage of ADR 0024, so they do not match its requirements at the source commit (see "Where the code differs" below). Where the text names a roadmap item ("R1", "R5", "R2/R4", "R3-consume") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research ("`research.md` R3") means that section of the same old specification. A file the text names beside it (`plan.md`, `data-model.md`) belonged to the old specification's own folder. Issue and pull request numbers are this repository's. The text describes the relational models first built (`Concept`, `ConceptRelation`, `ConceptLabel`); what the code does now is in "Where the code differs" below.

## Relations between concepts as first built

From 003.

Self-resolved ambiguities from when the spec was written. Each is defensible from grounding (issue #17,
CONTEXT.md, `docs/brainstorm.md`, the constitution) or from the integrity set the maintainer agreed
while the spec was written. Anything that could not be defensibly settled then was escalated to the
maintainer, not recorded here.

### Settled with the maintainer while the spec was written

- **Integrity set.** Enforce: reject self-relations; reject duplicates (same pair + type, incl.
  mirror-image `related`); enforce broader/related disjointness. **Do not** enforce acyclicity in
  the broader hierarchy — deliberate non-guarantee this slice. Confirmed by the maintainer.
- **ORM-only, admin deferred.** Corrected the intake framing: #15 and #16 both landed
  programmatic-only with all editing surfaces (incl. Django admin) deferred to R5. #17 follows that
  precedent — relations through the ORM only; admin/editor UI is R5. Confirmed by the maintainer.

### Self-resolved while specifying

- **Disjointness is checked at direct adjacency, not transitively.** SKOS's formal rule is
  related ⟂ broaderTransitive, but transitive enforcement needs the hierarchy traversal this slice
  deliberately omits (the cycle deferral). Scoping disjointness to directly-asserted broader/narrower
  pairs keeps it O(1)-ish and consistent with that deferral. Defensible: the two deferrals share one
  reason (no traversal this slice). Recorded in the spec (FR-008, Assumptions, Edge Cases).

- **Relations are intra-vocabulary; cross-scheme links are refused.** CONTEXT.md defines Relation as
  an "intra-vocabulary link" and Mapping as the cross-vocabulary mechanism that "lives in the JSON
  document, not the relation M2M." The issue says "concepts *within a vocabulary*." So both endpoints
  of a relation must share a `ConceptScheme`; a cross-scheme relation is refused (FR-009). Not a new
  decision — reading the grounding.

- **Stored relationship types = {broader, related}; narrower derived.** Per `docs/brainstorm.md`
  ("persist broader, read narrower back; normalise the symmetric related to one row"). The spec
  states the behaviour (FR-002, FR-003) and leaves the storage shape to planning.

- **Goal link G4 honoured as claimed.** The issue footer claims Serves: G4. The relation graph is
  part of what a managed vocabulary must export losslessly, so G4 (faithful round-trip) is a
  defensible anchor. Kept as the cited goal; not re-litigated.

### Self-resolved while planning

- **Storage: one `ConceptRelation` through model, canonical direction stored, inverse derived.** Per
  `docs/brainstorm.md`. One row per hierarchy edge (`source skos:broader target`); `narrower` is the
  read from the `target` side; `related` canonicalised to one PK-ordered row. Rejected: per-type M2M
  fields, both-direction storage, tree libraries (no polyhierarchy). Full reasoning in `research.md`
  R1–R2. **Revisit if:** the RDF exporter (R2/R4) needs a different persisted shape.

- **Integrity split: DB constraints where a single table expresses them, `clean()`+`save()` where it
  spans rows.** Unique `(source,target,kind)` (duplicate) and `CheckConstraint(~Q(source=target))`
  (self) are DB-level; disjointness (unordered pair, two kinds) and same-scheme (two tables) are
  `clean()` with a `save()` backstop, because `create()`/factories bypass `full_clean()` (the #15/#16
  pattern). `research.md` R3.

- **`ConceptRelation` FKs use `on_delete=CASCADE`.** An edge is not consumer data; it is meaningless
  without both endpoints. Article IX's `PROTECT`/deprecation governs *consumer references* to a
  concept and concept *retirement* (#19), not the relation edges themselves. `data-model.md`.
  **Revisit if:** #19 introduces a reason to retain dangling edges (it should not — deprecation keeps
  the concept row).

- **Read API is explicit methods, not a public M2M descriptor.** `broader`/`narrower`/`related` have
  three different read shapes (directional, inverse-directional, symmetric-spanning-both-columns) that
  one Django M2M accessor cannot express cleanly; explicit methods match #16's surface. `research.md` R4.

### During implementation — how the work was built

- **The build was done in one sequence on the branch, not as one worktree per story.** The five stories
  share one `models.py` + one migration (no parallelism to isolate), so the ordered task list was
  implemented directly on the branch, test-first, with the automated verification and weakened-test
  checks run before an independent review. **Revisit if:** a future feature
  in this repo splits cleanly into parallel independent stories — then build each story in its own worktree.

### Before review

- **Weakened-test check flags triaged and cleared (additive-only).** The weakened-test check flagged four modified
  test files (`tests/test_models.py`, `tests/test_factories.py`, `tests/test_standards.py`,
  `tests/factories.py`). Inspected: every change is an **addition** — new test classes
  (`TestBroaderNarrower`, `TestRelated`, `TestGraphIntegrity`), new factory/helper, new standards
  tests — plus two non-test edits (a widened import and the `ALL_MODELS` list gaining
  `ConceptRelation`). No pre-existing test function was modified, weakened, skipped, or deleted; no
  assertion was removed. Approved (a coarse file-level flag on a legitimate extension). The coverage
  extension is the intended shape for a story that adds a model to an existing suite.

- **Migration: single file, no squash needed.** The branch introduces exactly one migration
  (`0003_conceptrelation`). Migrate-from-zero reaches the final state and `makemigrations --check` is
  clean.

- **ADR graduation: none.** This repo records design in `docs/brainstorm.md` + the feature's
  `research.md`/`decisions.md`, not in a `docs/adr/` tree (none exists). Every decision here
  (canonical-direction storage, integrity placement, CASCADE-vs-Article-IX, explicit-method API) is
  already recorded in those docs, so none meets the "non-obvious AND not already recorded" ADR bar,
  and introducing the repo's first ADR mid-feature is unwarranted.

### Escalated to the maintainer

- None beyond the two points settled with the maintainer above. The remaining scope was settled by grounding.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Relations between concepts as first built

- **A relation is a link entry in the stating record's document, not a `ConceptRelation` row** (R1, R2; "Stored relationship types = {broader, related}; narrower derived"; "Storage: one `ConceptRelation` through model"). A concept states `skos:broader`, `skos:narrower` and `skos:related` as `{"@id": …}` entries in its `data` document, exactly as its publisher stated them, and `Resource.linked_uris()` reads them (`controlled_vocabularies/models.py`). There is no `ConceptRelation`, no `kind`, and no canonical direction: a file that states only `skos:narrower` keeps `skos:narrower` in the broader concept's document, and nothing rewrites it as `skos:broader` in the other's. Why: ADR 0024 (#224), released as 0.2.0, which replaced the seven relational tables with two tables holding documents of published statements.
- **The other end of a link is still read rather than stored, from both directions.** Nothing writes an inverse statement. A concept's page shows, beside the links its own document states, the links other concepts of its vocabulary state to it, turned round: `skos:broader` read as `skos:narrower`, `skos:narrower` as `skos:broader`, and `skos:related` as `skos:related` (`PropertyRows.INVERSES` and `PropertyRows.inferred_links`, `controlled_vocabularies/ui/rows.py`). A developer finds the same records with `RecordQuerySet.linking_to()`.
- **`related` is not canonicalised to one row** (R2). A related link stated from both ends is two statements, one in each document; the page shows each concept once on the other's page (`PropertyRows.entries` leaves out an inferred URI the record already states).
- **None of the integrity set is enforced** (the integrity set settled with the maintainer; R3; "Disjointness is checked at direct adjacency"; "Integrity split"). There is no `CheckConstraint(~Q(source=target))`, no `UniqueConstraint(source, target, kind)`, no disjointness check and no same-vocabulary check. A self link, a duplicate link and a pair stated both broader and related are stored as stated, and `validate_document` checks only a document's shape. The `Link` table carries no unique constraint, so a link stated twice gives two rows (ADR 0025). Why: ADR 0024, Consequences: "Statements are kept as published, so the package no longer enforces SKOS rules on them."
- **A link across vocabularies is kept, not refused** ("Relations are intra-vocabulary; cross-scheme links are refused"). A link to a concept of another vocabulary, or to a URI no record of the site holds, is stored like any other, and a page links it to the record's page when the site holds it (`PropertyRows.link`). Only the inverse stays within a vocabulary: `PropertyRows.inferred_links` reads links whose source is a concept of the page's own vocabulary. `CONTEXT.md` now defines **Relation** as stored "as links in the document, as the file stated them".
- **Cycles are still not prevented, and one traversal now exists** ("Cycle prevention (FR-010) is explicitly out"; R3's "Recursive-CTE subtree queries land with the feature that first needs them (subtree-scoped autocomplete, R3-consume)"). Nothing walks the hierarchy when a record is saved. The branch restriction added later walks it with one recursive query over the `Link` table, `RecordQuerySet.in_branch()`, which ends on a cycle because it joins with `UNION` (FS-008, ADR 0027).
- **The links are copied into a `Link` table, and its index replaces R6's** (R6: "one explicit `Index(target, kind)`"). Each top-level link entry of a record's document is copied into a `Link` row (`source`, `predicate`, `target`), rebuilt on every save that writes `data` (`Record.save`, `Record.refresh_links`). The table carries one composite index, `link_target_predicate` on `(target, predicate)`, beside the index of the `source` foreign key. Why: ADR 0025 (#229), which measured the pages reading every document at 1.7 to 5.6 seconds on a vocabulary of 37,840 concepts.
- **The read API is `linked_uris()` and `linking_to()`, not `broader()`, `narrower()`, `related()` and the write helpers** (R4; "Read API is explicit methods"). There is no `add_broader`, `add_related`, `remove_broader` or `remove_related`: a link is written by editing the document and saving the record. `Resource.linked_uris(curie)` returns the links a record states under one predicate, and `RecordQuerySet.linking_to(uri, *curies)` the records that link to a URI. ADR 0024 lists the old helpers among what was removed.
- **`on_delete=CASCADE` survives on `Link.source` only** ("`ConceptRelation` FKs use `on_delete=CASCADE`"). A record's `Link` rows are deleted with it. `Link.target` is a URI, not a foreign key, so deleting the record a link names leaves the link in the stating document and its row in place, and the page then shows the URI. A record a consuming model references cannot be deleted (FS-006).
- **No new runtime dependency is still true of relations** (R5). The import later declared `rdflib` as a runtime dependency for reading files (FS-005); nothing about relations depends on it.
- **The migration and the tests named are gone** (the points before review). Migrations restarted at a new `0001_initial` with 0.2.0 (FS-001); `0003_record_links` now creates the `Link` table and builds the rows of records already held (`build_links`). `TestBroaderNarrower`, `TestRelated`, `TestGraphIntegrity` and `tests/test_standards.py` no longer exist; relations are tested by `tests/test_models.py::TestRecordLinks`, `TestRecordQuerySet` and `tests/test_ui/test_rows.py::TestPropertyRowsInferredLinks`, and field metadata by `tests/test_models.py::TestFieldMetadata`, which walks `Link`'s fields.
- **The repository now records design in ADRs** ("ADR graduation: none … not in a `docs/adr/` tree (none exists)"). `docs/adr/` holds ADRs 0001 to 0029; the storage of links is ADR 0024 and 0025. `docs/brainstorm.md`, cited as the starting point throughout, was removed from the repository (bf19dbc).
- **There is still no editing surface** ("ORM-only, admin deferred"). No page or admin writes a link; authoring vocabularies through a page is set aside (`GOALS.md` G1).
- **The spec text these sections cite was rewritten.** 003's specification at the source commit describes links kept as published (its FR-006 to FR-008 say the package MUST NOT refuse a self link, a duplicate, a broader and related pair, or a link to another vocabulary), so the FR-006 to FR-010 cited above and in [research.md](research.md) name requirements of its first version that the rewrite replaced.
