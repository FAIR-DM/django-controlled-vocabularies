# FS-014: Developing the package

**Serves**: G9 (Embeddable and standalone — usable both installed into an existing Django project and run as a standalone system), G7 (Vocabulary browsing — a human-facing interface to search and navigate concepts, across both locally managed and external vocabularies)

The repository carries what a contributor needs to see the package working and to test a change to it. A demonstration project, `demo/`, wired the way the package's documentation tells a project to wire it, serves the package's documentation and its browsing pages after four documented commands on a fresh clone. One repeatable command, `seed_demo`, fills it with four vocabularies, a few datasets that use them and three sign-in accounts, and an unattended walk over HTTP checks the running demo on every proposed change, so it cannot rot unnoticed. The test suite shares its material: factories that build vocabularies, concepts, links and collections in a line or a few, fixture vocabularies in every serialization the import reads, an HTTP stub to serve them from, a test app of models using the concept fields, settings modules for a project without the admin, without the browsing app and without a database, and a static sweep that finds a string left untranslated. A test of a later feature uses these rather than rebuilding them. The rules code, tests and documentation are held to are pages under `docs/contributing/standards/`.

## User stories

### US-1 — A contributor runs the demonstration project from a fresh clone — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a fresh clone with dependencies installed (`uv sync --extra ui`), **When** `migrate`, `seed_demo`, `build_docs` and `runserver` are run through `uv run`, as `docs/tutorial.md` documents, **Then** a server is running and serves the populated list of vocabularies at `/browse/`.
2. **Given** the demo, **When** its root address is opened, **Then** it leads to the front page of the package's documentation, built from `docs/` and served inside the application shell, rather than to a missing page.
3. **Given** any page of the demo, documentation or browsing, **When** its sidebar is read, **Then** it holds the documentation's contents and an entry leading to the list of vocabularies.
4. **Given** the demo's settings, **When** the system checks run, **Then** they report nothing: the core routes and the browsing routes are mounted, the concept search control is installed with its middleware, and the base address of composed identifiers is the path the browsing pages are mounted at.
5. **Given** the demo, **When** its settings are read, **Then** they mark it as a demonstration and not a deployment: `DEBUG` is on, the database is a local SQLite file, and the secret key is a throwaway value; and the tutorial says plainly that it is not a production configuration.
6. **Given** the `ui` extra not installed, **When** a management command runs with the demo's settings, **Then** it stops with a message naming the extra to install, rather than a traceback.

### US-2 — A contributor resets the demonstration's content with one command — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a demo database in any state, **When** `seed_demo` runs, **Then** it holds four vocabularies: the DCMI Type Vocabulary, imported from a file that declares its own vocabulary; Data Collection Methods, which the command creates for a file that declares none and loads with `sync_vocabularies` from the demo's `CONTROLLED_VOCABULARIES`; and the two vocabularies the dataset pages draw on.
2. **Given** a seeded demo, **When** `seed_demo` runs again, **Then** it holds the same vocabularies with the same records, and a vocabulary added by hand in between is gone.
3. **Given** the seeded demo, **When** its concepts and collections are read, **Then** concepts carry alternative and hidden labels, and Data Collection Methods holds an unordered and an ordered collection, both shown on its page; a second run duplicates none of them.
4. **Given** the seeded demo, **When** "Fieldwork" is read, **Then** it has the narrower concept "Survey", a related pair stands beside it, and it carries a note only in German.
5. **Given** a seeded demo, **When** its accounts are used, **Then** `regular.user`, `staff.user` and `super.user` sign in with the password `password`; the regular user holds no permission, the staff user may sign in to the admin without being a superuser, the super user is one, and a second run resets an account that was changed.
6. **Given** a seeded demo, **When** its datasets are read, **Then** the seeded datasets exist, one of them holding a concept from a vocabulary the dataset form does not list.

### US-3 — A contributor adds a vocabulary through the demonstration's admin and sees it listed — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a signed-in superuser, **When** a vocabulary is added at the demo's admin with a default language and a document naming it, **Then** it is stored and appears on the list of vocabularies.
2. **Given** the demo, **When** its admin is opened, **Then** vocabularies and records are registered there by `demo/admin.py`, the demo's own module, as any project installing the package would register them; the package itself registers nothing (FS-009).

### US-4 — A contributor tries the concept fields on the demonstration's dataset pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** the seeded demo, **When** the list of datasets, a dataset's page, its edit page and its methods page are requested, **Then** each one renders, and the edit page draws one box per vocabulary the form lists.
2. **Given** a dataset holding a concept from a vocabulary its form does not list, **When** its edit page is saved, **Then** that concept is kept (FS-009).
3. **Given** the methods page, **When** it is requested, **Then** it shows the warning `controlled_vocabularies.W006`, which the page's deliberately mistaken form provokes; the form is built when the page asks for it, so the demo's own system checks stay silent.

### US-5 — A contributor relies on an unattended walk of the demonstration on every proposed change — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a pull request out of draft, or a push to `main` touching the demo, the package, `pyproject.toml`, the lock file or the workflow, **When** the Demo workflow runs, **Then** it installs the locked dependencies, runs `migrate` and `seed_demo` against a scratch database, starts the server, waits for it with a bounded poll, and walks it with `demo/smoke.py`, failing when any step does.
2. **Given** the running demo, **When** `demo/smoke.py` walks it, **Then** it checks that the list holds both declared vocabularies with their concept counts, that a search narrows the list to one, that a vocabulary's page lists a concept, that a search inside it finds a concept by a hidden label, that the authored vocabulary's page lists the concept the walk follows, that a concept's page shows its narrower concept and the collection that gathers it, that the same page read in German shows the German note and falls back to English elsewhere, and that a collection's page shows a concept it gathers.
3. **Given** a check that fails, **When** the walk ends, **Then** it prints the address, the status and a bounded excerpt of the page, and exits 1; a walk that passes prints what it walked and exits 0.
4. **Given** the tutorial and the workflow, **When** the tests run, **Then** they fail if the tutorial stops documenting any of the four commands, documents one without `uv run`, or the workflow stops running `migrate`, `seed_demo` or `runserver`.

### US-6 — A contributor builds test vocabularies, concepts, links and collections from factories — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** the test suite, **When** a test calls `ConceptSchemeFactory()`, **Then** it receives a saved vocabulary with an English name unique in the suite and an identifier of its own; `name=` chooses the name.
2. **Given** the factories, **When** a test calls `RecordFactory()` without a vocabulary, **Then** a vocabulary is created for it, and the concept is saved and named in that vocabulary's default language; `scheme=` places it in a given vocabulary.
3. **Given** a publisher's URI, **When** a test passes it as `uri=` to `ConceptSchemeFactory` or `RecordFactory`, including a collection made with `type=`, **Then** the saved row reports that URI.
4. **Given** `labelled(name, language, statements)`, **When** a test builds a document with it, **Then** the document names its subject in the given language and carries the further statements given.
5. **Given** `relation_graph()`, **When** a test calls it, **Then** it receives a parent and a child stated broader by the child, and two concepts joined by one related statement, all in one vocabulary.
6. **Given** `concept_below(parent, label, stated_by=…)`, **When** a test calls it, **Then** it receives a concept one level below the parent, with the link stated by the child (`skos:broader`) or by the parent (`skos:narrower`).
7. **Given** `collection_with_members()`, **When** a test calls it, with `ordered=True` or not, **Then** it receives a saved collection whose members are new concepts in its own vocabulary, an ordered one reading them back in the order given; `name=` names it.
8. **Given** `LinkFactory()`, **When** a test calls it twice, **Then** it receives two saved links, each from its own new record, with targets that do not repeat.

### US-7 — A contributor imports fixture vocabularies, and serves them over HTTP, in a test — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** `tests/fixtures/skos/`, **When** a test needs one published vocabulary in Turtle, RDF/XML and JSON-LD, **Then** `rocks.ttl`, `rocks.rdf` and `rocks.jsonld` hold the same vocabulary, and importing each stores the same documents.
2. **Given** the `http_stub` fixture, **When** a test sets a path's status, body, content type and headers, **Then** a server on a free local port answers that path with them, answers `404` for any other, and records the headers of every request it answered.
3. **Given** the `hanging_socket` fixture, **When** a test fetches its address, **Then** the connection is accepted and never answered, so a timeout is tested without a real wait.

### US-8 — A contributor tests a feature against the shared test project — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** `tests/testapp/models.py`, **When** a test needs a model using the concept fields, **Then** it finds one for single and multiple concepts, one or several vocabularies, a collection or a branch restriction, an inline parent, an abstract model a concrete one inherits, and an abstract model nothing inherits, each naming its vocabularies through module constants with sources under `tests/fixtures/skos/`.
2. **Given** a behaviour that must hold in a project without the admin, **When** a test runs `run_django_admin(…, settings="tests.settings_no_admin")`, **Then** the command runs in a fresh interpreter whose project never installs `django.contrib.admin` and mounts only the core routes.
3. **Given** a behaviour that must hold without the browsing app, or before a database is configured, **When** a test boots `tests.settings_core` or `tests.settings_no_database` in a fresh interpreter, **Then** it gets that project.
4. **Given** an admin declaration under test, **When** a test needs it, **Then** it is declared on a site of its own in `tests/test_admin.py`, and `tests/testapp/admin.py` holds only bare registrations.

### US-9 — A contributor finds a string left untranslated with the sweep — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a management module's source, **When** `visit_management_source()` sweeps it, **Then** it reports each string literal reaching a `CommandError`, a write to `self.stdout` or `self.stderr`, an argument's `help`, a command's `help` or a yielded line, and each positional placeholder inside a translation call.
2. **Given** a fields, checks, views, forms or admin module's source, **When** `visit_fields_checks_source()` sweeps it, **Then** it reports each string literal or f-string given as `help_text`, `verbose_name` or `verbose_name_plural` (as a keyword, a dict key or a `setdefault`), as an `error_messages` value, to `ValidationError` or `ImproperlyConfigured`, or as a system check's message or hint, and each positional placeholder inside a translation call.
3. **Given** a module the sweep covers (`management/rendering.py`, `management/sources.py`, the `import_skos` and `sync_vocabularies` commands, `fields.py`, `checks.py`, `forms.py`, `views.py`, `admin.py` and the browsing app's `views.py`), **When** its own test module runs, **Then** a sweep test there finds no bare literal and no positional placeholder in it.

## Behaviour

### The demonstration project

- `demo/settings.py` is written out in full rather than imported from the test settings, and loads the browsing stack the way `docs/how-to/add-the-browsing-pages-to-your-site.md` documents, plus `mvp_sphinx` to serve the documentation and two development reloaders (`django_browser_reload`, `django_watchfiles`). It stops at import with a message naming the `ui` extra when django-mvp cannot be imported. `DEMO_DB_PATH` and `DEMO_DOCS_BUILD_DIR` point the database and the documentation build at scratch locations, which the demo's tests and the workflow use; without them the documented start is unchanged.
- `CONTROLLED_VOCABULARIES_BASE_URI` is the address the browsing routes are mounted at (`browse/`), so the authored vocabulary's identifier leads back to its page and `controlled_vocabularies.ui.W001` stays silent; the imported vocabulary keeps its publisher's identifier (FS-002, FS-010).
- `demo/urls.py` mounts the admin, the dataset pages, the browsing routes at `browse/`, the core routes at `vocabularies/`, the reloader, and the documentation (`demo/mounted.py`'s `docs`, a `DocumentationApp`) as the main app; `""` redirects to `docs:front_page` under the name `home`, which django-mvp's footer menu reverses. `demo/menus.py` appends a Demo group, with Vocabularies and Datasets entries, after the documentation's contents.
- `demo/models.py` holds a `User` carrying django-mvp's preferences and a `Dataset` with two `MultiConceptField`s; `demo/forms.py` and `demo/views.py` draw its pages with the concept field and boxes per vocabulary (FS-009); `demo/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html` is the demo's styled copy of the package's unstyled box template, at the same path.
- `seed_demo` (`demo/management/commands/seed_demo.py`) deletes every vocabulary, creates the authored vocabulary under the slug `data-collection-methods`, calls `sync_vocabularies` (FS-007), imports `demo/seed/earth_science_disciplines.ttl` and `demo/seed/study_regions.ttl`, resets `ACCOUNTS` (`seed_accounts()`) and replaces the datasets (`seed_datasets()`, skipped where the demo app is not installed). It is destructive by design: anything entered through the admin is lost.

### The walk

- `demo/smoke.py` takes the server's base address, requests each page with the standard library, and checks it with one function per page (`check_list`, `check_search`, `check_vocabulary_page`, `check_concept_search`, `check_authored_vocabulary_page`, `check_concept_page`, `check_concept_page_in_a_second_language`, `check_collection_page`), following links it finds in the markup (`extract_vocabulary_url`). The first failure raises `SmokeCheckFailed`.
- `.github/workflows/demo.yml` runs on every pull request with no path filter, because the check is required and a path-filtered required check never reports on a pull request outside its paths. It takes no secrets and reads only the checkout. It does not build the documentation.

### Test material

- `tests/factories.py` holds a `factory_boy` factory for each of the package's models and for every concrete test app model but `IgneousSample`, and the helpers `labelled()`, `relation_graph()`, `collection_with_members()` and `concept_below()`. `tests/conftest.py` wraps them in the `scheme`, `concept` and `multilingual_scheme` fixtures, and holds `with_sessions`, `http_stub`, `hanging_socket` and `rdf_read_back`, which reads serialized RDF back into one graph so two renderings can be compared (FS-013).
- `tests/fixtures/skos/` holds the published vocabularies the tests import, among them `declares-de-at.ttl`, with variant language tags, and the files each test app model's `Vocabulary` names as its source. `tests/fixtures/security/` holds hostile RDF/XML and JSON-LD documents for the untrusted-input scan (FS-005), each described in its `README.md`.
- `tests/settings.py` is `tests/settings_core.py` plus the browsing stack; `tests/settings_no_admin.py` and `tests/urls_no_admin.py` are a project without the admin, and `tests/settings_no_database.py` a project with no database yet. `tests/test_smoke.py` checks that the package's runtime dependency `django_tomselect` is installed and its view and form fields import.
- `tests/i18n_sweep.py` holds `ManagementI18nVisitor` and `FieldsChecksI18nVisitor`, AST visitors over a module's source, because a translated message has already been formatted by the time it reaches a terminal or a page. The sweep tests are `TestReportRendererI18nSweep`, `TestSourcesI18nSweep`, `TestImportSkosCommandI18nSweep`, `TestSyncVocabulariesCommandI18nSweep`, `TestFieldsI18nSweep`, `TestChecksI18nSweep`, `TestFormsI18nSweep`, `TestViewsI18nSweep`, `TestAdminModuleI18nSweep` and the browsing views' sweep in `tests/test_ui/test_views.py`; `tests/test_ui/test_templates.py` checks the shipped templates' text (FS-010).

### Standards

- `docs/contributing/standards/` holds the four pages `CONSTITUTION.md` makes binding: `testing.md`, `code-documentation.md`, `documentation.md` and `django.md`. Each is shared with the maintainer's other repositories above its **Project additions** section, which holds this repository's own rules.
- Test modules mirror the source tree (`testing.md` §4). A test whose subject is not one Python module, such as the demo's tests and the browsing app's architecture, boot, packaging and template tests, is listed by exact path in `non-mirror-paths` in `pyproject.toml`.

### Translation and indexing

- The demo is not translated: it is a demonstration, not a shipped surface, and `seed_demo`'s help and output are plain text. The test material adds no model field of the package's and no index.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md). Planning notes: [planning-notes.md](planning-notes.md).

- **The demonstration is an ordinary consuming project**: it is wired from the package's own documentation, registers the package's models in its own admin, and starts with every system check silent.
- **Its pages are the package's documentation**, so the root address and every sidebar lead somewhere real.
- **One destructive, repeatable seed command**, so the demo returns to the same state from any state.
- **An unattended walk over real HTTP on every proposed change**, beside tests of each check, because a demonstration nobody walks rots silently.
- **Factories and fixtures are shared, never rebuilt per test**: one factory per model, variants at the call site.
- **A negative about the installed apps is proven in a fresh interpreter**, because a process builds its app registry once.
- **Untranslated strings are found by reading the source**, not the output.

## Out of scope

- The browsing pages the demo serves: FS-010, FS-011, FS-012; their RDF: FS-013.
- The concept fields, the boxes per vocabulary and the warning `controlled_vocabularies.W006` the dataset pages show: FS-006, FS-009.
- `sync_vocabularies` and the `CONTROLLED_VOCABULARIES` setting the seed uses: FS-007.
- The import the fixtures exercise, and the untrusted-input scan the security fixtures test: FS-005.
- What each feature's own strings and fields must carry: that feature's spec, under "Translation and indexing".
- A production configuration of the demo, and a browser test harness: not part of the package.

## Code

- `demo/settings.py`, `demo/urls.py` (`home`, `dataset-list`, `dataset-create`, `dataset-detail`, `dataset-update`, `dataset-methods`), `demo/mounted.py` (`docs`), `demo/menus.py`, `demo/admin.py` (`ConceptSchemeAdmin`, `RecordAdmin`), `demo/models.py` (`User`, `Dataset`), `demo/forms.py` (`DatasetForm`, `methods_form_class`), `demo/views.py` (`DatasetListView`, `DatasetCreateView`, `DatasetUpdateView`, `DatasetDetailView`, `DatasetMethodsView`), `demo/migrations/`
- `demo/management/commands/seed_demo.py` (`Command`, `seed_accounts`, `seed_datasets`, `ACCOUNTS`, `DATASETS`, `AUTHORED_SLUG`, `KEYWORD_VOCABULARY_FILES`); `demo/seed/dcmi_types.ttl`, `research_methods.ttl`, `earth_science_disciplines.ttl`, `study_regions.ttl`
- `demo/templates/demo/` (`dataset_list.html`, `dataset_list_item.html`, `dataset_detail.html`, `dataset_methods_form.html`), `demo/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html`
- `demo/smoke.py` (`walk`, `main`, `SmokeCheckFailed`, the `check_*` functions, `extract_vocabulary_url`); `.github/workflows/demo.yml`
- `tests/factories.py` (`ConceptSchemeFactory`, `RecordFactory`, `LinkFactory`, `labelled`, `relation_graph`, `collection_with_members`, `concept_below`, `LocalityFactory` and a factory for every other concrete test app model but `IgneousSample`)
- `tests/conftest.py` (`scheme`, `concept`, `multilingual_scheme`, `with_sessions`, `http_stub`, `HTTPStub`, `hanging_socket`, `rdf_read_back`, `RdfReadBack`); `tests/fixtures/skos/`, `tests/fixtures/security/`
- `tests/testapp/` (`models.py`: `ROCK_TYPE`, `MINERAL`, `ERA`, `UNUSED` and the consuming models; `admin.py`); `tests/settings.py`, `tests/settings_core.py`, `tests/settings_no_admin.py`, `tests/settings_no_database.py`, `tests/urls.py`, `tests/urls_core.py`, `tests/urls_no_admin.py`; `tests/test_checks.py` (`run_django_admin`); `tests/test_smoke.py`
- `tests/i18n_sweep.py` (`ManagementI18nVisitor`, `visit_management_source`, `FieldsChecksI18nVisitor`, `visit_fields_checks_source`)
- `tests/test_demo/`, `tests/test_factories.py`; `pyproject.toml` (`non-mirror-paths`)
- Docs: `docs/tutorial.md`, `docs/contributing/standards/testing.md`, `code-documentation.md`, `documentation.md`, `django.md`, `CONSTITUTION.md`, and `docs/adr/0013-the-django-admin-stays-an-optional-dependency.md`, `0024-a-vocabulary-is-stored-as-documents-of-its-published-statements.md`
