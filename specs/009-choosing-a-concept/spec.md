# FS-009: Choosing a concept in a form

**Serves**: G2 (One-field consumption — attach concepts to any Django model through a single field, so a vocabulary evolves as data rather than a code release of every consumer), G5 (Scale to large vocabularies — tens of thousands of concepts stay responsive to search, browse, and autocomplete)

A vocabulary of tens of thousands of concepts cannot be offered as a dropdown list. Both concept fields therefore render, by default, as a search-as-you-type control: a person filling in a form types a few letters, the matching concepts arrive a page at a time from the package's own search endpoint, and they pick one. The page never carries the vocabulary. A concept is found by any of its preferred, alternative or hidden labels, in any language, and shown under its name in the active language. The search offers only what the field admits, worked out on the server from the field's declaration (FS-006, FS-008), never from what the request asks for. The same control is what the field renders on a consuming model's Django admin pages, including inline rows added on the page, and it offers no way to create, change, delete or view a concept there. A developer wires it into a project once, with three entries that `manage.py check` names when one is missing, and may instead give one concept field a separate search box per vocabulary with `ConceptsByVocabularyField`. On PostgreSQL the search reads trigram indexes.

## User stories

### US-1 — A developer gets the search control on every form and admin page that carries a concept field, declaring nothing — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a model declaring a `ConceptField` or a `MultiConceptField`, **When** an ordinary `ModelForm` is built from it, **Then** the field is a `ConceptChoiceField` with a `ConceptWidget`, or a `MultiConceptChoiceField` with a `MultiConceptWidget`.
2. **Given** that form rendered against a vocabulary of a handful of concepts and again against one of many more, **When** the two outputs are compared, **Then** they are the same length and neither carries a concept's name.
3. **Given** the model registered in the admin with a `ModelAdmin` that says nothing about the field, **When** its add page, or a saved row's change page, is requested, **Then** the field renders as the same control, and the page does not grow with the vocabulary.
4. **Given** a form or an admin page submitted with a concept of the field's vocabulary chosen, **When** it is saved, **Then** the row holds that concept; a concept the field does not admit is refused, and a concept the row holds still cannot be deleted, as FS-006 describes.

### US-2 — A developer wires the control into a project once, and `manage.py check` names a step left out — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a project that includes `controlled_vocabularies.urls`, lists `django_tomselect` in `INSTALLED_APPS` and `django_tomselect.middleware.TomSelectMiddleware` in `MIDDLEWARE`, **When** a form carrying either field is rendered, **Then** the page carries the working control, with nothing configured per field or per form.
2. **Given** a project that has not included the route, **When** `manage.py check` runs, **Then** it reports the warning `controlled_vocabularies.W002`, with a hint naming the `include()` to add.
3. **Given** a project without `django_tomselect` in `INSTALLED_APPS`, or without its middleware in `MIDDLEWARE`, **When** `check` runs, **Then** it reports `controlled_vocabularies.W003` or `controlled_vocabularies.W004`, naming the entry to add.
4. **Given** any of these three checks, **When** it runs, **Then** what it reports is a warning, and it makes no database query.
5. **Given** the route included under a prefix of the project's choosing, **When** the route is reversed for the control, **Then** it resolves under that prefix.
6. **Given** a project that has not included the route and has ignored the warning, **When** a form carrying either field is rendered, **Then** it raises `ImproperlyConfigured` naming the `include()` and the `INSTALLED_APPS` entry, not the underlying `NoReverseMatch`.
7. **Given** a request that has not passed through the middleware, **When** a form carrying either field is rendered, **Then** the page carries no working control and nothing raises, which is why W004 exists.

### US-3 — A person filling in a form chooses a concept by typing a few letters — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept field and a search of a few letters, **When** the control asks the endpoint, **Then** the concepts with a name containing those letters come back, and no others.
2. **Given** the control opened with nothing typed, **When** it asks the endpoint, **Then** it is offered a first page of the concepts the field admits, in order of name, ignoring case.
3. **Given** a search that matches nothing, **When** it runs, **Then** the answer is an empty page, and no error is raised.
4. **Given** a vocabulary holding collections as well as concepts, **When** it is searched, **Then** a collection is never offered.
5. **Given** a several-concept field, **When** the person chooses several concepts and saves, **Then** the row holds every one of them.
6. **Given** a required field left empty, **When** the form is submitted, **Then** the form refuses it with its own required error, because the control's select carries no `required` attribute for the browser to stop the form on with nothing on screen (#275).

### US-4 — A person filling in a form finds a concept by any of its names and sees it under one — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a concept with an alternative label, **When** a fragment of it is searched for, **Then** the concept comes back, shown under its preferred label in the active language.
2. **Given** a concept with a hidden label, **When** a fragment of it is searched for, **Then** the concept comes back, shown under its preferred label.
3. **Given** a concept with preferred labels in several languages, **When** a fragment of any of them is searched for, whatever the active language, **Then** the concept comes back, shown under its label in the active language.
4. **Given** a concept with no label in the active language, **When** a fragment of its name in the vocabulary's default language is searched for, **Then** it comes back, shown under that name rather than blank.
5. **Given** a concept matching on more than one of its labels, **When** it is searched for, **Then** it comes back once.
6. **Given** a search differing from a concept's label only in the case of ASCII letters, **When** it runs, **Then** the concept comes back.

### US-5 — A person filling in a form tells apart two concepts of the same name from different vocabularies

Issue: https://github.com/FAIR-DM/django-controlled-vocabularies/issues/291

**Acceptance scenarios**

1. **Given** a field naming several vocabularies, or none, and two concepts with the same name in different vocabularies, **When** both are offered, **Then** each result shows the name of its vocabulary beside its own name.

### US-6 — A person filling in a form pages through a large vocabulary's matches — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a search matching more concepts than one page holds, **When** it runs, **Then** the answer carries one page of them and says more exist.
2. **Given** the same search, **When** the following page is asked for, **Then** it returns the next concepts in the same order, none repeated and none skipped.
3. **Given** a page past the last, **When** it is asked for, **Then** it returns nothing and says no more exist.
4. **Given** a request asking for a page larger than the endpoint allows, **When** it runs, **Then** the page is cut to the largest size allowed.
5. **Given** a field naming no vocabulary in a database holding several, **When** a search runs, **Then** it is bounded the same way.
6. **Given** a full page of concepts, **When** it is answered, **Then** it costs the same number of queries as a page holding one.

### US-7 — A person editing a record sees the concepts it already holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a row holding a concept, **When** its form or its admin change page is rendered, **Then** the control shows that concept under its name in the active language, with nothing typed.
2. **Given** a row holding several concepts, **When** its form is rendered, **Then** every one is shown.
3. **Given** either form, **When** it is submitted untouched, **Then** the row's concepts are unchanged.
4. **Given** a row holding three concepts, **When** one is removed and the form saved, **Then** exactly that one is removed.
5. **Given** a row holding a concept of a vocabulary its field no longer names, **When** the form is rendered, **Then** the concept is still shown, and the field's own validation decides what happens when the form is submitted.

### US-8 — A developer relies on the search to offer only what the field admits — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

The field's restriction is FS-006's and FS-008's. This story is the search honouring it.

**Acceptance scenarios**

1. **Given** a field naming one vocabulary and three vocabularies in the database, **When** a string matching concepts in all three is searched for, **Then** only the named vocabulary's concepts come back.
2. **Given** a field naming several vocabularies, **When** a search runs, **Then** it returns concepts of exactly those; given a field naming none, every concept is eligible.
3. **Given** a field restricted to a collection, **When** the control's choices are read, **Then** they are only the collection's members, in the sequence FS-008 US-6 sets for an ordered one.
4. **Given** a field and a request that also names a vocabulary the field does not name, **When** it is answered, **Then** it returns nothing; naming one of the field's own vocabularies narrows the field's restriction to it.
5. **Given** a request naming a vocabulary and no field, **When** it is answered, **Then** it returns that vocabulary's concepts and never a collection.
6. **Given** a request naming neither, or a field reference that does not resolve, names a model that does not exist, or names a field that is not a concept field, **When** it is answered, **Then** the response is byte for byte the same as a search that matched nothing.
7. **Given** a request carrying a filter or an ordering of its own, **When** it is answered, **Then** the filter empties the page and the ordering is ignored.
8. **Given** any result, **When** it is read, **Then** it carries exactly the concept's URI, its name in the active language and its vocabulary's name.
9. **Given** an anonymous request, **When** it reaches the endpoint, **Then** it is answered.
10. **Given** a rendered field, **When** its markup is read, **Then** it carries the reference `field=<app_label>.<model>.<field_name>` the control sends, which names a declaration and carries no restriction.

### US-9 — A person entering a record in the admin chooses a concept and can never create, change, delete or view one there — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** `Record` registered in the same admin site and a superuser signed in, **When** a consuming model's add page is rendered, **Then** neither field offers a way to add a concept.
2. **Given** the same, **When** a change page holding a concept is rendered, **Then** neither field offers a way to change, delete or view it, and the control still renders.
3. **Given** `Record` not registered, **When** either page is rendered, **Then** the result is the same.
4. **Given** the field listed in `readonly_fields`, or a person who may view the page but not change it, **When** the page is rendered, **Then** no control renders; a single concept is Django's own link to its change page while `Record` is registered, and several concepts are plain text.

### US-10 — A person adding inline rows in the admin gets a working control in each, including rows added on the page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a parent model with an inline of a consuming model and two saved rows, **When** the parent's change page is rendered, **Then** both rows carry the control, each showing its own concept.
2. **Given** an inline row whose field names a different vocabulary from the parent form's field, **When** the page is rendered, **Then** each carries its own field reference, so each searches what its own declaration admits.
3. **Given** the inline's empty template row, **When** the page is rendered, **Then** it carries a select whose configuration is registered under the template row's id, which the id of a row added on the page maps back to.
4. **Given** a row added with "Add another", **When** it appears, **Then** it carries one working control and no inert copy of the template row's.
5. **Given** an inline with no saved rows, **When** the first row is added on the page, **Then** it behaves as in scenario 4.
6. **Given** a new row with a concept chosen in it, **When** the parent is saved, **Then** the row is created holding that concept.

### US-11 — A developer's own choice for the field in a `ModelAdmin` wins, and nothing is reported — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a `ModelAdmin` naming the field in `autocomplete_fields`, **When** the page is rendered, **Then** Django's own autocomplete renders, not this package's control, and no related-object link appears.
2. **Given** a `ModelAdmin` naming the field in `raw_id_fields`, **When** the page is rendered, **Then** Django's raw identifier input renders.
3. **Given** a `ModelAdmin` whose form declares its own widget for the field, **When** the page is rendered, **Then** that widget renders, with no related-object link.
4. **Given** any of the three, **When** the form is submitted with a concept the field admits, **Then** the row saves; with one it does not admit, it is refused.
5. **Given** any of the three, **When** the admin site's checks run, **Then** they report nothing.

### US-12 — A developer's project without the Django admin is unaffected, and a custom admin site gets the control — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a project without `django.contrib.admin` installed, **When** `check` runs, **Then** it reports exactly what the same project reports with the admin installed.
2. **Given** the same project, **When** a form carrying either field is rendered, **Then** `django.contrib.admin` has not been imported.
3. **Given** any project, **When** the package is loaded, **Then** it registers nothing with the admin.
4. **Given** a consuming model registered on a custom `AdminSite`, **When** its add page is rendered and submitted, **Then** the control renders with no related-object link, a concept the field admits saves and one it does not admit is refused.
5. **Given** the same model registered on the default site and a custom one, **When** each renders it, **Then** both render the control.

### US-13 — A developer gives one concept field a search box per vocabulary — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a `ConceptsByVocabularyField` listing three vocabularies, by URI or by anything with a `uri`, **When** the form is drawn, **Then** it draws one optional box per vocabulary in the listed order, each labelled with its vocabulary's name and described by its `skos:definition`.
2. **Given** a vocabulary with no definition, **When** its box is drawn, **Then** it shows the vocabulary's `dcterms:description`, or nothing when it has neither.
3. **Given** definitions in several languages, **When** the form is drawn, **Then** the box shows the one in the active language, else the default language, else one with no language.
4. **Given** a box, **When** a person searches in it, **Then** it offers concepts of its own vocabulary only, and on a model form only those the model field admits.
5. **Given** a model form over a row holding concepts of the listed vocabularies, **When** the form is drawn, **Then** each concept sits in its own vocabulary's box.
6. **Given** choices in several boxes, **When** the form is saved, **Then** the model field holds every choice, each once, and a box emptied removes what it held.
7. **Given** a row holding a concept of a vocabulary the form does not list, **When** the form is saved, **Then** that concept is still held.
8. **Given** a vocabulary not loaded yet, **When** the field is built and the form drawn, **Then** building reads no database, and its box is labelled with the vocabulary's URI and offers nothing.
9. **Given** a vocabulary listed twice, **When** the field is built, **Then** it is refused with `ImproperlyConfigured`.
10. **Given** a model form whose field lists a vocabulary the model field does not admit, **When** `check` runs, **Then** it reports the warning `controlled_vocabularies.W006` once for each form, field and vocabulary, naming all three; it stays silent for a model field naming no vocabulary, a plain form, or a vocabulary the model field admits.
11. **Given** a form imported only through the project's URL configuration, **When** `check` runs, **Then** W006 sees it, and a URL configuration that fails to import does not stop the check.
12. **Given** a plain form, **When** it is cleaned, **Then** the field returns the chosen concepts.
13. **Given** a form drawn and submitted with no change, **When** it is asked whether the field changed, **Then** it says no; given a concept added, it says yes.
14. **Given** a disabled field, **When** the form is drawn and saved, **Then** it draws the row's concepts and keeps them.

### US-14 — A developer sets up one box by declaring its field — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a `ConceptChoiceField` declared for a vocabulary, **When** its box is drawn, **Then** it takes one concept, the first of the row's concepts from that vocabulary by URI, the same one each time.
2. **Given** a row holding two concepts of a vocabulary whose box takes one, **When** the form is saved with that box untouched, or with another concept chosen in it, **Then** the concept the box did not show is still held.
3. **Given** a declared field with a label, or with help text, **When** its box is drawn, **Then** the box shows that label instead of the vocabulary's name, or that text instead of its definition.
4. **Given** a declared field left with Django's default help text, **When** its box is drawn, **Then** the box shows the vocabulary's definition; with `help_text=False` or `None`, it shows none.
5. **Given** a required declared field, **When** the form is submitted with that box empty and another filled, **Then** the form is refused with "Choose a concept in <box label>.", and the whole field is required unless the developer says otherwise.
6. **Given** a required declared field with its own message for an incomplete value, **When** that box is left empty, **Then** that message is shown.
7. **Given** a declared field whose widget is a `ConceptWidget`, a `MultiConceptWidget` or a subclass of one, **When** its box is drawn, **Then** it uses that widget, narrowed to its vocabulary; any other widget is left as declared.
8. **Given** a declared field for a vocabulary the field does not list, **When** the field is built, **Then** it is refused with `ValueError`; given a declared field that is not a concept field, with `TypeError`.

### US-15 — A person filling in a form sees each box's errors under that box — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** an empty required box and a filled one, **When** the form is submitted, **Then** the error is drawn with the empty box, which is marked `data-invalid`, and not in the field's own error list.
2. **Given** the same submission, **When** the form's errors are read in code, **Then** the error is among them and the form is invalid.
3. **Given** a box with an error and help text, **When** it is drawn, **Then** its select carries `aria-invalid="true"` and an `aria-describedby` naming its error list and its help text, and the field ships the script that copies both onto the control the person types in.
4. **Given** a required box, **When** the form is drawn, **Then** no box carries a `required` attribute.
5. **Given** a required field with every box empty, **When** the form is submitted, **Then** the field reports that it is required, at the field.
6. **Given** a form refused for one box, **When** it is drawn again, **Then** every other box still holds what the person chose.
7. **Given** a concept the box's own field refuses, **When** the form is submitted, **Then** that error is drawn with the box too, while an error about the whole field stays with the field.

### US-16 — A developer running PostgreSQL gets concept search read from an index — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a PostgreSQL database, **When** the package's migrations run, **Then** they enable `pg_trgm` and add the GIN trigram indexes `record_pref_label_trgm` and `record_search_text_trgm`, over `UPPER(pref_label)` and `UPPER(search_text)`, the expressions `icontains` compares.
2. **Given** the same database, **When** that migration is reversed, **Then** both indexes are dropped and the extension stays.
3. **Given** any other database, **When** the migrations run, **Then** neither is added, and search works unchanged.

## Behaviour

### The control

- `ConceptFieldMixin.formfield()` (FS-006) returns `ConceptChoiceField` or `MultiConceptChoiceField` (`controlled_vocabularies/forms.py`), subclasses of django-tomselect's model choice fields rendering `ConceptWidget` and `MultiConceptWidget`. Each hands its widget the model field it was built from (`model_field`). `tomselect_config()` points the control at the route name `AUTOCOMPLETE_URL_NAME` (`controlled_vocabularies:concept-autocomplete`), submits the concept's `uri` and shows its `display_label`, with django-tomselect's framework-free styling so a project's own settings cannot impose a CSS framework.
- The widgets combine four mixins: `ConceptWidgetValidationMixin`, `ConceptWidgetReferenceMixin`, `ConceptWidgetRouteMixin` and `ConceptWidgetDisplayMixin`, each a class a project may subclass. The page carries only the concepts a row already holds, so its size does not depend on the vocabulary's.
- `ConceptWidgetDisplayMixin` resolves the concepts a row holds against every record, so one its field no longer admits is still shown and not lost on the next save; the lookup is widened for that one call only, so validation keeps the restriction. It labels each with `display_label()` (FS-001), escaped.
- Neither widget draws `required` on its select (`use_required_attribute()` returns `False`): the search box hides the select, and the browser would refuse the form pointing at nothing visible. The form's own `required` error reports an empty required field (#275).
- The control needs a browser running JavaScript. Without it the select offers only the concepts a row already holds; the form's validation is unchanged, so nothing the field refuses can be saved.
- A result shows only the concept's name. The endpoint returns its vocabulary's name too, but the control does not display it (US-5).

### Wiring and its checks

- A project wires three entries once: `path("<prefix>/", include("controlled_vocabularies.urls"))` (the route `concept-autocomplete`, namespace `controlled_vocabularies`), `django_tomselect` in `INSTALLED_APPS`, because Django finds another package's templates and static files only in an installed app, and `TOMSELECT_MIDDLEWARE` (`django_tomselect.middleware.TomSelectMiddleware`) in `MIDDLEWARE`, because the widget builds the control only when the middleware has stored the request. The admin needs nothing more.
- `check_concept_autocomplete_route_included()`, `check_django_tomselect_installed()` and `check_tomselect_middleware_installed()` (`controlled_vocabularies/checks.py`), registered in `ControlledVocabulariesConfig.ready()`, return a `Warning` with id `CHECK_ID_MISSING_ROUTE` (W002), `CHECK_ID_MISSING_INSTALLED_APP` (W003) or `CHECK_ID_MISSING_MIDDLEWARE` (W004), each with a hint naming the entry. They read settings and the URL configuration only, never the database. They are warnings because a project still being set up is not broken.
- `ConceptWidgetRouteMixin.get_autocomplete_context()` turns the `NoReverseMatch` of a missing route at render time into `ImproperlyConfigured` with `MISSING_ROUTE_MESSAGE`.

### The search endpoint

- `ConceptAutocompleteView` (`controlled_vocabularies/views.py`) is django-tomselect's `AutocompleteModelView` over `Record`. `search()` matches the typed text with `icontains` against `search_text`, every preferred, alternative and hidden label of the concept in every language (FS-001), or `pref_label`, its name in the vocabulary's default language. One filter over one table, so a concept comes back once. Notes, definitions and notation are not searched.
- Case is ignored as far as the database folds it: for every letter on PostgreSQL, and for ASCII letters only on SQLite. Accents are not folded, so whether `e` finds `é` is the database's collation (ADR 0014).
- Results are ordered `(Lower("pref_label"), "pk")`, a total order, so paging is stable, except for FS-008 US-6's ordered collection with nothing typed. `page_size` is 20, and django-tomselect cuts a larger request to its maximum of 200. `paginate_queryset()` returns an empty last page for a page past the end instead of the library's page 1. `hook_queryset()` selects the vocabulary with each record, so a page costs a fixed number of queries.
- `prepare_results()` returns for each result exactly `uri`, `display_label` (the name in the active language, else `pref_label`) and `vocabulary` (the vocabulary's `display_label()`).
- `allow_anonymous = True` and no permission rule: concept names and URIs are what the package publishes anyway. A project that must withhold them restricts or leaves out the `include()` (ADR 0008).

### The search honours the field's restriction

- `ConceptAutocompleteView.declared_field()` resolves the request's `field=<app_label>.<model>.<field_name>` to a concept field, or to `None` when the reference is missing, malformed, names no model or field, or names a field that is not a concept field. `restrict_to_declaration()` applies that field's `get_limit_choices_to()`, so the vocabulary restriction (FS-006) and a collection or branch (FS-008) hold in the search as in validation. It also filters by the vocabularies' ids, so PostgreSQL can read a page off the record index in its sort order. A reference that does not resolve returns `queryset.none()`, the same answer as a search that matched nothing (ADR 0010). The reference is not signed: altering it can only name another declaration, whose own restriction then applies.
- `restrict_to_vocabulary()` reads a `vocabulary=` URI (ADR 0029). With a field, it narrows the field's restriction; with no field, it returns that vocabulary's concepts; with a field reference that does not resolve, nothing.
- `allowed_filter_fields` and `allowed_ordering_fields` are empty lists, so a filter supplied by the request empties the page and an ordering supplied by the request is ignored. `value_fields` is `["uri", "display_label"]`, with `display_label` also in `virtual_fields`: django-tomselect's widget checks its label field against `value_fields`, and `virtual_fields` keeps it out of the `values()` query.
- A submitted form never asks the endpoint. `ConceptWidgetValidationMixin.get_queryset()` builds the choices from the model field's `get_limit_choices_to()`, narrowed to the widget's `vocabulary` when one is set, and reads nothing from the request. A widget with neither offers nothing. `ConceptWidgetReferenceMixin.get_autocomplete_params()` writes the `field=` reference, and `vocabulary=` when set, into the control's configuration.

### In the admin

- Django's admin wraps every relation's widget in `RelatedFieldWidgetWrapper`, which draws the add, change, delete and view links. `DeclinesAdminRelatedWrapperMixin`, the first base of both form fields, owns the `widget` attribute and unwraps the wrapper when it is assigned, for the default control and for whatever widget a project declares instead (ADR 0011). `raw_id_fields` is never wrapped by Django.
- `related_field_widget_wrapper_class()` (`controlled_vocabularies/admin.py`) imports the wrapper class only when `django.contrib.admin` is installed, and returns `None` otherwise. The module registers nothing (ADR 0013). Nothing depends on which `AdminSite` a model is registered on.
- A read-only field is left out of the form, so no form field is built and nothing is declined. Django shows a single concept as a link to its admin change page while `Record` is registered, and several as plain text.
- A project's `autocomplete_fields`, `raw_id_fields`, `readonly_fields` or declared widget renders as declared, and no check reports it (ADR 0012).
- Both widgets ship `controlled_vocabularies/js/concept-inline.js` in their `Media`. On Django's `formset:added` event it finds each `select[data-tomselect]` in the added row, looks up the configuration registered under the template row's id (the row's last `-<digits>-` replaced by `-__prefix__-`), removes the inert copy of the control the clone carried and initialises the select, because django-tomselect does not listen for that event.
- Under a several-concept field the admin adds the sentence *Hold down "Control", or "Command" on a Mac, to select more than one.* to the help text. It is Django's, and the package leaves it.

### A box per vocabulary

- `ConceptsByVocabularyField` is a `MultiValueField` with `require_all_fields=False`, declared on a form by hand under the name of the model field it fills; no model field builds it. It takes `vocabularies` and an optional `fields` mapping keyed by vocabulary. `box_field()` deep-copies each declared field, refuses one that is not a concept field, and gives an undeclared vocabulary an optional `MultiConceptChoiceField`. A box's widget is narrowed to its vocabulary when it is a `ConceptWidgetValidationMixin`. `required` defaults to whether any box is. Building reads no database.
- `ConceptsByVocabularyWidget`, a `MultiWidget`, draws the template `controlled_vocabularies/widgets/concepts_by_vocabulary.html`: a `<div data-concepts-by-vocabulary>` holding, per box, a `<div data-vocabulary>` with its `<label>`, the box's widget, its errors in `<ul id="<box id>_error">` and its help text in `<div id="<box id>_helptext">`. The markup has no styling; a project styles it or overrides the template. `box_label()` gives the declared label, else the vocabulary's `display_label()`, else its URI; `box_help_text()` gives the declared help text, else `ConceptScheme.definition()` (`skos:definition`, else `dcterms:description`, chosen by `entries_in_reading_language()` in `controlled_vocabularies/_language.py`), and nothing for `False` or `None`. Drawing reads the listed vocabularies in one query.
- `ConceptsByVocabularyWidget.sort()` puts the row's concepts in their boxes, by URI order, so a box that takes one shows the same first concept each time. `ConceptsByVocabularyField._clean_bound_field()` works out `kept`, the concepts no box shows (those of unlisted vocabularies and every one after the first in a box that takes one), and `compress()` returns every box's choices with `kept`, each record once. `get_bound_field()` hands the model field of the same name, when it is a concept field, to every box's widget; on a plain form there is none, and the field returns the chosen concepts. `has_changed()` compares box by box.
- `clean()` raises an empty required box's error, from `box_error()`, and any error from a box's own field with the code `box`, and keeps them on the box's widget to draw. `ConceptsByVocabularyBoundField.errors` leaves code `box` out, while `form.errors` keeps it. A box with errors carries `aria-invalid` and `aria-describedby`, and `concept-box-aria.js`, in the widget's `Media`, copies both onto the search control a person types in, since Tom Select copies only `aria-label`. No box draws `required`.
- `check_concepts_by_vocabulary_fields()` (`checks.py`) first loads the URL configuration, ignoring any error, then walks every imported form class (`form_classes()`) and returns a `Warning` with id `CHECK_ID_BOX_OUTSIDE_MODEL_FIELD` (W006) for each model form, field and vocabulary the model field does not admit. A form nothing has imported by then is not seen.

### Concept search on PostgreSQL

- Migration `0002_indexed_concept_search` runs `add_trigram_indexes()` on PostgreSQL only: `CREATE EXTENSION IF NOT EXISTS pg_trgm`, then a GIN `gin_trgm_ops` index on `UPPER(column)` for each entry of `TRIGRAM_INDEXES`. They are written as SQL in the migration, not in `Record.Meta.indexes`, so they are never built on another database and `django.contrib.postgres` is not needed. `remove_trigram_indexes()` drops the indexes and keeps the extension, which another application may use. A search of one or two characters is too short for a trigram index. The same migration redefines `record_scheme_type_label` over `Lower("pref_label")`, the endpoint's order (FS-001).
- Enabling `pg_trgm` needs a database user allowed to create the extension; otherwise an administrator runs `CREATE EXTENSION pg_trgm;` once before migrating.

### Translation and indexing

- `MISSING_ROUTE_MESSAGE`, the messages and hints of W002, W003, W004 and W006, the box error "Choose a concept in %(box)s." and the duplicate-vocabulary `ImproperlyConfigured` are lazily translated with named placeholders. The `ValueError` and `TypeError` raised while a box field is built are developer diagnostics and stay untranslated. The box template draws no text of its own, and the two scripts put none in front of a person.
- The endpoint's ordering and first page read `record_scheme_type_label` (FS-001); the search reads the trigram indexes on PostgreSQL. No other index is added.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md). The several-vocabularies field's planning notes: [planning-notes.md](planning-notes.md).

- **The control is a dependency, the vocabulary logic is not**: django-tomselect, chosen for having nothing transitive, a view closed by default, a capped page and no jQuery (ADR 0009).
- **The package carries the endpoint**, and a project includes it once at a prefix of its choosing.
- **Three wiring entries, each reported by a warning when missing**, because each fails quietly otherwise.
- **A typed string matches every label in every language**, and a result is shown under one name. Case is ignored as the database folds it; accents are not promised (ADR 0014).
- **Results are in a stable order, not ranked**, so paging neither repeats nor skips.
- **The search derives its restriction from the field's declaration, on every path** (ADR 0010); a request may ask for less with `vocabulary=`, never more (ADR 0029). The field reference is not signed.
- **The endpoint carries no permission rule**; including the route is the lever (ADR 0008).
- **A concept is chosen in the admin, never created there**, refused by the form field itself (ADR 0011).
- **A project's explicit declaration wins, and nothing is reported** (ADR 0012).
- **The Django admin stays optional** (ADR 0013).
- **A box per vocabulary is a form field declared by hand**, set up through Django's `MultiValueField` shape, with each box's errors drawn under it.
- **Trigram indexes live in a migration that runs on PostgreSQL only.**

## Out of scope

- The fields themselves, their vocabulary restriction, deletion and W001: FS-006. Collections, branches, W005 and an ordered collection's sequence in the search: FS-008.
- How a concept's labels are stored, `search_text`, `display_label()` and `record_scheme_type_label`: FS-001.
- The vocabulary search on the browsing list, and a vocabulary's own page and its search: FS-010, FS-011.
- An admin for the package's own vocabularies and records, the admin's changelist, ranking results by relevance, matching notation, styled boxes, filling a single-concept model field from boxes, and a box per collection or branch: not part of the package.
- Test models, admin registrations and factories (`tests/testapp/`, `tests/factories.py`), and the demo's dataset pages and its styled copy of the box template: FS-014.

## Code

- `controlled_vocabularies/forms.py` (`ConceptChoiceField`, `MultiConceptChoiceField`, `ConceptWidget`, `MultiConceptWidget`, `ConceptWidgetValidationMixin`, `ConceptWidgetReferenceMixin`, `ConceptWidgetRouteMixin`, `ConceptWidgetDisplayMixin`, `DeclinesAdminRelatedWrapperMixin`, `ConceptsByVocabularyField`, `ConceptsByVocabularyWidget`, `ConceptsByVocabularyBoundField`, `SortedValue`, `tomselect_config`, `MISSING_ROUTE_MESSAGE`)
- `controlled_vocabularies/views.py` (`ConceptAutocompleteView`: `search`, `hook_queryset`, `declared_field`, `restrict_to_declaration`, `restrict_to_vocabulary`, `paginate_queryset`, `prepare_results`), `controlled_vocabularies/urls.py` (URL name `concept-autocomplete`)
- `controlled_vocabularies/checks.py` (`check_concept_autocomplete_route_included`, `check_django_tomselect_installed`, `check_tomselect_middleware_installed`, `check_concepts_by_vocabulary_fields`, `form_classes`, `CHECK_ID_MISSING_ROUTE`, `CHECK_ID_MISSING_INSTALLED_APP`, `CHECK_ID_MISSING_MIDDLEWARE`, `CHECK_ID_BOX_OUTSIDE_MODEL_FIELD`, `AUTOCOMPLETE_URL_NAME`, `TOMSELECT_MIDDLEWARE`), `controlled_vocabularies/apps.py` (`ControlledVocabulariesConfig.ready`)
- `controlled_vocabularies/admin.py` (`related_field_widget_wrapper_class`), `controlled_vocabularies/_language.py` (`entries_in_reading_language`)
- `controlled_vocabularies/templates/controlled_vocabularies/widgets/concepts_by_vocabulary.html`, `controlled_vocabularies/static/controlled_vocabularies/js/concept-inline.js`, `concept-box-aria.js`
- `controlled_vocabularies/migrations/0002_indexed_concept_search.py` (`add_trigram_indexes`, `remove_trigram_indexes`, `TRIGRAM_INDEXES`)
- `pyproject.toml` (the `django-tomselect` dependency)
- Docs: `docs/how-to/choose-a-concept.md`, `docs/how-to/choose-concepts-from-several-vocabularies.md`, `docs/how-to/prepare-postgresql-for-concept-search.md`, `README.md` (Installation), `CONTEXT.md` (**Concept search control**), and `docs/adr/0008-the-concept-search-endpoint-carries-no-permission-rule.md`, `0009-the-search-control-is-a-dependency-the-vocabulary-logic-is-not.md`, `0010-a-restriction-is-derived-on-every-path-not-carried-on-one.md`, `0011-a-concept-is-chosen-in-the-admin-never-created-there.md`, `0012-an-explicit-declaration-wins-and-nothing-is-reported.md`, `0013-the-django-admin-stays-an-optional-dependency.md`, `0014-database-collation-differences-are-disclosed-not-repaired.md`, `0029-a-search-may-name-a-vocabulary-when-no-field-is-named.md`
