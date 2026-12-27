# FS-001 research

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/001-vocabulary-concepts/research.md (the opening and R8; the opening is also FS-002's, R1 to R6 are FS-002's and R7 is FS-014's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/002-multilingual-concepts/research.md (the opening, R1, R2, R4, R5, R6, R7 and R8; R2 is also FS-002's and R7 also FS-014's; R3 is FS-002's)

Each section below keeps its own numbers. An R-number, D-number or numbered item, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line; a T-number names a task in that specification's task list. The old specifications are named by their numbers: 001 (a vocabulary and its concepts), 002 (names and descriptions in several languages), 005 (concepts keep the identifier they were published under) and 007 (an import keeps every published language). 001 and 002 are now FS-001, save 001's identifier sections and 002's supplied slug, which are FS-002 with 005; their test factories are FS-014 (developing the package); 007 is FS-005 (importing a vocabulary), and the sections of it here are those on how an imported row's slug is made. Where the text names a roadmap item ("roadmap R2", "R4 owns that moment") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research means that section of the same old specification. Issue and pull request numbers are this repository's. A research section and the decisions it points to are in the topic of the same name in [research.md](research.md) and [decisions.md](decisions.md).

## How a concept was first named

From 001.

Decisions that resolve the plan's open technical points. Format: decision · rationale · alternatives.

### R8 — Concept's preferred label is a single field this slice; #16 grows it

**Decision**: `Concept.label` is a plain `CharField` holding the default-language preferred label. It
seeds the slug and makes the object meaningful.

**Rationale**: multilingual labels/definitions/notes are sibling #16, which extends label storage (into
the language-keyed shared/translated shape from the design notes) **without disturbing the identity
mechanism** — the slug-from-label and computed-URI paths are what must stay stable, and they will. This
seam was accepted when the spec was approved (`decisions.md` item 1). Keeping the label a single field now is the
simplest thing that satisfies this slice.

**Alternatives**: introduce the JSON shared/translated document now — rejected for this slice: it is
#16's charter and has no other consumer here; building it now is exactly the speculation Article II/III
warn against. The identity seam, not the label storage, is the load-bearing part, and it is preserved.

## Names and descriptions in several languages

From 002.

Decisions taken at planning, with the reasoning that makes each defensible. The load-bearing one is
the storage shape; the rest follow from it. Decisions the maintainer ruled on while the spec was written live in `decisions.md`; this
file is the technical layer.

### R1 — Storage: relational child models, not django-parler + JSON documents

**Decision.** Store per-language, multi-valued labels and notes as two concrete relational child
models — `ConceptLabel` and `ConceptNote` — each a row per (concept, language, kind, value). The
`brainstorm.md` lean toward django-parler plus a shared/translated JSON document and a predicate
registry is **not** adopted in this slice.

**Why.** The document-plus-registry apparatus earns its keep at two boundaries that do not exist
yet: *import escrow* for arbitrary unknown predicates (roadmap R2) and the *key-value predicate
editor* (roadmap R5). #16 has neither. What it has is a fixed, known set of SKOS lexical and
documentary predicates, each with a declared cardinality and translatability — which relational rows
model directly and index natively. Choosing rows now honours constitution Articles II (Simplicity)
and III (Anti-Abstraction): no new runtime dependency, no JSON-in-column query gymnastics, ordinary
Django constraints do the enforcing (one preferred label per language is a `UniqueConstraint`).

**Cost, named (Article VIII discipline — deliberate, not silent).** If R2/R5 later want the
document+registry model, a relational→document migration is required. That is a tracked, testable
step at the point its consumer arrives, and it does not touch the identity mechanism (URIs are
composed from slugs, not from label storage). Deferring is cheaper than carrying an unused
abstraction across every intervening feature. **Flagged for the maintainer when the plan was approved**, because it
overturns a `brainstorm.md` lean.

**Alternatives rejected:**

- *django-parler translated fields.* parler models one translated row per (object, language) with
  single-valued fields; SKOS's many-alt-labels-per-language do not fit without stuffing JSON lists
  into a parler field, which is the worst of both worlds (a heavy dependency AND JSON querying).
- *JSON document + projected columns now.* Real long-term design, but its value is escrow and a
  dynamic predicate set — both absent here. Building it now is the premature-generalisation the
  feature framework explicitly guards against.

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

### R4 — Language configuration

**Decision.** Available languages are `settings.LANGUAGES`; the application default is
`settings.LANGUAGE_CODE`. `ConceptScheme` gains `default_language` (a `CharField`, `blank=True`,
choices bound to `settings.LANGUAGES`); an `effective_default_language` property returns the override
or falls back to `settings.LANGUAGE_CODE`. Language values on labels/notes validate against
`settings.LANGUAGES`.

**Why.** Standard Django i18n configuration, no bespoke registry (Simplicity). Storing the override
as a plain code with a property fallback keeps the "app default unless overridden" rule in one place.

### R5 — Notes and definition as one `ConceptNote` model, typed by kind

**Decision.** One `ConceptNote(concept, language, kind, value)` model covers `definition` and the six
documentary notes (`scopeNote`, `example`, `editorialNote`, `historyNote`, `changeNote`, `note`),
`kind` a choices field over the SKOS predicate names. Multiple rows per (concept, language, kind) are
allowed (SKOS permits repeated notes); no uniqueness constraint on notes.

**Why.** They are handled identically (language-tagged text); a shared model with a `kind`
discriminator is simpler than seven fields or seven models (Anti-Abstraction) and makes the later RDF
mapping a single kind→predicate table. `definition` is not special-cased structurally; if a hot
index on the default-language definition is ever wanted, it is an additive projection decision, out
of scope here.

### R6 — Label search indexing

**Decision.** The identity/lookup value (`Concept.label`) and the `ConceptLabel(language, kind, text)`
lookup path are indexed for label search; `ConceptNote.value` (free prose, no lookup path this slice)
is deliberately unindexed, recorded per Article XIII. The `(concept, language)` uniqueness for
preferred rows is a `UniqueConstraint`.

**Why.** FR-015 + Article XIII: a field with a query path is indexed, and an unindexed queryable
field is a recorded decision. Label search (by pref/alt/hidden text) is the real query path this
feature introduces; note prose is not searched yet (that is browsing, R6).

### R7 — No new runtime dependency; test tooling unchanged

**Decision.** No runtime dependency is added (R1 avoids parler/rdflib). Tests use the existing
`pytest`/`pytest-django` + `factory_boy` from `mvp-shared[test]`; add `ConceptLabelFactory` and
`ConceptNoteFactory` and extend `ConceptFactory` for multilingual traits, mirroring the source tree
per the project's testing standard.

**Why.** `deptry` fails a declared-but-unused dependency, and this slice imports neither parler nor
rdflib. Keeping the scaffold lean keeps every check passing from the first commit.

### R8 — Supersession annotation of #15's artifacts

**Decision.** As part of this feature's PR, annotate the specific #15 statements this feature
overrides — its `spec.md` single-label assumption, the `data-model.md` `Concept.label` "one label"
note, and `decisions.md` §1 — with strikethrough plus a forward "Superseded by 002 (#16)" tag, and
add a line to #15's `decisions.md` recording the external supersession. The `label` field itself is
**not** struck (it survives, meaning clarified). Surgical and atomic with the change, per the
cross-spec supersession convention.

**Why.** The maintainer's rule that a later feature may supersede an earlier one needs a visible paper trail, or
a future reader trusts a stale decision. Strikethrough preserves the history; the forward tag makes
the current truth unambiguous. A dedicated task carries it so it lands in this PR.
