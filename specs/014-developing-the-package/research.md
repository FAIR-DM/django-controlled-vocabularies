# FS-014 research

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/001-vocabulary-concepts/research.md (R7, the test factories; the rest is FS-001's and FS-002's)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/002-multilingual-concepts/research.md (R7, whose factory half is this specification's; its dependency half is also in FS-001's research)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/008-import-from-command-line/research.md (R8, the HTTP stub the tests serve fixtures from; also in FS-005's research, which carries the whole file)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/012-concept-selection-in-the-admin/research.md (R6, the test environment; also in FS-009's research, which carries the whole file)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/013-find-a-vocabulary/research.md (R6, the test project changes the browsing pages forced; also in FS-010's research, which carries the whole file)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/019-choose-concepts-by-vocabulary/research.md ("The prototype", whose last line folds the prototype's seed into `seed_demo`; also in FS-009's research, which carries the whole file)

Each section below keeps its own numbers. An R-number or D-number, a numbered item, and an FR-, SC- or US-number belongs to the old specification named in its section's "From" line: 001 (a vocabulary and its concepts) and 002 (names and descriptions in several languages), both now FS-001; 008 (running an import from the command line, now FS-005, its declared vocabularies FS-007); 012 (choosing a concept in the admin) and 019 (choosing concepts from several vocabularies), both now FS-009; 013 (finding a vocabulary, now FS-010); 014 (a vocabulary's page, now FS-011); 015 (a record's page, now FS-012). A number of one of those specifications that is not carried here is in the new specification that holds it: 002's numbered items §9, §18, §24 and §28 are in FS-001's decisions, for example. A T-number names a task in that old specification's task list, its `tasks.md`, and `plan.md` its plan; a User Story or US-number names one of its stories (013's User Story 3, the demonstration project, is this specification's US-1 to US-5). Issue numbers are this repository's: #16 grew a concept's names into several languages, #50 and #51 are the import and its languages, #140 the list of vocabularies, and #267 the prototype of choosing concepts by vocabulary. "R5" in 013's D21 is an item of `docs/ROADMAP.md` as it stood then, a curator interface; an "Article" is an article of `CONSTITUTION.md`. Most of this was written while a vocabulary was held in relational tables (`Concept`, `ConceptLabel`, `ConceptNote`, the scheme's `name` and `static_uri`), before ADR 0024 replaced them with documents of published statements; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Test factories

From 001.

### R7 — Factories with `factory_boy`; confirm it ships in the test bundle

**Decision**: `tests/factories.py` provides `ConceptSchemeFactory` and `ConceptFactory` (the latter
sub-factories a scheme when none is given), built on `factory_boy` + `factory.django.DjangoModelFactory`.

**Rationale**: `factory_boy` is the standard Django factory library and gives US-4's "vocabulary in a few
lines" directly. Factories live in `tests/` because US-4 scopes them to this repo's later-feature tests.

**Resolved (Constitution VII)**: `factory_boy` is already provided by `mvp-shared[test]` (confirmed by
the maintainer). No dependency work is needed; `deptry` stays green because it is a test-only import.

From 002. Also in FS-001, for its dependency half.

### R7 — No new runtime dependency; test tooling unchanged

**Decision.** No runtime dependency is added (R1 avoids parler/rdflib). Tests use the existing
`pytest`/`pytest-django` + `factory_boy` from `mvp-shared[test]`; add `ConceptLabelFactory` and
`ConceptNoteFactory` and extend `ConceptFactory` for multilingual traits, mirroring the source tree
per the testing standard.

**Why.** `deptry` fails a declared-but-unused dependency, and this slice imports neither parler nor
rdflib. Keeping the scaffold lean keeps every check passing from the first commit.

## Fixtures and the HTTP stub

From 008. Also in FS-005.

### R8 — Serving a fixture over HTTP in tests

The suite uses `pytest-django` and `factory_boy` from the `mvp-shared[test]` bundle. Nothing in it
serves HTTP today, and `tests/fixtures/skos/` already holds the SKOS documents #50 and #51 use.

`http.server.ThreadingHTTPServer` on an ephemeral port, started in a fixture and torn down after,
serves a fixture file with a chosen status and `Content-Type` using only the standard library. That
covers every URL scenario the spec names: success, a non-2xx status, HTML content, and a redirect.
A connection that never answers is tested against a socket that accepts and never responds, so the
timeout is exercised without a real wait.

**Taken into the plan:** one HTTP stub fixture in `tests/conftest.py` or a sibling, reusable and
parameterised by status, body and content type. No new test dependency.

## The test project and its settings

From 012. Also in FS-009.

### R6 — Test environment

`tests/settings.py` today has no `django.contrib.admin`, no `sessions`, no `messages`, no
`staticfiles`, and a single middleware entry. The admin's own system checks (`admin.E4xx`) require
several of those, so admin tests need them present.

The two requirements pull in opposite directions: FR-001/003/004/005/007/008 need the admin
installed, FR-006 needs a project without it to be unaffected. Resolved by keeping one settings
module for the suite and proving the negative out of process:

- `tests/settings.py` **gains** the admin and its prerequisites, so the admin tests are ordinary
  tests;
- FR-006 is proven by a settings module with no admin, exercised through `django-admin check` in a
  subprocess. `tests/test_checks.py:34-42` already has `_run_django_admin()` for exactly this shape,
  so the idiom exists and is reused rather than invented.

Eleven consuming models already exist in `tests/testapp/models.py`, covering single-value,
multi-value, several vocabularies, and no vocabulary. No new consuming model is needed except a
parent for the inline stories.

**Known limit, recorded rather than solved:** the `formset:added` behaviour is browser behaviour,
and this package has no browser test harness. Adding one for one story is a large dependency
against Article VII. What is provable server-side — the script ships, it is in the widget's media,
the template row renders a registered configuration, the event name and id substitution are what
Django emits — is asserted; the end-to-end click is a documented manual check. Recorded in
`decisions.md` D12 so it is a known gap rather than an implied guarantee.

From 013. Also in FS-010.

### R6 — Test project changes this forces

`tests/settings.py` today installs the admin, `django_tomselect`, the package and a test app.
The UI stack adds `django_cotton`, `easy_icons`, `flex_menu`, `crispy_forms`, `crispy_tailwind`,
`mvp` and the ui app itself, plus django-mvp's context processor and the `EASY_ICONS` / `FLEX_MENUS`
settings (`django-literature`'s `tests/settings.py` is the working list to copy). `tests/urls.py`
mounts the ui routes under a prefix of the test project's choosing, so a hard-coded path in a view
would be caught.

The existing `tests/settings_no_admin.py` is the precedent for the core-only variant: a second
settings module, run out of process, because a Python process builds its app registry once at
startup and proving an app *absent* needs a fresh interpreter.

CI installs no extras today (`poetry-install-args: ''`). It must install this one, or every ui test
fails at import. The matrix runs 3.12 and 3.13 only, so the extra's `>=3.12` marker never bites
there; the package floor stays 3.11 and the extra is simply unavailable at that version.

## The demonstration project

From 019. Also in FS-009.

### The prototype

From `PROTOTYPE.md` on `prototype-vocabulary-inputs` and issue #267. Every item it lists as built is in this feature. Items it lists as faked or skipped, and what this build does about each:

- No tests and no review: rebuilt test-first, reviewed.
- Lint not clean: the demo views get docstrings.
- The check can't see forms the URL configuration never imports: kept as a documented limit. A check can only read classes Python has imported, and importing every module of a project to look for forms would run their import-time code.
- Styling belongs to the project: unchanged.

Two things the prototype does that the spec settles differently or adds:

- FR-013 refuses a vocabulary listed twice. The prototype did not.
- The prototype seeded its datasets with its own command. The build folds them into `seed_demo`, so the demo has one seed command as before.
