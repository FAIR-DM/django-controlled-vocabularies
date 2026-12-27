"""System checks for the wiring and declarations of the concept fields."""

import contextlib

from django.apps import apps
from django.conf import settings
from django.core import checks
from django.core.exceptions import ImproperlyConfigured
from django.db import DatabaseError
from django.urls import NoReverseMatch, reverse
from django.utils.translation import gettext_lazy as _

from .fields import ConceptField, ConceptFieldMixin, MultiConceptField
from .models import ConceptScheme, Record

CHECK_ID = "controlled_vocabularies.W001"
CHECK_ID_MISSING_ROUTE = "controlled_vocabularies.W002"
CHECK_ID_MISSING_INSTALLED_APP = "controlled_vocabularies.W003"
CHECK_ID_MISSING_MIDDLEWARE = "controlled_vocabularies.W004"
# Its own id rather than W001: projects silence checks by id, and silencing "vocabulary not
# loaded" says nothing about a mistyped collection or branch URI (FS-008 US-5).
CHECK_ID_MISSING_RESTRICTION_TARGET = "controlled_vocabularies.W005"
CHECK_ID_BOX_OUTSIDE_MODEL_FIELD = "controlled_vocabularies.W006"

#: The middleware the control's widget needs on the page (``forms.py``). Named
#: once here for the same reason as :data:`AUTOCOMPLETE_URL_NAME`.
TOMSELECT_MIDDLEWARE = "django_tomselect.middleware.TomSelectMiddleware"

#: The name the control's widget reverses at render time (``forms.py``'s
#: ``tomselect_config()``). Named once here so the check and the widget cannot drift
#: apart about which route is being asked for.
AUTOCOMPLETE_URL_NAME = "controlled_vocabularies:concept-autocomplete"


def concept_fields():
    """Return every concept field declared on an installed model."""
    return [
        field
        for model in apps.get_models()
        for field in model._meta.get_fields()
        if isinstance(field, (ConceptField, MultiConceptField))
    ]


def check_concept_field_vocabularies(app_configs, **kwargs):
    """Warn about every vocabulary a concept field names that is not in the database."""
    fields = concept_fields()
    uris = {uri for field in fields for uri in field.vocabulary_uris()}
    if not uris:
        return []

    # Checks run before migrate, and before a project has configured its database at all.
    # Neither a missing table nor a missing database is evidence that a vocabulary is absent.
    try:
        existing = set(
            ConceptScheme.objects.filter(uri__in=uris).values_list("uri", flat=True)
        )
    except (DatabaseError, ImproperlyConfigured):
        return []

    return [
        checks.Warning(
            _(
                "%(model)s.%(field)s names vocabulary '%(vocabulary)s', which has not been loaded yet."
            )
            % {
                "model": field.model._meta.label,
                "field": field.name,
                "vocabulary": uri,
            },
            hint=_(
                "Run manage.py sync_vocabularies, or silence this check with SILENCED_SYSTEM_CHECKS."
            ),
            obj=field,
            id=CHECK_ID,
        )
        for field in fields
        for uri in field.vocabulary_uris()
        if uri not in existing
    ]


def check_concept_field_restriction_targets(app_configs, **kwargs):
    """Warn about every collection or branch restriction naming a target that is missing."""
    restricted = [
        field
        for field in concept_fields()
        if field.collection is not None or field.branch is not None
    ]
    if not restricted:
        return []

    # The triple is the key: a target held in some other vocabulary is not this one's, and
    # a collection is not a branch root. One query serves both restrictions.
    # Same guard as check_concept_field_vocabularies.
    try:
        existing = set(
            Record.objects.filter(
                scheme__uri__in={field.vocabulary[0].uri for field in restricted},
                uri__in={field.collection or field.branch for field in restricted},
                type__in=[*Record.COLLECTION_TYPES, Record.Type.CONCEPT],
            ).values_list("scheme__uri", "uri", "type")
        )
    except (DatabaseError, ImproperlyConfigured):
        return []

    warnings = []
    for field in restricted:
        vocabulary = field.vocabulary[0].uri
        if field.collection is not None:
            if not any(
                (vocabulary, field.collection, type_) in existing
                for type_ in Record.COLLECTION_TYPES
            ):
                warnings.append(
                    checks.Warning(
                        _(
                            "%(model)s.%(field)s names collection '%(target)s', which does not exist in the '%(vocabulary)s' vocabulary."
                        )
                        % {
                            "model": field.model._meta.label,
                            "field": field.name,
                            "target": field.collection,
                            "vocabulary": vocabulary,
                        },
                        hint=_(
                            "Correct the URI, or load a version of the vocabulary that holds this collection."
                        ),
                        obj=field,
                        id=CHECK_ID_MISSING_RESTRICTION_TARGET,
                    )
                )
        elif (vocabulary, field.branch, Record.Type.CONCEPT) not in existing:
            warnings.append(
                checks.Warning(
                    _(
                        "%(model)s.%(field)s names branch root '%(root)s', which is not a concept of the '%(vocabulary)s' vocabulary."
                    )
                    % {
                        "model": field.model._meta.label,
                        "field": field.name,
                        "root": field.branch,
                        "vocabulary": vocabulary,
                    },
                    hint=_(
                        "Correct the URI, or load a version of the vocabulary that holds this concept."
                    ),
                    obj=field,
                    id=CHECK_ID_MISSING_RESTRICTION_TARGET,
                )
            )
    return warnings


def check_concept_autocomplete_route_included(app_configs, **kwargs):
    """Warn when the project has not included this package's URL configuration."""
    try:
        reverse(AUTOCOMPLETE_URL_NAME)
    except NoReverseMatch:
        return [
            checks.Warning(
                _(
                    "controlled_vocabularies's URL configuration is not included in the project's URLconf."
                ),
                hint=_(
                    'Add path("<prefix>/", include("controlled_vocabularies.urls")) to the project\'s root URLconf.'
                ),
                id=CHECK_ID_MISSING_ROUTE,
            )
        ]
    return []


def check_django_tomselect_installed(app_configs, **kwargs):
    """Warn when ``django_tomselect`` is not in ``INSTALLED_APPS``."""
    # Django finds another package's templates and static files only inside an installed app.
    if apps.is_installed("django_tomselect"):
        return []
    return [
        checks.Warning(
            _("django_tomselect is not in the project's INSTALLED_APPS."),
            hint=_('Add "django_tomselect" to INSTALLED_APPS.'),
            id=CHECK_ID_MISSING_INSTALLED_APP,
        )
    ]


def check_tomselect_middleware_installed(app_configs, **kwargs):
    """Warn when ``TomSelectMiddleware`` is not in ``MIDDLEWARE``."""
    # Nothing raises without it: the widget renders an empty <select> with no search control, so
    # this check is the only report (FS-009 US-2).
    if TOMSELECT_MIDDLEWARE in settings.MIDDLEWARE:
        return []
    return [
        checks.Warning(
            _(
                "django_tomselect's TomSelectMiddleware is not in the project's MIDDLEWARE."
            ),
            hint=_(
                'Add "django_tomselect.middleware.TomSelectMiddleware" to MIDDLEWARE. Without it '
                "the concept field renders as an empty select carrying no search control."
            ),
            id=CHECK_ID_MISSING_MIDDLEWARE,
        )
    ]


def form_classes(base=None):
    """Yield every form class imported so far, depth first.

    Args:
        base: The class whose subclasses to walk. Defaults to Django's ``BaseForm``.

    Yields:
        Each subclass of ``base``, then its own subclasses.
    """
    from django import forms

    base = base or forms.BaseForm
    for subclass in base.__subclasses__():
        yield subclass
        yield from form_classes(subclass)


def check_concepts_by_vocabulary_fields(app_configs, **kwargs):
    """Warn about every box for a vocabulary its model field refuses.

    Reads the model forms imported by the time the checks run, which is as many as the
    URL configuration imports through its views. A form nothing has imported by then is
    not seen. A warning names the form, the field and the vocabulary, once for each.
    """
    from django.core.exceptions import FieldDoesNotExist
    from django.urls import get_resolver

    from .forms import ConceptsByVocabularyField

    # Importing the URL configuration imports the views, and with them most projects'
    # forms. A URL configuration that fails to import is for Django's own url checks to
    # report, and this check must still run over the forms already imported.
    with contextlib.suppress(Exception):
        get_resolver().url_patterns  # noqa: B018

    warnings = []
    seen = set()
    for form_class in form_classes():
        model = getattr(getattr(form_class, "_meta", None), "model", None)
        if model is None:
            continue
        for name, field in getattr(form_class, "base_fields", {}).items():
            if not isinstance(field, ConceptsByVocabularyField):
                continue
            try:
                model_field = model._meta.get_field(name)
            except FieldDoesNotExist:
                continue
            if (
                not isinstance(model_field, ConceptFieldMixin)
                or not model_field.vocabulary
            ):
                continue
            accepted = set(model_field.vocabulary_uris())
            for uri in field.vocabulary_uris:
                key = (form_class, name, uri)
                if uri in accepted or key in seen:
                    continue
                seen.add(key)
                warnings.append(
                    checks.Warning(
                        _(
                            "%(form)s.%(field)s draws a box for the '%(vocabulary)s' "
                            "vocabulary, which %(model)s.%(model_field)s does not "
                            "accept, so the box offers nothing and no concept from it "
                            "can be saved."
                        )
                        % {
                            "form": ".".join(
                                (form_class.__module__, form_class.__qualname__)
                            ),
                            "field": name,
                            "vocabulary": uri,
                            "model": model._meta.label,
                            "model_field": model_field.name,
                        },
                        hint=_(
                            "Add the vocabulary to the model field's vocabulary "
                            "argument, or remove it from the form field."
                        ),
                        obj=form_class,
                        id=CHECK_ID_BOX_OUTSIDE_MODEL_FIELD,
                    )
                )
    return warnings
