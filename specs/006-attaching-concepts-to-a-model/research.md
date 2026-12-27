# FS-006 research

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/009-attach-concept-to-model/research.md (all of it: the opening, R1 to R7 and the rejected alternatives)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/010-attach-several-concepts/research.md (all of it: the opening and R1 to R7)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line; a T-number names a task in that specification's task list, and a phase name (US0, Phase F) a phase of that list. The old specifications are named by their numbers: 009 (attaching one concept to a model) and 010 (attaching several), both now FS-006. Where the text names either in its old "FS-0NN" form, the prefix is dropped so it cannot be read as a new number; 010's "A collection (FS-004)" means collections, which are FS-004 now as then. An "Article" is an article of `CONSTITUTION.md`. Where the text names a roadmap item ("R2", "R3", "R4") it means an item of `docs/ROADMAP.md` as it stood then; an R-number naming a section of research ("`research.md` R2", "009's R1") means that section of the same or the named old specification. A file the text names beside it (`plan.md`, `tasks.md`) belonged to the old specification's own folder. Issue and pull request numbers are this repository's: #86 and #87 are the issues 009 and 010 were written for, and #88 and #89 those for search-as-you-type selection and the admin (FS-009). The text was written when a field named its vocabulary by slug and pointed at the relational `Concept` model; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## How this research was done

From 009.

Phase 0. Every unknown the plan depends on, resolved against Django's own source in the project's
virtualenv (Django 5.2, `django/db/models/fields/related.py` and `django/core/checks/`) rather than
against documentation or recollection. Line numbers are from that installed copy.

From 010.

Phase 0. Every unknown the plan depends on, resolved against Django's own source in the project's
virtualenv (Django 5.2.16) rather than against documentation or recollection. Line numbers are from
that installed copy. Where a reading was uncertain, it was confirmed by running a throwaway app
outside the repo tree, and the observed output is quoted.

The governing fact for this whole feature: **almost nothing 009 relied on carries over.** The
single-value field got its constraint, its validation and its delete protection from
`ForeignKey`'s own machinery. A many-valued relation supplies none of the three, and each has to be
built. R1 to R3 establish that; R4 to R6 settle how.

## Restricting the choices, and refusing a concept outside them

From 009.

### R1 — `limit_choices_to` gives both the form restriction and model validation, lazily

**Question.** FR-005 wants a concept from another vocabulary refused at validation, and FR-006 wants
a form to offer only the named vocabulary's concepts. Are those two mechanisms or one? And does
either of them query the database when the field is declared, which FR-003 forbids?

**Finding.** One mechanism, and it queries nothing at declaration time.

`ForeignKey.validate()` (related.py:1122) filters the target queryset by the value and then applies
`qs.complex_filter(self.get_limit_choices_to())` before checking `.exists()`. A value outside
`limit_choices_to` therefore raises `ValidationError` from `full_clean()` with code `invalid`.

`ForeignKey.formfield()` passes `limit_choices_to` through to the form field
(`RelatedField.formfield()`, `db/models/fields/related.py` ~line 467), and
`apply_limit_choices_to_to_formfield` (`forms/models.py:123`) narrows the queryset. So the choices
a `ModelForm` offers are restricted by the same declaration.

`limit_choices_to` accepts a `Q` object, which is a lazily-evaluated expression tree and issues no
query when constructed. `Q(scheme__slug=<slug>)` therefore satisfies FR-003: the declaration holds a
string and a `Q`, and the database is first touched when something validates or renders.

**Consequence for the plan.** The field sets `limit_choices_to=Q(scheme__slug=vocabulary)` in
`__init__`. No custom queryset, no custom form field, no descriptor. Two functional requirements are
met by one line, which is the Article II and Article III answer.

**What still needs writing.** The default `invalid` message reads "concept instance with id 4 does
not exist", which is wrong twice over — the concept does exist, and the message does not name the
vocabulary FR-005 requires. So `error_messages["invalid"]` is overridden with a translatable message
carrying a named placeholder. That is a message override, not a validation override.

From 010.

### R1 — `limit_choices_to` restricts a form and nothing else

**Question.** 009's R1 found that `limit_choices_to` gave both the form restriction (FR-006) and
model validation (FR-005) from one declaration. FR-005 and FR-006 here read almost identically, so
does the same single mechanism serve both?

**Finding.** No. On a many-valued relation `limit_choices_to` is a form-layer feature only.

`apply_limit_choices_to_to_formfield` (`forms/models.py:123-138`) rewrites the form field's queryset
with an `Exists` subquery, and `ModelMultipleChoiceField._check_values` (`forms/models.py:1621-1657`)
rejects a submitted primary key outside that queryset with `invalid_choice`. So FR-006 is met, and a
tampered form post is met with it.

Nothing else reads it. `related_descriptors.py`'s `_add_items` and `_get_target_ids`
(lines 1420-1450, 1505-1570) validate the model type, the database, and a non-null primary key —
never `limit_choices_to`. `full_clean()` never reaches it either, for the reason in R2.

Observed, with `limit_choices_to={"name__startswith": "ok"}`:

```
form queryset: ['ok-one', 'ok-four'] | all concepts: ['ok-one', 'nope-two', 'ok-four']
out-of-limit choice is_valid: False | errors: {'concepts': ['Select a valid choice. …']}
.add() of out-of-limit concept succeeded: True
full_clean() after out-of-limit add: PASSED
```

**Consequence for the plan.** `limit_choices_to` still earns its place — it satisfies FR-006 and
costs one line. It cannot satisfy FR-005, and a plan that assumed the 009 shape would ship a
field whose central guarantee holds only for form submissions. This is decision D2 in
`decisions.md`, and the empirical line above is its evidence.

### R2 — `full_clean()` does not see a many-valued relation at all

**Question.** FR-005 and FR-010 both say "when the record is validated". What does record validation
actually cover?

**Finding.** Not this. `Model.full_clean()` (`db/models/base.py:1634-1678`) calls `clean_fields()`,
`clean()`, `validate_unique()` and `validate_constraints()`. `clean_fields()` (lines 1681-1706)
iterates `self._meta.fields`, and `Options.fields` (`db/models/options.py:523-563`) is documented as
returning forward fields *excluding* `ManyToManyField`, enforced by an explicit
`is_not_an_m2m_field` filter. Many-valued fields live in the separate `Options.many_to_many`
property, which nothing in the validation path reads.

```
full_clean() with empty required m2m: PASSED (no error raised)
Item._meta.fields: ['id', 'title']
Item._meta.many_to_many: ['concepts']
```

**Consequence for the plan.** Two requirements lose their assumed home. FR-005's refusal has to be
attached to the write itself (R3), and FR-010's required-set rule has to be installed onto
validation deliberately (R5).

### R3 — `m2m_changed` is the write-path hook, and it survives an explicit `through`

**Question.** If validation cannot refuse a foreign concept, what can, and does it still work once
the relation carries an explicit through model (which R4 shows is needed for a different reason)?

**Finding.** `m2m_changed` fires on `pre_add` for `.add()` and `.set()`, and an explicit through
model does not suppress it. The only path that skips the signal is the `bulk_create` fast path, and
`_get_add_plan` (`related_descriptors.py:1470-1500`) disables that fast path whenever the through is
not auto-created or a listener is connected:

```python
can_ignore_conflicts = (
    self.through._meta.auto_created is not False
    and connections[db].features.supports_ignore_conflicts
)
must_send_signals = (...) and (signals.m2m_changed.has_listeners(self.through))
```

`set()` (lines 1325-1352) is implemented as `remove()` + `add()`, so it passes through the same
hook. The signal's `sender` is the through model, so a receiver connects with `sender=<through>`.

Two details the plan depends on:

- `pk_set` on `pre_add` is `missing_target_ids` (line 1531) — concepts already attached are excluded.
  Re-attaching a concept a record already holds fires nothing and writes nothing, which is decision
  D4 satisfied by Django itself rather than by code of ours.
- Raising from a `pre_add` receiver aborts the write before any row is inserted, which is what FR-005
  means by a mixed write being refused whole.

```
through: Link | _meta.auto_created: False
.add() signals: [('pre_add', [1]), ('post_add', [1])]
.set() signals: [('pre_add', [2]), ('post_add', [2])]
```

**Consequence for the plan.** FR-005's refusal is a `pre_add` receiver that checks the incoming
primary keys against the named vocabulary in one query and raises `ValidationError` naming it. A
write straight at the through table's own manager bypasses this, which is exactly the bypass the
spec's Assumptions already declare.

## A concept a row holds cannot be deleted

From 009.

### R5 — `on_delete` is fixed, and the consumer may not override it

**Question.** FR-010 says ordinary field options pass through and are not silently overridden.
FR-007 requires `PROTECT`. A consumer passing `on_delete=CASCADE` would satisfy the first and break
the second.

**Finding.** These do not actually conflict, because FR-010 forbids *silent* overriding.

**Consequence for the plan.** `__init__` refuses an `on_delete` argument with a `TypeError` naming
the reason. That is a developer-facing diagnostic at import time, not a user-facing string, so
Article XII exempts it from translation. Everything else a relation takes — `null`, `blank`,
`related_name`, `related_query_name`, `verbose_name`, `help_text`, `db_index`, `db_constraint` —
passes straight through.

`PROTECT` lives in the relation, so it holds against `queryset.delete()` and against a cascade
arriving from `ConceptScheme`. Django raises `ProtectedError` in both. Deleting the vocabulary is
refused as a consequence of protecting its concepts rather than by a separate rule, which is worth
asserting in a test precisely because nothing in the code says so.

From 010.

### R4 — Delete protection needs an explicit through model, because the auto-created one cascades

**Question.** 009 got FR-007 free from `on_delete=PROTECT` on the foreign key. Where does a
many-valued relation put that?

**Finding.** Django's auto-created join model gives both of its foreign keys `on_delete=CASCADE`, so
deleting a concept silently removes every membership pointing at it — the exact failure US-3 exists
to prevent, and one that leaves no trace.

`PROTECT` (`db/models/deletion.py:34-44`) raises unconditionally once the collector reaches it, and
both delete paths reach it. `Collector.collect()` (lines 308-357) walks the candidate relations,
calls the handler at line 345 and re-raises an aggregated `ProtectedError` at 349-357;
`can_fast_delete` (lines 185-227) returns `False` whenever a related foreign key's `on_delete` is not
`DO_NOTHING`, so the fast path cannot skip it. `Model.delete` (`base.py:1272-1281`) and
`QuerySet.delete` (`query.py:1177-1201`) both build that same collector.

```
instance.delete():  ProtectedError -> Cannot delete some instances of model 'Concept' …
queryset.delete():  ProtectedError -> Cannot delete some instances of model 'Concept' …
unrelated queryset.delete(): (1, {'probeapp.Concept': 1})
```

That covers both halves of US-3's first two scenarios, and the third — deleting the vocabulary —
follows without extra work, because collecting a `ConceptScheme` cascades to its concepts and the
collector then meets the protected membership.

**Consequence for the plan.** The relation carries a through model whose foreign key to `Concept` is
`PROTECT`. Since the source model belongs to the consuming project and is unknown here, that through
model is generated per declaration, the way Django generates its own. R6 settles whether that
survives migrations and deconstruction.

## Migrations, and the generated membership model

From 009.

### R2 — `deconstruct()` must strip three inherited kwargs

**Question.** What does a `ForeignKey` subclass have to do to migrate cleanly?

**Finding.** `ForeignKey.deconstruct()` emits `to` (related.py:725–729), `on_delete`
(related.py:716), and — from `ForeignObject.deconstruct()` — `limit_choices_to` whenever it is truthy
(related.py:386–387).

All three are fixed by this field rather than supplied by the consumer, and `limit_choices_to` is
derived from `vocabulary`. Left alone, every generated migration would carry a redundant `to`, a
redundant `on_delete`, and a `Q` object literal that duplicates the `vocabulary` string and would
drift from it the moment either changed.

**Consequence for the plan.** `ConceptField.deconstruct()` deletes `to`, `on_delete` and
`limit_choices_to` from the returned kwargs and adds `vocabulary`. The migration then records the
one thing the consumer actually wrote. A round-trip test — deconstruct, reconstruct from the emitted
kwargs, compare — is the cheapest guard against this rotting, and `makemigrations --check` after
`migrate` catches the rest.

From 010.

### R6 — The through model is generated per declaration, and stays invisible

**Question.** R4 says the relation needs a through model whose foreign key to `Concept` is
`PROTECT`. The source model belongs to the consuming project, so no through model can be written by
hand in this package. Can one be generated, and does the rest of Django accept it?

**Finding.** Yes, and Django already does exactly this for every ordinary many-valued relation.
`create_many_to_many_intermediary_model()` (`related.py:1308-1361`) builds the join model at
`contribute_to_class` time, and the only change this feature needs is `on_delete=PROTECT` instead of
`CASCADE` on the foreign key to the target. The generated model's `Meta.auto_created` is set to the
*owning model class* — a truthy value, not the boolean it looks like — and that one attribute is
what keeps it invisible:

- `deconstruct()` (`related.py:1822-1826`) emits `through` only when `not …auto_created` is true, so
  an auto-created through is never written into a migration's field kwargs.
- The schema editor creates and drops the table as a side effect of the owning model
  (`backends/base/schema.py:535-537`), gated on the same attribute.
- Migration state never holds it, because `ProjectState.from_apps` (`migrations/state.py:592-597`)
  calls `apps.get_models()`, which defaults `include_auto_created=False`
  (`apps/registry.py:169-179`).

The whole approach was run end to end in a throwaway app. The migration carries one `CreateModel`
for the owning model with the field on it and no operation for the join model, the table is created
anyway, `makemigrations --check` is clean afterwards, `deconstruct()` emits no `through`, `.add()`
and `.set()` still fire `m2m_changed`, deleting a referenced concept raises `ProtectedError` from
both `instance.delete()` and `queryset.delete()`, and deleting the consuming record removes only the
join rows:

```
Item.delete() -> (3, {'probe4.Item_concepts': 2, 'probe4.Item': 1})
concepts still present: ['c1', 'c2']
join table DDL: CREATE TABLE "probe4_item_concepts" (… "concept_id" integer NOT NULL REFERENCES …)
makemigrations --check: CLEAN (exit 0, no changes)
```

Historical models rendered from a migration get the protection too, because the migration names the
field subclass by import path and state rendering re-runs its `contribute_to_class`.

**Two consequences the plan has to carry.**

First, `on_delete` never reaches the DDL — Django emits no `ON DELETE` clause for any relation, and
`PROTECT` is enforced entirely by the Python collector. The join table is byte-identical to a stock
one. So the guarantee holds for the ORM, including a queryset delete, and does not hold against SQL
issued outside Django. That is the same boundary the rest of the package already has, and the README
should not overstate it.

Second, and easier to get wrong: because `auto_created` is truthy, `_get_add_plan`'s
`can_ignore_conflicts` becomes true again, so Django will take the `bulk_create(ignore_conflicts)`
fast path — which skips `m2m_changed` entirely — **whenever no receiver is connected for that
through model**. The vocabulary check of R3 therefore depends on its receiver being connected before
any write can happen. Connecting it inside `contribute_to_class`, against the through model just
generated for that declaration, is what makes that unconditional: the field cannot exist on a model
without its own guard attached. A receiver connected later, from `AppConfig.ready()` or a module
imported on demand, would leave a window in which writes are silently unchecked.

**Deconstruction of the field itself** follows 009's pattern. `RelatedField.deconstruct`
(`related.py:384-392`) emits `limit_choices_to` whenever it is truthy and `ManyToManyField.deconstruct`
always emits `to`, while `Field.clone()` (`fields/__init__.py:666-673`) rebuilds the field by calling
`__init__` with exactly those kwargs. Both must be stripped and `vocabulary` recorded instead, or
`makemigrations`, `makemigrations --check`, `migrate` and pytest-django's test-database build all
fail at clone time. Research confirmed the failure mode directly: a subclass that rejects
an emitted kwarg raises `TypeError` from `clone()`, and one that silently pops it without recording a
replacement loses it from the deconstruction altogether, so migration state and field definition
diverge without an error.

## Required means at least one

From 010.

### R5 — `blank=False` covers the form half of "required" and nothing else

**Question.** FR-010 wants required to mean at least one concept, at validation and in a form.

**Finding.** The form half is free. `Field.formfield` (`db/models/fields/__init__.py:1101-1105`)
derives `required` from `not self.blank`, `ManyToManyField.formfield`
(`related.py:2041-2054`) passes it to `ModelMultipleChoiceField`, and that field's `clean`
(`forms/models.py:1605-1611`) raises `required` on an empty selection.

```
formfield class: ModelMultipleChoiceField | required: True
empty selection is_valid: False | errors: {'concepts': ['This field is required.']}
```

The model half is absent, per R2, and the ordering constraint underneath it is real rather than
incidental: `ModelForm._post_clean` (`forms/models.py:474-500`) calls `full_clean()` on the instance
*before* `_save_m2m` writes the selection, so a required-set check that ran on an unsaved instance
would refuse every legitimate creation. This is decision D3 restated as a mechanism.

**Consequence for the plan.** The required rule is installed onto `full_clean` by the field itself,
and it applies only to a record that already has a primary key. An unsaved record is skipped,
because its memberships cannot exist yet. The two halves then compose: the form catches an empty
submission, and the model catches a record left empty afterwards.

## A vocabulary that has not been loaded yet

From 009.

### R3 — A system check runs before `migrate`, so it has to be a warning

**Question.** The spec asserts that an `Error` would block the migration that creates the tables the
vocabulary is imported into. Is that true?

**Finding.** Yes. `BaseCommand.requires_system_checks` defaults to `"__all__"`
(`core/management/base.py:270`), and neither `migrate` nor `makemigrations` overrides it. Both
therefore run every registered check before doing any work, and a check returning an `Error` raises
`SystemCheckError` and aborts the command.

Tag choice matters and cuts against the obvious answer. `Tags.database` looks right, but a
database-tagged check only runs when `--database` is passed to `manage.py check`. The mechanism is a
convention rather than registry filtering: `commands/check.py:48` collects `--database` into
`databases`, `check.py:87` passes it down, and each database-tagged check opens with
`if databases is None: return []` (`core/checks/database.py`). That is exactly backwards for a check
whose whole purpose is to surface in an ordinary CI `manage.py check`. So the check is registered
untagged.

`SILENCED_SYSTEM_CHECKS` filters by check ID, so a stable ID is all FR-004's silencing clause needs.

**Consequence for the plan.** One app-level check function, registered untagged in the app config's
`ready()`, returning `Warning` objects with a stable ID. It walks `apps.get_models()`, collects every
declared `ConceptField`, and resolves the distinct vocabulary slugs in **one** query rather than one
per field.

**The failure mode this must survive.** The check runs on a database with no tables — the first
`migrate` on an empty database is precisely that state, and it is also the state every CI run starts
in. A query against `ConceptScheme` there raises `ProgrammingError` (Postgres) or `OperationalError`
(SQLite), and an unreached database raises `OperationalError` too. All are subclasses of
`django.db.DatabaseError`, so one `except DatabaseError: return []` covers every case FR-004 names.
This needs a test that runs the check against an unmigrated connection, not a mocked one.

## Reading a concept back

From 009.

### R4 — The label fallback belongs on `Concept`, not on the field

**Question.** Where does FR-008's active-language-then-default resolution live?

**Finding.** `Concept.preferred_label(language=None)` (models.py:731) returns `self.label` when
`language` is `None` or matches the scheme's effective default, and otherwise the matching
`ConceptLabel` row's text, or `None`. It reads `self.labels.all()` deliberately so a caller's
`prefetch_related("labels")` collapses the read path to one query.

The resolution FR-008 asks for is a composition of two calls to that method, and it is a property of
a **concept**, not of the field pointing at one. #87 will need the identical resolution for each
concept in a set, and a serializer or an export rendering a concept reached any other way needs it
too.

**Consequence for the plan.** Add `Concept.display_label()` — active language via
`django.utils.translation.get_language()`, falling back to the scheme's default. `preferred_label()`
is not touched, which keeps the "did this language have a label?" question answerable for import
reporting and the future editor. The consuming model then gets `get_<field>_label()` and
`get_<field>_uri()`, which delegate.

**Why `get_FOO_…` rather than properties.** Django's own precedent for a derived read named after a
field is `get_FOO_display()`, contributed by `Field.contribute_to_class`. Following it means the
generated names sit in a namespace consumers already recognise as framework-generated, and cannot
collide with an ordinary attribute the way a bare `topic_label` property could. `setattr` is guarded
so a model that already defines the name is left alone rather than silently overwritten.

### R7 — Query cost, and what the README has to say about it

`get_<field>_label()` on a freshly-loaded record costs a query for the concept, then a query for its
labels, then a query for the scheme when the active language is not the default. Rendering a list of
records that way is the N+1 every Django project meets eventually.

Nothing in the spec requires solving it, and solving it inside the field would mean a custom manager
or descriptor caching, which is the abstraction Article III exists to refuse. What it does require
is that the README says `select_related("<field>__scheme")` and `prefetch_related("<field>__labels")`
collapse it, because a consumer who does not know the storage layout — which is the whole premise of
FR-008 — cannot work that out.

## Indexing

From 009.

### R6 — Indexing

Article XIII requires the indexing decision to be deliberate and recorded. A `ForeignKey` creates an
index on its column by default (`db_index=True`, stripped from `deconstruct` at related.py:143–146).

Kept. The whole point of the field is that consumers filter their own records by concept, and a
consumer cannot add an index to a column this package defines the semantics of. The write cost is
one index on one integer column.

From 010.

### R7 — Indexing

Article XIII requires the indexing choice to be deliberate and recorded. The membership table's two
foreign keys each carry Django's automatic index, and the pair carries the uniqueness constraint the
join needs. The queries this feature issues are "which concepts does this record hold" (source
side), "does any record hold this concept" (the delete guard, served by the collector's own reverse
lookup), and the `pre_add` check's lookup of incoming concepts by primary key and vocabulary. Each
is served by an existing index, so the plan adds none.

## Rejected alternatives

From 009.

### Rejected alternatives

- **A custom descriptor exposing `record.topic_label` as a property.** Rejected: it can silently
  shadow an attribute the consuming model already defines, and it buys nothing over the
  `get_FOO_…()` naming Django already established.
- **A database `CheckConstraint` enforcing vocabulary membership.** Rejected in the spec (D4) and
  confirmed here: it needs the concept's scheme denormalised onto the consuming table, which this
  package cannot keep in step because it does not own that table's writes.
- **A `database`-tagged system check.** Rejected: those are skipped by a bare `manage.py check`,
  which is the command FR-004 exists to make useful.
- **A callable `limit_choices_to`.** Unnecessary. A `Q` is already lazy, and a callable would be
  re-evaluated per form render for no gain.
