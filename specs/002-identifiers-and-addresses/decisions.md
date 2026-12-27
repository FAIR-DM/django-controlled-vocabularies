# FS-002 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/001-vocabulary-concepts/decisions.md (the opening, "Self-resolved at specify", "Deferred by design", "Self-resolved at plan", "Self-resolved during implementation", the triage of the weakened-test check and "US-5 — Field metadata i18n + deliberate indexing"; all but "Self-resolved during implementation" and the triage are also FS-001's; "Pre-merge migration squash" is FS-001's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/002-multilingual-concepts/decisions.md (the opening, the decisions settled with the maintainer, "Deferred by design", the implementation of US-5 and the review hardening batch; all but the implementation of US-5 are also FS-001's, which holds the rest of the file save US-6's implementation, FS-014's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/005-concepts-keep-identifier/decisions.md (all of it)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/007-import-keeps-published/decisions.md (the opening, and D18, D35, D39, D41, D42, D43, D44, D46, D47, D50, D51, D54, D61, D62, D63, D66, D70 and D72, on how an imported row's slug is made; the opening is also FS-005's, which holds the rest of the file)

Each section below keeps its own numbers. An R-number, D-number or numbered item, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line; a T-number names a task in that specification's task list. The old specifications are named by their numbers: 001 (a vocabulary and its concepts), 002 (names and descriptions in several languages), 005 (concepts keep the identifier they were published under) and 007 (an import keeps every published language). 001 and 002 are now FS-001, save 001's identifier sections and 002's supplied slug, which are FS-002 with 005; their test factories are FS-014 (developing the package); 007 is FS-005 (importing a vocabulary), and the sections of it here are those on how an imported row's slug is made. Where the text names a roadmap item ("roadmap R2", "R4 owns that moment") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research means that section of the same old specification. Issue and pull request numbers are this repository's. A research section and the decisions it points to are in the topic of the same name in [research.md](research.md) and [decisions.md](decisions.md).

## Identity and slugs before external identifiers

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

### Self-resolved during implementation (US1)

6. **`conf.DEFAULT_BASE_URI = "http://localhost:8000/vocabularies"`.**
   R2 mandates a default but leaves the value to implementation. Chose a localhost placeholder
   rather than reusing the `https://example.org/...` spec example: it signals "configure me for a
   real deployment" and keeps the package usable standalone (Django dev-server convention). The
   test suite pins its own `CONTROLLED_VOCABULARIES_BASE_URI` so URI assertions never depend on this
   default. README documentation of the default is T012's job (not in this task set).

7. **Slug collisions surface as `ValidationError` via an explicit pre-save check.**
   R4 says a colliding slug is "refused ... surfaces as a validation error, not auto-suffixed", but
   the DB `unique=True` constraint alone would raise `IntegrityError` (and break the test
   transaction). Added an explicit `ConceptScheme.objects.filter(slug=…).exclude(pk=self.pk).exists()`
   check in `save()` that raises `ValidationError` before hitting the DB, keeping `unique=True` as the
   integrity backstop. Honest, minimal, and matches R4's stated behaviour. The same pattern will
   apply per-scheme for `Concept` in US2.

### Before review — triage of the weakened-test check

8. **Weakened-test check flag on `tests/settings.py` — reviewed, approved (not a test weakening).**
   The check for weakened tests, run before review, flagged `tests/settings.py` as a
   `modified_preexisting_test` because the filename contains "test". It is a Django settings
   module, not a test-suite file. The only change vs `origin/main` appends
   `CONTROLLED_VOCABULARIES_BASE_URI = "https://example.org/vocabularies"` (US-1, needed for
   deterministic URI-composition assertions). No test assertion was modified, deleted, or
   weakened. Approved (legitimate change recorded here). The heuristic's
   name-based match on a settings module is a known false positive (scope the matcher to `test_*.py`/`*_test.py`, not any path containing
   "test").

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

## The slug a developer supplies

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

### Deferred by design (recorded so later constitution checks read them as deliberate)

- **Storage mechanism** for per-language, multi-valued labels/notes (the shared/translated document
  split and any predicate registry the brainstorm leans toward): a planning and implementation
  decision, not fixed by this spec.
- **Publishing / URI freezing** (Article VIII data contract): unchanged from #15 — all identifiers
  here are computed and dynamic while unpublished.
- **Notation codes**: language-independent, no consumer here; first feature that needs it models it.
- **Relations (#17), collections (#18), lifecycle (#19), RDF import/export (R2/R4)**: sibling/later.

### Implementation (US-5)

25. **`slug_is_manual` is a boolean flag on `Concept`, not a "slug came from import" enum or a
    nullable override slug.** `save()` re-derives the slug from `label` only when the flag is `False`;
    a `True` flag means the slug is the curator's and is left exactly as stored. **Why**: FR-010 needs
    a single bit — "does the label drive the slug or not" — and a boolean expresses precisely that with
    the least surface. A separate override-slug column would duplicate `slug` and force every reader to
    decide which one wins; encoding provenance as an enum (auto/manual/imported) would pre-build R2
    import semantics this slice does not own. The flag defaults `False`, so every existing and
    factory-built concept keeps #15's derive-on-save behaviour untouched. **Revisit if**: R2 import
    needs to distinguish "manual" from "imported" for audit — then widen to an enum, keeping `False`/
    auto as the default.

26. **`set_slug(value)` stores the value verbatim — it does not re-slugify.** The entry point sets
    `slug = value`, flags it manual, and saves; the non-empty and within-scheme uniqueness checks still
    run (FR-012), but the value is not passed through `slugify`. **Why**: FR-010 acceptance 1 requires
    the slug to be *exactly* what was set, and the same mechanism must later carry an imported
    vocabulary's own URI-path slugs unchanged (spec Assumption "imported vocabularies keep their own
    slugs", R2). Re-slugifying would silently rewrite a curator's or a source's chosen identifier.
    Callers own the responsibility of passing a URL-safe value; the model only guarantees non-empty and
    unique. **Revisit if**: a UI layer (R5) wants to offer "tidy this into a slug" — that belongs in the
    UI, not in `set_slug`.

27. **The empty-slug guard splits by provenance: an auto slug errors on `label`, a manual one on
    `slug`.** In `save()`, when not manual an empty derived slug raises `ValidationError({"label": …})`
    (unchanged from #15 — a bad *label* is the cause); when manual an empty explicit slug raises
    `ValidationError({"slug": …})` (the *slug* the caller set is the cause). **Why**: the error points
    at the field the curator can actually fix, and it keeps the existing US-2 `test_empty_label_is_rejected`
    / message tests (which read `error_dict["label"]`) green — the manual branch is additive and never
    reached by label-derived saves. **Revisit if**: `full_clean`-based validation replaces the hand-rolled
    save checks — then both would surface through the normal field-cleaning path.

28. **The US-5 red (T014) fails on the missing entry point and field, not a blanked module.** The four
    tests call `concept.set_slug(...)` and read `concept.slug_is_manual`, neither of which exists
    pre-T015, so they fail with a precise `AttributeError` while the module imports and the prior 74
    tests stay green. The migration `0005` is generated during T015 so the DB-backed tests can run, but
    committed separately in T016 (mirrors US-4's §23 split). **Why record it**: continues §18/§24's
    discipline — the red must isolate US-5, never collapse collection.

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

## Identifiers a publisher assigned

From 005.

Rationale too long to sit inline in `spec.md`, plus every ambiguity resolved without asking the
maintainer. Each entry states what was unclear, what was chosen, and why the choice is defensible.

### D1 — The identity split: static URI and local URL

**Ambiguous**: a single composed string currently serves as both a record's identity and the address
it would be viewed at. An imported record needs those to differ, because its identity belongs to its
publisher while it still has to be viewable here.

**Chosen**: two named things. The **static URI** is identity, stored, and belongs to whoever
published the record. The **local URL** is this site's own address for the record, always composed
from the site's configured address, the vocabulary's slug, and the record's slug. For a locally
authored, unpublished record the two are the same string, which is why they look like one thing in
the code today.

**Why defensible**: it is the smallest change that lets an imported record be both truthfully
identified and locally viewable, and it matches how SKOS itself treats a concept's URI (a global
identifier, not a site path). Established in the intake discussion, not inferred.

### D2 — Every record has a permanent URI; the column holds it once it turns static

**Ambiguous**: how a permanent URI behaves before the record is published.

**Chosen**: every record always has one. It is **dynamic** while the record is authored here and
unpublished, composed from the site's configured address and the record's slugs and free to move when
those move. It turns **static** when the record arrives from an external publisher, or when its
vocabulary is published, and never changes afterwards. The difference between the two states is
whether the value can still move, never whether it exists.

**Why defensible**: the maintainer's position is that the identifier is dynamic until publication
and static from then on, which is exactly these two states. An always-present value keeps one rule for
the whole system, avoids every caller special-casing an absent identity, and preserves R1's behaviour
exactly, so this feature is not a breaking change. The alternative — no identifier at all until
publication — would have made lookup fail for unpublished local records and forced a null check into
every consumer for no gain.

*(Corrected 2026-08-03. An earlier draft of this entry claimed an unpublished record has no permanent
URI. That was this run's wording, not the maintainer's, and it is wrong: the URI exists throughout and
only its mutability changes. The column was renamed from `permanent_uri` to `static_uri` at the same
time, because a column named for the whole concept implied records without one had no identity.)*

### D3 — Fixedness is recorded, never inferred from the configured base address

**Ambiguous**: how the system tells a fixed identifier from a provisional one.

**Chosen**: the record records it explicitly.

**Why defensible**: the obvious shortcut — treat any identifier outside the configured base address
as external — breaks in two ordinary situations. The configured address can change, which would
silently reclassify every record in the database, and an external publisher's address may
legitimately sit under the same base. Inference by string comparison would make identity depend on a
setting, which is precisely what Article IX forbids.

### D4 — The local URL gets no routes in this feature

**Ambiguous**: the local URL was described as something resolved dynamically, in the manner of a
Django URL.

**Chosen**: this feature defines the composition rule and exposes the value. It adds no URL
configuration, no views, and no `get_absolute_url`.

**Why defensible**: the package currently has no `urls.py` and no views at all, so a route defined
here would resolve to nothing and a reverse lookup would have no name to find. Serving concept URLs
is roadmap R4 and the browsing interface is R6; each brings the views its routes need. Whether the
local URL is later produced through Django's URL machinery instead of composed directly is a
decision for whichever of those lands first, and nothing here forecloses it.

### D5 — Which identifiers an external publisher may assign

**Ambiguous**: `spec.md` initially required only a "well-formed absolute identifier", which does not
say whether `javascript:`, `data:`, or a 4000-character value is acceptable.

**Chosen**: any absolute URI carrying a scheme, refusing schemes that can carry executable content
(`javascript:`, `data:`, `vbscript:`) and refusing anything longer than 500 characters.

**Why defensible**: a stored identifier is rendered as a link once the browsing interface exists, so
a script-bearing value accepted here becomes a hazard there, and the database is the wrong place to
discover that. A strict allowlist of `http` and `https` was rejected because real vocabularies do use
`urn:` identifiers and refusing them would discard valid content to solve a problem that a short
refusal list already closes. The 500-character bound is far beyond any identifier real SKOS
vocabularies use and stays within the unique-index limit of every mainstream database, including
MySQL's 3072-byte cap on `utf8mb4` — a larger bound would leave the uniqueness requirement
unenforceable as an index on some deployments. Refusing hostile schemes on the way in does not
relieve R6 of escaping what it renders; both are wanted.

*(Superseded 2026-08-03. This entry's denylist shape — refuse three named schemes, accept every
other one — was replaced by D15's allowlist: accept only a short, known-safe list of schemes, refuse
everything else, with the three schemes named here kept as a second, belt-and-braces gate inside
that allowlist. D15 keeps this entry's own reasoning for not restricting to `http`/`https` alone —
`urn:` and the other non-http schemes real vocabularies carry — it only changes which values fail
the check: not "on the three-scheme refusal list" but "not on the known-safe list." The 500-character
bound and the reasoning for it are untouched by this correction.)*

### D6 — Fixedness moves one way only

**Ambiguous**: whether a fixed identifier can become provisional again, and whether a re-import
rewrites the identifier it matched on.

**Chosen**: no reversal, ever. A record becomes fixed when created from external content (here) or
when its vocabulary is published (R4). A re-import matches an existing record *by* its identifier and
therefore never has occasion to rewrite it.

**Why defensible**: the draft carried an "other than an explicit re-import" escape hatch in FR-002,
which was sloppy — upsert-by-URI finds the record *using* the identifier, so the matched identifier
is by definition already equal. Removing the hatch makes the guarantee absolute and easier to test. A
record whose identifier was wrongly recorded as fixed is corrected by removing the record, which is
data repair, not a state transition the model needs to support.

### D7 — The published attribute names are kept

**Ambiguous**: introducing the term "static URI" invites renaming the existing identifier
attribute to match it.

**Chosen**: the existing identifier attribute and the existing lookup-by-identifier keep their names
and meanings, and gain external values and external resolution. Only the local URL is a new name on
the surface.

**Why defensible**: the existing attribute has always denoted the record's identity — that is what
Article IX and the shared glossary say it is — so the static URI is what it already meant, and a
rename would churn every call site and every downstream consumer to say the same thing. Stated as a
requirement rather than left to planning so the change cannot arrive as a rename of a published
package's public surface.

### D8 — Storage shape deferred to planning

**Ambiguous**: whether the static URI is a stored column kept in step on save, a stored column
with a computed fallback, or something else; how fixedness is represented; how a provisional value
keeps up with slug and configured-address changes.

**Chosen**: not decided here. `spec.md` fixes the observable guarantees and leaves the mechanism to
planning, guided by `docs/brainstorm.md` and the R1 precedent.

**Why defensible**: every one of those choices is invisible to a curator and testable only through
the guarantees already written down. Fixing them in the specification would constrain the
implementers without adding a single verifiable promise.

### D9 — The glossary splits, and this feature updates it

**Ambiguous**: `CONTEXT.md` defines one term, **URI**, as "the globally stable identifier of a scheme
or concept". After this feature that sentence describes only half of what the code holds.

**Chosen**: the entry becomes **static URI**, and **local URL** joins it as a distinct term. Both
land with this feature rather than after it.

**Why defensible**: the shared vocabulary exists so specs, issues, and code use the same words. A
glossary that still names one URI while the models carry two addresses would mislead the very next
feature to read it, which is the import work in #50.

### D10 — Deviation during implementation: three tasks landed with the foundational commit, ahead of their tests

**What happened**: while implementing US-1 (T001–T008), the `uri`/`has_static_uri` rework (T006),
the `save()` validation call (T007), and the cross-model duplicate check (T008) were written in the
same pass as the foundational validator (T002) and field (T003), before `TestStaticUri` (T005) was
authored — inverting tasks.md's prescribed test-first order for Phase 2.

**Remediation taken**: before writing `TestStaticUri`, each test's discriminating power was verified
directly against the already-written implementation by temporarily reverting the relevant code path
(the `self.static_uri or` composition in all three `uri` properties, then separately the `save()`
validation/cross-model-check calls), confirming the exact expected tests failed for the right reason,
then restoring. All 15 tests in `TestStaticUri` were confirmed non-vacuous this way before the
final green run.

**Why defensible, not swept under the rug**: the safety property test-first exists to protect — tests
that actually exercise the code and would catch a real regression — was verified after the fact rather
than by construction. It was not verified by the more reliable means (red before green, by construction)
and is logged here so a reviewer can weigh it. No test was weakened, skipped, or written to match a
bug; the mutation check above is the evidence.

### D11 — `get_by_uri`'s exact-match step catches `ObjectDoesNotExist`, not `self.model.DoesNotExist`

**Ambiguous**: not called out in `tasks.md` or `research.md`/`data-model.md` — an implementation detail
that surfaced only once `StaticUriLookupMixin` was made generic.

**Chosen**: `StaticUriLookupMixin.get_by_uri` catches `django.core.exceptions.ObjectDoesNotExist`
around the exact-match `self.get(static_uri=uri)` call, rather than `self.model.DoesNotExist` (what
the pre-existing `ConceptManager.get_by_uri` used, and what each manager's own
`_get_by_local_parse` still raises explicitly).

**Why defensible**: `StaticUriLookupMixin` is `models.Manager[_StaticUriModel]`, generic over a
`TypeVar` bound to `models.Model`, so it can back `ConceptSchemeManager`, `ConceptManager`, and
`CollectionManager` from one implementation (research R6's stated goal — one shared mixin, not three
drifting copies). mypy/django-stubs can resolve `.DoesNotExist` off a *concrete* model class
(`type[Concept]`) but not off a still-generic `type[_StaticUriModel]`, because the attribute is
injected by Django's `ModelBase` metaclass rather than declared on `Model` itself, and the stubs'
special-casing needs a concrete class to hang it on. `Model.DoesNotExist` is always a subclass of
`django.core.exceptions.ObjectDoesNotExist`, so catching the base class here is exactly as precise —
`self.get()` raises no other `ObjectDoesNotExist` subclass in this call — while removing an annotation
mypy cannot check. Each manager's own `_get_by_local_parse` keeps raising `self.model.DoesNotExist`
explicitly (there the model is concrete, not generic), so the observable exception type callers see is
unchanged in every case tested.

### D12 — A deferred load is not an exemption from fixedness, and fixedness starts at the storing save

**Ambiguous**: T025 delivered the rewrite guard as a snapshot taken in `from_db`, and deliberately
left a record loaded with `static_uri` deferred unconstrained — there was no snapshot to compare
against, so the guard skipped. Reviewing that code found the exemption is reachable from ordinary
code, and found a second hole the same snapshot design created.

**Chosen**: both are closed (T026).

1. A record loaded with the column deferred now has the stored value read back and compared, but
   only once the column has actually been assigned. While the column is still deferred nothing about
   the identifier can have changed, so every identifier check is skipped and the column is never
   fetched — an untouched deferred save costs exactly what it did before.
2. Each `save()` now adopts the value it wrote as the stored one, so the instance that first stores
   an identifier is fixed from that moment rather than from its next load.

**Why**: FR-002 and FR-013 say a stored identifier is never changed, without qualification. Probing
the delivered code showed `Model.objects.only("id").get(pk=...)` followed by an assignment and a
save rewrote a stored identifier silently, and the same route set it to `None`, returning an imported
record to a provisional identity — the exact failure the feature exists to prevent. `.only()` and
`.defer()` are ordinary performance idioms in Django list views, not exotic escape hatches, so an
invariant that any of them bypasses is not an invariant. The second hole was reachable without any
deferral at all: a record created provisional, given an identifier and saved, could be given a
different identifier and saved again from the same in-memory instance, because its snapshot was still
`None`. That is precisely the instance R4's publish action will be holding.

**Cost**: one extra query, paid only on a save that assigns a previously deferred `static_uri`.
Each of the three parts is covered by tests that fail when that part alone is removed.

**Not covered, deliberately**: `QuerySet.update()` and raw SQL bypass this, as they bypass every
`save()`-based rule in Django, including the slug and default-language rules this app already relies
on. Nothing portable defends against that at the database level for a conditional invariant.

**Also not covered (T037, added on review — verified, not merely inferred)**: `QuerySet.bulk_create()`
bypasses `save()`/`clean()` entirely and issues the `INSERT`s directly — confirmed by probing it
against a scheme and an unsafe scheme, a blank string, and a cross-model duplicate, all three of which
it accepts (the per-model partial `UniqueConstraint` still catches a same-model duplicate at the
database, which is exactly what `TestStaticUriDatabaseUniqueness` deliberately uses `bulk_create`
to exercise). Django's fixture loader (`loaddata`) and the raw deserializer path it uses
(`django.core.serializers`) bypass `save()`/`clean()` the same way fixtures always have for every other
model-level rule in this app. Both are the same class of gap as `QuerySet.update()` and raw SQL above:
nothing portable defends against a conditional, cross-row invariant at the database level for a write
path Django itself designed to skip per-instance validation.

### D13 — An empty string is the absence of an identifier, and is stored as null

**Context**: `static_uri` is `null=True` so the partial `UniqueConstraint`
(`condition=Q(static_uri__isnull=False)`) leaves provisional records unconstrained — any number
of them may coexist holding nothing. An empty string is not null, so it falls *inside* that
constraint, while `uri` returns `self.static_uri or self.local_url` and `has_static_uri`
returns `bool(self.static_uri)`: both read `""` as absent. A record assigned `""` therefore
behaves as provisional in every observable way and still occupies the unique slot, and the second
such record fails at the database.

**Chosen**: `""` normalises to `None` on the way in, in each model's `clean()` and in the shared
save-path checks.

**Why**: probing the delivered code showed two vocabularies created with `static_uri=""` raise
`IntegrityError: UNIQUE constraint failed` on the second, with a message naming a constraint the
caller never knowingly engaged. `""` rather than `None` is the ordinary shape of importer and
serializer code — `node.get("about") or ""` — and #50's importer is the first caller this feature
exists to serve, so leaving it to every caller to remember guarantees the bug arrives there. Django
already normalises the form path (`CharField.formfield` passes `empty_value=None` when the field is
nullable), so this only closes the direct-assignment path, which is the one the importer uses.

**Placement**: after the deferred guard, so an untouched deferred column is still never fetched, and
before the rewrite guard, so clearing a *stored* identifier by assigning `""` is still refused as a
clear (FR-002, FR-013) rather than slipping through as a no-op.

**Alternative rejected**: dropping `null=True` and making `""` the sentinel for absence. That
inverts the problem — the partial constraint would need `condition=~Q(static_uri="")`, which is
the same rule expressed less portably, and it would break every existing `static_uri__isnull`
query already written into the tests and `get_by_uri`.

### D14 — An externally assigned identifier cannot shadow a local record's own address; the reverse direction is a residual limitation

**Context**: a three-lens review found a verified hijack. With the base address
`https://example.org/vocabularies`, a local concept whose `local_url` is
`https://example.org/vocabularies/colours/red` was displaced when another record was saved with
`static_uri` set to that exact string. `get_by_uri` tries a stored match first — correctly, per
FR-003/R6 — so once stored it resolved to the imposter, and the victim was no longer reachable by
its own identity. #50's importer would then write into the wrong record.

**Chosen (T034)**: on save, when a `static_uri` is being stored (assigned and different from what
is already stored) and it sits under this site's configured base address, it is resolved through the
same local-parse machinery `get_by_uri` uses across all three models. If it resolves to a *different*
existing record, the save is refused (`static_uri_shadows_local_url`). If it resolves to nothing,
or to this same record, it is accepted — an external identifier that legitimately sits under this
site's address is still externally assigned (spec.md Edge Case 1); nothing here contradicts that.

**Residual limitation, not fixed here**: the reverse direction — a later slug or base-address change
that moves a local record's *own* composed address onto an identifier some other record already has
stored — is not defended against. By the time that collision would occur, the stored identifier is
already fixed (D6: fixedness moves one way only), so the only correct response would be refusing the
rename or address change that creates the collision. That responsibility belongs with R4's
publication lifecycle, which owns freezing and renaming policy, not with the save path this feature
adds. Recorded here rather than silently left, per the review's instruction.

### D15 — Accepted URI schemes are an allowlist, not a denylist; this supersedes the D5 gate decision

**Context**: D5 chose "refuse `javascript`/`data`/`vbscript`, accept everything else" — a denylist of
three script-bearing schemes. A three-lens review found that shape wrong for the actual hazard: a
stored `static_uri` is rendered as a link once the browsing interface exists, so the accepted set
needs to be small and known-safe, not merely known-not-hostile. Under the denylist, `file:///etc/passwd`,
`about:blank`, `blob:`, `jar:`, `filesystem:`, and `view-source:` were all accepted for that field.

**Chosen (T035)**: accept only `http`, `https`, `urn`, `doi`, `info`, `ark` by default — the schemes
real SKOS vocabularies actually use — overridable via the new
`CONTROLLED_VOCABULARIES_ALLOWED_URI_SCHEMES` setting, read through `conf.get_allowed_uri_schemes()`
in the same style as the base address (`conf.get_base_uri()`). The D5 denylist stays as a second,
belt-and-braces gate inside the allowlist branch: even a downstream project that overrides the
allowlist to include `javascript` is still refused it.

**This supersedes D5's shape, not its content**: D5 explicitly rejected "a strict allowlist of `http`
and `https`" because real vocabularies use `urn:` identifiers and refusing them would discard valid
content. This allowlist is not that — it is `http`/`https` plus the non-http identifier schemes D5
itself named as the reason not to restrict to `http`/`https` alone (`urn:`), extended with `doi`,
`info`, and `ark`, the other non-http schemes real SKOS vocabularies carry. D5's own reasoning is why
this allowlist is shaped the way it is; only the closed-vs-open shape of the check changes.

*(Widened 2026-08-03, review round 4. `tag`, `hdl`, and `oai` added to the default allowlist:
real published vocabularies use all three, and refusing them is exactly the objection that sank the
first, `http`/`https`-only allowlist attempt above — applied a second time, this time against this
entry's own list. `DEFAULT_ALLOWED_URI_SCHEMES` in `conf.py` is now `("http", "https", "urn", "doi",
"info", "ark", "tag", "hdl", "oai")`; the setting override and the D5 denylist backstop are
unchanged.)*

### D16 — The field is `static_uri`, not `permanent_uri`; "permanent" is reserved for the `uri` accessor

**Context**: the field, validator, constraints, and every message shipped through T037 as
`permanent_uri`/`validate_permanent_uri`. A correction during review (after T037) rejected that name:
"permanent" was being used two ways in the same sentence — the `uri` accessor, which is a record's
permanent identity and always answers, and the stored column, which is empty for most of a record's
life. Reusing "permanent" for the column let prose drift into claiming an unpublished record "has no
permanent URI," which is false — it has one (`uri`), it just is not yet static.

**Chosen**: rename the column, validator, private helpers, error codes, and constraint names to
`static_uri`/`validate_static_uri`/`has_static_uri` everywhere (`models.py`, migration 0005 —
regenerated in place since the feature is unreleased, not layered with a second rename migration —
tests, and this spec set). `uri` keeps its name and stays the always-answering accessor
(`self.static_uri or self.local_url`); "static" now names only the fixed, verbatim-held state, and
"dynamic" names the composed, rename-following one. Every `static_uri` `help_text` was reworded to
say it holds the identifier "once it is fixed... and is never recomputed after that," rather than
describing the unfixed state as an absence.

**Why defensible**: this is a naming and prose correction only — `has_static_uri`'s truth table,
`uri`'s composition, and every constraint are byte-identical to `has_permanent_uri`'s before it
(verified by the full suite passing unchanged after the rename). It closes a real ambiguity: "permanent"
read naturally as a claim about the record's identity (correct) when applied to `uri`, and as a claim
about the column's contents (also seemingly correct, but misleading once "provisional" records are
described as lacking it) when applied to the field. One English word cannot honestly carry both.

**Revisit if**: R4 introduces vocabulary-level publication and needs a third state (e.g. "static because
published" vs. "static because externally assigned") — at that point `has_static_uri` alone may need to
say which, and D2's two-state framing — dynamic until fixed, static from then on — would need revisiting
alongside it.

### D17 — Weakened-test check flags on four test files, triaged and cleared

**Flagged**: the weakened-test check run before review raised four `modified_preexisting_test` flags, on
`tests/factories.py`, `tests/test_factories.py`, `tests/test_models.py` and `tests/test_standards.py`.

**Triaged**: no pre-existing test was weakened, renamed or deleted. Comparing the base and head
revisions function by function, every test name present at `dfd8cdb` is still present at `aa2d644`,
and the whole diff across `tests/` removes four lines: one docstring line, two docstring fragments
reflowed by the formatter, and one import line replaced by a longer one. Test count rose from 119 to
220 in `test_models.py` alone. The flags are the expected consequence of adding tests to files that
already existed, which is what the testing standard requires — a new file per feature would violate
the mirror-the-source-tree rule.

**Cleared** on that evidence, per that check's rules, which allows a legitimate change to be
approved with a recorded decision rather than escalated.

### D18 — The identity guard is removed: uniqueness is per model, immutability is a UI concern

**Supersedes** D12 (deferred loads and when fixedness starts), D13's refusal half (clearing a
stored identifier with a blank), D14 (shadowing a local record's address, and its reverse), the
cross-model half of research R4, and the case-folding and row-locking work added in review
round 4. It narrows FR-002, FR-006, FR-011 and FR-013.

**Decided by the maintainer**, 2026-08-03, after four review rounds each found a further way past the
save-time guard.

**What was built and is now gone.** Roughly 250 lines enforcing two rules in Python on every
save: that no two records anywhere hold the same stored identifier, and that a stored identifier
can never be rewritten or cleared. Between them they needed a database read-back on every save, a
`SELECT ... FOR UPDATE` inside a transaction, a probe of the two other models, a check that a
stored identifier did not collide with a local record's composed address, its mirror, a
scheme-and-host case-folding helper so those comparisons matched what the database would match,
and a subclass registry to keep the probe complete. Three reviewers found a defect in some part of
that machinery in each of rounds 2, 3, 4 and 5.

**Why it goes — the uniqueness half.** It was never needed. R1 already gives `ConceptScheme.slug`
a site-wide unique constraint and `Concept` and `Collection` a unique `(scheme, slug)` each, so a
*composed* URI cannot collide: the parts it is built from cannot. Every guard defending composed
identifiers was re-proving a database constraint that predates this feature. For two *stored*
identifiers to collide across models, a source file would have to give a `skos:Concept` and a
`skos:Collection` the same URI, which in RDF asserts they are the same resource. No real published
vocabulary does this, and #50's importer catches such a file while reading it, naming the offending
statement — a better error than an `IntegrityError` from a constraint the caller never touched.
What remains is a per-model unique index on the column, which is the index the lookup needs anyway
and costs nothing beyond it.

**Why it goes — the immutability half.** An imported vocabulary's identifiers are stable across
imports because the publisher keeps them stable. Where they are not, that is a defect in the source
data, not something the model layer should be spending a query and a row lock per save to detect.
The place to stop a curator editing a published record's identifier is the interface that exposes
the field, by making it non-editable once the record is published — recorded here as a requirement
on whichever feature adds the admin, since this package currently has no `admin.py`, no `urls.py`
and no views.

**What survives**: the field, its per-model unique index, `uri`, `local_url`, `has_static_uri`,
`get_by_uri` (including its refusal of a falsy identifier, which otherwise matched an arbitrary
provisional record), normalising `""` to `None` on the way in, and `validate_static_uri`.

**Why the validator survives when nothing else does.** It is one declarative field validator with
no queries and no state. This is a reusable package, and a downstream project may let its users
upload SKOS files, so a stored `javascript:` identifier rendered as a link by R6's browsing
interface is an injection route Django's template autoescaping does not close. The control-character
check went with the rest of the round-4 work; the scheme allowlist stayed.

**Revisit if** a real vocabulary is found that gives two different kinds of record the same URI, or
if R4's publication action turns out to need a stronger guarantee than "the application never
overwrites a stored value" when it freezes identifiers at import scale.

## Addresses made from published identifiers

From 007.

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking the
maintainer. Each entry states what was unclear, what was chosen, and why the choice is defensible.
The spec is the contract. This file is why the contract reads the way it does.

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
in FR-002, which now stands as it was approved with the spec.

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
slugs that promise is unkeepable. The fix is not scope added on top of 007, it is what makes
007's own approved requirement true. Shipping D33's workaround instead would mean landing code
written to be deleted.

**Cost, named rather than hidden.** Local addresses for vocabularies published under opaque codes
become opaque — `/vocabularies/v-113/00123` where today they read `/soil-types/clay`. D6 called that
out and it remains true. It is accepted because the addresses are correct and permanent, which is
what a vocabulary's consumers need from them, and because a readable-but-unstable address is worse
than an opaque stable one for every use a URL is put to.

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

### D41 — Fix cycle 2: an earlier task gave a vocabulary's own slug a collision, and no mechanism to resolve one

A regression against `cd4f1c6`, reproduced and confirmed on both branches before
the fix was started. T030 (D39) moved a scheme's own slug from `slugify(row.name)` to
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

### D42 — Fix cycle 2: an unusable derived scheme slug must be fatal, and the concept-side guard was never mirrored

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

### D43 — Fix cycle 3: a collection is the third imported record with a published
identifier, and it was the one D35 missed

Round two of the review returned all three lenses red, and every lens independently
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

### D44 — Fix cycle 3: an unusable derived collection slug is set aside; a name collision
is no longer reachable at all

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

### D46 — Fix cycle 3: a record's slug is read back from storage, never recomputed, once it
has one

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

### D47 — Fix cycle 3: a derived slug is bounded to its field, and a name gets the guard
`Concept.label` already has

Reproduced against `b3e1e1d`: a concept identified as `<http://pub.example/L#>` plus 400 `a`
characters imported with `fatal=[]` and stored a 400-character slug in a `SlugField(max_length=255)`
— a row `full_clean()` then refuses (`"Ensure this value has at most 255 characters"`), so no
`ModelForm` can ever save it again. `local_url` came out 435 characters. `static_uri` accepts up to
500 and no `save()` on this path calls `full_clean()`, so nothing catches it — silent on SQLite,
which does not enforce `VARCHAR` length; a bare `DataError` on PostgreSQL, aborting the whole run
(the failure SEC-002's own code comment already names). The same hole reaches `ConceptScheme.name`
and `Collection.name`, and the scheme's own slug — a scheme is the whole file, so that one takes
the run down with it rather than losing one record.

**Two independent guards, because the two failures are different shapes.** `unique_slug_for_identifier`
now takes `max_length` (read from the calling model's own `SlugField`, via `Model._meta.get_field(
"slug").max_length` — never a literal `255` written a second time) and truncates its derived base
to fit, leaving room for a numeric collision suffix, so the returned candidate never exceeds the
field regardless of how many collisions it resolves. `ConceptScheme.name` and `Collection.name`
get the same pre-write length check `Concept.label` already has (`VALUE_TOO_LONG`, SEC-002, D34):
checked before the write, the record is set aside rather than written with a value the model would
refuse; the record still imports, holding whatever name it already had (or none, if this is its
first import) rather than an unchecked over-long one.

**Revisit if:** never — the same discipline SEC-002/D34 already established for a label, applied
to the two other free-text fields and the one length this codebase had not yet bounded.

**ADR:** none — bounds a derived value to its own field and reuses the guard Concept.label already had. Applying an existing guard to a new field.

### D50 — Fix cycle 4: a matched record's stored slug is now on the write path, so it must
be caught, not merely trusted

Round-three security review (SEC-301) reproduced: after T041, a matched record's slug is read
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

**Correction (CORR-407, 2026-08-05, fix cycle 5):** the description above of the scheme's call
site is stale within this same fix cycle — T050/ARCH-304 (D55, below) replaced
`row.set_slug(row.slug)` with the two statements it performed directly, so `resolve_scheme` has
never called `set_slug()`; see D55. The "no fatal finding" outcome this entry describes for the
scheme is also superseded, by T052/D57 (fix cycle 5): a matched scheme that cannot be written now
adds `FatalReason.VOCABULARY_RECORD_INVALID` alongside `STORED_SLUG_INVALID`, because nothing else
in the file has a resolved vocabulary to import into once the scheme itself is not written. The
underlying diagnosis and the choice to use `SetAsideReason` for the slug specifically remain
correct; only these two details are corrected here rather than rewritten in place, per this file's
own append-only convention.

**ADR:** docs/adr/0002-an-address-is-minted-once-and-read-back-forever.md — recorded there as the consequence of reading a stored slug back rather than regenerating it: a value the importer did not mint cannot be assumed valid, so it is validated at the point of use.

### D51 — Fix cycle 4: a collision suffix as long as the field slices the base away

SEC-303: `unique_slug_for_identifier`'s collision retry computed `base[: max_length -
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

**Correction (SEC-405, 2026-08-05, fix cycle 5):** the "does not guarantee" caveat above is
resolved, not merely documented — see D63, below. The docstring's own claim that the candidate
"never exceeds `max_length`" was left false for the case this entry already named as unreachable
in practice; D63 makes it true by construction instead of leaving the gap between the code and its
own documented contract open.

**ADR:** none — an off-by-one in a slice bound, reproduced and fixed. A defect, not a position.

### D54 — Fix cycle 4: the slug-pinning machinery is extracted, the same way `static_uri`
already was

ARCH-302: `slug_is_manual` (the field declaration), `set_slug()`, and the manual-slug branch of
`save()` (the empty/malformed-slug raise) were declared three times — on `ConceptScheme`,
`Concept` and `Collection` — byte-identical apart from `help_text` wording. The repo had already
diagnosed and fixed this exact shape once, for `static_uri`: `_static_uri_field(help_text)`
exists so the field's shared attributes are declared once, and `tests/test_standards.py`'s
`TestStaticUriFieldAttributesAgree` guards the copies from drifting apart. There was no equivalent
for `slug_is_manual`, so the same drift was unguarded — and CORR-304/ARCH-303 had already found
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

### D61 — Fix cycle 5: assert the manual-slug refusal message, not only its type

CORR-405 (round 4, low): T048's `test_explicit_slug_that_is_empty_or_malformed_is_refused`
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
reverted in the working tree before committing — the production code is unchanged.

Scoped to the one test CORR-405 named. `Concept`'s own manual-slug test
(`TestReviewHardening.test_explicit_slug_with_invalid_characters_is_refused`) has no empty-slug
case at all — a gap that predates this feature entirely and is out of this cycle's scope, since
CORR-405 named only the test T048 itself introduced.

**Revisit if:** never — the shared `_validate_manual_slug` means this one strengthened test
already proves both raises for all three models; there is nothing left to weaken again.

**ADR:** none — strengthens one test to assert the specific refusal rather than the exception type. Test hygiene.

### D62 — Fix cycle 5: two documentation casualties from D54's extraction, restored

CORR-406/CORR-407 (round 4, both low): T049's extraction of `slug_is_manual` onto
`StaticUriModel` (D54) dropped the `No db_index: ...` comment both concrete field declarations
carried, with no replacement — `grep -rn db_index controlled_vocabularies/` returned nothing.
Separately, `StaticUriModel.set_slug()`'s shared docstring (also written by T049) claims "only
`SchemeResolver.resolve_scheme` routes an import through it," which T050 — later in the very same
fix cycle — made false: ARCH-304 replaced `resolve_scheme`'s `row.set_slug(row.slug)` with the two
statements it performed directly, so no production code calls `set_slug()` at all (D55 says so in
so many words). D50's own prose, describing the pre-ARCH-304 shape, went stale in the same cycle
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

### D63 — Fix cycle 5: unique_slug_for_identifier's candidate is clamped to max_length,
matching its own documented contract

SEC-405 (round 4, low): T046/D51 truncated the *base* to leave room for the suffix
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

### D66 — Fix cycle 6: `unique_slug_for_identifier`'s collision loop gives up rather than
looping forever

CORR-503 (round 5, medium) claimed SEC-405's own clamp (D63) turns the collision loop
non-terminating. Established real before touching anything, as the fix's instructions required: the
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
is exactly the shape the two pre-existing SEC-303/SEC-405 tests exercise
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

### D70 — Fix cycle 7: the collision loop's give-up seeded `tried` with `base` itself,
abandoning a resolvable collision; the give-up return is now guarded at all three call sites

CORR-601/SEC-604 (round 6, high and low). D66 (T056, fix cycle 6) added a give-up to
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
gives up; the SEC-303/SEC-405 fixtures and a normal 255-length chain still resolve on their first
or second retry as before).

**SEC-604**, closed in the same task since an unresolvable collision must be reported, never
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

### D72 — CORR-701 (review round 7, fix cycle 8): `EMPTY_SLUG`'s message names its outcome, not
a cause that is false at every one of its call sites

**CORR-701** (round 7, medium): `EMPTY_SLUG` rendered "'%(subject)s' has a preferred label made
up only of characters this application strips when deriving a URL slug, so no usable slug could
be derived from it; it was set aside." That sentence was written for FIX 5/D39, when the slug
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
URL slug could be derived". This is the reviewer's own preferred remedy (a) over minting a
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

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Identity and slugs before external identifiers

- **The URI is stored, once, not computed on read** (001's R1 and R6, and the R1/R6 headline of "Self-resolved while planning": a computed `uri` and a `get_by_uri` that parses the path). `Resource.uri` is a stored, unique `CharField(max_length=500)`, which `Resource.mint_identity()` fills from `minted_uri()` the first time a row without one is saved and never changes. There is no `get_by_uri`; a row is looked up with `objects.get(uri=...)`. Why: 005 added a stored column for a publisher's identifier (R1 there), and ADR 0024 folded the two into one `uri`, composed once.
- **The base address is read as decided** (001's R2, §3 and §6). `conf.get_base_uri()` reads `CONTROLLED_VOCABULARIES_BASE_URI`, falls back to `DEFAULT_BASE_URI` (`"http://localhost:8000/vocabularies"`) and strips a trailing slash. A record's URI is built from the base and both slugs (`Record.minted_uri()`: `{base}/{vocabulary-slug}/{record-slug}`), not from its vocabulary's URI as R2 put it (`{scheme.uri}/{concept.slug}`), so a record created in code inside an imported vocabulary does not sit under the publisher's address. A collection's URI has a `collection/` segment (ADR 0017, restated by ADR 0024).
- **A name with no slug characters gives the model's name, not an error** (001's R3: "empty result rejected"; §7's refusal messages). `Resource.unique_slug()` falls back to `self._meta.model_name` (`record`, `conceptscheme`) when slugifying leaves nothing (test `tests/test_models.py::TestIdentity::test_a_name_with_no_slug_characters_still_gets_a_slug`). Why: the 0.2.0 models (#224).
- **A collision is resolved with a numeric suffix, not refused** (001's R4, §4 and §7). `Resource.unique_slug()` adds `-2`, `-3` and so on until no sibling holds the slug; `ConceptScheme.slug`'s `unique=True` and `unique_record_slug_per_scheme` remain the database's backstop. Why: 007's D35 and D41 (a collision between two published identifiers is ordinary in SKOS), ADR 0002 and ADR 0024.
- **A slug is made once and never re-derived** (001's R5: "`save()` recomputes the slug from the name/label each time"). `Resource.mint_identity()` returns at once for a row that has a URI and a slug. Why: 002's supplied slug (R3, §25), then 007's D35 and D46, ADR 0002 and ADR 0024.
- **The test setting moved** (§8: `tests/settings.py` sets the base address). `CONTROLLED_VOCABULARIES_BASE_URI = "https://example.org/vocabularies"` is in `tests/settings_core.py`, which `tests/settings.py` imports.

### The slug a developer supplies

- **There is no `slug_is_manual` and no `set_slug()`** (002's R3, §4, §25 to §28). A slug supplied when a row is created is kept by `Resource.mint_identity()` (`self.slug = self.slug or self.unique_slug(...)`), and since no slug is ever re-derived, nothing needs to tell a supplied slug from a derived one (test `tests/test_models.py::TestIdentity::test_a_supplied_slug_is_kept`). Why: ADR 0024 removed `set_slug` and the other helpers.
- **A supplied slug is not validated on save** (§36: `validate_unicode_slug` run explicitly in `save()`). `Resource.slug` is a `SlugField(allow_unicode=True)`, so `full_clean()` refuses a malformed slug, but `save()` does not call `full_clean()`, and a slug such as `foo/bar` written in code is stored. The pages' routes take `<str:…>`, which does not match `/`, so such a record has no page. No requirement asks for more: a row written in code is the developer's to clean.
- **A supplied slug that another record of the vocabulary holds is refused by the database on save, or by `full_clean()` through the constraint** (002 spec US-5 scenario 4), with no test (FS-002 US-5).
- **The identity anchor is not a field** (002's R2). A record's slug comes from its URI, its `pref_label`, or the slug supplied, and `pref_label` is a copy (FS-001).
- **`get_by_uri` and its base match are gone** (§40).

### Identifiers a publisher assigned

- **One `uri` column; no `static_uri`, `local_url`, `has_static_uri`, `StaticUriLookupMixin`, `get_by_uri` or `validate_static_uri`** (005's R1 to R3 and R6; D1 to D3, D7, D9, D11, D13, D16; D18's "What survives"). `Resource.uri` holds the publisher's URI or the one minted once, and nothing composes a URI on read, so a change of the base address moves no stored URI, where R1 and D2 had a provisional identifier follow it. The address a row is viewed at comes from the browsing pages' routes (`controlled_vocabularies/ui/urls.py`), not from a `local_url` value, and `CONTEXT.md` names one term, **URI**, not the **static URI** and **local URL** D9 introduced. Why: ADR 0024, which superseded ADR 0001.
- **There is no allowlist of schemes and no field validator** (R5, D5, D15 and its widening). `CONTROLLED_VOCABULARIES_ALLOWED_URI_SCHEMES` and `conf.get_allowed_uri_schemes()` are gone. The import refuses a blank node, a URI whose scheme is `javascript`, `data` or `vbscript` (`UNSAFE_SCHEMES`), and one longer than the column (`SkosImporter.identifiable`, `controlled_vocabularies/exchange/skos.py`); any other scheme is accepted, and a URI is not required to be absolute. A row created in code is not checked at all. Why: ADR 0024, Consequences.
- **Uniqueness is per model, as D18 decided**: `uri` is `unique=True` on each model, with no check across the two tables (R4's superseded half is gone).
- **An empty `uri` means "mint one", not null** (D13). `Resource.uri` is `blank=True` and not nullable, and `mint_identity()` treats an empty value as absent and fills it.
- **The browsing pages have routes now, and still no `get_absolute_url`** (R7, D4). The pages route on the slugs (`vocabulary-detail`, `concept-detail`, `collection-detail`), and `PropertyRows.link` reverses them for a record held on the site; where they are mounted is FS-010's.
- **No admin exposes `uri`** (D18: "The place to stop a curator editing a published record's identifier is the interface that exposes the field … a requirement on whichever feature adds the admin"). The package registers no `ModelAdmin` for `ConceptScheme` or `Record` (`controlled_vocabularies/admin.py` holds only `related_field_widget_wrapper_class`), and the pages that edited vocabularies were removed (ADR 0024), so no interface exposes the field.
- **D12 and D14's guards, and the residual limitation D14 records, are moot**: no save-time guard exists (D18), and no composed address moves, because a URI and a slug are fixed when a row is first saved.
- **A record another vocabulary holds moves only when the file places it in the vocabulary being imported** (the old 005 specification's edge case: a matched record "moves into the vocabulary being imported and takes a new slug there"). `SkosImporter.run` moves a record held by another vocabulary only when `SkosImporter.claimed_nodes` finds it named with `skos:inScheme` or `skos:topConceptOf`, or listed by the vocabulary's `skos:hasTopConcept`; otherwise it is left alone and named in the report's `held_elsewhere` (FS-005). Why: the 0.2.0 change (#224), recorded in `CHANGELOG.md` and `docs/explanation/slugs-and-addresses.md`.

### Addresses made from published identifiers

- **The slug machinery of 007 was replaced by `Resource.mint_identity()` and `Resource.unique_slug()`** (D35, D39, D41 to D44, D46, D47, D50, D51, D54, D61 to D63, D66, D70, D72: `assign_unique_slug`, `unique_slug_for_identifier`, `identifier_slug_segment`, `SchemeResolver.resolve_scheme`, `set_slug`, `slug_is_manual`, `StaticUriModel`, `_validate_manual_slug`, and the set-aside reasons `EMPTY_SLUG`, `STORED_SLUG_INVALID`, `VOCABULARY_SLUG_UNUSABLE`). None of these exists. What the code does:
  - an imported row's slug comes from its URI's fragment, else its last path segment, else its `pref_label` (`mint_identity()`), for a vocabulary, a concept and a collection alike (D35, D39, D43);
  - a collision takes `-2`, `-3` and so on among the row's siblings, and the import reads a file's records in the order of their URIs (`SkosImporter.record_nodes` sorts them), so the same file gives the same suffixes when the database holds the same rows (D35, D41); nothing tests two identifiers ending in the same segment;
  - a matched row keeps the slug it holds, because `mint_identity()` returns for a row that has a URI and a slug (D46, D50), and the slug is not validated again;
  - a slug can never be empty, because `unique_slug()` falls back to the model's name, so nothing is set aside or refused for an unusable slug (D42, D44, D72); the report has no set-aside bucket at all (ADR 0024, FS-005);
  - a slug's base is cut to `SLUG_BASE_LENGTH` (240) before a suffix is added, so a slug stays inside its 255-character column without a give-up path (D47, D51, D63, D66, D70).
- **A vocabulary loaded from a declaration takes its declared slug** (D35, D39 derive it from the identifier). `sync_vocabularies` loads a vocabulary named in `CONTROLLED_VOCABULARIES` under the key it is declared by (FS-007; `docs/explanation/slugs-and-addresses.md`).
- **D18's note that an address can move with a variant-matched label is moot.** Slugs are no longer made from labels, and language tags are no longer matched against `LANGUAGES` (ADR 0024).
