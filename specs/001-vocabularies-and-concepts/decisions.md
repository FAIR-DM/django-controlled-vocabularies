# FS-001 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/001-vocabulary-concepts/decisions.md (the opening, "Self-resolved at specify", "Deferred by design", "Self-resolved at plan", "US-5 — Field metadata i18n + deliberate indexing" and "Pre-merge migration squash"; all but the last are also FS-002's; "Self-resolved during implementation" and the triage of the weakened-test check are FS-002's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/002-multilingual-concepts/decisions.md (the opening, the decisions settled with the maintainer, "Self-resolved at specify", "Deferred by design", the implementation of US-1, US-2, US-3, US-4 and US-7, the triage of the weakened-test check, the review fix that freezes the default language and the review hardening batch; the opening, the decisions settled with the maintainer, "Deferred by design" and the hardening batch are also FS-002's; the implementation of US-5 is FS-002's and of US-6 FS-014's)

Each section below keeps its own numbers. An R-number, D-number or numbered item, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line; a T-number names a task in that specification's task list. The old specifications are named by their numbers: 001 (a vocabulary and its concepts), 002 (names and descriptions in several languages), 005 (concepts keep the identifier they were published under) and 007 (an import keeps every published language). 001 and 002 are now FS-001, save 001's identifier sections and 002's supplied slug, which are FS-002 with 005; their test factories are FS-014 (developing the package); 007 is FS-005 (importing a vocabulary), and the sections of it here are those on how an imported row's slug is made. Where the text names a roadmap item ("roadmap R2", "R4 owns that moment") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research means that section of the same old specification. Issue and pull request numbers are this repository's. A research section and the decisions it points to are in the topic of the same name in [research.md](research.md) and [decisions.md](decisions.md).

## How a concept was first named

From 001.

Ambiguities resolved without escalation while specifying, with the reasoning that makes each
defensible. Decisions the maintainer ruled on live on issue #15; this file carries the fine grain.

> **Superseded in part — 2026-07-24.** 002 (#16) replaced this feature's single-label assumption
> with the multilingual label/note model. §1 below is struck and forward-tagged in place; the
> `Concept.label` field survives as the default-language preferred label and identity anchor. No
> other decision in this record is affected.

### Self-resolved while specifying

1. ~~**A concept carries one plain preferred label in this slice.**~~ **[Superseded by 002 (#16), 2026-07-24]**
   Ambiguous because full label modelling belongs to sibling #16, yet the identity design derives
   the concept slug from the preferred label, so this slice needs one. Resolved to a single
   default-language label that #16 later grows into the multilingual model. Grounded in the
   intake discussion: the concept slug is "based off of the preferred label of the concept".
   **002 has now landed that multilingual model** (per-language preferred/alternative/hidden
   labels + SKOS notes on `ConceptLabel`/`ConceptNote`). The `Concept.label` field itself survives
   as the required default-language preferred label and identity anchor — only the *one-label*
   framing was superseded.

2. **Notation codes are deferred.**
   Notation is identity-adjacent (a language-independent code), so it was a candidate for this
   slice. Excluded: identity here composes from slugs, and no requirement in this slice consumes
   a notation. First feature that needs it models it.

3. **The URI base address is deployment configuration; the mechanism is left to planning.**
   The spec fixes only the composition rule (base + vocabulary slug + concept slug) and its
   determinism. How the base is configured is not a user-visible property of this feature.

4. **Slug collisions are refused, not auto-disambiguated.**
   Two concepts in one vocabulary whose labels slug identically could be silently suffixed
   (`heat-flow-2`) or rejected. Rejected is the honest behaviour for curated vocabularies: a
   silent suffix mints an identifier the curator never chose, and identifiers are this
   feature's whole point. The curator resolves the wording.

5. **Deleting a vocabulary deletes its concepts.**
   A concept cannot exist outside a vocabulary, and lifecycle/protected-removal is sibling #19.
   Documented as an edge case with a test so the behaviour is explicit, not accidental.

### Deferred by design (recorded so later constitution checks read them as deliberate)

- **Constitution Article IX mechanisms** (lifecycle states, deprecation-not-deletion, PROTECT
  references, upsert-by-URI): deferred to siblings #19 (lifecycle) and the import feature
  (upsert). This slice contains no import and no external references, so the invariants have no
  surface here yet. The identity groundwork (URI as identity, never the database key) IS
  honoured here.
- **Identifier freezing at publish** (constitution Article VIII data contract): the publishing
  feature. All identifiers in this slice are computed and dynamic.
- **Architectural note to land as an ADR (agreed at intake):** the internal storage shape is not
  raw JSON-LD/RDF; RDF serializations are produced only at the import/export boundary. To be
  authored when the boundary features arrive, or earlier as a docs change.

### Self-resolved while planning

Full rationale in `research.md` (R1–R8). Headlines:

- **R1/R6** URI is a computed property (not stored); lookup by URI parses the path — a stored/frozen
  URI column waits for the publishing feature.
- **R2** base address = one Django setting `CONTROLLED_VOCABULARIES_BASE_URI` with a default, read in
  a thin `conf.py`; no settings framework.
- **R3** slugs via `slugify(allow_unicode=True)` so non-Latin labels stay usable; empty-after-slug is
  rejected.
- **R7** factories use `factory_boy` in `tests/`; confirm it ships in `mvp-shared[test]` or add it as a
  test-only dep (US-4 justification) — checked during implementation, before writing.
- **R8** the concept's preferred label is a single `CharField` this slice; #16 grows label storage
  without touching the identity mechanism.

## Names and descriptions in several languages

From 002.

Ambiguities resolved without escalation while specifying, with the reasoning that makes each
defensible. Decisions the maintainer ruled on while the spec was written are summarised first;
the fine grain follows. This file is the durable record of why the spec reads as it does.

### Settled with the maintainer while the spec was written

1. **Identity anchors to the default-language preferred label (evolve #15, do not rebuild).**
   Multilingual labels force the question "which label drives the slug". Chosen: a required
   preferred label in the vocabulary's default language is the anchor; the slug derives from it and
   the URI composes exactly as in #15. Other languages are additive and never touch identity. The
   alternative — decoupling identity into a language-neutral opaque/notation code — was weighed and
   rejected for this slice: it pulls the feature into publishing/identity-freezing territory (R4)
   that #16 does not own.

2. **This supersedes #15's single-`label` decision.** #15 recorded its single label as a deliberate
   deferral to this feature (its `decisions.md` §1, R8). #16 is the legitimate owner and overrides
   it. Nothing is released (repo at 0.0.x, models branch-local, no shared DB), so the change is a
   clean evolution with no data migration.

3. **Default language: app-wide with a per-vocabulary override.** The effective default language is
   the application's configured default (`LANGUAGE_CODE`), overridable per `ConceptScheme`. Reason:
   the package explicitly hosts several independently-authored vocabularies in one instance, which
   will not share one primary language; without the override a German vocabulary in an English
   instance would anchor its identifiers in English. App-wide-only was the considered alternative;
   rejected because the need is already visible in the package's purpose. (US-4, FR-009/FR-011.)

4. **The concept slug is overridable.** It auto-derives from the default-language preferred label
   unless explicitly set; an explicit slug is preserved across later relabels. This removes the
   sharp edge of anchoring identity to a label and, with one mechanism, leaves room for later import
   (R2) to carry an external vocabulary's own slugs unchanged. The live "type label → slug fills in,
   override if you want" UX is roadmap R5; #16 owns only the model-layer rule. (US-5, FR-010.)

5. **Descriptions: the full SKOS documentary note family.** `definition` (primary) plus `scopeNote`,
   `example`, `editorialNote`, `historyNote`, `changeNote`, and a generic `note`, all language-tagged.
   Reason: they are handled identically to labels once the per-language mechanism exists, so the
   marginal cost is near zero, and carrying them all makes the later faithful round-trip (G4) real
   from the start. The minimal alternative (definition + scope note only) was rejected as a false
   economy. (US-3, FR-006.)

6. **Scope of the slug/identity discussion is locally-authored vocabularies only.** Imported
   external pre-published vocabularies keep their source URI slugs — the package never re-derives or
   edits them (they are the published identity). That is import behaviour (R2), out of scope here;
   FR-010's explicit-slug mechanism is what will accommodate it later.

### Self-resolved while specifying

7. **Labels and notes are language-tagged, multi-valued values; preferred label is one-per-language.**
   The issue fixes the cardinalities on the name side ("one preferred name per language, plus any
   number of alternative and hidden names"). Extended the same shape to notes: each documentary note
   type (and the definition) is a language-tagged value that may occur more than once per language,
   because SKOS permits repeated notes and uniform handling is simpler than special-casing single vs
   multi. The spec states cardinality as WHAT (one preferred per language; many for the rest); the
   storage shape is left to planning.

8. **Available languages = the application's configured languages; default = its configured default.**
   No bespoke language registry. `settings.LANGUAGES` is the value set a concept may carry; the
   effective default is `settings.LANGUAGE_CODE` unless a vocabulary overrides it. Standard Django,
   so recorded as an assumption rather than re-specified.

9. ~~**Changing a vocabulary's default language does not retroactively re-slug existing concepts.**
   A slug moves only when its own source label changes (and no explicit slug is set).~~
   **⟶ Superseded by §35 (review fix, 2026-07-24).** The freeze makes the stronger guarantee — the
   default language cannot change at all once concepts exist, so the "changed default language"
   scenario no longer arises. The reasoning below is exactly what the freeze now enforces. Reason:
   retroactive re-slugging would silently rewrite identifiers of concepts a curator may already
   depend on — the opposite of the stability the identity model promises. Documented as an edge case
   with a test so it is explicit, not accidental.

10. **SKOS pairwise label disjointness (S13) is not enforced this slice.** The condition that a
    concept's preferred/alternative/hidden labels within one language be pairwise distinct is a
    validation nicety that adds cross-list checking over three multi-valued sets per language, with
    no consumer yet (no editor, no import). Deferred to a later validation/editor feature and
    recorded as a deliberate omission, not an oversight.

11. **Definition projection/indexing left to planning.** Whether the definition (or which value) is
    projected into an indexed column is a data-model/plan decision. The spec fixes only that the
    value used for preferred-label lookup is indexed (FR-015), inheriting #15's rule that a field
    with a query path is indexed and any queryable-but-unindexed field is a recorded decision.

### Deferred by design (recorded so later constitution checks read them as deliberate)

- **Storage mechanism** for per-language, multi-valued labels/notes (the shared/translated document
  split and any predicate registry the brainstorm leans toward): a planning and implementation
  decision, not fixed by this spec.
- **Publishing / URI freezing** (Article VIII data contract): unchanged from #15 — all identifiers
  here are computed and dynamic while unpublished.
- **Notation codes**: language-independent, no consumer here; first feature that needs it models it.
- **Relations (#17), collections (#18), lifecycle (#19), RDF import/export (R2/R4)**: sibling/later.

### Implementation (US-1)

12. **`add_label` validates through `Model.full_clean()`.** `Concept.add_label` builds an unsaved
    `ConceptLabel`, calls `full_clean()`, then `save()`. **Why**: one call routes both US-1 refusals to
    `ValidationError` — the second-preferred-per-language case via `validate_constraints()` (the partial
    `UniqueConstraint`), and the preferred-in-default-language case via the model's `clean()`. No
    hand-rolled duplicate check that could drift from the DB constraint. **Revisit if**: bulk label
    authoring needs to skip per-row validation for performance (then batch-validate explicitly).

13. **Partial `UniqueConstraint` condition uses the literal `"preferred"`, not `Kind.PREFERRED`.**
    In `ConceptLabel.Meta` the condition is `Q(kind="preferred")`. **Why**: a nested `Meta` class body
    cannot reference its sibling nested `Kind` enum (Python class-scoping), and `ConceptLabel` is not
    yet bound during its own body. The literal equals `Kind.PREFERRED`'s value and is documented inline.
    **Revisit if**: the `Kind` values are ever renamed — the literal must move with them.

14. **`Kind` carries PREFERRED/ALTERNATIVE/HIDDEN now; only PREFERRED is exercised in US-1.**
    **Why**: `ConceptLabel` is the shared label model US-2 builds alt/hidden labels on (data-model.md);
    fixing its full lexical vocabulary once avoids a churn migration. US-1 adds no alt/hidden *helpers*
    (those are US-2). **Revisit if**: US-2 changes the label taxonomy.

### Implementation (US-2)

15. **`add_label` was left unchanged in US-2; only the two readers were added.**
    T006 asked to "extend `add_label` for alt/hidden kinds". Inspecting §12's implementation, no code
    change was needed: `add_label` already builds any-`Kind` row and validates via `full_clean()`, and
    since the only uniqueness is the *partial* `PREFERRED` constraint, alt/hidden rows validate and save
    with no special-casing. Only the docstring was widened to state this. **Why record it**: so the "no
    diff to `add_label`" reads as deliberate, not a skipped task. **Revisit if**: a kind ever needs its
    own uniqueness or normalisation.

16. **A wrong expected value in the T005 hidden-labels test was corrected within T006.**
    T005 asserted `sorted(hidden_labels("en")) == ["heet flow", "heatflow"]`; Python sorts `"heatflow"`
    first (`'a'` < `'e'` at index 1). The list order was the test author's slip, not implementation
    behaviour, so the expectation was fixed in the T006 commit rather than bending the reader. **Why**:
    the correction touches only a test the same implementation authored in T005 (no *pre-existing* test was
    modified); folding it into T006 keeps the red→green story of the fixture honest.

17. **No US-2 migration.** T007 generated none: §14 already baked all three `Kind` values in US-1's
    `0002`, and US-2 added no model fields, so `makemigrations --check` is clean. Per the task's "only
    add a migration if Django reports drift", the step is a verification, not an artifact. **Revisit if**:
    a later story adds a `ConceptLabel`/`Concept` field on this branch before the migrations were squashed ahead of review.

### Implementation (US-3)

18. **T008 tests pass note kinds as plain choice-value strings, not the `ConceptNote.Kind` enum.**
    US-1/US-2 tests reference `ConceptLabel.Kind.PREFERRED`; the US-3 tests instead pass `"definition"`,
    `"scope"`, … as literals. **Why**: `ConceptNote` does not exist at T008, so importing its `Kind`
    would fail at module import and turn every test in the file red at *collection* — erasing the signal
    that only the new US-3 tests are red and the 65 prior tests still pass. Passing the choice values
    keeps the module importable, so the red is a precise `AttributeError` on the missing `Concept`
    methods (`add_note`/`definition`). The literals equal the `Kind` member values chosen in T009.
    **Revisit if**: the `Kind` values are renamed — the literals must move with them.

19. **`ConceptNote.kind` values are the logical names; each carries its SKOS CURIE via a side map.**
    `Kind` values are `definition/scope/example/editorial/history/change/note` (matching the public
    contract's documented `kind ∈ {…}` set), and a module-level `SKOS_CURIE` dict maps each to its
    SKOS predicate CURIE (`skos:definition`, `skos:scopeNote`, `skos:example`, `skos:editorialNote`,
    `skos:historyNote`, `skos:changeNote`, `skos:note`). **Why**: the write contract passes the logical
    kind, not a CURIE, so the stored value is the logical name; carrying the CURIE alongside makes the
    later RDF export a straight kind→predicate lookup (tasks.md US-3 checkpoint) without coupling the
    stored value to RDF syntax. **Revisit if**: a kind needs more than one predicate, or the CURIE
    prefix is made configurable.

20. **`ConceptNote.value` is deliberately UNINDEXED (Article XIII recorded decision).**
    `value` is free documentary prose (`TextField`) with no lookup path in this slice — notes are read
    by fetching a concept's related `concept_notes` and filtering on the auto-indexed FK plus
    `language`/`kind`, never by searching `value`. Indexing free text would cost write/storage for a
    query nobody issues here. FR-015 requires only the *label*-lookup value indexed (that is
    `ConceptLabel`), and #15's rule is "a queryable-but-unindexed field is a recorded decision" — this
    is that record. **Revisit if**: full-text search over note bodies is added (then a dedicated search
    index / `GinIndex` chosen for the search engine, not a plain b-tree).

21. **`add_note` validates through `Model.full_clean()`, mirroring `add_label` (§12).** It builds an
    unsaved `ConceptNote`, calls `full_clean()`, then `save()`. **Why**: one path validates the
    `language`/`kind` choices and the non-empty `value` (and any future note constraint) consistently
    with the label writer, with no hand-rolled checks. Notes carry no uniqueness, so nothing beyond
    field validation trips. **Revisit if**: bulk note authoring needs to skip per-row validation.

### Implementation (US-7)

32. **The duplicate-preferred-per-language refusal gained a `clean()`-level check — the exact
    hand-rolled check §12 avoided — but the partial `UniqueConstraint` stays the integrity backstop.**
    §12 routed the second-preferred-per-language refusal through `validate_constraints()` and warned
    off "a hand-rolled duplicate check that could drift from the DB constraint". US-7 (Article XII,
    FR-010) requires that refusal to carry a *translatable* message with a named placeholder, and a
    constraint's `violation_error_message` is interpolated eagerly (`% {"name": …}`), so it cannot
    yield the lazy `ValidationError(msgid, params={…})` form the standard demands. So `ConceptLabel.clean()`
    now queries for an existing `PREFERRED` row in the same `(concept, language)` and raises the
    named-placeholder error. **Why this is not the drift §12 feared**: the `clean()` query and the
    partial constraint test the *identical* condition (`kind="preferred"`, same `(concept, language)`);
    the constraint is unchanged and still fires on any `save()` that bypasses `full_clean` (e.g.
    factory_boy, §30) — the `clean()` check is a message layer in front of it, not a replacement.
    **Revisit if**: the constraint's condition and the `clean()` query ever diverge — they must move
    together, so keep them adjacent in the model.

33. **The missing-default-language-label message (FR-002) was reworded to name the language, and stays
    keyed to `"label"`; the manual empty-slug message keeps its bare form.** The auto-slug empty guard
    in `Concept.save()` — which fires exactly when the default-language `label` is empty (§27) — now
    raises `ValidationError(_("A preferred label in the default language '%(language)s' is required."),
    params={"language": effective_default_language})` instead of the old slug-worded string. It is still
    keyed to `"label"`, so #15's `test_empty_label_message_is_translatable` and US-2's empty-label test
    (which read `error_dict["label"]`) stay green. The *manual*-branch empty-slug error
    (`"An explicit slug must not be empty."`, keyed to `"slug"`, §27) is left a bare `_()` string with no
    placeholder — it is a slug-provenance error, not the FR-002 anchor requirement, and #15 §9 rules that
    placeholder-free messages need no `params`. **Revisit if**: FR-002 ever needs enforcing on a
    non-empty label that still slugifies to empty (e.g. punctuation-only) as a distinct message.

34. **The `(language, kind, text)` index on `ConceptLabel` was the story's one schema change (migration
    `0006`); everything else is Python-only.** data-model.md fixes this index for the label lookup/search
    path (FR-015); it was absent (the model carried only the ordering tuple and the partial constraint),
    so it was the sole `makemigrations` output. `ConceptNote.value` is confirmed **unindexed** (§20) and
    the reinstated `test_standards.py` now asserts it, alongside walking all four models' `_meta` so any
    future field inherits the metadata + indexing standard automatically. **The US-7 red (T018)** is
    assertion/`KeyError` failures on the message and index gaps (the module imports and 12 metadata
    assertions are already green) — the §18/§24/§28 discipline, isolating US-7 without collapsing
    collection. **Revisit if**: note bodies gain a search path — then a search-engine-specific index
    (not a plain b-tree) is chosen and §20 revisited.

### Before review — triage of the weakened-test check

**The weakened-test check flagged 6 items — reviewed, all benign (no test weakening).**
The project's checks passed before review (lint/typecheck/test/build). The weakened-test check (base `main`) flagged
`deleted_test` on `test_concept.py`, `test_identity.py`, `test_scheme.py`, `test_smoke.py` and
`modified_preexisting_test` on `conftest.py`, plus `deleted_test` on `test_standards.py`. Triage:
- The four `test_*` deletions are the `chore/align-tests` consolidation into `test_models.py` that
  already merged to `main` (PR #27) — they exist on neither `main` nor this branch, so this feature
  deleted nothing (stale-base artifact of the check's run).
- `test_standards.py` was **reinstated** (added) by US-7 (T018, commit e812bfd), not deleted — the
  flag is inverted/stale.
- `conftest.py` is a fixtures module, not an assertion-bearing test; T001 added the multi-language
  settings fixture. Same name-based false-positive class recorded for #15 (its decisions §8).
Independent re-verification on the finished branch, before review: **99 tests collected, 99 passed**, no assertion
removed or weakened. Approved; no fix cycle warranted.

### Review fixes — hardening batch

Applied after the three-lens review (all findings addressed to a clean PR; only the note-size
cap is deferred, with a reason). Test coverage lives in `TestReviewHardening` + the freeze tests.

36. **Manual slug is validated, not just stored (security, medium).** `Concept.save()` now runs
    `validate_unicode_slug` on an explicit slug before persisting, so `set_slug("foo/bar")` or a
    slug with spaces/control chars is refused. It is still stored verbatim (not re-slugified) — but
    a malformed slug would corrupt the composed URI and break `get_by_uri` (Article IX). Since
    `save()` never calls `full_clean()`, the validator is applied explicitly.

37. **The default-language-preferred rule is backstopped at `save()` (correctness/security, medium).**
    The rule "no separate PREFERRED `ConceptLabel` in the effective default language" lived only in
    `clean()`; `.objects.create()`/factories bypass `full_clean`, so a second identity anchor could
    be planted. Extracted to `_reject_default_language_preferred()` and called from both `clean()`
    and `save()`. A cross-table DB constraint against `Concept.label` is not expressible, so this is
    the honest backstop; the one-preferred-per-language rule keeps its partial `UniqueConstraint`.

38. **`choices=settings.LANGUAGES` dropped from the model fields (correctness, low → real packaging
    bug).** Binding the setting as field `choices` froze the maintainer's `LANGUAGES` into shipped
    migration `0002`, so a downstream project with different `LANGUAGES` saw spurious
    `makemigrations --check` drift. The `language`/`default_language` fields now carry no choices;
    language codes are validated at runtime against `settings.LANGUAGES` (`_configured_language_codes`)
    in `ConceptLabel.clean()`, `ConceptNote.clean()`, and `ConceptScheme.save()`. Migration
    regenerated — no language list is frozen. `kind` choices stay (they are not settings-derived).

39. **Read helpers are prefetch-friendly (architecture, medium).** `preferred_label`, `alt_labels`,
    `hidden_labels`, `definition`, and `notes` now iterate the cached related set (`self.labels.all()`
    / `self.concept_notes.all()`) instead of `.filter()`, which bypassed any `prefetch_related`
    cache and forced N+1 on the FR-007 read-by-language path. A bulk caller that
    `select_related("scheme").prefetch_related("labels","concept_notes")` now adds zero queries per
    concept (asserted with `django_assert_num_queries`).

40. **`get_by_uri` matches a '/'-terminated base (security, low).** The prefix test was
    `uri.startswith(base)`, which accepted a sibling path sharing the base as a raw prefix
    (`<base>X/a/b`). Now matches `f"{base}/"`, so only genuinely in-base URIs resolve.

41. **`SKOS_CURIE` removed (architecture, low — YAGNI).** The kind→predicate map had no consumer
    this slice (RDF export is R2/R4); Articles II/III discourage carrying speculative infrastructure
    ahead of its use. It lands with the exporter that first serializes RDF. Supersedes the standalone
    `SKOS_CURIE` mention in §19 — the `Kind` values remain named for their SKOS properties, which is
    all this slice needs.

42. **Deferred: `ConceptNote.value` size cap (security, low/speculative).** Harmless for this
    ORM-only slice (trusted programmatic writes). Flagged for the R5 write layer to impose a
    max length at the request boundary, where untrusted input first arrives — not here.

## The default language

From 002.

### Implementation (US-4)

22. **`effective_default_language` reads `self.default_language or settings.LANGUAGE_CODE` — no
    explicit blank check.** `default_language` is `CharField(blank=True)` whose unset value is the
    empty string, which is falsy, so the `or` short-circuits to the app default without a separate
    `if not self.default_language` guard. **Why**: it matches the exact contract in `data-model.md`
    and keeps the property a one-liner. The US-1 `TestConceptSchemeDefaultLanguage` test (an *unsaved*
    `ConceptScheme()`, no override) still passes because the field default is `""`. **Revisit if**:
    the field ever becomes nullable (`null=True`) — then `None or ...` still works, but the intent
    would be clearer as `self.default_language or settings.LANGUAGE_CODE` unchanged.

23. **US-4 is a genuine field-add migration (`0004`), unlike US-2's no-migration.** Adding
    `ConceptScheme.default_language` is a real schema change, so `makemigrations` produced
    `0004_conceptscheme_default_language.py` (contrast §17, where US-2 added no field and drifted
    nothing). No data move: the override only *decides* which language `Concept.label` already holds,
    so overriding a scheme to `de` means its concepts' `label` field carries the German preferred
    label and the slug derives from it — the identity mechanism from #15 is reused, not rebuilt
    (spec Assumption "identity mechanism preserved"). The branch's migrations are squashed to one before
    review. **Revisit if**: a later story on this branch adds a `ConceptScheme` field before
    the squash.

24. **The US-4 red (T011) fails on the missing field, not a blanked module.** The three tests read or
    pass `default_language`, which does not exist pre-T012, so they fail precisely — an
    `AttributeError` reading `scheme.default_language`, a `TypeError` passing it to `create()` — while
    the module still imports and the prior 71 tests stay green. The no-override test asserts
    `scheme.default_language == ""` first so its red is the missing field, not an accidental pass on
    the already-correct app-default behaviour. **Why record it**: mirrors §18's discipline — the red
    signal must isolate the new story, never collapse the file at collection.

### Review fix — freeze the default language once concepts exist

35. **A `ConceptScheme`'s `default_language` is frozen once the vocabulary has concepts.**
    Raised as a **high-severity** review finding and approved by the maintainer. `Concept.label` holds the
    preferred label in the scheme's *effective default language*; if the default language could be
    changed after concepts exist, every concept's identity anchor would be silently reinterpreted
    (its `label` would no longer be the default-language preferred label) and a `ConceptLabel`
    PREFERRED row could collide with the new default language, breaking the
    one-preferred-per-language invariant. **Fix**: `ConceptScheme.save()` compares the incoming
    `default_language` against the stored value and, when it differs and `self.concepts.exists()`,
    raises a translatable `ValidationError`. Before any concept exists the change is free (nothing
    anchors to it yet); a no-op re-save (same value) never trips the guard. Logic-only — no schema
    change, no migration. Tests: three cases in `TestConceptSchemePerVocabularyDefaultLanguage`
    (free before concepts, frozen after, same-value allowed). Strengthens FR-009 and supersedes §9.
    **Revisit if**: a supported "re-anchor this vocabulary to another language" operation is ever
    wanted — it would need an explicit, deliberate re-slug/migration path, not a silent field edit.

## Field metadata, translation and indexing

From 001.

### US-5 — Field metadata i18n + deliberate indexing

9. **Lazy validation messages via `ValidationError(msgid, params=…)`, not `_(msgid) % {…}`.**
   Article XII wants validation messages translatable with named `%(slug)s` placeholders and the
   msgid static. The obvious `_("… '%(slug)s' …") % {"slug": self.slug}` does *not* work: Django's
   lazy proxy `__mod__` evaluates eagerly (verified — `isinstance(_(...) % {...}, Promise)` is
   `False`), so the message would be a plain, already-interpolated `str` — no longer translatable at
   catalog-load time. Instead the collision errors raise the nested form
   `ValidationError({"slug": ValidationError(_("… '%(slug)s' …"), params={"slug": self.slug})})`,
   which keeps `.message` a lazy `Promise` (the static msgid) and holds the value in `.params`,
   interpolated only at render. `test_standards.py` asserts the msgid is a `Promise`, contains the
   named placeholder, carries the value in `params`, and renders with the real slug — meaningful,
   not tautological. Empty-name/label messages have no placeholder, so a bare `_( … )` string
   suffices. `DoesNotExist` diagnostics in `get_by_uri` stay unwrapped (Article XII developer-facing
   exemption).

10. **Metadata standard enforced by iterating `_meta`, not a hand-listed field set.**
    `test_standards.py` walks `Model._meta.get_fields()` filtered to concrete, editable, non-auto
    fields (`concrete and editable and not auto_created`), so any field added by a later story is
    automatically held to the `verbose_name` + non-empty `help_text` lazy-translatable standard
    without touching the test. Indexing assertions are guards that already held at baseline
    (`slug.unique`, FK `db_index`, the `(scheme, slug)` `UniqueConstraint`); `name`/`label` stay
    deliberately unindexed this slice (no query path — label search belongs to #16), per Article XIII
    and the data-model indexing record.

### Pre-merge migration squash (the maintainer, 2026-07-23)

11. **Squashed the feature's three migrations into one `0001_initial`.** `0001_initial`, `0002_concept`,
    and `0003_*` (metadata) were branch-local and unapplied to any shared DB, so deleting and
    regenerating them is safe regardless of release state (a migration only becomes load-bearing once
    a DB anyone cares about has applied it — never true for a pre-merge feature branch). All were
    schema/metadata-only (no `RunPython`/`RunSQL`), so delete-and-regenerate was the clean mechanism.
    Verified: single `0001_initial` creates both models with full metadata; `makemigrations --check`
    clean; migrate-from-zero via the test DB green (53 passed); ruff/mypy/deptry green. Policy now in
    constitution Article XIII.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### How a concept was first named

- **A vocabulary is stored as two tables holding documents, not as a concept with label and note rows** (001's R8: "`Concept.label` is a plain `CharField`"; its "Superseded in part" note and §1). `controlled_vocabularies/models.py` declares `ConceptScheme` and `Record`, sharing the abstract `Resource`. Every statement is kept in `data`, a record's name is read with `Resource.label()`, and `pref_label` is a copy refreshed from the document by `Resource.name_in_default_language()` on every save. There is no `Concept` model and no `Concept.label`. Why: ADR 0024 (#224), released as 0.2.0. The migrations restarted at a new `0001_initial` with no data migration, and `docs/how-to/upgrade-from-0-1-0.md` tells a site on 0.1.0 to import its vocabularies again (FS-007).
- **Notation codes are kept** (001's §2: "Notation codes are deferred"). A `skos:notation` is a statement in the document like any other and is read with `first_value()` (test `tests/test_models.py::TestDocumentReaders::test_first_value_returns_a_literal_as_text`). Why: ADR 0024, which closed the concern of #181 that an import discarded notations.
- **Deleting a vocabulary deletes its records, as decided** (001's §5). `Record.scheme` is a foreign key with `on_delete=CASCADE` (test `tests/test_models.py::TestRecord::test_deleting_a_vocabulary_deletes_its_records`). A record a consuming model references cannot be deleted (FS-006). Lifecycle states (#19 in "Deferred by design") were never built: the package keeps no lifecycle of its own on a concept, and an `owl:deprecated` statement is kept like any other (`CONTEXT.md`, **Deprecated**).
- **The storage shape is a document of JSON-LD-shaped entries, recorded in ADR 0024** ("Deferred by design": "the internal storage shape is not raw JSON-LD/RDF … To be authored when the boundary features arrive"). A document's keys are CURIEs or full URIs and its entries are `{"@value": …}`, `{"@id": …}` or an embedded node, with no `@context`; RDF is built from a document only when a row is read as RDF (`Resource.to_graph()`, FS-013).
- **The identifier headlines of "Self-resolved while planning" no longer hold**: the URI is stored, not computed, and slugs are made once rather than on every save. FS-002's decisions say what the code does.

### Names and descriptions in several languages

- **The relational label and note models were replaced by the document the research rejected** (002's R1, R2 and R5: `ConceptLabel`, `ConceptNote`, a preferred label in the default language held as a field). Preferred, alternative and hidden labels, the definition and the six notes are entries under their SKOS predicates in `data`, read with `values()` and `label()`. There is no `ConceptLabel`, `ConceptNote`, `add_label`, `add_note`, `preferred_label`, `alt_labels`, `hidden_labels` or `notes` (§12 to §21, §39), no partial constraint `one_preferred_label_per_language` (§13, §30, §32) and no `_reject_default_language_preferred` (§37). Why: ADR 0024 records that sorting published values into fixed places dropped every value with no place (#181), and that the relational shape cost most of the importer.
- **No SKOS label rule is enforced** (§7 and §12: one preferred label per language enforced; §10: disjointness deferred). Two preferred labels in one language are stored as published (`validate_document` checks only the document's shape). Why: ADR 0024, Consequences: "Statements are kept as published, so the package no longer enforces SKOS rules on them."
- **A language tag is not checked against `LANGUAGES`** (R4: "Language values on labels/notes validate against `settings.LANGUAGES`"; §8; §38's `_configured_language_codes`). Any tag is stored as the publisher wrote it, and `Resource.label()` matches a tag without regard to case. Why: ADR 0024, which removed matching against `LANGUAGES` because it stored some values under a language other than the one they were published in.
- **Label search reads a copied column, not an indexed label table** (R6 and §34: an index on `ConceptLabel(language, kind, text)`). `Record.search_text` holds every preferred, alternative and hidden label, one per line, refreshed by `Record.save()`. The model declares no index on it; on PostgreSQL migration 0002 adds trigram indexes for concept search (FS-009). As §20 decided for note bodies, definitions and notes are not searched: they are not in `search_text`.
- **Reading never queries** (§39's prefetch-friendly helpers). Every reading method reads the row's own `data`, so reading names and notes of many records adds no query per record.
- **`get_by_uri` is gone** (§40). A row is looked up with `objects.get(uri=...)` (FS-002).
- **The validation messages of §32 and §33 are gone with the rules they reported.** The model's only validation messages are `validate_document`'s.
- **The note-size cap stays unbuilt** (§42, deferred to a write layer). `data` has no size limit, and no page writes a document: the pages that created and edited vocabularies were removed (ADR 0024), and authoring through a page is set aside (`GOALS.md` G1).
- **The supersession annotations of R8 are history.** 001's own files carried the strikethrough and forward tags quoted in the topic above; both old folders are replaced by this specification.

### The default language

- **The default language is required on the vocabulary, with no application-wide fallback when a row is read** (002's §3: "app-wide with a per-vocabulary override"; R4 and §22: `default_language` with `blank=True` and `effective_default_language` falling back to `LANGUAGE_CODE`). `ConceptScheme.default_language` is a `CharField` without `blank=True`, and `Record.default_language` reads its vocabulary's. `LANGUAGE_CODE` is read only by the import, for a vocabulary it creates whose records' preferred labels carry no language (`SkosImporter.upsert_scheme`, FS-005). Why: ADR 0024; the old 002 specification was rewritten to match ("The default language is the vocabulary's").
- **The default language is not frozen once a vocabulary has records** (§35; §9's struck reasoning). `ConceptScheme.save()` has no such guard. A changed default language changes no URI or slug, because both are fixed when a row is first saved (`Resource.mint_identity()`, FS-002), and each record's `pref_label` follows it when that record is next saved. The freeze protected a slug derived from the default-language label, and that derivation is gone (ADR 0024).
- **No test checks that a vocabulary without a default language is refused when cleaned.** The field is required, so `full_clean()` refuses one; the missing test is recorded for FS-001 US-7.

### Field metadata, translation and indexing

- **The metadata standard is walked as §10 describes, from another file.** `tests/test_models.py::TestFieldMetadata::test_every_field_has_a_translatable_verbose_name_and_help_text` walks the concrete, editable, non-auto fields of `ConceptScheme`, `Record` and `Link`. `tests/test_standards.py` no longer exists.
- **No test asserts an index or a constraint** (001's §10: "Indexing assertions are guards that already held at baseline"; 002's §34: `test_standards.py` asserts `ConceptNote.value` unindexed). The model's indexes and constraints are the unique `ConceptScheme.slug`, the unique `uri` of both models, `Record.scheme`'s foreign-key index, `unique_record_slug_per_scheme` and `record_scheme_type_label` (`Record.Meta`); nothing asserts any of them.
- **The lazy, placeholder form of §9 is used by `validate_document`, and nothing tests it.** `validate_document` raises `ValidationError(_("The value of '%(predicate)s' …"), params={"predicate": key}, code="document_bad_entries")`. The slug-collision messages §9 was written for are gone, because a collision is resolved by a suffix (FS-002). No test asserts that the message stays lazy or carries the predicate in `params`, and the translation sweep in `tests/i18n_sweep.py` is not run over `models.py`.
- **The migrations restarted again with 0.2.0** (001's §11 squashed three into `0001_initial`). ADR 0024 restarted them at a new `0001_initial`; there are now `0001_initial`, `0002_indexed_concept_search` and `0003_record_links`.
