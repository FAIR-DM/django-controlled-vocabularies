# FS-014 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/013-find-a-vocabulary/decisions.md (D17 to D21, on the demonstration project, and D22, which is also in FS-010's decisions; the rest is FS-010's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/014-look-inside-a-vocabulary/decisions.md (D9 and D15, on what the demonstration seeds, and D14, on a test factory; the rest is FS-010's and FS-011's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/015-read-single-record/decisions.md (D-015-06, the demonstration's locale middleware; also in FS-012's decisions, which carries the whole file)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/019-choose-concepts-by-vocabulary/decisions.md (D8, the demonstration's four vocabularies; also in FS-009's decisions, which carries the whole file)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/001-vocabulary-concepts/decisions.md (from "Self-resolved at plan", its opening line and the R7 headline, on the factories; the rest of that section is in FS-001's and FS-002's decisions)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/002-multilingual-concepts/decisions.md ("Implementation (US-6)", items 29 to 31, the multilingual factories; the rest is FS-001's and FS-002's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/012-concept-selection-in-the-admin/decisions.md (D13, D21, D22 and D23, on the test project and its factories; also in FS-009's decisions, which carries the whole file)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/013-find-a-vocabulary/spec.md, https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/014-look-inside-a-vocabulary/spec.md and https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/015-read-single-record/spec.md (no clarifications: none of their Clarifications bears on the demonstration project or the test material; their stories on it are in [spec.md](spec.md))

Each section below keeps its own numbers. An R-number or D-number, a numbered item, and an FR-, SC- or US-number belongs to the old specification named in its section's "From" line: 001 (a vocabulary and its concepts) and 002 (names and descriptions in several languages), both now FS-001; 008 (running an import from the command line, now FS-005, its declared vocabularies FS-007); 012 (choosing a concept in the admin) and 019 (choosing concepts from several vocabularies), both now FS-009; 013 (finding a vocabulary, now FS-010); 014 (a vocabulary's page, now FS-011); 015 (a record's page, now FS-012). A number of one of those specifications that is not carried here is in the new specification that holds it: 002's numbered items §9, §18, §24 and §28 are in FS-001's decisions, for example. A T-number names a task in that old specification's task list, its `tasks.md`, and `plan.md` its plan; a User Story or US-number names one of its stories (013's User Story 3, the demonstration project, is this specification's US-1 to US-5). Issue numbers are this repository's: #16 grew a concept's names into several languages, #50 and #51 are the import and its languages, #140 the list of vocabularies, and #267 the prototype of choosing concepts by vocabulary. "R5" in 013's D21 is an item of `docs/ROADMAP.md` as it stood then, a curator interface; an "Article" is an article of `CONSTITUTION.md`. Most of this was written while a vocabulary was held in relational tables (`Concept`, `ConceptLabel`, `ConceptNote`, the scheme's `name` and `static_uri`), before ADR 0024 replaced them with documents of published statements; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## The demonstration project's wiring

From 013. D22 is also in FS-010.

### D19 — `demo/settings.py` sets `LANGUAGE_CODE` explicitly, one line past the README

**Ambiguous**: `seed_demo` failed by hand — `SkosImportFailed`,
`DEFAULT_LANGUAGE_UNCONFIGURED` — even though the identical import already passed under
`tests.settings` in every automated test. The difference is `LANGUAGE_CODE`: Django's own
default is `"en-us"`, and Django's own default `LANGUAGES` list does not contain `"en-us"` as an
exact member (it holds `"en"` and several regional variants, not that one) — so
`ConceptScheme.effective_default_language` resolves to a code the importer's own configuration
check refuses to import against, before a single concept is stored. `tests.settings` never hits
this because it sets `LANGUAGE_CODE = "en"` explicitly; `demo/settings.py`, written to match only
README.md's "Finding a vocabulary" section, did not set it at all and inherited Django's
default.

**Chosen**: `LANGUAGE_CODE = "en"` in `demo/settings.py`, with a comment naming the failure it
prevents.

**Why defensible**: this is not a disagreement with the README — the "Finding a vocabulary"
section documents the `ui` stack's own requirements, not the general Django project settings a
`startproject` scaffold already supplies (`ALLOWED_HOSTS`, `TIME_ZONE`, `USE_I18N`, all of which
`demo/settings.py` also sets without README backing). `LANGUAGE_CODE` belongs in that same
category: ordinary project boilerplate, needed here only because Django's own default happens to
be a code its own default `LANGUAGES` list does not contain. No package behaviour changed;
`controlled_vocabularies/` is untouched.

**Revisit if**: the package ever tolerates an unconfigured default language (a design change,
not a demo one) — at that point this line stops being load-bearing rather than becoming wrong.

**ADR:** none — one settings module's own value, discovered by the by-hand verification T017
requires and folded into that task's commit since T015 (where `demo/settings.py` was written)
is already landed.

### D21 — the demo project registers the vocabulary model, the package still registers nothing

**Ambiguous**: User Story 3 promises a reader can "add a vocabulary by hand to see it appear",
and README.md turns that into a documented instruction — run `createsuperuser`, sign in at
`/admin/` — with `demo/urls.py` mounting the admin for exactly that purpose. Nothing anywhere
in the repository registers `ConceptScheme` with an admin site: the package registers nothing
deliberately, because a curator interface is R5 and a package that registered its own models
would take that decision away from every project installing it. Following the documented steps
led to an admin index holding only users and groups. Confirmed by reading `admin.site._registry`
under `demo.settings`, which returned `['auth.Group', 'auth.User']`.

**Chosen**: a `demo/admin.py` registering the model with a `ModelAdmin` whose form carries
`name`, `description`, `default_language` and `static_uri`. The package is untouched.

**Why defensible**: the registration belongs to the project that documents it, which is what a
real installing project would do, so the demo demonstrates the actual arrangement rather than a
privileged one. The four-field form is not decoration — `slug` is unique, required and derived
from `name` on every save while `slug_is_manual` is unset, so a bare `admin.site.register()`
serves a form demanding a value the model is about to compute, and the submission is refused.
The test in `tests/test_demo/test_admin.py` walks the whole documented instruction (sign in, GET
the form, POST it, read the list back) rather than asserting registration, and was proved
against both failure shapes: with `demo/admin.py` removed it fails on the missing form, and with
the model registered bare it fails on the refused submission.

**Revisit if**: R5 lands a curator interface the package itself ships, at which point the demo
should use that rather than declaring its own.

**ADR:** none — a demo project's own wiring, decided by what the story already promised.

### D22 — The demo wires the whole package, not only the part this feature added
**Ambiguous**: `demo/settings.py` was built from the README's browsing section alone, which
documents what the `ui` extra needs and nothing else. That section is not wrong — it adds to the
package's base configuration rather than replacing it — but a demo built from it starts with three
warnings from the package's own system checks: the core routes are not mounted, `django_tomselect`
is not installed, and its middleware is absent.

**Chosen**: the demo installs `django_tomselect` and its middleware and mounts
`controlled_vocabularies.urls`, so it starts silently. The test asserts on `run_checks()` rather
than on `manage.py check`'s exit code.

**Why defensible**: the demo's whole purpose is to be read as an example of how to wire this
package. An example that warns on every startup is a worked example of the mistake, and the reader
most likely to copy it is the one least able to tell which warnings are safe to ignore. The
management command exits zero on warnings, so an exit-code assertion would have passed this
configuration forever — which is exactly what happened. `run_checks()` is what makes the silence
the thing under test.

The README gains a sentence saying the browsing section adds to the base configuration rather than
replacing it, because a reader following it in isolation hit the same three warnings the demo did.

**Revisit if**: the package's checks grow a warning a demonstration genuinely cannot satisfy — at
which point the test needs a named exception, not a weakened assertion.

**ADR:** none — a demo configuration decision, local to this repository.

From 015. Also in FS-012.

### D-015-06 — The demo gains `LocaleMiddleware` so the seeded German note is reachable at all

**Decided (2026-08-24, US-6):** T024 asks the seed to carry "a value falling back across
languages" and the walk to exercise it. The demo had no way to read a page in anything but
`LANGUAGE_CODE` ("en"): `USE_I18N = True` was set, but no middleware ever consulted a request's
own language preference, so `get_language()` returned "en" for every request regardless of what
it asked for. A German-only note on "fieldwork" would have been real, correctly stored data that
no live request could ever reach — provably present in the database, unprovably present on any
page a person or `demo/smoke.py` could actually request.

Added `django.middleware.locale.LocaleMiddleware` to `demo/settings.py`, between
`SessionMiddleware` and `CommonMiddleware` (Django's own required position). No `LANGUAGES`
setting was added alongside it: Django's own default list already carries "de", and the demo
declares none of its own for the same reason `docs/adr/...` gives for not freezing a maintainer's
choice into a downstream project's migration (`_configured_language_codes()`, `models.py`) — the
demo is meant to read as an ordinary consuming project, not one carrying settings this package
would never ask a real project to add. `demo/smoke.py`'s own `get()` gained an optional `headers`
argument so the walk could request `Accept-Language: de` — the same header a real browser sends,
not a URL parameter or query string this package's own routes carry no concept of.

**Rejected:** seeding the German note without any way to read it live, and treating T006's own
`translation.override("de")` pytest coverage as sufficient proof of FR-005. That leaves the
seed content permanently unreachable by the one thing this task exists to run for real — "a real
run, not a reading" — and by `demo/smoke.py` itself, which is what runs unattended on every
proposed change (SC-008). Also rejected: giving the vocabulary itself a non-English
`default_language`, which would have needed no middleware change at all. `research_methods.ttl`'s
own preferred labels are all `@en`; a concept's identity anchor must carry a preferred label in
its target vocabulary's *effective default* language (`import_concepts`'s own requirement), so
every concept in the file would have been set aside rather than imported, and the demo would have
seeded nothing.

## What the demonstration seeds

From 014.

### D9 — The demonstration gains collections and richer labels

**Ambiguity**: the demonstration project delivered by #140 seeds two vocabularies, neither of which
holds a single collection, and whose concepts carry only a preferred label each. Nothing said this
feature must change that.

**Chosen**: FR-018 and FR-019 require the demonstration to hold a vocabulary carrying both an
ordered and an unordered collection and concepts carrying alternative and hidden labels, and require
the unattended check to open a vocabulary page and search inside it.

**Why defensible**: #140's third user story exists because the maintainer pointed out that nothing
in the first two let him confirm the page renders, and that a test asserting markup and a person
looking at a page are different evidence. Two parts of this feature are invisible on the
demonstration as it stands — the collections section, and a search matching a name the reader is
never shown — so shipping it unchanged would reintroduce exactly the gap that story closed. The
hidden label is the sharper of the two: it is the one behaviour here that cannot be confirmed by
reading the page, only by searching for something that is not on it. The unattended check is
extended for the same reason it exists: a demonstration nobody walks rots without saying so.


**ADR:** none — what the demonstration project seeds. It constrains no code and no interface.

### D15 — The demo's seeded collections both go in the authored vocabulary, not the imported one

**Ambiguity**: T020 names `demo/seed/dcmi_types.ttl` and `demo/seed/research_methods.ttl` as
candidate files, the same pair T016 (US-3's altLabel/hiddenLabel task) actually touched both of.
Nothing in the task says a collection must be split one per file, or that both must land in the
same file.

**Chosen**: both the `skos:Collection` and the `skos:OrderedCollection` go in
`research_methods.ttl`, the locally authored vocabulary. `dcmi_types.ttl` is unchanged.

**Why defensible**: `dcmi_types.ttl` declares its own `skos:ConceptScheme` at a real,
externally-registered address (`http://purl.org/dc/dcmitype/`) and is loaded with no target
scheme override, so every URI in that file is read as this vocabulary's actual, externally
fixed identity (`CONTEXT.md`'s **Static URI**) — the whole reason it reads as "Imported" rather
than "Held here". A collection minted under that same namespace would carry a `purl.org` static
URI nobody at the Dublin Core Metadata Initiative actually assigned — a curator's own grouping
presented as if it were part of the published vocabulary. `research_methods.ttl` carries no such
risk: every concept in it already sits under the reserved `example.org` placeholder domain
(RFC 2606), used precisely because nothing under it can be mistaken for a real publisher's
identifier. Two collections in one file over one each keeps that reasoning in a single place
rather than requiring it twice, and the acceptance criterion — "both render on a page anyone can
open" — asks for one page holding both, not one collection per vocabulary.

**ADR:** none — an application of the rule that a vocabulary's identity comes from where it was published (docs/adr/0006-a-document-identity-comes-from-where-it-was-published.md), applied to seed data.

From 019. Also in FS-009.

### D8: The demo seeds four vocabularies, and two demo tests say so

**Decision:** `seed_demo` loads the two new vocabularies the dataset pages use, so `tests/test_demo/test_seed.py` expects four vocabularies and `tests/test_demo/test_demo.py` finds the imported one by name. The mistaken form on the methods page is built when the page asks for it, so the demo's own system checks stay silent.

**Why:** Both tests assumed the demo held exactly two vocabularies, which this feature changes by design. No assertion was weakened. A form declared at import would make every start of the demo print W006.

**Revisit if:** the demo's seed is split per page.

**ADR:** none — it concerns the demo only

## Testing the demonstration

From 013.

### D17 — The demo's boot test proves the root redirect by URL resolution, not by request

**Ambiguous**: T015's test needs to prove the demo's root address is wired to the vocabulary
list (FR-015, scenario 4). The obvious way is `django.test.Client().get("/", follow=True)` and
asserting on the redirect chain — but that requires a migrated database (the view queries
`ConceptScheme`) and `"testserver"` in `ALLOWED_HOSTS`, neither of which the demo's own
settings should carry only to satisfy this test: a migrated scratch database duplicates what
T016's seed test already proves, and `"testserver"` in a settings file a reader treats as the
real configuration is exactly the kind of test-only value plan.md's Complexity Tracking already
rules out for this module.

**Chosen**: `django.urls.resolve("/")` against the demo's own urlconf, asserting the matched
view is `RedirectView` with `pattern_name="controlled_vocabularies_ui:vocabulary-list"` and
`url_name="home"`. No database, no test client, no settings changed to accommodate the test.

**Why defensible**: this proves exactly what FR-015 requires — the root address is configured to
lead to the list — without asserting anything about the view's runtime behaviour, which is
already covered by `test_ui/test_views.py` and, end to end over real HTTP, by T017's unattended
walk (FR-017). A resolution check and a live-server walk are complementary evidence, not a gap
between them.

**Revisit if**: this test starts standing in for the smoke walk rather than beside it — at that
point it should assert less, not more.

**ADR:** none — one test's own method, not a package-wide rule.

### D18 — `seed_demo` is tested by passing a `Command` instance to `call_command`

**Ambiguous**: T016's test needs to run the real `seed_demo` command against the test database
and assert on what it left behind. The ordinary way, `call_command("seed_demo")`, resolves the
command by name through `django.core.management.get_commands()`, which walks `INSTALLED_APPS`
— and `demo` is deliberately not one of `tests.settings`' installed apps (T015, D17): it carries
only the front end's own settings and urlconf for the pytest process, not the demo project's.

**Chosen**: `call_command(Command())` — passing an already-imported `Command` instance rather
than a name string. This is `call_command`'s own documented second calling convention, not a
workaround: it runs the identical `execute()`/`handle()` path — argument parsing, `self.style`,
`self.stdout` — that `manage.py seed_demo` runs, against a command object the test imports
directly (`from demo.management.commands.seed_demo import Command`).

**Why defensible**: nothing about the command is faked — the same `ConceptScheme`/`Concept`
models, the same `import_skos`, the same file paths a real run uses (the testing rule "real over fake
over stub over mock"). The only thing bypassed is command-name *discovery*, which depends on
`demo` being an installed app and has nothing to do with what the command itself does. T017's
unattended walk additionally proves the command runs correctly through the real
`manage.py seed_demo` CLI, over a live server, so the discovery path this test skips is proved
elsewhere.

**Revisit if**: `demo` is ever added to a shared test settings module for an unrelated reason —
at that point `call_command("seed_demo")` becomes available and this indirection can go.

**ADR:** none — one test's own method.

### D20 — `non-mirror-paths` entries are exact files, an apostrophe broke the array

**Ambiguous**: the test-layout check, which reads the `non-mirror-paths` list in
`pyproject.toml`, flagged `tests/test_demo/test_demo.py` and `tests/test_demo/test_seed.py` as
mirroring no source module, even though T015 declared `"tests/test_demo/"` as a directory-prefix
exception in that list. The check's parser extracts the array's text and then matches quoted
strings with a regex too naive to know TOML comments from string literals — an apostrophe in an
in-array comment ("module's subject") was read as a string delimiter, corrupting every entry after
it. `test_smoke.py` was never actually covered by the declaration at all; it passed only because
the check itself carries it as a standing exception for every repository that uses it, unrelated
to anything this story wrote.

**Chosen**: list the three `tests/test_demo/` files explicitly, and move the explanatory
comment above the array (matching the file's own existing style for the `test_ui/` entries),
written with no apostrophe.

**Why defensible**: matches the check's own documented convention exactly (explicit files,
comment outside the array) rather than inventing a directory-prefix shorthand the check's
regex-based parser cannot safely round-trip. Confirmed by calling the check's own reader of the
declared paths directly and reading its output before and after.

**Revisit if**: the parser is ever hardened past regex extraction — this workaround for its
current form should not be read as guidance beyond it.

**ADR:** none — one repo's own `pyproject.toml` entry, discovered by running the check
rather than by reading its source in advance.

## Test factories

From 001.

### Self-resolved while planning (the factory headline)

Full rationale in `research.md` (R1–R8). Headlines:

- **R7** factories use `factory_boy` in `tests/`; confirm it ships in `mvp-shared[test]` or add it as a
  test-only dep (US-4 justification) — checked during implementation, before writing.

From 002.

### Implementation (US-6)

29. **The `multilingual` trait carries the en anchor as `Concept.label` and only the *de* preferred
    label as a `ConceptLabel` row — it never mints a `PREFERRED` row in the default language.** The
    trait adds one `ConceptLabel(language="de", kind=PREFERRED)` plus en+de definition notes; the en
    preferred label is the anchor `label` the base factory already sets. **Why**: `Concept.label` *is*
    the default-language preferred label (§9, data-model), and `ConceptLabel.clean()` rejects a
    `PREFERRED` row in the effective default language — a factory that added an en `PREFERRED` row would
    build an object the model forbids. Sourcing the second language from `de` (the fixed non-default in
    `tests.settings.LANGUAGES`) makes "preferred labels in more than one language" true through the two
    legitimate channels — the field for the default, a row for the rest. **Revisit if**: a scheme with a
    non-`en` `default_language` needs fixtures — then parameterise the trait's languages off
    `scheme.effective_default_language` rather than hard-coding `de`.

30. **The trait uses `RelatedFactory` (post-generation children), and the standalone factories default
    to the languages that are valid *without* `full_clean`.** `ConceptLabelFactory` defaults
    `language="de", kind=PREFERRED`; `ConceptNoteFactory` defaults `language="en", kind=DEFINITION`.
    factory_boy calls `Model.save()`, not `full_clean()`, so the DB partial-unique constraint
    (`one_preferred_label_per_language`) is the only guard that fires — one `de` preferred per concept
    is fine. **Why the de default for labels**: a `PREFERRED` label needs a non-default language to be a
    legitimate standalone row; `de` is that language in the test settings, so `ConceptLabelFactory()`
    with no args yields a valid, saveable row rather than one that only the absent `full_clean` would
    reject. **Revisit if**: the factories gain a `full_clean` step (e.g. to exercise `clean()` paths) —
    then the default (language, kind) must stay `clean()`-valid or move behind an explicit trait.

31. **The US-6 red (T017) fails at import — the new factories and trait do not exist — while the other
    72 tests stay green.** The six new tests import `ConceptLabelFactory`/`ConceptNoteFactory` and call
    `ConceptFactory(multilingual=True)`; pre-GREEN the import raises `ImportError`, collapsing only
    `tests/test_factories.py` (its six prior tests included), and the remaining 72 pass. **Why record
    it**: unlike §18/§24/§28 (an `AttributeError`/blank-module signal that keeps the module importing),
    a factories story's red is necessarily an *import* failure isolated to the one test module — the
    signal still isolates US-6 and never touches the other modules' collection.

From 014.

### D14 — `ConceptSchemeFactory` derives the slug it would have had once saved

**Ambiguity**: none at spec or plan level. T004 was reported blocked against this and is settled
here, when the stories were brought together.

**Found**: `ConceptScheme.slug` is derived in `save()`, so a `.build()` fixture carries a blank one.
Nine tests in `tests/test_ui/test_views.py::TestVocabularyListEntry` render the row partial from
built, unsaved schemes — deliberately, so an assertion about one row is never confused by the
page's chrome. The moment the row reverses the vocabulary's own route, every one of them raises
`NoReverseMatch`, which says nothing about the row and everything about the fixture.

**Not chosen**: adding `slug=` to the nine call sites, which leaves the next `.build()` caller to
rediscover the same trap; or guarding the anchor with `{% if object.slug %}`, which would put a
branch in shipped markup to accommodate a test fixture, and would silently drop the link from a
real page if the condition ever held.

**Chosen**: the factory derives `slug` with the same `slugify(name, allow_unicode=True)` call
`save()` makes. A built scheme now carries the slug it would have had once saved, and a created one
is unchanged — `slug_is_manual` stays False, so `save()` recomputes the identical value.

**Revisit if**: the factory ever needs to build a scheme whose slug deliberately disagrees with its
name, which today only `set_slug()` produces and only on a saved instance.


**ADR:** none — the behaviour of one test factory.

From 012. Also in FS-009.

### D21 — US-3's inline registrations and factory live outside `tasks.md`'s file list
**Decision**: `Locality` (the parent model, with its own `ConceptField`) and the `locality`
foreign key on `Specimen` are declared in `tests/testapp/models.py` as `tasks.md` T008 names, but
the `TabularInline`/`StackedInline` registrations are on dedicated sites in `tests/test_admin.py`,
not in `tests/testapp/admin.py`. `LocalityFactory` was added to `tests/factories.py`, a file
`tasks.md` T008 and the task's note on test-project ownership both omit.

**Why**: `tests/testapp/admin.py`'s own module docstring states the project's convention — bare
registrations only; anything that declares something (an inline is a declaration) belongs on its
own site in `tests/test_admin.py`, the pattern every prior story (`concept_registered_admin_site`,
`bare_admin_site`) already follows. The task's own context named this explicitly and asked
for the departure to be recorded here. `LocalityFactory` follows the one-factory-per-model
structure rule (constitution Article X) — every other model `tests/testapp/models.py` carries has
one in `tests/factories.py`, and `Locality` is exercised by `pytest.mark.django_db` tests that need
a saved instance the same way.

Also decided here: `Locality` carries its own `ConceptField` (`primary_mineral`, vocabulary
`"mineral"`, distinct from `Specimen.rock_type`'s `"rock-type"`) — not required by T008's acceptance
text alone, but by `spec.md` US-3 scenario 4 ("an inline row whose field declares a different
vocabulary **from the parent form's field**"), which presupposes the parent form has a field of its
own to contrast against. Without it, T009's second test would have nothing to prove.

**Revisit if**: a future story needs `Locality` registered on the default site for some other
reason — at that point a bare registration belongs in `tests/testapp/admin.py` alongside
`Specimen`/`Outcrop`/`RockSample`, unrelated to this decision.

**ADR:** none — test-file placement, local to this feature.

## The test project and its settings

From 012. Also in FS-009.

### D13 — The test project gains the admin, and the no-admin case is proven out of process
**Ambiguous**: FR-001 through FR-008 need `django.contrib.admin` installed in the test project, and
FR-006 needs a project without it to be unaffected. One settings module cannot be both.

**Chosen**: `tests/settings.py` gains the admin and the five applications and middleware its own
system checks require. FR-006 is proven by `tests/settings_no_admin.py` exercised through
`django-admin check` in a subprocess.

**Why defensible**: `tests/test_checks.py` already runs `django-admin` in a subprocess for exactly
this shape of assertion, so the idiom is the repo's own rather than invented for this feature. The
alternative — running the whole suite twice under two settings modules — doubles CI time to prove
one negative.

**ADR:** none — test-harness structure serving docs/adr/0013-the-django-admin-stays-an-optional-dependency.md.

### D22 — US-4's registrations also live outside `tasks.md`'s file list
**Decision**: `tasks.md` names `tests/testapp/admin.py` as a file T012 and T013 touch. Neither
task does: every registration each declares — `autocomplete_fields`, `raw_id_fields`, a
form-declared widget, `readonly_fields` — is exactly the kind of declaration
`tests/testapp/admin.py`'s own module docstring reserves for a dedicated site in
`tests/test_admin.py`. All eight new `ModelAdmin`/`ModelForm` classes and the four fixtures both
tasks add (`autocomplete_site`, `raw_id_site`, `declared_widget_site`, `readonly_concept_site`)
live there instead, alongside the equivalent US-1/US-2/US-3 sites already following the same
convention.

**Why**: this is the same departure D21 recorded for T008 — the task's own
context on test-project ownership named it explicitly for this story too and asked for it to be
recorded here rather than reasoned through silently. `tests/testapp/admin.py` stays exactly what
its docstring says it is: three bare registrations proving the default needs nothing declared.

**Revisit if**: a future story needs one of these declarations available to tests outside
`tests/test_admin.py` — at that point it moves to `tests/testapp/admin.py`, unrelated to this
decision.

**ADR:** none — test-file placement, local to this feature.

### D23 — The no-admin proof's `_run_django_admin` gains a `settings` parameter, and one file joins its list
**Decision**: `tests/test_checks.py:_run_django_admin()` gains a `settings: str = "tests.settings"`
keyword parameter, threaded into `DJANGO_SETTINGS_MODULE`. Every pre-existing call site is
unaffected — the default reproduces exactly what the hardcoded value did. `tasks.md` T014 named this
change explicitly and asked for it to be recorded here (constitution Article I); the task's
own note on the subprocess helper repeats the same instruction.

A second file joins T014's list beyond the two `tasks.md` names (`tests/settings_no_admin.py`,
`tests/test_checks.py`): `tests/urls_no_admin.py`. `tests/settings.py`'s `ROOT_URLCONF` points at
`tests.urls`, which mounts `admin.site.urls` unconditionally — reusing it for the no-admin settings
module resolves that path lazily but still walks it while building `URLResolver.app_dict`, which
constructs `AdminSite`'s default site and imports `django.contrib.admin` regardless of which route is
being reversed. That would fail the FR-006 proof for a reason having nothing to do with the feature.
`tests/urls_no_admin.py` mounts only `controlled_vocabularies.urls` — what a project without the
admin actually has mounted — and `tests/settings_no_admin.py`'s `ROOT_URLCONF` names it instead.

**Why defensible**: both changes are the minimum needed to make the acceptance-named files work at
all; neither widens what T014 proves. The `settings` parameter is additive and backward-compatible
(a `str` default, not a behavior change for any existing caller). The extra urlconf module is a test
fixture, not production code, and follows the same convention `tests/urls.py`'s own docstring already
states — the admin mounted only where a project would actually mount it.

**Revisit if**: a later story needs the no-admin urlconf to carry more than the one route — at that
point `tests/urls_no_admin.py` grows with it, unrelated to this decision.

**ADR:** none — a test-helper signature, backward-compatible and local.

## Where the code differs

Checked against the code at the source commit.

### The demonstration project's wiring

- **The root address leads to the documentation, not to the list** (013's D17: "the matched view is `RedirectView` with `pattern_name=\"controlled_vocabularies_ui:vocabulary-list\"`"). `demo/urls.py` routes `""` to a `RedirectView` with `pattern_name="docs:front_page"`, named `home`, and mounts the package's documentation as the demo's main app (`mount("docs/", docs, main=True)`, `demo/mounted.py`'s `DocumentationApp`). `tests/test_demo/test_demo.py::TestDemoProject` still checks the root by URL resolution, in a subprocess, beside `run_checks()` and the settings that mark the demo as one; `tests/test_demo/test_docs.py` follows the redirect with a real request against a scratch database.
- **The demo's admin registers both tables, and the form is the document** (013's D21: "a `ModelAdmin` whose form carries `name`, `description`, `default_language` and `static_uri`"). Those columns, and `slug_is_manual`, went with ADR 0024. `demo/admin.py` registers `ConceptScheme` (`pref_label`, `slug` and `uri` listed, `pref_label` read-only) and `Record` (filtered by vocabulary and type). `tests/test_demo/test_admin.py` posts `default_language` and the `data` document and reads the vocabulary back from the list.
- **`LANGUAGE_CODE = "en"` now names the import's fallback** (013's D19: "`ConceptScheme.effective_default_language` resolves to a code the importer's own configuration check refuses"). That check and that property are gone; a vocabulary takes its default language from what its file publishes (FS-005), and `SkosImporter` falls back on `settings.LANGUAGE_CODE` when the file names none. The line stays in `demo/settings.py`, with a comment saying so.
- **The demo wires the whole package** as 013's D22 decided: `django_tomselect` and its middleware are installed and `controlled_vocabularies.urls` is mounted at `vocabularies/`, beside the browsing routes at `browse/`. It also installs `django_filters`, `mvp_sphinx`, `mvp_layout`, `mvp_forms`, `object_preferences` with a `demo.User` model, and two development reloaders, none of which existed when D22 was written.

### What the demonstration seeds

- **`seed_demo` loads the authored vocabulary through `sync_vocabularies`** (014's D9 and D15 and 013's User Story 3 speak of a seed command that imports two files). `seed_demo` deletes every vocabulary, creates "Data Collection Methods" under the slug `data-collection-methods`, and runs `sync_vocabularies`, which loads `demo/seed/dcmi_types.ttl` and loads `demo/seed/research_methods.ttl`, which declares no vocabulary, into the one it created, both as the demo's `CONTROLLED_VOCABULARIES` declares (FS-007). It then imports the two files the dataset pages use with `import_skos`, as 019's D8 decided, resets the three sign-in accounts and replaces the datasets.
- **"Imported" and "Held here" are not shown** (014's D15: "the whole reason it reads as \"Imported\" rather than \"Held here\""). The list no longer says whether a vocabulary was imported (FS-010). The collections are in `research_methods.ttl`, as D15 chose, and the DCMI file is unchanged; **Static URI** is no longer a term in `CONTEXT.md`, since every row holds its `uri`.
- **The walk covers more than D9 asked**: `demo/smoke.py` also opens the authored vocabulary's page, a concept's page in English and in German, and a collection's page (015's D-015-06 and SC-008).

### Testing the demonstration

- **`seed_demo` is still tested by passing a `Command` instance** (013's D18), in `tests/test_demo/test_seed.py`; `demo` is not an installed app of `tests.settings`, so `seed_datasets()` skips the datasets there.
- **The `non-mirror-paths` list names seven `tests/test_demo/` files** (013's D20: "the three `tests/test_demo/` files"): `test_admin.py`, `test_datasets.py`, `test_demo.py`, `test_docs.py`, `test_documented_commands.py`, `test_seed.py` and `test_smoke.py`, with the comment above the array. `docs/contributing/standards/testing.md` documents a trailing slash as a directory prefix; the list keeps exact files, so a new test under `tests/test_demo/` is still checked.

### Test factories

- **The factories build documents** (001's R7, 002's R7 and its items 29 to 31, 014's D14). `ConceptFactory`, `ConceptLabelFactory`, `ConceptNoteFactory` and the `multilingual` trait went with ADR 0024. `tests/factories.py` holds `ConceptSchemeFactory` and `RecordFactory`, whose name or label is a `Params` value written into `data` by `labelled()`, a `RecordFactory` that makes a collection when given `type`, `LinkFactory`, and the helpers `relation_graph()`, `collection_with_members()` and `concept_below()`. A concept in several languages is a document passed as `data`; `tests/conftest.py`'s `multilingual_scheme` names and defines one in English and German. `factory_boy` still comes from `mvp-shared[test]`.
- **`ConceptSchemeFactory` derives no slug** (014's D14). A scheme has no `name` column to derive one from; `Resource.save()` mints the URI and the slug on the first write, from the URI's last segment or the preferred label.
- **`LocalityFactory` is as 012's D21 describes**, beside a factory for every other concrete model of `tests/testapp/models.py` except `IgneousSample`, which its tests build directly.

### The test project and its settings

- **`tests/settings.py` is built on `tests/settings_core.py`** (012's R6 and D13, 013's R6). The core settings carry the admin, its prerequisites and `django_tomselect`; `tests/settings.py` adds the browsing stack. `tests/settings_core.py` is what `tests/test_ui/test_boot.py` boots in a fresh interpreter to prove the core starts with no browsing app, the core-only variant 013's R6 planned, and `tests/settings_no_database.py` covers a project that has no database yet. `crispy_tailwind`, which 013's R6 lists, is not installed; the browsing pages use the daisyUI pack. CI installs with `uv`, not Poetry, and installs no extra: the dev dependency group carries django-mvp, so the default `uv sync` gives the browsing tests what they need (`.github/workflows/tests.yml`).
- **`_run_django_admin` is `run_django_admin`** (012's D23), in `tests/test_checks.py`, still taking `settings`; `tests/urls_no_admin.py` is as D23 describes.
