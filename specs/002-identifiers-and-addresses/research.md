# FS-002 research

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/001-vocabulary-concepts/research.md (the opening and R1 to R6; the opening is also FS-001's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/002-multilingual-concepts/research.md (R2 and R3; R2 is also FS-001's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/005-concepts-keep-identifier/research.md (all of it)

Each section below keeps its own numbers. An R-number, D-number or numbered item, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line; a T-number names a task in that specification's task list. The old specifications are named by their numbers: 001 (a vocabulary and its concepts), 002 (names and descriptions in several languages), 005 (concepts keep the identifier they were published under) and 007 (an import keeps every published language). 001 and 002 are now FS-001, save 001's identifier sections and 002's supplied slug, which are FS-002 with 005; their test factories are FS-014 (developing the package); 007 is FS-005 (importing a vocabulary), and the sections of it here are those on how an imported row's slug is made. Where the text names a roadmap item ("roadmap R2", "R4 owns that moment") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research means that section of the same old specification. Issue and pull request numbers are this repository's. A research section and the decisions it points to are in the topic of the same name in [research.md](research.md) and [decisions.md](decisions.md).

## Identity and slugs before external identifiers

From 001.

Decisions that resolve the plan's open technical points. Format: decision · rationale · alternatives.

### R1 — URI is a computed property, not a stored column

**Decision**: `Concept.uri` and `ConceptScheme.uri` are computed on read from the configured base
address and the slugs; nothing is stored.

**Rationale**: in this slice every vocabulary is unpublished and slugs track their source text, so a
stored URI would need re-syncing on every rename — and a scheme rename would cascade a rewrite across
every concept it holds. That machinery has no consumer until publishing (freeze) and import
(upsert-by-URI) exist. Composition is cheap and deterministic. Uniqueness is still guaranteed
structurally by the slug constraints, so "no two concepts share a URI" holds without a stored column.

**Alternatives**: a stored, indexed `uri` with cascade re-sync — rejected for this slice as premature
(it belongs with the publishing feature that first freezes it); revisited then, not now.

### R2 — Base address is a single Django setting with a default

**Decision**: a thin `controlled_vocabularies/conf.py` reads `settings.CONTROLLED_VOCABULARIES_BASE_URI`
(a full base, e.g. `https://example.org/vocabularies`) with a sensible default, and strips a trailing
slash. Scheme URI = `{base}/{scheme.slug}`; concept URI = `{scheme.uri}/{concept.slug}`.

**Rationale**: the spec fixes the composition rule but leaves the mechanism to planning. One setting is
the simplest thing that works for both installed-in-a-host and standalone modes, and it avoids building
a settings framework (Anti-Abstraction). Reading it in one place keeps the rule from scattering.

**Alternatives**: Django `Sites` framework — rejected as heavier than needed and coupling identity to a
DB row; a per-scheme `base_uri` field — deferred, it only matters for imported external vocabularies
(import feature), not for locally-authored ones.

### R3 — Slugs via `slugify(..., allow_unicode=True)`, empty result rejected

**Decision**: derive slugs with Django's `django.utils.text.slugify(value, allow_unicode=True)`.
`SlugField(allow_unicode=True)`. If the slugified value is empty (e.g. a label of only punctuation),
raise a `ValidationError` rather than mint an empty identifier.

**Rationale**: the spec requires non-Latin labels ("Wärmefluss", Cyrillic) to yield usable slugs. With
`allow_unicode=False`, "Wärmefluss" degrades to "warmefluss" and pure-Cyrillic collapses to empty.
`allow_unicode=True` preserves Unicode letters, giving usable, percent-encodable slugs, and matches
SKOS's international content. Empty-after-slug is a genuine error the curator must fix.

**Alternatives**: ASCII-only slugs — rejected, they mangle or empty non-Latin labels; auto-suffixing an
empty slug to something synthetic — rejected, it mints an identifier the curator never chose.

### R4 — Slug collisions are refused, not auto-disambiguated

**Decision**: uniqueness is `ConceptScheme.slug` unique app-wide and `UniqueConstraint(scheme, slug)`
for concepts. A colliding slug surfaces as a validation error; the model does not silently append
`-2`.

**Rationale**: recorded spec decision — identifiers are this feature's whole point, and a silent suffix
mints one the curator never chose. The curator resolves the wording. (This mirrors the "reject, don't
invent" stance in the identity design.)

**Alternatives**: auto-suffix on collision — rejected as above; per-scheme non-unique slugs — rejected,
it would let two concepts in a vocabulary resolve to the same URI.

### R5 — Slug regenerates from source text on every save (this slice)

**Decision**: `save()` recomputes the slug from the name/label each time. There is no "freeze" and no
manual slug override in this slice.

**Rationale**: the spec requires renames to flow through to slugs and URIs while unpublished. Freezing
at publish is a later feature; until it exists, dynamic is correct and simplest.

**Alternatives**: set-once slugs — rejected, they contradict the approved "dynamic until published"
behaviour; a `slug` the curator edits by hand — deferred to the publishing/editing features.

### R6 — Lookup by URI via a manager method that parses the path

**Decision**: `Concept.objects.get_by_uri(uri)` strips the configured base and splits the remainder into
`scheme-slug/concept-slug`, then queries `get(scheme__slug=…, slug=…)`. No stored URI needed.

**Rationale**: with a fixed base and structural uniqueness, the URI ↔ (scheme-slug, concept-slug) map is
bijective, so parsing is exact. Keeps identity as the URI (Article IX) while the storage stays computed.

**Alternatives**: a stored indexed `uri` for direct lookup — rejected with R1; full-text/like matching —
unnecessary and wrong for an exact-identity lookup.

## The slug a developer supplies

From 002.

### R2 — The identity anchor stays a field on `Concept`; translations are child rows

**Decision.** Keep the default-language preferred label as a concrete field on `Concept` (evolving
#15's `label`). Additional languages' preferred labels, and all alternative and hidden labels, live
in `ConceptLabel` child rows; the default-language preferred label is **not** duplicated as a row.

**Why.** A child row needs its concept's primary key to exist, but the slug derives from the
preferred label — a chicken-and-egg if every label is a child row (a concept would briefly exist
with no slug). Keeping the identity-bearing label on the model dissolves the ordering problem: the
slug derives from a field that is present at first `save()`, exactly as in #15. It also minimises the
supersession — #15's `label` field survives with a clarified meaning; only #15's *assumption* that a
concept has one label total is superseded.

**Trade-off, named.** The default language is asymmetric (a field) versus other languages (rows), so
"read the preferred label for language X" is a small helper: return `label` when X is the effective
default, else query the child rows. The asymmetry has a clear rationale — identity — and is recorded
so it reads as deliberate. Symmetric all-rows storage was rejected for the ordering cost above.

### R3 — Slug override provenance

**Decision.** Add a persisted boolean to `Concept` (working name `slug_is_manual`, default `False`).
`save()` re-derives `slug` from the default-language label **only when** the flag is `False`; an
explicitly set slug sets the flag and pins the value. Uniqueness-within-scheme (from #15) applies to
both derived and manual slugs.

**Why.** FR-010 needs to distinguish "auto slug that should track the label" from "curator's chosen
slug that must not move". A blank-triggered auto-populate cannot express "pinned to a value that
happens to equal the label", and re-deriving on every save (as #15 did) would clobber a manual slug.
An explicit flag is the honest, minimal signal. The public API sets it via a keyword/manager helper
so callers never poke the boolean directly.

## Identifiers a publisher assigned

From 005.

Design decisions taken at planning, each with the alternatives weighed and why they lost.

### R1 — The stored column holds only externally assigned identifiers; provisional ones stay composed

**Decision**: each of `ConceptScheme`, `Concept`, and `Collection` gains one nullable stored column
holding an externally assigned identifier. A record with no value in that column composes its
identifier on read exactly as R1 does today. The `uri` accessor returns the stored value when there is
one and the composed value otherwise.

**Rationale**: FR-005 requires a provisional identifier to follow both a rename *and* a change to the
site's configured base address. A column that is always populated and re-synced on `save()` cannot
satisfy the second half — every already-saved row would keep the old address until something touched
it, and the database would quietly hold a value that disagrees with the setting. Composing on read has
no staleness to manage, no resync command to write, and no migration to run when the address changes.
It is also the smallest possible change from the R1 code: the composition already exists and is
already the only behaviour, so this feature *adds* a stored override rather than replacing anything.

The largest bonus is the upgrade path. Because a pre-existing row simply has no stored value, it keeps
composing exactly as it did before, so FR-009 and the Article IX "migrations preserve concept URIs"
invariant are satisfied by construction, with no data migration and nothing to get wrong.

**Alternatives**:
- *Always-stored, re-synced on save* — the shape the intake discussion gestured at. Rejected: fails
  FR-005's configured-address clause, needs a resync command nobody asked for, and introduces a second
  source of truth for a value that is otherwise derivable.
- *Stored for everything, with the base address frozen at first save* — rejected: it makes an
  unpublished record's identifier accidentally static, which is exactly the distinction the feature
  exists to draw.

### R2 — Static-versus-dynamic is the presence of the stored value, not a separate flag

**Decision**: a record's permanent URI is static when `static_uri` holds a value and dynamic when it
does not. Every record has a permanent URI either way. No boolean field is added.

**Rationale**: FR-003 forbids inferring the state by testing the identifier against the configured base
address, because the address can change and a publisher's address may resemble it. It does not require
a dedicated flag — it requires the fact to be recorded rather than guessed. Column presence *is* a
recorded fact, and it cannot disagree with the data the way a parallel boolean can: a flag says
"static" while the column is empty, and now two fields describe one truth. Publication (R4) freezes a
local record by writing the composed value into the same column, so the representation is already what
the next feature needs.

**Alternatives**:
- *A `uri_is_external` boolean alongside the column* — rejected: a second field that can contradict the
  first, with no state it can express that presence cannot.
- *Deriving it from whether the identifier starts with the configured base* — rejected outright by
  FR-003, and for the reasons FR-003 gives.

### R3 — `uri` stays the accessor name; `local_url` is the new one

**Decision**: `uri` remains the public accessor on all three models and now means the static URI —
stored value or composed fallback. `local_url` is added for this site's address. The stored column is
named separately from the accessor so both can coexist.

**Rationale**: FR-014 requires the published surface to keep its name and meaning. The existing `uri`
has always denoted identity (Article IX, `CONTEXT.md`), which is exactly the static URI, so keeping
the name is the honest choice rather than a compatibility concession. A field literally named `uri`
would collide with the property of that name, which is why the column takes a distinct name and the
property does the resolving.

**Alternatives**:
- *Rename the property to `static_uri` and make `uri` the column* — rejected: churns every call site
  and every downstream consumer to say what the name already said, and breaks a published package's API
  for no behavioural gain.

### R4 — Uniqueness is a per-model database constraint, and nothing else

**Superseded 2026-08-03 by decisions.md D18.** This section originally paired the per-model
constraint with a cross-model validation check, and recorded the race that check loses to a
concurrent write as an accepted cost. Both the check and the acceptance are gone.

**Decision**: each model gets a `UniqueConstraint` on its stored identifier column. Uniqueness
across the three models is not enforced at all.

**Rationale**: identity is already unique by construction, and was before this feature existed. R1
gives `ConceptScheme.slug` a site-wide unique constraint and gives `Concept` and `Collection` a
unique `(scheme, slug)` each. A composed identifier therefore cannot collide, because the parts it
is built from cannot — the same argument R1 used to justify not storing a URI in the first place,
and the reason the composition is structurally unambiguous besides (a scheme composes one segment
below the base, a concept two, a collection three with a literal `collection` segment between).

For two *stored* identifiers to collide across models, a source file would have to declare the same
URI for a `skos:Concept` and a `skos:Collection`. In RDF that asserts the two are the same resource,
so the file is malformed rather than merely awkward, and no real published vocabulary does it.
#50's importer reads the file and can report the offending statement, which is a better error than
an `IntegrityError` naming a constraint the caller never knowingly touched.

The per-model constraint is kept because the column needs an index for `get_by_uri` regardless, and
a unique index is that index.

**Alternatives**:
- *A cross-model validation check* — built, then removed (D18). It cost two indexed queries on every
  save that set an identifier, could not be made race-free without a lock, and defended against a
  malformed source file that the importer catches better.
- *A shared `Identifier` table with a one-to-one from each model* — rejected, and now moot. It buys
  true cross-table uniqueness and costs a join on every identity read, a third table in every
  fixture, and a migration that has to move data if it is ever removed. With the requirement itself
  withdrawn there is nothing left for it to buy.

### R5 — Accepting an identifier: absolute, no script-bearing scheme, 500 characters

**Decision**: validation requires an absolute URI carrying a scheme, refuses `javascript`, `data`, and
`vbscript`, and caps length at 500 characters. Refusals raise translatable messages with named
placeholders.

**Rationale**: settled when the spec was written and recorded in `decisions.md` D5. The planning-level point is *where* it
runs: on the field's validators so it holds for `full_clean()`, and in `save()` so it also holds on the
path an importer will actually use. The R1 slug work already established that `save()` never calls
`full_clean()` in Django, so validation placed only on the field would not protect the import path —
the same trap `Concept.slug` had to be defended against.

**Alternatives**:
- *Django's `URLValidator` alone* — rejected: it is built for `http`/`https`/`ftp` and rejects `urn:`
  identifiers, which real vocabularies use.
- *Validation in the importer instead of the model* — rejected: it would leave the model accepting
  values the specification says can never be stored, and #50 is not the only future writer.

### R6 — Lookup resolves the stored column first, then falls back to the existing parse

**Decision**: lookup by identifier queries the stored column for an exact match, and on no match falls
back to R1's existing base-relative parse. Lookup is added to all three models through one shared
manager mixin rather than being reimplemented per model.

**Rationale**: an external identifier is an indexed equality lookup, which is both correct and the fast
path at the scale G5 anticipates. A provisional identifier has no stored value to match, so the
existing parse remains the only way to resolve it, and it already works. Order matters: stored first
means a fixed identifier is never mistaken for a composable one, even if it happens to sit under this
site's own address, which is the case FR-003 and the edge-case list call out.

#50 needs to resolve a vocabulary by identifier as well as a concept, so putting the behaviour on a
mixin shared by the three managers avoids writing it three times and drifting.

**Alternatives**:
- *Parse first, stored second* — rejected: an external identifier resembling this site's address would
  resolve to the wrong record.
- *Concept-only lookup, as R1 shipped* — rejected: the import work upserts schemes and collections by
  identifier too, and would otherwise reimplement this immediately.

### R7 — No routes, no views

**Decision**: `local_url` is composed and returned as a value. No `urls.py`, no view, no
`get_absolute_url`.

**Rationale**: settled when the spec was written (`decisions.md` D4). The package has no URL configuration at all, so a
route added here would resolve to nothing and a reverse lookup would have no view to name. R4 and R6
bring the views their routes need.
