# FS-009 research

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/011-choose-concept-by-typing/research.md (all of it: the candidates, Req 1 to Req 8, candidates (c) and (d), and the recommendation)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/012-concept-selection-in-the-admin/research.md (all of it: the opening and R1 to R7)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/019-choose-concepts-by-vocabulary/research.md (all of it: Assumptions checked, Planning notes, The prototype, What already exists)

Each section below keeps its own numbers. A D-number, an FR-, SC- or US-number, an R-number naming a section of research ("`research.md` R2", "R4 describes") and a "Req n" belong to the old specification named in its section's "From" line; a T-number names a task in that specification's task list, an A-number a section of its plan, and DR-, SEC- and ADMIN- numbers findings of its design or code review. The old specifications are named by their numbers: 011 (choosing a concept by typing), 012 (concept selection in the Django admin) and 019 (choosing concepts from several vocabularies in one field), all now FS-009. 012 has two decisions numbered D24, kept as written. Where an opening says decisions taken with the maintainer live in `spec.md` under Clarifications, those questions and answers are now in this file, each under its topic. An "Article" is an article of `CONSTITUTION.md`, which then lived at `memory/constitution.md`. Where the text names a roadmap item (R3, R4, R5 the curator interface, R6 the browsing interface, R7 scale) it means an item of `docs/ROADMAP.md` as it stood then. A file the text names beside it (`plan.md`, `tasks.md`, `PROTOTYPE.md`) belonged to the old specification's own folder or, for `PROTOTYPE.md`, to the branch `prototype-vocabulary-inputs`. Issue and pull request numbers are this repository's: #88, #89 and #268 are the issues 011, 012 and 019 were written for, #267 the prototype, #86 and #87 the issues for the two concept fields (FS-006), and #131 the pull request that delivered 012. The text of 011 and 012 was written while concepts were rows of a relational `Concept` model with label rows and the field's column held a database id; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Choosing the search control

From 011.

### Candidates evaluated
(a) django-tomselect (b) django-autocomplete-light / DAL (c) vanilla Tom Select + custom view (d) no other credible non-jQuery Django-specific option was found — see note below

---

### Req 1 — Package carries the endpoint; consumer wires one route; widget resolves by name

**django-tomselect**: The endpoint logic lives entirely in the package as `AutocompleteModelView` (`django_tomselect/autocompletes.py`). The package does **not** ship a `urls.py` to `include()` — the consuming project writes one `path("...", MyAutocompleteView.as_view(), name="...")` per view, per the Quick Start. The widget never hardcodes a path: `TomSelectConfig(url="concept_autocomplete", ...)` is a Django URL **name**, resolved via the package's own `safe_reverse()`/`safe_url()` helpers at render time (confirmed in `autocompletes.py` and used identically in `forms.py`/widgets). Since both your FK and M2M fields target the same `Concept` model, **one view + one URL entry serves both fields** — satisfies "ONE route." (Source: `github.com/OmenApps/django-tomselect/blob/main/src/django_tomselect/autocompletes.py`, README Quick Start.)

**DAL**: Same shape — you subclass an `Autocomplete` view (`dal/views.py`), register it yourself in your `urls.py`, and the widget (`dal/widgets.py`) resolves the endpoint by URL name, not a hardcoded path. No package-provided `urls.py` to include either. (Source: `github.com/yourlabs/django-autocomplete-light/blob/master/src/dal/views.py`.)

**Verdict**: Both satisfy the *substance* of Req 1 (server owns the endpoint code, widget resolves by name, one shared Concept view covers both fields) but **neither package literally ships an includable URLconf** — that detail in your spec isn't met literally by either off-the-shelf option. Flagging this as the one place evidence didn't match the requirement's exact wording.

---

### Req 2 — Server-side restriction from the field declaration; are request params trusted? (read from source, not docs)

**django-tomselect** — read `autocompletes.py` end to end:
- `model` is a **class attribute on the view**, fixed by whichever `path()` the request hit. A request cannot change which model is queried, and cannot address another model — the URL routing pins it.
- `value_fields` (what's returned to the browser) is **hardcoded on the view class**; not influenced by any request parameter.
- `search_lookups` (what fields the typed text matches against) is **hardcoded on the view class**. The request supplies the search *string*, never a field name.
- **Nuance you should know**: `filter_by`/`exclude_by` (used for dependent/chained fields, e.g. "narrow Concepts by selected scheme") accept `dependent_field__lookup_field=value` from the URL. By default (`allowed_filter_fields = None`), the only check is that `lookup_field` **structurally exists somewhere on the model** (`_validate_filter_field` walks `model._meta.get_field`) — it does **not** by default restrict to fields the view author intended to expose as filters. Same pattern for `ordering` (`allowed_ordering_fields = None` by default → any request-supplied ordering field that exists on the model is applied, guarded only by try/except `FieldError`). Both allowlists exist (`allowed_filter_fields`, `allowed_ordering_fields`) but are **opt-in, not the default**. Practical effect: a hand-edited request can filter/order by a field on `Concept` that wasn't in your declared `search_lookups`/`value_fields` — it can't leak that field's *value* (responses are still built strictly from `value_fields`), but it can act as a boolean oracle (e.g. "does any Concept with `deprecated=True` match this text") unless you set the allowlists. **Recommendation: explicitly set `allowed_filter_fields` and `allowed_ordering_fields` on any view you write**, even though the library doesn't force you to.
- Permissions (`permission_required`, `allow_anonymous`, `skip_authorization`) are also declared server-side on the view class, checked in `dispatch()`/`has_permission()` before any queryset code runs.
(Source: read directly from `autocompletes.py`, lines covering `setup()`, `_validate_filter_field`, `apply_filters`, `order_queryset`, `has_permission`, `dispatch`.)

**DAL** — read `dal/views.py`:
- `model` and `search_fields`/`model_field_name` are class attributes on the Autocomplete subclass — same "fixed by the view class" model as tomselect.
- There is **no generic filter_by/exclude_by URL mechanism** at all. DAL's "forwarded" dependent-field data (a JSON dict from `request.GET`/`POST`) is handed to you as `self.forwarded`, and it's entirely **up to you to consume it** by overriding `get_queryset()` yourself. That means DAL has no built-in field-allowlist bug to worry about (nothing is auto-applied against arbitrary model fields) — but it also means the filtering safety is 100% on the implementer, with no framework guardrail either way.
- I found **no built-in authentication/permission gate** on the base view for GET requests in this file — `has_add_permission()` exists only for the POST "create new" path. Unlike tomselect, there's no declarative `permission_required`/`allow_anonymous` on the base class; you're expected to mix in `LoginRequiredMixin` or similar yourself if you want gating. This is a real difference: tomselect makes access control opt-out-of-default-open (`skip_authorization=False` unless you say otherwise, and anonymous is *not* allowed by default — you must set `allow_anonymous=True`), whereas DAL's example views are commonly anonymous-accessible unless you add the mixin.
(Source: `github.com/yourlabs/django-autocomplete-light/blob/master/src/dal/views.py`, full file read.)

**Verdict on Req 2**: django-tomselect has the stronger default posture (auth is closed-by-default; model/search fields are fixed) but has one soft spot (filter/order allowlists are opt-in) that you should close explicitly. DAL puts more of the trust boundary in the hands of whoever writes the Autocomplete subclass, both for permissions and filtering — riskier as a default, more flexible if you're careful.

---

### Req 3 — Bounded page, has-more flag, stable paging

**django-tomselect**: `paginate_queryset()` uses Django's `Paginator`, returns `{"results", "page", "has_more", "next_page", "total_pages"}`. Page size is clamped server-side to `MAX_PAGE_SIZE = 200` regardless of what the request asks for (`0 < requested_page_size <= MAX_PAGE_SIZE`, clamped if exceeded) — a deliberate DoS guard per the code comment. Ordering is applied before pagination (`get_queryset()` → `order_queryset()` → `paginate_queryset()`), and falls back to the model's PK if nothing else is set, so paging is stable (no repeats/skips) as long as the ordering field doesn't change between requests. **Met.**

**DAL**: `BaseQuerySetView` extends Django's `BaseListView` with `paginate_by = 10`; `has_more()` returns `page_obj.has_next()`. Standard Django `Paginator` under the hood — same stability guarantee. I did not find a page-size cap in the base view (no MAX_PAGE_SIZE equivalent) — page size looks like a fixed class attribute, not request-adjustable, so this is a non-issue by a different mechanism (no request-controlled page size at all vs. tomselect's clamp). **Met.**

---

### Req 4 — Settable as the DEFAULT widget of a custom model field via `formfield()`

Both packages ship plain Django `forms.Field`/`forms.ModelChoiceField` subclasses (`TomSelectModelChoiceField`/`TomSelectModelMultipleChoiceField` for tomselect; DAL's `dal/fields.py` + `ModelSelect2`/`ModelSelect2Multiple` widgets for DAL) that behave like any normal Django form field/widget. Either can be returned unconditionally from a custom model field's `formfield()` override — this is a completely standard Django pattern for both, not something either package does anything unusual to support or block. **Both fully met; no differentiator here.**

---

### Req 5 — Static assets ship inside the package (no npm step for consumers)

**django-tomselect**: `pyproject.toml` → `[tool.setuptools.package-data]` explicitly bundles `static/**/*.js`, `static/**/*.css`, `static/**/*.map` into the wheel. **Met, verified from the actual build config**, not marketing copy.

**DAL**: `pyproject.toml` sets `include-package-data = true`, and `src/dal_alight/static/dal_alight` and similar directories exist in the repo tree (confirmed via GitHub contents API and referenced in the ruff exclude list for generated/vendored static files). **Met**, though I did not fetch the actual compiled JS to confirm it's not a placeholder — moderate confidence rather than the direct proof I have for tomselect.

---

### Req 6 — No jQuery anywhere in the runtime dependency chain

**django-tomselect**: Built on [Tom Select](https://tom-select.js.org/), which is a vanilla-JS rewrite of Selectize with **no jQuery dependency** by design — this is Tom Select's entire reason for existing. **Met.**

**DAL**: Ships **two** widget backends: `dal_select2` (wraps select2.js, which **requires jQuery** — this is select2's own hard dependency, unrelated to DAL) and `dal_alight` ("native web component", no jQuery). To satisfy your jQuery constraint you'd have to commit to `dal_alight` specifically and avoid `dal_select2` everywhere in the app. **Conditionally met** — jQuery-free only if you consistently choose the non-default/less-historically-used backend.

**What django-select2 would have given up for the record**: it wraps select2.js directly, which has jQuery as a hard runtime dependency (confirmed by select2's own project — it's a jQuery plugin, not a standalone widget). That's the entire reason it's excluded per your constraint; there's no configuration that removes the jQuery requirement from django-select2 itself.

---

### Req 7 — Django ≥5.2 incl. 6.0, Python ≥3.11, license

| | django-tomselect | django-autocomplete-light |
|---|---|---|
| Version | **2026.6.2** (PyPI, uploaded 2026-06-13) | **5.0.0** (PyPI, uploaded 2026-06-18) |
| Django | `django>=4.2.29` dependency; classifiers list 4.2, 5.1, 5.2, 6.0 — so it **spans a wider matrix including 4.2**, and 5.2/6.0 are covered | `django>=5.2` dependency; classifiers list only 5.2, 6.0 — **narrower, but exactly matches** your ≥5.2 floor |
| Python | `>=3.11,<4.0`; classifiers 3.11–3.14 | `>=3.11`; classifiers 3.11–3.14 |
| License | MIT (confirmed via GitHub API `license.spdx_id`) | MIT (confirmed via GitHub API `license.spdx_id`) |

(Source: both packages' `pyproject.toml` read directly from `raw.githubusercontent.com`, and GitHub repo API `license` field.)

Both satisfy the requirement as stated. Tom-select's broader floor (still supporting 4.2) is irrelevant to you either way since your floor is 5.2.

---

### Req 8 — Active maintenance

| | django-tomselect (OmenApps/django-tomselect) | DAL (yourlabs/django-autocomplete-light) |
|---|---|---|
| Last release | 2026.6.2, **2026-06-13** | 5.0.0, **2026-06-18** (v5.1.0rc1 already tagged) |
| Repo created | 2023-07-02 | 2012-05-03 |
| Last push | 2026-06-13 | 2026-06-29 |
| Stars / forks | 87 / 10 | 1,870 / 462 |
| Open issues+PRs | **4** | **212** |
| Release cadence (observed) | Roughly every 1–2 weeks through May–June 2026 (2026.5.1 → 2026.5.2 → …→ 2026.6.2, six releases in six weeks) | Major-version churn: 4.0.1→4.0.3→**5.0.0**(Jun 18)→5.1.0rc1, i.e. mid-2026 is a live rewrite cycle, not a stable trickle |
| Maintainer(s) | Effectively one person (jacklinke / OmenApps org) | Larger org (yourlabs), longer history, much bigger backlog |

(Source: GitHub REST API `repos/.../releases`, `repos/.../{owner}/{repo}` for star/issue/push counts, both fetched directly on 2026-08-13.)

**Read on this**: tomselect is younger, single-maintainer, but has a tight recent cadence and a small, apparently well-triaged issue count (4 open). DAL is older and far more widely used, but 212 open issues against a repo mid-way through a **major backend rewrite** (the jQuery-dependent `dal_select2` being joined/potentially superseded by the jQuery-free `dal_alight` as of the just-shipped 5.0.0) is a signal that the non-jQuery path specifically is the newer, less field-proven part of DAL, not the long-hardened one.

---

### Candidate (c) — Vanilla Tom Select + custom Django view

Tom Select itself is jQuery-free and actively maintained as a JS library. Going this route means you write and own: the URL-conf/view (so Req 1's endpoint-ownership becomes your code, not a dependency's), the field-allowlist/permission logic for Req 2 (you'd have full control but also full responsibility — no borrowed hardening), pagination/has-more contract for Req 3, and you'd vendor Tom Select's built JS/CSS into your package's `static/` to satisfy Req 5. This is viable but is strictly more code and more attack surface to review than adopting a maintained package — django-tomselect already **is** essentially this, pre-built, with the model/permission/pagination contracts worked out and tested by someone else.

### Candidate (d) — other non-jQuery options

I did not find another credible, actively maintained, Django-specific, non-jQuery autocomplete package beyond tomselect and DAL's `dal_alight` backend. (`django-select2` and other select2-wrapping packages are jQuery-bound by construction, per Req 6's constraint.)

---

### Recommendation

**Adopt django-tomselect**, per the maintainer's steer, with one required deviation from its defaults: **explicitly set `allowed_filter_fields` and `allowed_ordering_fields`** on your `ConceptAutocompleteView` rather than relying on the library's default (schema-exists-only) validation, since default behavior lets a hand-edited request filter/order by any field on `Concept`, not just the ones you intended to expose.

**Reasoning**: it satisfies Req 2's authorization model most cleanly of the two real candidates (closed-by-default auth, declared search/value fields with no bypass), ships a genuine DoS-guarded pagination contract (Req 3's `MAX_PAGE_SIZE` clamp is a level of care I didn't find an equivalent for in DAL), bundles its static assets, and is jQuery-free with no caveat (unlike DAL, where you'd have to be disciplined about never touching `dal_select2`). Its release cadence over the last two months is tighter than DAL's, even though its community is smaller.

**Strongest argument against it**: it's maintained by essentially one person, on a repo that's three years old versus DAL's fourteen — if that maintainer stops, you have a much thinner bus factor than adopting the far more widely-used DAL. If long-term multi-maintainer risk matters more to you than the cleaner default security posture, DAL with `dal_alight` pinned as the only backend is the fallback, with the understanding that `dal_alight` is the newer, less-proven half of that project as of its 2026-06-18 major release, and that you would need to hand-roll your own auth gating.

**Requirement with thin evidence — flagging explicitly**: Req 1's literal phrasing ("the package itself carries the search endpoint in its own URL conf") isn't met by either package in the literal sense of an includable `urls.py` — both require you to write the `path()` entry yourself, even though both fully satisfy the underlying intent (server owns the endpoint code; widget resolves by name, not assumption). If that literal packaging detail matters to the spec's author, it's worth a follow-up conversation rather than treating it as satisfied by inference.

## How the admin builds a concept field

From 012.

Phase 0. Everything here was read from the installed source or measured by running it, not recalled.
Versions in the project environment: Django 5.2.16, django-tomselect 2026.6.2, Python 3.14.

### R1 — How the admin builds a form field, and where it takes the widget away

`ModelAdmin.formfield_for_dbfield` (`django/contrib/admin/options.py:162`) is the whole story for a
foreign key or many-to-many field:

1. `db_field.choices` truthy → `formfield_for_choice_field`, which never reaches the rest. Not our
   case; neither consumption field sets `choices`.
2. `formfield_overrides` for the field's exact class is merged into `kwargs` (`options.py:180`).
3. `formfield_for_foreignkey` / `formfield_for_manytomany` calls `db_field.formfield(**kwargs)`.
4. **`options.py:215` then replaces the widget unconditionally**, for every field not listed in
   `raw_id_fields`:
   `formfield.widget = RelatedFieldWidgetWrapper(formfield.widget, db_field.remote_field, self.admin_site, **wrapper_kwargs)`

Two consequences settle the design.

**Our `formfield()` survives, and so does `model_field`.** `ConceptFieldMixin.formfield()`
(`controlled_vocabularies/fields.py:118-143`) sets `model_field` unconditionally and `form_class`
by `setdefault`, and the admin reaches it through `db_field.formfield(**kwargs)` like any other
caller. Measured: with `Concept` registered in a probe admin site, the wrapper's inner widget is
`ConceptWidget`/`MultiConceptWidget` with `model_field` correctly bound. So nothing has to be done to
make the control *reachable* in the admin — that part is already true.

**There is no hook to decline the wrapper.** The wrap at `options.py:215` is not conditional on the
widget, the field class, or `formfield_overrides`. `raw_id_fields` is the only escape, and it is a
project-side declaration that replaces the control entirely. Everything else is wrapped, including
`autocomplete_fields` and a form-declared widget. The wrapper's own constructor
(`django/contrib/admin/widgets.py`) computes what it offers from arguments the `ModelAdmin` passes:

- `can_add_related` defaults to `admin_site.is_registered(rel.model)` when the model admin does not
  supply it, otherwise `related_modeladmin.has_add_permission(request)`;
- `can_change_related`, `can_delete_related`, `can_view_related` come from the matching permission
  methods, and are additionally forced off for a multi-value widget
  (`multiple = getattr(widget, "allow_multiple_selected", False)`);
- `can_delete_related` is also forced off when the relation cascades. Ours is `PROTECT`, so it is
  not forced off.

**Measured, with `Concept` registered and a superuser** (probe against `tests.testapp`):

| Field | Wrapped | add | change | delete | view |
|---|---|---|---|---|---|
| `Specimen.rock_type` (`ConceptField`) | yes | True | True | True | True |
| `Outcrop.minerals` (`MultiConceptField`) | yes | True | False | False | False |

This is the FR-004 problem in one table, and it confirms the specification's premise: nothing
renders today only because the package registers nothing in the admin. The moment R5 registers
`Concept`, a superuser sees all four on a consuming model's page.

### R2 — The mechanism: the form field declines the wrapper

`options.py:215` is an ordinary attribute assignment onto our own form field. A `widget` property
whose setter unwraps a `RelatedFieldWidgetWrapper` back to the widget it wraps is enough, and it is
local to this package: no Django code is patched, no project declares anything, and every other
assignment path is untouched.

Prototyped and measured on the same probe:

| Field | Widget after `formfield_for_dbfield` | Wrapped |
|---|---|---|
| `Specimen.rock_type` | `ConceptWidget` | no |
| `Outcrop.minerals` | `MultiConceptWidget` | no |

and a plain `ModelForm` outside the admin still gets `ConceptWidget` with `model_field` bound, so
nothing outside the admin changes.

Two constraints on how it is written:

- **It must not import `django.contrib.admin` at import time** (FR-006). The setter resolves
  `RelatedFieldWidgetWrapper` lazily, and only when `django.contrib.admin` is among the installed
  applications. A project without the admin never loads it and never pays for it.
- **It must not fight an explicit project declaration** (FR-005). It does not. `raw_id_fields` skips
  the wrap in Django itself. `autocomplete_fields` and a declared widget arrive as a `widget=`
  **constructor kwarg** rather than an attribute assignment, so the project's widget is what renders
  — and they are then wrapped like anything else, so the setter unwraps them too. That is FR-004
  applying to whatever control renders, not an exception to FR-005: the project gets the widget it
  asked for, without the related-object affordances.

### R3 — The other thing the admin adds to a many-to-many field

`formfield_for_manytomany` appends *Hold down "Control", or "Command" on a Mac, to select more than
one.* to `help_text` for any `SelectMultiple` that is not a `CheckboxSelectMultiple` or an
`AutocompleteSelectMultiple`. `TomSelectModelMultipleWidget` subclasses `forms.SelectMultiple`, so
it fires. Measured on `Outcrop.minerals`: the help text came back as
`"The minerals observed at this outcrop, if any. Hold down “Control”, or “Command” on a Mac, to
select more than one."`

The instruction is false under this control — there is nothing to hold Control on. **Nothing is
done about it in this feature** (`decisions.md` D15). It has no requirement behind it, and the design
review found that the obvious remedy does not even work: `options.py:337-341` reads
`form_field.help_text = format_lazy("{} {}", help_text, msg) if help_text else msg`, so with an
empty help text the admin's sentence *replaces* rather than appends, and a rule that ignores appends
cannot suppress it. The rule that would — freezing `help_text` after construction — silently
no-ops the ordinary `self.fields["minerals"].help_text = …` a consuming project writes in its own
`ModelForm.__init__`, which is a published-package regression bought for a requirement nobody made.

Also rejected: setting `allow_multiple_selected = False` on the widget. It would suppress the help
text, but `Select.get_context` uses the same flag to emit the `multiple` attribute on the rendered
element, so a real multi-select would stop being one.

Recorded as a candidate follow-up issue.

### R5 — The related-object popup is broken under this control, independently of policy

Worth recording because it removes a counter-argument rather than supporting one. If the add
affordance did render, `dismissAddRelatedObjectPopup`
(`django/contrib/admin/static/admin/js/admin/RelatedObjectLookups.js:126-142`) appends an `<option>`
to the native `<select>` and fires a jQuery `change`. Tom Select hides that select and drives its
own DOM, and the plugin that would resynchronise it (`change_listener`) is not enabled — the
library's default plugin list is empty and the widget template never requests it. The concept would
save, and the visible control would never show it. So the affordances FR-004 removes are ones that
do not currently work anyway.

## Inline rows in the admin

From 012.

### R4 — Inline rows, and why the library does not cover them

django-tomselect ships **no admin integration at all**: no `ModelAdmin` mixin, no admin widget, no
admin documentation, and its own example project registers models with a plain `ModelAdmin` that
does not use its widgets. Confirmed by grep over the installed distribution (zero hits for `admin`,
`RelatedFieldWidgetWrapper`, `formfield_for_dbfield`, `jQuery`) and against the upstream repository
(OmenApps/django-tomselect; the package moved from jacklinke).

Initialisation has two layers:

- each widget renders an inline `<script>` that calls `window.djangoTomSelect.initialize(element,
  config)` on `DOMContentLoaded` (`templates/django_tomselect/tomselect.html:683-688`);
- the first widget in a request also renders `tomselect_setup.html`, which defines
  `window.djangoTomSelect` and installs a `MutationObserver` on `document.body`
  (`tomselect_setup.html:496-521`).

Django's admin adds an inline row by cloning the empty-form template row in JavaScript
(`django/contrib/admin/static/admin/js/inlines.js:67`) and firing a bubbling `formset:added` event
(`inlines.js:91`). Two facts decide the work:

1. **The cloned row's inline script does not run.** jQuery marks scripts in a clone of an in-page
   element as already evaluated, and `domManip` skips them. So the per-widget initialiser never
   fires for a new row.
2. **The library does not listen for `formset:added`** — zero occurrences in the distribution. Its
   only path is the MutationObserver, which does see the new row, but then looks the configuration
   up by element id through `findSimilarConfig` (`tomselect_setup.html:265-291`). That function
   normalises `-<digits>-` to `-X-`. Django's template row carries `__prefix__`, not digits
   (`admin/edit_inline/stacked.html:19`), so the registered key normalises to itself and the new
   row's key never matches it. With `extra = 0` and no existing children, **no numbered row was
   ever rendered, so nothing matches and the new row silently gets a bare select.**

So this package supplies the missing piece: a small script that listens for `formset:added`, finds
`select[data-tomselect]` in the added row, recovers the configuration registered against the
template row by substituting `__prefix__` back into the id, and initialises. It is additive — it
does not replace or patch the library's own paths, and it does nothing on a page with no formsets.

Upstream is aware of the general problem: issue #13 ("Add support for formsets", closed) names
copying `formset.empty_form` and initialising the widgets in it, and #31 covers dependent fields in
formsets. Neither produced admin coverage.

## The admin's test environment

From 012.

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

### R7 — Environment note, outside this feature

The project has 58 Poetry virtualenvs, one per worktree ever
created, and the currently activated one was missing `django-tomselect` until it was reinstalled.
Not this feature's work; worth cleaning up separately.

## Choosing concepts from several vocabularies in one field

From 019.

### Assumptions checked

- **The search widgets can be limited to one vocabulary.** Checked on the prototype: the widget passes a `vocabulary` parameter to the search endpoint, which filters by it on top of the model field's own restriction. A real browser search in each box returned only that vocabulary's concepts.
- **`MultiValueField` with `require_all_fields=False` honours each sub-field's `required`.** Read in Django 5.2's `django/forms/fields.py`: an empty required sub-field adds its `incomplete` message, which defaults to the parent's "Enter a complete value."
- **A bound field's error list can be filtered.** `BoundField.errors` reads `form.errors[name]`. A `get_bound_field` returning a subclass changes what the field's template shows without changing `form.errors`. Checked on the prototype in a real browser.
- **The browser blocks a hidden required select.** Checked on the prototype: with `required` on the hidden select, the submit was blocked with no message on screen and no request reached the server.

### Planning notes

- **The prototype is the agreed design, and its code a starting point.** Adopted. The build reads `PROTOTYPE.md` and the prototype's `forms.py`, `checks.py`, `views.py`, template and demo pages, and rebuilds each test-first. Its markup is copied across where it is good.
- **The demo carries its own styled copy of the box template.** Adopted. The package template stays unstyled, and the demo overrides it at the same path.
- **An issue asking django-mvp-forms for styled boxes is filed once this merges.** Adopted, as a step after the merge. Nothing in this repository depends on it.

### The prototype

From `PROTOTYPE.md` on `prototype-vocabulary-inputs` and issue #267. Every item it lists as built is in this feature. Items it lists as faked or skipped, and what this build does about each:

- No tests and no review: rebuilt test-first, reviewed.
- Lint not clean: the demo views get docstrings.
- The check can't see forms the URL configuration never imports: kept as a documented limit. A check can only read classes Python has imported, and importing every module of a project to look for forms would run their import-time code.
- Styling belongs to the project: unchanged.

Two things the prototype does that the spec settles differently or adds:

- FR-013 refuses a vocabulary listed twice. The prototype did not.
- The prototype seeded its datasets with its own command. The build folds them into `seed_demo`, so the demo has one seed command as before.

### What already exists

| Piece | Where the search stopped |
|---|---|
| Splitting one value across several inputs and merging it back | Django: `MultiValueField` and `MultiWidget` |
| One search box per vocabulary | This repo: `ConceptChoiceField`, `MultiConceptChoiceField` and their widgets, given a `vocabulary` |
| Narrowing a search to one vocabulary | This repo: `ConceptAutocompleteView` gains a `vocabulary` parameter |
| A vocabulary's name in the active language | This repo: `ConceptScheme.display_label()` |
| A vocabulary's definition in the active language | New code: a small helper over `Resource.values()`. The existing label lookup picks by language for labels only |
| Errors shown with one part of a field | New code: a `BoundField` subclass filtering by error code. Django has no per-sub-field error display |
| Warning about a misconfigured form | Django: the system checks framework, as W001 to W005 already use |
| Finding form classes for the check | Python: `__subclasses__()` over `BaseForm`. Django keeps no registry of forms |
| Styled boxes | Not this package's job (spec FR-011) |
