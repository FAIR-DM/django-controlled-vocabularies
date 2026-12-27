# FS-004 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/004-collections-group-concepts/decisions.md (all of it: the opening and D1 to D8)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line. The old specifications are named by their numbers: 001 (a vocabulary and its concepts), 002 (names and descriptions in several languages), 003 (relations between concepts) and 004 (collections). 001 and 002 are now FS-001, 003 is FS-003 and 004 is FS-004; where the text names one of them in its old "FS-0NN" form, the prefix is dropped so it cannot be read as a new number. The FR numbers are those of 004's specification as it was first written, before it was rewritten to the storage of ADR 0024, so they do not match its requirements at the source commit (see "Where the code differs" below). Where the text names a roadmap item ("R1", "R5", "R2/R4") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research ("`research.md` R5") means that section of the same old specification. `plan.md` and its Complexity Tracking belonged to the old specification's own folder. Issue and pull request numbers are this repository's. The text describes the models first built (`Collection`, `CollectionMember`, `Concept`, `ConceptRelation`); what the code does now is in "Where the code differs" below.

## Collections as first built

From 004.

Self-resolved ambiguities and the reasoning behind them. Decisions settled while the spec was written are
recorded here; the record of what the maintainer approved lives on issue #18.

### D1 — No admin surface: align with the sibling slices (settled while the spec was written)

**Ambiguous:** the intake framing and R1's roadmap text both name "the Django admin" as an R1
deliverable, and the first draft carried "models + ORM + Django admin" into the statement read back to
the maintainer.

**Chosen:** programmatic-only — models + ORM + tests, no Django admin or editor UI.

**Why:** all three landed R1 sibling slices (001 #15, 002 #16, 003 #17) uniformly deferred
*every* admin/editor surface to roadmap R5 (the code-free management interface, G1); `admin.py` is
empty. Registering only Collection in admin would leave a half-built surface (schemes, concepts,
relations unregistered) and drag in Concept-admin work — searchable/autocomplete member pickers at
scale (G5) — that the siblings deferred. Flagged to the maintainer explicitly while the spec was written; he chose to align
with the siblings.

### D2 — No nested collections (settled while the spec was written)

**Ambiguous:** SKOS permits a collection's members to be concepts *or* other collections (a shallow
tree of groupings).

**Chosen:** members are **concepts only**; no nesting this slice.

**Why:** nesting adds real model complexity (recursive membership, cycle concerns, ordered reads
over mixed member types) for a capability no one has asked for. Matches how CONTEXT.md phrases a
collection. Deferrable additively if a concrete need appears. The maintainer confirmed it while the spec was written.

### D3 — Ordered-ness is a property of the collection (settled while the spec was written)

**Ambiguous:** whether every collection always carries an (optional) order, or "ordered" is a
declared kind.

**Chosen:** a collection is either ordered (members carry a deliberate sequence) or unordered (a
plain set); ordered-ness is set on the collection. Confirmed by the maintainer.

**Why:** mirrors the SKOS `Collection` vs `OrderedCollection` distinction and keeps unordered
collections free of meaningless position bookkeeping.

### D4 — Collection carries a stable within-vocabulary identifier (self-resolved)

**Ambiguous:** the spec must round-trip (G4), but identity/URI mechanics for a collection were not
stated at intake.

**Chosen:** a collection gets a name plus a derived, URI-composable identifier, following the
existing `ConceptScheme` / `Concept` slug+`uri`-property precedent; two collections in one
vocabulary are distinguishable by it. The RDF *serialization* is deferred to R2/R4.

**Why:** Article IX makes identity-as-URI a day-one invariant for the domain; a collection that
managed vocabularies hold must be identifiable to survive export. Reuses the settled precedent
rather than inventing a new identity mechanism. Defensible from what was settled while the spec was written.

### D5 — Duplicate membership held once; intra-vocabulary confinement (self-resolved)

**Chosen:** a (collection, concept) membership is unique (a set, not a multiset), enforced by a DB
constraint; a member must belong to the collection's own vocabulary.

**Why:** consistent with the dedup and intra-vocabulary precedents 003 set for relations. Both
are the integrity guarantees a curator most needs. Defensible from what was settled while the spec was written.

### D6 — Removal semantics deferred to #19 (self-resolved)

**Chosen:** how a member concept is retired (deprecation not deletion; `PROTECT`) is #19's concern;
this slice only adds collections and membership referencing existing concepts.

**Why:** matches the 003 boundary; #19 (lifecycle) explicitly owns safe removal and depends on
this slice. Confirmed with the maintainer while the spec was written that lifecycle is a later spec.

### D7 — Ordering is hand-rolled; `django-ordered-model` rejected (planning)

**Considered:** The maintainer flagged `django-ordered-model` for consideration as a well-supported ordering API.

**Chosen:** hand-rolled `position` `PositiveIntegerField` on `CollectionMember`; no ordering library.

**Why:** the library's last release is March 2023 and its test matrix reaches only Django 5.1 — no
Django 5.2 LTS or 6.0, which this repo's CI *requires* (Article X, the seven checks). Depending on
unmaintained code for a core domain model contradicts Article VII (dependency discipline) and the
package's evolve-for-years mandate (Article VIII). The alternative is trivial: an ordered read is
`ORDER BY position`, rearranging is reassigning positions, and mid-list removal leaves relative order
intact because integer gaps are harmless — so the library's headline gap-free-reordering feature buys
nothing here. Full evaluation in `research.md` R5; trade-off recorded in `plan.md` Complexity Tracking.
The maintainer confirmed a reasoned rejection is an acceptable planning outcome.

### D8 — Weakened-test check flags triaged additive-only (during implementation)

**Flags:** a modified pre-existing test file, on `tests/factories.py`, `test_factories.py`, `test_models.py`,
`test_standards.py`.

**Triage:** additive-only. 393 insertions / 2 deletions across the four files; the only two deleted
lines are the `test_models.py` model-import line and the `test_standards.py` `ALL_MODELS` line, each
*extended* to include `Collection`/`CollectionMember` (so the existing metadata field-walk covers the
new models automatically). No pre-existing test assertion was weakened, reordered, or removed — every
other change is a new appended test class/function. Consistent with the 002/003 pattern of
extending the shared suite. Article I satisfied (no pre-existing behaviour test modified).

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Collections as first built

- **A collection is a record, not a `Collection` model with a `CollectionMember` through model** (R1; D3, D4). A collection is a `Record` whose `type` is `skos:Collection` or `skos:OrderedCollection` (`Record.Type.COLLECTION`, `Record.Type.ORDERED_COLLECTION`, `Record.COLLECTION_TYPES`, `Record.is_collection`, `controlled_vocabularies/models.py`). Its members are `{"@id": …}` entries in its own document, under `skos:member`, or in sequence under `skos:memberList`. There is no `Collection`, `CollectionMember`, `ordered` boolean or `position` column. Why: ADR 0024 (#224), released as 0.2.0. It is the shape R1 rejected as (c), "a JSON list of concept ids": the concept side is queried after all, through the `Link` table every record's links are copied into (ADR 0025, FS-003).
- **Ordered-ness is the collection's type, and the sequence is the order of its `skos:memberList`** (R2: "a hand-rolled `position` integer, ordered read is `ORDER BY position`"; D3, D7). `Record.member_uris()` returns the `skos:memberList` entries in their stored order, then each `skos:member` entry not already listed. Rearranging is editing the list and saving the record; removing a member leaves the others in their order because the list keeps it. No ordering library is a dependency, as D7 decided.
- **Membership is not held once in the document, and `member_uris()` lists each member once** (R3 and D5: "`UniqueConstraint(collection, concept)`"). A document may list a URI twice, or both under `skos:member` and in `skos:memberList`; it is stored as given, and `member_uris()` drops the repeats (`dict.fromkeys`). The `Link` table keeps a row for each entry (ADR 0025).
- **Members are not confined to the collection's vocabulary** (R3 and D5: "Intra-vocabulary … checked in `clean()`/`save()` on `CollectionMember`"). A collection may list a concept of another vocabulary, or a URI no record of the site holds; both are stored and returned by `member_uris()`, and a collection's page links a member to its page when the site holds it (`PropertyRows.link`, `controlled_vocabularies/ui/rows.py`, FS-012). Why: ADR 0024, Consequences: "Statements are kept as published, so the package no longer enforces SKOS rules on them."
- **A collection listed as a member is kept, and nothing expands it** (D2: "members are **concepts only**"). Nothing refuses a member URI that names a collection; `member_uris()` returns that URI and not the nested collection's members, and a field restricted to the outer collection offers only the concepts it lists itself (`ConceptField`'s collection restriction, `controlled_vocabularies/fields.py`, FS-008). Nesting is therefore stored as published and not provided as behaviour, which keeps D2's outcome without refusing a published statement.
- **The helper API is gone** (R6: `Collection.add`, `remove`, `members`, `set_member_order`, `Concept.collections`). A collection's members are read with `Record.member_uris()` and written by editing its document. The collections that hold a concept are found with `RecordQuerySet.linking_to(concept.uri, "skos:member", "skos:memberList")` over the vocabulary's collections, which is how a concept's page names them (`ConceptDetailView.get_context_data`, `controlled_vocabularies/ui/views.py`, FS-012). ADR 0024 lists `Collection.add` among the helpers removed.
- **A collection's URI is stored, and its slug is unique among all its vocabulary's records** (R4: "`Collection.uri` is composed as `{scheme.uri}/collection/{slug}` (a property)" and "`UniqueConstraint(scheme, slug)`"). A collection keeps the URI it was published with. One created without a URI is given `{base}/{vocabulary-slug}/collection/{slug}` once, when first saved (`Record.minted_uri`), and its slug shares `unique_record_slug_per_scheme` with the vocabulary's concepts. The `collection` segment of R4 survives in the minted URI and in the page address, as ADR 0017 decided, though ADR 0024 superseded that ADR's reason (one slug constraint per model). FS-002 holds both.
- **Removal is still not a lifecycle** (D6: "how a member concept is retired … is #19's concern"). The package keeps no lifecycle of its own on a concept. A record a consuming model references cannot be deleted (FS-006); a listed concept deleted anyway leaves its URI in the collection's document, and the pages show the URI.
- **There is still no admin or editing surface** (D1). No page or admin writes a collection; authoring vocabularies through a page is set aside (`GOALS.md` G1). `controlled_vocabularies/admin.py` holds only the lookup of the admin's related-field widget wrapper, for the concept field (FS-009).
- **The tests named are gone** (D8). `tests/test_standards.py` and its `ALL_MODELS` list no longer exist. Collections are tested by `tests/test_models.py::TestRecord` (`test_member_uris_of_a_collection_are_its_members`, `test_member_uris_of_an_ordered_collection_keep_their_sequence`, `test_a_member_stated_both_in_sequence_and_as_a_member_is_listed_once`, `test_member_uris_of_a_concept_is_empty`), and the factory `collection_with_members` is FS-014's.
- **The spec text these sections cite was rewritten.** 004's specification at the source commit describes members kept as published (its FR-007 says the package MUST NOT refuse a member held by another vocabulary or by no record of the site), so the FR-004 (held once), FR-005 (intra-vocabulary), FR-006 and FR-007 (ordered reads) and FR-008 (no relation asserted) cited in [research.md](research.md) name requirements of its first version.
