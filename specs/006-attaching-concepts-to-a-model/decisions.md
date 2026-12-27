# FS-006 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/009-attach-concept-to-model/decisions.md (all of it: the opening and D1 to D9)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/009-attach-concept-to-model/spec.md (its Clarifications, both sessions, every question and answer)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/010-attach-several-concepts/decisions.md (all of it: the opening and D1 to D16)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/010-attach-several-concepts/spec.md (its Clarifications, both sessions, every question and answer)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line; a T-number names a task in that specification's task list, and a phase name (US0, Phase F) a phase of that list. The old specifications are named by their numbers: 009 (attaching one concept to a model) and 010 (attaching several), both now FS-006. Where the text names either in its old "FS-0NN" form, the prefix is dropped so it cannot be read as a new number; 010's "A collection (FS-004)" means collections, which are FS-004 now as then. An "Article" is an article of `CONSTITUTION.md`. Where the text names a roadmap item ("R2", "R3", "R4") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research ("`research.md` R2", "009's R1") means that section of the same or the named old specification. A file the text names beside it (`plan.md`, `tasks.md`) belonged to the old specification's own folder. Issue and pull request numbers are this repository's: #86 and #87 are the issues 009 and 010 were written for, and #88 and #89 those for search-as-you-type selection and the admin (FS-009). The text was written when a field named its vocabulary by slug and pointed at the relational `Concept` model; what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 009.

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking the
maintainer. Each entry states what was unclear, what was chosen, and why the choice is defensible.
The spec is the contract. This file is why the contract reads the way it does.

### Clarifications, session 2026-08-11 (intake)

One decision was taken with the maintainer at intake, because it decides whether the field is usable in a project whose deployment order has not yet run an import.

### Clarifications, session 2026-08-11 (coverage scan)

Four further ambiguities surfaced by the structured coverage scan over the drafted spec, resolved here against the intake decision, `CONTEXT.md`, and the constitution.

From 010.

Its opening paragraph repeats 009's, above, word for word, and is kept once.

The single-value field ([#86](https://github.com/SamuelJennings/django-controlled-vocabularies/issues/86),
`specs/009-attach-concept-to-model/`) settled naming by slug, the missing-vocabulary check, the
constraint's enforcement layer and the label readback, and those decisions are inherited here rather
than retaken. What follows is only what a *set* of concepts makes different.

### Clarifications, session 2026-08-12 (intake)

One decision was taken with the maintainer at intake, because it decides what the feature is rather than how it is built.

### Clarifications, session 2026-08-12 (coverage scan)

Four further ambiguities surfaced by the structured coverage scan over the drafted spec, resolved here against the intake decision, the delivered single-value field, `CONTEXT.md`, and the constitution.

## A vocabulary that has not been loaded yet

From 009.

### Clarification, session 2026-08-11 (intake)

- **Q: A field is declared in code, but the vocabulary it names is data that arrives by import. What happens on an install where that import has not run yet?** → A: The field never fails at import or migration time over a missing vocabulary. The gap is reported as a Django system check, so it surfaces in CI and on deploy, and at runtime the field simply has nothing to offer. Whether an empty value is then an error is decided by the field's own required-or-optional declaration, exactly as for any other Django field. The alternative — refusing to boot — would make a fresh install unbootstrappable, because the vocabulary can only be imported by a project that is already running. Integrated into FR-003, FR-004, and User Story 4.

### Clarification, session 2026-08-11 (coverage scan)

- **Q: A system check that fails stops `migrate` from running. Does this one?** → A: No. It is a warning, not an error, and it carries a stable identifier so a project that knows the vocabulary arrives later can silence it. An error would contradict the intake decision directly: `manage.py migrate` runs the system checks first, so an error on a missing vocabulary would block the migration that creates the tables the vocabulary is imported into. The check must also stay silent when it cannot ask the question at all — an unmigrated or unreachable database is not evidence that a vocabulary is missing. Integrated into FR-004 and Edge Cases.

### D1 — A missing vocabulary is a warning, never a failure to start

The maintainer's decision at intake, recorded here because it is the one that shapes most of the
rest of the spec.

A model field is read when Python imports the module holding it. A vocabulary is rows in a table.
The two arrive at completely different times, and there is no ordering that lets a declaration
assume its vocabulary is present: on a fresh install the vocabulary is imported by a management
command, which needs the tables, which need `migrate`, which needs the models to import cleanly.
A declaration that refused to load without its vocabulary would make the package impossible to
bootstrap, and would break every CI run that starts from an empty database.

So the declaration carries the vocabulary's name and nothing more, and the gap is reported by a
system check. That puts it where a developer already looks — `manage.py check` runs in CI, and
`migrate` and `runserver` run it too — rather than in an exception at an arbitrary import.

**ADR:** none — a feature-level decision about this field's failure behaviour, not a standing rule.

### D3 — The check is a warning, and it is silent when it cannot ask

Django runs the system check framework before most management commands, including `migrate`. A
check returning an `Error` stops the command. So a check that errored on a missing vocabulary would
block the migration that creates the table the vocabulary is imported into, which is D1 inverted.
It has to be a `Warning`.

A warning that cannot be turned off is noise for the project that knows perfectly well the
vocabulary arrives in a later deployment step, so it carries a stable identifier and
`SILENCED_SYSTEM_CHECKS` handles the rest. That is Django's own mechanism for exactly this, and
inventing a package setting to duplicate it would be the anti-abstraction Article III warns about.

The third part is the one most likely to be missed in implementation. The check queries the
database, and it runs in states where the database has no tables yet — the first `migrate` on an
empty database is precisely that state. A missing table is not evidence that a vocabulary is
absent, so the check reports nothing rather than either raising or claiming the vocabulary is
missing. The same holds for a database that cannot be reached at all.

**ADR:** none — an implementation-shaping constraint inside one feature.

## How a field names its vocabularies

From 009.

### Clarification, session 2026-08-11 (coverage scan)

- **Q: How does a declaration name its vocabulary, given the vocabulary may not exist when the declaration is read?** → A: By the URI of the vocabulary's concept scheme (#233, ADR 0026). The candidates are its slug, its URI, and a reference to the row itself. A row reference is ruled out by the intake decision, since resolving one needs a database. A slug is ruled out because it is a name one site gives a vocabulary: a model shipped in a reusable app cannot know it, and two apps could use one slug for different vocabularies. Every vocabulary the package holds arrives from a published file that states its URI, so the URI is the same on every machine. A declaration naming a URI no vocabulary holds is caught by the very check the intake decision adds, which reports the named vocabulary as absent. Integrated into FR-002 and Edge Cases.

### D2 — The declaration names its vocabulary by slug

Three candidates, and the intake decision eliminates one of them outright.

A reference to the vocabulary row itself is out, because resolving one needs a database query at
declaration time, which D1 forbids.

The URI is the tempting answer, because `CONTEXT.md` is emphatic that identity lives in the URI and
never in the primary key. It does not survive contact with the detail underneath that sentence. A
vocabulary's `uri` is only fixed once `static_uri` is set, which happens when an external publisher
assigned it or when this site publishes the vocabulary — and publishing does not exist until R4.
Until then the URI is *dynamic*: composed from the site's configured base address. The same
vocabulary therefore has one URI on a developer machine, another in staging, and another in
production, and a declaration naming any of them is wrong in the other two. A key that varies by
deployment is not a key.

The slug is unique app-wide, is the segment the local address is built from, and is a plain string
that needs no database to write down.

Its weakness is real and worth stating plainly: for a locally authored vocabulary the slug is
re-derived from the name on every save, so renaming a vocabulary moves its slug and orphans every
declaration naming it. Three things make that acceptable. The failure is loud, because it is
precisely the state D1's check reports. It is avoidable, because `slug_is_manual` already exists to
pin a slug that must not move. And it is temporary in the direction that matters, because a
published vocabulary's slug is frozen by the same mechanism that freezes its URI.

**ADR:** none yet — if #87, #88 and #89 all confirm the slug as the declaration key, the rule is
worth promoting to an ADR at the end of R3 rather than at the start.

From 010.

### D9 — A declaration names zero, one, or several vocabularies

Raised by the maintainer on 2026-08-12, after the design review and before any code existed. It
supersedes the part of D2's context that assumed exactly one vocabulary, and it replaces FR-002's
refusal of an unnamed one.

The original requirement was written from the single-value field's shape, where naming exactly one
vocabulary is the whole point, and it carried that assumption across without re-examining it. The
argument for refusing an unnamed vocabulary — that an unconstrained field is a plain many-to-many
and offers none of this field's guarantees — turns out to be wrong on its own terms. An
unconstrained `MultiConceptField` still protects its references from deletion, still reads back labels
and identifiers, and still enforces the required-set rule. Those are three of the five guarantees,
and they are the three a plain many-to-many does not give you.

The use case is ordinary rather than exotic. Research metadata routinely carries keywords drawn
from whatever the project has imported, and more often from a named handful of published schemes
than from exactly one. A field that cannot express either shape sends those projects back to the
hand-rolled relation this package exists to remove.

**Three shapes, one parameter.** `vocabulary="rock-type"` restricts to one. `vocabulary=["gcmd",
"agu-index"]` restricts to the union. Omitting it restricts nothing. All three are the same `Q`
construction — `scheme__slug`, `scheme__slug__in`, or no filter at all — so the list form costs
almost nothing beyond the bare omission, and it is the form most research profiles actually want:
"keywords from GCMD or AGU" is a boundary, and without a list the only way to name two vocabularies
would be to accept every vocabulary.

**What is given up, stated rather than implied.** A field naming no vocabulary makes no promise
about which concepts land in it. The write-path refusal has nothing to enforce, the form offers
every concept, and the system check has no vocabulary that could be missing so it reports nothing.
The README says this in as many words. A field that quietly offers a weaker guarantee than its
siblings is worse than one that says what it does not do.

**ADR:** none — a decision about this field's declaration options, taken before release, with no
existing behaviour to supersede. Article VIII's data contract is untouched: nothing here changes a
concept's URI or its serialized form.

## Where the restriction is enforced

From 009.

### Clarification, session 2026-08-11 (coverage scan)

- **Q: Where does the vocabulary constraint bite — at validation, or in the database?** → A: At validation, through the field's own validation and the choices it offers, in the same place every other rule in this package is enforced. A bulk queryset write bypasses model-level rules, and this rule is no different. A database-level constraint would have to duplicate each concept's vocabulary onto the consuming table to be checkable, which trades a real schema cost and a synchronisation problem against a bypass that requires deliberately writing around the model layer. Integrated into FR-005 and Assumptions.

### D4 — The vocabulary constraint is validation, the delete guard is the database

These two guarantees sound like one guarantee and are enforced in different places, which is worth
being explicit about because the difference shows up in exactly one scenario a reader will ask
about: bulk queryset operations.

The vocabulary constraint is a model-layer rule. `Model.full_clean()` and form validation refuse a
concept from the wrong vocabulary, and the choices a form offers make one unreachable in the first
place. A `queryset.update()` writes around all of it. That is not a gap peculiar to this feature —
`CONTEXT.md` already records the same for `static_uri`, and it is true of every `clean()` method in
every Django project. Closing it at the database would mean copying each concept's vocabulary onto
the consuming table so a check constraint could compare them, which buys a bypass nobody reaches by
accident at the cost of a denormalised column that must be kept in step forever.

The delete guard is different, and it does not have that weakness. Article IX requires
`on_delete=PROTECT`, which lives in the relation itself, so it holds against a bulk delete and
against a cascade arriving from the vocabulary above it. That asymmetry is deliberate and is stated
in the spec's Assumptions so it is not read later as an inconsistency.

**ADR:** none — Article IX already carries the standing rule this applies.

From 010.

### Clarification, session 2026-08-12 (coverage scan)

- **Q: Where does the vocabulary constraint bite, given a many-valued relation is written through its own manager rather than by assignment?** → A: At form validation, in the choices a form offers, **and on the relation's own write path**. For the single-value field, validating the record was enough, because the value is an attribute of the record and record validation sees it. A many-valued relation is not: it is written by its own manager, after the record is saved, and validating the record never inspects it. Leaving enforcement at record validation alone would mean the ordinary way to use this field — adding concepts through the relation — carries none of the guarantee the field exists to provide, which is the difference between this field and a plain many-to-many to `Record`. The refusal therefore holds wherever a membership is created, and the message names the expected vocabulary as the single-value field's does. Integrated into FR-005 and Assumptions.

### D2 — The constraint must bite on the relation's own write path, not only at validation

This is the one place where copying the single-value field's answer would produce a field that does
not work.

009 put the vocabulary constraint at model and form validation, and that was right there,
because a single-value field's value is an attribute of the record: assign it, validate the record,
and the check runs over what you assigned. `CONTEXT.md` records the resulting rule for the whole
package — model-level rules are enforced at validation, and a bulk queryset write goes around them.

A many-valued relation breaks the premise that argument rests on. Its contents are not an attribute
of the record. They live in a separate table, they are written through the relation's own manager
after the record is saved, and validating the record does not look at them at all. The ordinary,
documented, entirely non-exotic way to attach a concept is to write the relation — and that path
would carry no constraint whatsoever. A developer would follow the obvious usage, put a concept
from the wrong vocabulary into a record, get no complaint from anything, and the field's central
guarantee would be decorative.

That is a different situation from the bulk-write bypass `CONTEXT.md` describes. A bulk write is a
deliberate step around the model layer, taken by someone who knows they are taking it. Writing a
relation through its manager is not a step around anything; it is the interface.

So the refusal holds wherever a membership is created. A write carrying several concepts is refused
whole rather than partially applied, because a half-applied write leaves the record in a state
nobody asked for and the caller has no way to discover which members landed.

What stays bypassable is a write aimed straight at the join table, which is the true equivalent of
the bulk-write case and is left exactly as permissive as every other model-level rule in this
package.

**ADR:** none yet — this is a feature-level reading of an existing standing rule rather than a new
one. If a third feature needs the same distinction, the rule in `CONTEXT.md` should be amended to
state it, and that amendment is an ADR.

### D16 — the write-path refusal checks both directions

**Context.** T005 connected the `pre_add` receiver and ignored reverse-direction writes, on the
reasoning that a reverse write carries the owner model's primary keys in `pk_set` rather than
concepts', so checking `pk_set` against the vocabulary would be meaningless.

**Problem.** The premise is true and the conclusion does not follow. Django gives every relation a
live reverse accessor unless the declaration hides it with `related_name="+"`, so
`concept.deposit_set.add(a_deposit)` reaches the same through model as
`deposit.rock_types.add(a_concept)`. Reproduced on the plainest possible declaration —
`Deposit.rock_types`, which names no `related_name` at all: the forward write of a Mineral concept
is refused, the reverse write of the same concept succeeds in silence, and the membership then reads
back through the plural accessors as if it were legitimate. FR-005 and SC-002 were both false as
implemented.

**Decision.** Check both directions, with a different question in each. On a forward write the
incoming concepts are `pk_set` and are resolved in one query, as before. On a reverse write the
single concept being attached is `instance`, and its scheme is what the vocabulary is checked
against. Same `ValidationError`, same message.

**Verified.** Three tests drive the real relation managers: the default reverse accessor, a named
one, and a valid reverse attach that must still succeed. The two refusal tests fail against the
`reverse` early return and pass against the fix.

**Author.** Found in review as finding 1 (critical) and applied before merging.

**ADR:** none — it closes a hole in an existing feature-level rule (D2) rather than adding a standing
one. The generalisation worth keeping is about testing rather than architecture: a guarantee stated
over "the relation" has to be exercised from both of the relation's ends, because Django gives every
relation a reverse accessor whether or not the declaration mentions one.

## Options the field sets itself

From 009.

### D9 — `limit_choices_to` is refused, not merged (review finding 3)

`ConceptField` sets `limit_choices_to` to express the vocabulary constraint itself. A consumer
passing their own was silently discarded: `get_limit_choices_to()` returned only the scheme
filter, so a consumer narrowing choices further shipped a form offering more than they asked for
and nothing said so.

Refused with a `TypeError` at construction, the way `on_delete` already is. Combining the two `Q`
objects with `&` is the larger design change and is not what the failure demanded — a consumer who
needs a narrower set can filter the form field's queryset in their own `ModelForm`.

**ADR:** none yet — the same call as D2's. It is a feature-level choice about one field's
constructor today. If #87's `MultiConceptField` and #88's widget reach the same answer, "a field that
owns a relation option refuses a consumer's override rather than merging it" becomes a standing
rule for the package's field family and earns an ADR then.

## A concept a row holds cannot be deleted

From 009.

### D6 — Observed drift: Article IX still describes a per-concept lifecycle

Not a decision, recorded because this feature is the first to read Article IX in anger.

Article IX says referenced concepts are removed via deprecation, "`draft` → `published` →
`deprecated`". The closing comment on
[#19](https://github.com/SamuelJennings/django-controlled-vocabularies/issues/19) supersedes that
model: publication is a vocabulary-level, one-way release event, and a concept carries only a
deprecated marker rather than a three-state status. `CONTEXT.md` still carries the old shape too.

Nothing in this feature depends on which is right, because neither publication nor deprecation
exists yet and this spec assumes only that a concept is present or absent. The clause that *is* in
force — `on_delete=PROTECT` — is unambiguous and is implemented here. The reconciliation belongs to
R4, where publication is actually built. Raised to the maintainer when the spec was approved so it is a known
inconsistency rather than a surprise found during R4.

**ADR:** none from this feature. R4 should amend Article IX and the `CONTEXT.md` Lifecycle row
together.

From 010.

### Clarification, session 2026-08-12 (coverage scan)

- **Q: What happens to the memberships when the consuming record itself is deleted?** → A: The record goes, its memberships go with it, and every concept it held survives untouched. The protection runs one way — it exists so nobody can pull a concept out from under a record, not so a record cannot be deleted. This matches the single-value field, where deleting the record leaves the concept alone. Integrated into FR-007 and User Story 3.

### D5 — Deleting a consuming record removes its memberships and keeps the concepts

The protection Article IX requires runs one way: a curator must not be able to pull a concept out
from under a record. It says nothing about the record, and a record that could not be deleted
because it happened to be tagged would make the field a liability to declare.

This matches the single-value field exactly, where deleting the record leaves the concept alone,
and it is the only reading consistent with what the concepts are — shared reference data that
outlives any particular consumer of it.

**ADR:** none — it restates Article IX's existing one-way protection for a second field type and
matches the single-value field exactly, so it adds no standing rule.

## Reading a concept back

From 009.

### Clarification, session 2026-08-11 (coverage scan)

- **Q: In which language does a record read back its concept's label?** → A: The active language, falling back to the concept's `pref_label`, its name in the vocabulary's default language, when the concept carries no preferred label in the active one. A concept that has any name has a `pref_label`, so the readback does not come back empty for a concept that is named. Returning nothing for a site whose active language a vocabulary does not carry would make the readback unusable for exactly the multilingual case G6 exists to serve. The underlying per-language read, `label()`, stays available for a caller that wants one specific language. Integrated into FR-008.

### D5 — The label readback falls back to the vocabulary's default language

`Concept.preferred_label(language)` returns `None` when the concept has no preferred label in that
language. Handing that behaviour straight to a consuming record would mean a site running in German
against an English-only vocabulary renders empty strings everywhere, and every consumer writes the
same two-line fallback the package should have written once.

The fallback target is the vocabulary's own default language, because a concept is guaranteed to
carry a preferred label there — that is the label its identity is anchored on. So the readback is
total for any concept that exists, which is what lets a template use it without a guard.

This adds a resolution rule rather than replacing one. `preferred_label(language)` keeps its exact
current behaviour for a caller that genuinely wants to know whether a specific language is present,
which import reporting and the future editor both need.

**ADR:** none — a behaviour of this field, layered over an existing model method that is unchanged.

## A set of concepts

From 010.

### Clarification, session 2026-08-12 (intake)

- **Q: Does the set of attached concepts carry an order the consuming project can rely on?** → A: No. The set is unordered, and a record's concepts come back in a stable but unspecified order. Tagging a dataset with several methods reads as a set rather than a sequence, and an order would put a position on every membership of every consuming model permanently, for a want nobody has stated. The collections feature already covers deliberately ordered groupings of concepts, on the vocabulary side where the order is the publisher's. If ordered tagging is ever wanted on the consumer side, it arrives then as its own feature. Integrated into FR-001 and Assumptions.

### Clarification, session 2026-08-12 (coverage scan)

- **Q: A record already holds a concept and the same concept is attached again. Is that an error?** → A: No. It is a set, so attaching a concept already present leaves the record holding it exactly once and reports no error. Refusing would make a caller check membership before every write for no benefit, and a set with a duplicate in it is not a state the feature has any reading for. Integrated into FR-001 and Edge Cases.

### D1 — The set is unordered

The maintainer's decision at intake.

An order over a record's concepts is not free. It has to live somewhere, and the only place it can
live is on the membership itself, which means every consuming model in every project carries a
position column forever, written on every attachment and read on every access. That is a permanent
cost paid by every consumer.

Against it, the use the issue actually describes: a dataset tagged with several methods, a
publication covering several topics. Neither reads as a sequence. Nobody asks which method came
first.

The package already has an answer for concepts that genuinely belong in an order, and it is on the
other side of the relationship. A collection (FS-004) is a curator's deliberately grouped set of
concepts with an optional order, and it lives in the vocabulary, where the person who knows the
order owns it. A consumer that needs an ordered set of concepts is describing a collection, not a
tagging field.

If ordered tagging on the consumer side is ever wanted, it arrives then as its own feature, with a
use case to shape it. Adding it now would be speculation, which Article II rules out.

**ADR:** none — a feature-level decision about this field's shape, not a standing rule.

### D4 — Attaching a concept twice is a set operation, not an error

A record either holds a concept or it does not. There is no reading of the feature under which a
record holds a concept twice, and no consumer has anything to do with the information that it was
attached again.

Refusing the second attachment would mean every caller checks membership before every write, which
is work for no benefit and a race in any concurrent path.

**ADR:** none — this is what a set means, not a rule this project chose and could have chosen
differently, so there is nothing for a standing record to carry.

## Required means at least one

From 010.

### Clarification, session 2026-08-12 (coverage scan)

- **Q: What does declaring the field required mean, when a many-valued relation has no empty state at the database level?** → A: At least one concept, checked when a record is validated and by any form built from the model, and the field declared optional accepts a record holding no concepts at all. A record is saved before its memberships can be written, so the check is a validation rule rather than a storage constraint, and a project that writes memberships without validating gets the same latitude it gets everywhere else in this package. Integrated into FR-010 and User Story 5.

### D3 — Required means at least one concept, checked at validation

"Required" has an unambiguous meaning for an ordinary field: the column rejects null. A many-valued
relation has no column and therefore no empty state to reject, so the word has to be given a
meaning deliberately or every consumer will invent one.

The meaning chosen is the one Django's own forms already use for this shape: a required
many-valued field demands at least one selection. Taking it any further — enforcing it in the
database — is not possible without a trigger, because the record must exist before its memberships
can be written, so there is an instant in every single successful save where the set is empty and
correct.

That instant is also why this is a validation rule and not a save-time refusal. Refusing to save a
record whose set is empty would refuse the first half of every legitimate write.

A project that writes memberships without validating gets the same latitude it gets from every
other model-level rule here, which is the consistency `CONTEXT.md` already documents.

**ADR:** none — a feature-level decision about this field's declaration options.

### D8 — The required-set rule is installed onto `full_clean`, guarded on the primary key

D3 fixed the meaning of required. This fixes where it runs, and the constraints are not stylistic.

Django gives a field no hook into model validation for a many-valued relation: `full_clean()` calls
`clean_fields()`, which iterates `_meta.fields`, which excludes many-to-many by an explicit filter
(`research.md` R2). Either the rule runs at the form layer only — which would leave FR-010's first
half unimplementable as approved — or the field installs the check itself. It installs it, once per
consuming class, delegating to the original.

**One installation, every field.** The wrapper is installed once per class, so it cannot be bound to
the field that triggered the installation — a second required `MultiConceptField` on the same model would
then go unenforced with nothing raising. It resolves the class's required `MultiConceptField`s at call
time and applies FR-010 to each.

Two further constraints came out of the probe rather than out of taste:

- **An unsaved record is skipped.** Touching the relation descriptor when the primary key is `None`
  raises `ValueError`, and `full_clean` catches only `ValidationError`, so an unguarded check turns
  an ordinary `ModelForm.is_valid()` on a new object into an uncaught crash. It is also the correct
  semantic: a record exists before its memberships can, so an empty set on an unsaved record is the
  right intermediate state of every legitimate creation.
- **Other errors survive.** The wrapped `full_clean` raises before the added check runs, so the check
  catches that `ValidationError`, merges its own message into the error dictionary under the field's
  name, and re-raises. A record with a bad character field and an empty required set reports both.

The cost is honest: this is the most invasive thing the feature does, because it modifies a class the
package does not own. It is bounded — one wrapper per class, delegating, merging — and it is the
price of `full_clean()` meaning what the spec says it means. A consuming model that overrides
`full_clean` after declaring the field would shadow it, which the README states.

**ADR:** none — a mechanism internal to this field, not a rule anything else inherits. It becomes
ADR-worthy only if a second feature needs the same installation trick, at which point the pattern is
the decision rather than this instance of it.

### D14 — the required-set wrapper is guarded on the method, not on a class flag

**Context.** T009 installs a `full_clean` wrapper once per consuming class. The design review's
correction to D8 made the wrapper resolve the class's required `MultiConceptField`s from
`type(self)._meta.get_fields()` at call time, so that a model declaring two required fields has both
enforced. tasks.md also carried the earlier instruction to guard the install on `cls.__dict__`
rather than `getattr`, on the reasoning that a subclass inheriting the flag would lose the check.

**Problem.** The two instructions interact. With call-time resolution the inherited wrapper already
covers a subclass's own fields, so the `__dict__` guard does not preserve a check — it installs a
second wrapper around the first. Verified structurally on a multi-table pair: the parent carries one
wrapper, the child carries a second nested around it, and each enumerates the same fields, so every
empty required field on the child is reported twice.

**Decision.** Guard on the resolved method instead. `_install_required_set_check` tags its wrapper
with `_multi_concept_field_required_set_check` and returns early when `cls.full_clean` already carries
that tag. A subclass that inherits the wrapper installs nothing; a subclass that overrides
`full_clean` itself gets an untagged method and is wrapped normally. The `__dict__` guard's original
purpose is served by call-time resolution, which is the mechanism that made it unnecessary.

**Verified.** `TestMultiConceptFieldRequiredSet::test_an_inheriting_model_does_not_get_a_second_wrapper`
fails against the `__dict__` guard and passes against the tag.

**Author.** Applied when the stories were brought together before review, rather than in the story's own change: the interaction was
visible only once T009's code and the review's correction were both in front of the same reader.

**ADR:** none — a mechanism internal to this field's own installation, the same class of decision as
D8, which it corrects. It becomes ADR-worthy only if a second feature installs a validation wrapper
the same way, at which point the pattern is the decision rather than this instance of it.

## Two fields, two implementations

From 010.

### D6 — Whether the two fields share an implementation is a design question, not a spec one

The obvious move on reading this feature is to factor the vocabulary constraint, the check and the
readback out of the single-value field and have both fields use the shared thing. It may well be
right. It is not the spec's decision, and this feature does not assume it.

Article III is explicit that an abstraction is earned by a present, concrete second use rather than
assumed, and this feature is exactly that second use — which is an argument for extracting, not a
licence to have already done so. The judgement belongs in `plan.md`, made against the two
implementations once both shapes are known, and the outcome has to hold up at design review either
way. What the spec fixes is that the two fields present the same idea to a developer, not that they
are built the same way.

**ADR:** none at spec time. If the plan does extract a shared base, that is a public extension point
and Article VIII makes it part of the Python API contract, so it wants an ADR then.

### D7 — The two fields do not share an implementation (resolves D6)

Taken while planning, with both shapes in view, which is what D6 said it would take.

The overlap is smaller than the two features' matching prose suggests. `research.md` R1 to R6
establish that every mechanism differs: `ForeignKey` against `ManyToManyField`, `validate()` against
an `m2m_changed` receiver, an inherited `on_delete=PROTECT` against a generated through model, a
column's `null=False` against a validation hook installed on the consuming class. What actually
repeats is storing and stripping the `vocabulary` kwarg — about six lines — and the shape of the
contributed accessors.

A base class holding six lines of kwarg handling would have to sit above two classes with different
parents, so it would be a mixin invented to avoid a small duplication rather than a shared concept.
Article III's own instruction covers the case: prefer duplication over the wrong abstraction. The
next reader of a declaration should find out what it does in one hop.

One thing is genuinely shared and is treated that way: the system check already walks every field of
every model, and gains a second type in its filter. A widened filter is not an abstraction.

**ADR:** none — declining to extract is the status quo, and nothing downstream inherits it. If a
third consumption field ever arrives, the question is properly reopened then, and by that point an
extraction would have three uses to shape it.

## Translation

From 009.

### D8 — The on_delete/vocabulary refusals are exempt from the translation sweep

`fields.py` raises two bare `TypeError`s from `ConceptField.__init__()`: a consumer-supplied
`on_delete`, and a missing or empty `vocabulary`. Neither is wrapped with `gettext_lazy`, and
T012's standards test does not ask them to be.

Both fire at Python import time, while a project's own `models.py` is being read — before a
request exists, before a user is involved, before there is anyone to localize the message for.
The reader is the developer who wrote the field declaration, working from a traceback in their
own terminal or CI log, exactly like Django's own `TypeError`s for a malformed field (an
unrecognised kwarg, an invalid `on_delete` value) which are equally untranslated. Wrapping them
would suggest an end user might see one, which they cannot: a model that raises at import time
never serves a page.

So `TestFieldsChecksI18nSweep`'s visitor (`tests/test_standards.py`) does not treat `TypeError`
as a sink at all — only `ValidationError`, `checks.Warning`, `checks.Error`, `help_text`/
`verbose_name` keyword literals, and `error_messages`/`default_error_messages` dict values,
every one of them a message that can reach an end user through a form, an admin page, or
`manage.py check`. The two `TypeError`s are exempt by construction rather than by a special case
the visitor has to carve out and someone later has to remember why.

**ADR:** none — a scope boundary for one feature's translation sweep, not a standing rule.

From 010.

### D15 — The i18n sweep recognises a metadata key in any dict literal, not only `error_messages`

**Context.** T011 audits every string this feature's code puts in front of a person. T003's
generated through model builds its `Meta` as a plain dict passed to `type("Meta", (), {...})`,
carrying `verbose_name` and `verbose_name_plural` — both already wrapped in `gettext_lazy` in the
real code, but a shape the sweep's existing keyword-argument checks (`ForeignKey(verbose_name=…)`,
`kwargs.setdefault("verbose_name", …)`) cannot see, because the dict is a positional argument to
`type(...)`, not a keyword.

**Decision.** Rather than add a third special case gated on the variable name `meta` (mirroring how
`error_messages`/`default_error_messages` are matched by name), `_FieldsChecksI18nVisitor` gained a
`visit_Dict` that flags any dict literal's value under a `help_text`/`verbose_name`/
`verbose_name_plural` key, wherever that dict appears. This is strictly broader than the one shape
T003 actually uses, but it costs nothing extra to check and it means a future dict-shaped `Meta` —
or any other dict carrying one of these keys — is covered without a fourth special case.
`verbose_name_plural` was added to `_FIELD_METADATA_KEYWORDS` for this, since the through model's
`Meta` carries both.

**Verified.** `TestFieldsChecksI18nVisitorCatchesAViolation::test_catches_a_bare_verbose_name_dict_literal_value`
proves the new visitor method against a synthetic snippet. Separately, `verbose_name` in the real
`fields.py` and `hint` in the real `checks.py` were each unwrapped by hand, in turn, and
`TestFieldsChecksI18nSweep`'s parametrized test against the real files was watched to fail on each
before being restored — proving the sweep catches a real regression in both modules it covers, not
only the synthetic snippets `TestFieldsChecksI18nVisitorCatchesAViolation` feeds it.

**Revisit if:** a third dict-literal shape needs a different key set than
`_FIELD_METADATA_KEYWORDS` covers; this generic match can then narrow back to a name-gated check
for that one shape instead.

**ADR:** none — a test-tooling decision internal to this file's own AST sweep, not a change to any
shipped behaviour or public surface.

## Tests written while building

From 009.

### D7 — US-5's weakened-test flags are import lines, approved

The weakened-test check flagged `tests/test_fields.py` and `tests/test_models.py` as modified pre-existing
test files across `d07c48c..86227e4`. The check works at file granularity, so an append to a file
that also gains an import reads the same as a rewritten assertion.

The diff carries no change to any pre-existing test function. In `test_models.py` the modification
is one added import (`django.utils.translation`) and a new class inserted between two existing ones.
In `test_fields.py` it is two added imports (`ConceptLabel`, `translation`), an alphabetical reorder
of an existing `from django.db.models import` line, and a new class appended after the last test.
`TestConceptPreferredLabels` is untouched, which is what T010 relies on as its regression proof.

Approved as a legitimate refactor, recorded with this decisions.md entry.

**ADR:** none — a one-off triage of a tooling flag on one commit range, not a rule that outlives
this feature.

From 010.

### D10 — Two of the six consuming models land with the membership model, not held for the rest (during implementation, US0)

`tasks.md` lists the order T002, T003, T001, and T001 itself says its models can be written
either before or after T002/T003, "either way the phase is one sequential unit and exits green as a
whole." T003's own acceptance criteria say its tests run "against a real model from T001, none
against the helper in isolation" — so T003 cannot be proven without at least one consuming model
existing first, and its "two declarations on one model" case needs a second.

Rather than build all six of T001's models ahead of T003 (which would generate a throwaway
migration under the stock `CASCADE` through model, replaced the moment T003's `PROTECT` override
lands), or write T003 against a synthetic helper call the task explicitly rules out, the
implementation added exactly the two models T003's own acceptance scenarios require —
`Deposit` (one required `MultiConceptField`, proves the generated membership model's `PROTECT`/`CASCADE`
split) and `Survey` (two `MultiConceptField`s with `related_name="+"` on one model, proves the hidden
related_name rewrite and the absence of a double-registration warning) — as part of the T003 commit,
with their own migration. T001 adds the remaining four models and a second migration.

**Revisit if:** a later story finds the two-migration split (0002 under T003, 0003 under T001)
awkward to review. Migrations are squashed before merging regardless, so this is not expected to
matter past this branch.

**ADR:** none — a sequencing choice inside one phase of one branch, with no consequence that
survives the squash.

### D11 — Two write-path tests wrap the refused write in its own `transaction.atomic()` (during implementation, US2)

Not anticipated by `tasks.md`, `plan.md` or `research.md` — a mechanical consequence of how Django
implements the relation manager, surfaced only once the receiver from T005 actually raised inside a
test.

`ManyRelatedManager.add()` and `.set()` (`related_descriptors.py`) both run inside
`transaction.atomic(using=db, savepoint=False)`. When the `pre_add` receiver raises a
`ValidationError` from inside that block, and the block holds no savepoint of its own, the exception
poisons the whole connection: pytest-django's own transaction wrapping each test is left needing a
rollback, and the next query issued in that same test raises `TransactionManagementError` instead of
running. Two of T005's tests read the record's set back after the expected raise (to assert it is
unchanged, per the acceptance criteria), so both hit this.

The fix is the pattern Django's own docs use for asserting a raise from inside code that itself uses
`atomic(savepoint=False)`: give the raising call its own nested `transaction.atomic()`, which opens a
savepoint the exception rolls back to on its way out, leaving the outer test transaction usable
afterwards. No production code changed; this is a test-authoring detail, not a behavioural choice
about the field.

**ADR:** none — a Django transaction mechanic, not a decision about this feature's behaviour or
public surface.

### D12 — The check's "three vocabularies" scenario is tested against the existing two-vocabulary `FieldNote`, not a new fixture (during implementation, US6)

`tasks.md`'s T010 acceptance describes "a field naming three vocabularies of which one is absent"
as the case that proves the warning names only the absent slug, not the field's whole declaration.
The test app's only multi-vocabulary field is `FieldNote.keywords`, which T001 declared naming
two (`"rock-type"`, `"mineral"`), not three.

Adding a third vocabulary to `FieldNote` was rejected: US-8/T012's own acceptance criteria need a
concept from a vocabulary `FieldNote` does *not* name, to prove the write-path refusal, and widening
`FieldNote` to three named vocabularies would either remove that third, unnamed vocabulary or force
a fourth — changing a shared fixture another story's not-yet-landed task depends on. Adding a
wholly new model was rejected too: T001 already enumerated, deliberately, the one model per shape
`tasks.md` lists, and keeping a change inside its own story's files favours reusing what Phase F already
built over expanding shared test infrastructure for a scenario a smaller fixture already proves.

`test_reports_only_the_absent_vocabulary_when_a_field_names_several` uses `FieldNote` with only
`"Rock Type"` created, `"mineral"` left absent: the assertion is on the *mechanism* (iterate the
field's every named slug, warn only for the ones absent from the database), and two named
vocabularies with one absent exercises exactly the same code path three would — the only thing three
would additionally prove is that a second *present* vocabulary is also correctly excluded, which
`test_reports_nothing_once_the_multi_concept_fields_vocabulary_exists` and the pre-existing
`test_reports_nothing_once_every_named_vocabulary_exists` already exercise for `FieldNote` once both
its vocabularies exist.

**Revisit if:** a future story needs a genuine three-vocabulary fixture for its own reasons; this
test can then move onto it without weakening in the meantime.

**ADR:** none — a test-authoring scope decision, not a change to this feature's behaviour or public
surface.

### D13 — The accessors' collision-guard proof uses `isolate_apps`, not a new testapp model; the accessors also guard an unsaved record (during implementation, US4)

`tasks.md`'s T008 acceptance names the collision guard directly: "a model that already defines
either accessor name itself... keeps its own definition," the same guard `ConceptField`'s T011
proved against a real, purpose-built testapp model (`Artifact.get_mineral_label`). No existing
`MultiConceptField` testapp model both names no vocabulary (so the `multilingual_scheme`/
`single_language_scheme` fixtures' concepts can be attached without tripping T005's write-path
check) and already defines `get_keywords_labels()` itself — `Photograph` is the only
no-vocabulary model, and every other test in this file that uses it relies on the field-contributed
accessors being real, so adding a permanent pre-existing definition to it would either break those
or force a second no-vocabulary model. `TestMultiConceptFieldMembershipModel`'s own
`test_declaring_two_multi_concept_fields_on_one_model_warns_of_nothing` already establishes the pattern
for this exact situation — a throwaway model declared inside the test body under
`@isolate_apps("tests.testapp")` — so `test_a_models_own_definition_survives_the_contribution_guard`
follows that precedent rather than widening `tests/testapp/models.py` for a scenario the isolated
model proves just as directly, and without touching `tests/factories.py` (outside this story's
allowed files) to give it one.

Separately: `get_<name>_labels()`/`get_<name>_uris()` return `[]` for an unsaved instance
(`instance.pk is None`), not only for a saved one holding no concepts. `tasks.md` doesn't call
this out explicitly, but FR-008/FR-009 both say "a record holding nothing MUST return an empty
result rather than raise," and Django's many-to-many manager raises `ValueError` — not the
`AttributeError`-subclassing `RelatedObjectDoesNotExist` `ConceptField`'s singular accessors
already guard against — the moment its queryset is touched before the instance has a primary key.
Without the `pk is None` guard, `get_<name>_labels()`/`get_<name>_uris()` would crash on exactly the
required-`MultiConceptField`, not-yet-saved case `TestConceptFieldLabelAndUriAccessors`'s own
`test_both_accessors_return_none_on_a_required_field_with_nothing_attached` already covers for the
singular field. `test_both_accessors_return_an_empty_list_on_an_unsaved_record_rather_than_raising`
proves it against `Deposit`, the required `MultiConceptField`.

**Revisit if:** a future story needs a testapp model with its own pre-existing `get_<name>_labels`/
`get_<name>_uris` definition for other reasons; this test can then move onto it.

**ADR:** none — a test-authoring scope decision and a direct reading of FR-008/FR-009's own words,
not a change to this feature's behaviour or public surface beyond what those requirements already
state.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### How a field names its vocabularies

- **A field names each vocabulary by its URI, never by slug** (009's D2, "The declaration names its vocabulary by slug"; 009's R1, `Q(scheme__slug=<slug>)`; 009's R3, "resolves the distinct vocabulary slugs in one query"; 010's opening, "settled naming by slug"; 010's D9, `vocabulary="rock-type"`, `scheme__slug`, `scheme__slug__in`). `ConceptFieldMixin.normalise_vocabulary()` (`controlled_vocabularies/fields.py`) accepts a URI or a `Vocabulary` and refuses anything else through `require_uri()` with a `TypeError` that says to name the vocabulary by its URI. The restriction filters on `scheme__uri__in` (`ConceptFieldMixin.resolve_restriction()`). 009's specification was already rewritten to say so in its clarification on naming. Why: ADR 0026 (#233), which superseded ADR 0022; once the package stopped authoring vocabularies (ADR 0024), every vocabulary arrives with the URI its publisher gave it, so the URI is the same on every machine and a model in a reusable app can name it.
- **A field may say where a vocabulary is published.** `Vocabulary(uri, source=, format=)` is a frozen dataclass in `fields.py`; a field's migration records only the URIs (`ConceptFieldMixin.deconstruct()`), so changing a source needs no migration. Loading from a source is FS-007's.

### Restricting the choices

- **`limit_choices_to` is a callable, not a `Q` built in `__init__`** (009's R1, "The field sets `limit_choices_to=Q(scheme__slug=vocabulary)` in `__init__`"; its rejected alternative "A callable `limit_choices_to`. Unnecessary."). `apply_vocabulary()` installs `resolve_restriction` as `limit_choices_to`, which returns a `Q` at call time: `type=Record.Type.CONCEPT`, the vocabularies' URIs, and a collection or branch restriction when one is declared (FS-008). Why: the collection and branch restrictions must be read live (016's R2, ADR 0010, ADR 0027), and every path already calls `get_limit_choices_to()`, which invokes a callable.
- **The field points at `Record`, limited to concepts, not at a `Concept` model** (009's R4 and R7, `Concept.preferred_label`, `ConceptLabel`; 010's R1 to R6 probes on `Concept`). Both fields set `to="controlled_vocabularies.Record"` and the restriction always includes `type=Record.Type.CONCEPT`, so a collection is never offered or accepted, even by a field naming no vocabulary (`tests/test_fields.py::TestSharedVocabularyRestriction::test_a_collection_is_never_admitted`, `::TestMultiConceptFieldWritePathVocabularyCheck::test_a_collection_is_refused_even_by_a_field_naming_no_vocabulary`). Why: ADR 0024.
- **A form renders this package's search control, not Django's default select** (009's R1, "No custom queryset, no custom form field"). `ConceptFieldMixin.formfield()` returns `ConceptChoiceField` or `MultiConceptChoiceField` (`controlled_vocabularies/forms.py`); the restriction still reaches it through `get_limit_choices_to()`. The control is FS-009's.
- **The refusal message is chosen by `refusal()`** (009's R1, "`error_messages["invalid"]` is overridden"). `ConceptField.validate()` catches the foreign key's `invalid` error and raises again with the message `refusal()` picks: `invalid` naming the vocabularies' URIs, `invalid_unrestricted` for a field naming none, and `invalid_restricted` or `invalid_branch` for a restriction (FS-008), keeping the foreign key's own `params`.
- **The write guard reads the field's whole restriction and is connected for every field** (010's R3, "checks the incoming primary keys against the named vocabulary"; 010's D16). `refuse_concepts_the_restriction_does_not_admit()` filters the incoming concepts by `field.get_limit_choices_to()` in both directions, and `MultiConceptField.contribute_to_class()` connects it for every concrete declaration, so a field naming no vocabulary still refuses a collection.

### The column holds the concept's URI

- **The foreign key holds the concept's URI, not its database id** (009's R6, "one index on one integer column"; 010's R6, `"concept_id" integer NOT NULL`). `ConceptField.__init__()` sets `to_field="uri"` and refuses one from the consumer, and `create_membership_model()` gives the membership table's concept column `to_field="uri"`. A default is written as a URI, and `get_<field>_uri()` reads the column with no query (`tests/test_fields.py::TestConceptFieldStoresTheConceptsUri`). Why: #220, released as a breaking change (`CHANGELOG.md`), so a dump or an export can be read without a join.

### A vocabulary that has not been loaded yet

- **The check also stays quiet when no database is configured at all** (009's R3: "one `except DatabaseError: return []`"). `check_concept_field_vocabularies()` (`controlled_vocabularies/checks.py`) catches `DatabaseError` and `ImproperlyConfigured` (`tests/test_checks.py::TestChecksSurviveAnUnconfiguredDatabase`). Its message says the vocabulary "has not been loaded yet", naming the model, the field and the URI, and its hint names `manage.py sync_vocabularies` (FS-007). It is registered untagged in `ControlledVocabulariesConfig.ready()` (`controlled_vocabularies/apps.py`), as R3 decided.

### Reading a concept back

- **`display_label()` reads the record's own document** (009's R4: `Concept.display_label()` composed from two `preferred_label()` calls over `ConceptLabel` rows; R7: a query for the concept, its labels and its scheme, collapsed by `select_related("<field>__scheme")` and `prefetch_related("<field>__labels")`). `get_<field>_label()` calls `Resource.display_label()`, which returns the label in the active language from `data`, else `pref_label` (FS-001), with no further query. Reading it over a list costs one query per row for the concept, which `select_related("<field>")` collapses (`docs/how-to/attach-a-concept-to-a-model.md`); `get_<field>_uri()` costs none.

### Required means at least one

- **The required-set check is skipped while a `ModelForm` is validated** (010's D8: the wrapper applies to any record that has a primary key). The wrapper installed by `MultiConceptField.install_required_set_check()` runs only when `validate_unique` is true. `ModelForm._post_clean()` is the only caller that passes `validate_unique=False`, and it runs before `save_m2m()` writes the submission, so an edit that fills an empty required field is not refused for the set it is about to replace; the form field's own `required` refuses an empty submission instead (#124; `tests/test_fields.py::TestMultiConceptFieldRequiredSet::test_a_saved_rows_valid_submission_is_accepted_with_its_relation_empty`, `::test_a_saved_rows_empty_submission_is_still_refused`).
- **Names lost their leading underscore** (010's D14, `_install_required_set_check`, `_multi_concept_field_required_set_check`). The method is `MultiConceptField.install_required_set_check()` and the tag `multi_concept_field_required_set_check`; the behaviour is as D14 decided (`::test_an_inheriting_model_does_not_get_a_second_wrapper`).

### Options the field sets itself

- **`to_field` is refused as well as `on_delete`, `through` and `limit_choices_to`** (009's R5 and D9). `ConceptField.__init__()` refuses `on_delete` and `to_field`, `MultiConceptField.__init__()` refuses `through`, and `apply_vocabulary()` refuses `limit_choices_to`, each with a `TypeError` (#220 added `to_field`).

### A concept a row holds cannot be deleted

- **Article IX no longer describes a per-concept lifecycle** (009's D6, "Observed drift"). `CONSTITUTION.md` Article IX now says deprecation is what the publisher states (`owl:deprecated`), kept like any other statement, and `CONTEXT.md` **Deprecated** says the package keeps no lifecycle of its own on a concept. The reconciliation D6 asked of roadmap item R4 was made by ADR 0024, not by building publication.

### Translation and tests

- **The translation sweep moved** (009's D8 and 010's D15: `TestFieldsChecksI18nSweep` and `_FieldsChecksI18nVisitor` in `tests/test_standards.py`). The visitor is `FieldsChecksI18nVisitor` in `tests/i18n_sweep.py`, with `visit_Dict` as D15 describes, run by `tests/test_fields.py::TestFieldsI18nSweep` and `tests/test_checks.py::TestChecksI18nSweep`; `tests/test_standards.py` no longer exists. The declaration-rule `TypeError`s stay untranslated, as D8 decided (`tests/test_fields.py::TestDeclarationRuleTypeErrorsStayUntranslated`).
- **Test and model names drifted** (010's D13, `test_both_accessors_return_an_empty_list_on_an_unsaved_record_rather_than_raising`). The test is `tests/test_fields.py::TestMultiConceptFieldAccessorsWithoutADatabase::test_both_accessors_return_an_empty_list_on_an_unsaved_row_rather_than_raising`. The test models D10 to D13 name (`Deposit`, `Survey`, `FieldNote`, `Photograph`, `Artifact`) are still in `tests/testapp/models.py`; the migrations D10 split were consolidated.
