"""Form fields and widgets that render a concept field as a search-as-you-type control."""

import copy
from urllib.parse import urlencode

from django import forms
from django.core.exceptions import FieldDoesNotExist, ImproperlyConfigured
from django.urls import NoReverseMatch
from django.utils.html import escape
from django.utils.translation import gettext_lazy as _
from django_tomselect.app_settings import AllowedCSSFrameworks, TomSelectConfig
from django_tomselect.forms import (
    TomSelectModelChoiceField,
    TomSelectModelMultipleChoiceField,
)
from django_tomselect.widgets import TomSelectModelMultipleWidget, TomSelectModelWidget

from .admin import related_field_widget_wrapper_class
from .checks import AUTOCOMPLETE_URL_NAME
from .models import Record

__all__ = [
    "ConceptChoiceField",
    "ConceptWidget",
    "ConceptWidgetDisplayMixin",
    "ConceptWidgetReferenceMixin",
    "ConceptWidgetRouteMixin",
    "ConceptWidgetValidationMixin",
    "ConceptsByVocabularyField",
    "ConceptsByVocabularyWidget",
    "DeclinesAdminRelatedWrapperMixin",
    "MultiConceptChoiceField",
    "MultiConceptWidget",
]

MISSING_ROUTE_MESSAGE = _(
    "controlled_vocabularies's URL configuration is not included in the project's "
    'URLconf. Add path("<prefix>/", include("controlled_vocabularies.urls")) to the '
    'project\'s root URLconf, and add "django_tomselect" to INSTALLED_APPS.'
)


def tomselect_config() -> TomSelectConfig:
    """Return the TomSelect configuration both concept widgets render with.

    Returns:
        A config with the framework-free CSS default, so a project's own TomSelect
        settings cannot impose a CSS framework on these widgets.
    """
    # css_framework takes the enum's value: TomSelectConfig.validate() rejects the member itself.
    return TomSelectConfig(
        url=AUTOCOMPLETE_URL_NAME,
        value_field="uri",
        label_field="display_label",
        css_framework=AllowedCSSFrameworks.DEFAULT.value,  # type: ignore[arg-type]
    )


class ConceptWidgetValidationMixin:
    """Limit a widget's queryset to the restriction of its model field."""

    model_field = None

    def get_queryset(self):
        """Return the concepts the model field's restriction admits, or none without a model field."""
        # Built from the model field directly: the library's own version reads an ambient request,
        # whose GET carries no `field=` reference on a form POST, so every submission would fail.
        if self.model_field is None:
            return Record.objects.none()
        return Record.objects.complex_filter(self.model_field.get_limit_choices_to())


class ConceptWidgetReferenceMixin:
    """Name the model field a widget belongs to in every autocomplete request it makes."""

    model_field = None

    def get_autocomplete_params(self) -> str:
        """Return the ``field=`` reference to the widget's own model field."""
        if self.model_field is None:
            return ""
        meta = self.model_field.model._meta
        return urlencode(
            {"field": f"{meta.app_label}.{meta.model_name}.{self.model_field.name}"}
        )


class ConceptWidgetRouteMixin:
    """Report a missing autocomplete route as a configuration error at render time."""

    def get_autocomplete_context(self):
        """Raise ``ImproperlyConfigured`` when the autocomplete route is not included."""
        # Wrapped here rather than in get_autocomplete_url(): the library reverses the route in
        # get_search_lookups() first, so the URL hook is never the first to fail.
        try:
            return super().get_autocomplete_context()
        except NoReverseMatch as exc:
            raise ImproperlyConfigured(MISSING_ROUTE_MESSAGE) from exc


class ConceptWidgetDisplayMixin:
    """Display an already-attached concept whether or not the field's restriction still admits it."""

    def _get_selected_options(self, value, autocomplete_view):
        """Resolve the selected options against every concept, not the restricted queryset."""
        # Otherwise a concept the field no longer admits drops out of the render and is lost on
        # the next save. The shadow lasts one call, so validation still sees the restriction.
        self.get_queryset = lambda: Record.objects.all()
        try:
            return super()._get_selected_options(value, autocomplete_view)
        finally:
            del self.get_queryset

    def get_label_for_object(self, obj, autocomplete_view):
        """Label a concept with its ``display_label()``."""
        # display_label is a method, so the library's getattr would render the bound method.
        if isinstance(obj, Record):
            return escape(obj.display_label())
        return super().get_label_for_object(obj, autocomplete_view)


class ConceptWidget(
    ConceptWidgetRouteMixin,
    ConceptWidgetReferenceMixin,
    ConceptWidgetValidationMixin,
    ConceptWidgetDisplayMixin,
    TomSelectModelWidget,
):
    """The control :class:`ConceptChoiceField` renders."""

    # Initialises the control in an inline row added by "Add another", which django-tomselect misses (FS-011).
    class Media:
        js = ["controlled_vocabularies/js/concept-inline.js"]


class MultiConceptWidget(
    ConceptWidgetRouteMixin,
    ConceptWidgetReferenceMixin,
    ConceptWidgetValidationMixin,
    ConceptWidgetDisplayMixin,
    TomSelectModelMultipleWidget,
):
    """The control :class:`MultiConceptChoiceField` renders."""

    class Media:
        js = ["controlled_vocabularies/js/concept-inline.js"]


class DeclinesAdminRelatedWrapperMixin:
    """Keep the admin's add, change, delete and view wrapper off a field's widget.

    Must come before the django-tomselect field class in a subclass's bases, so this
    property is found before ``ChoiceField``'s plain ``widget`` class attribute.
    """

    @property
    def widget(self):
        """The widget stored on the field, or ``None`` before one is set."""
        return getattr(self, "_widget", None)

    @widget.setter
    def widget(self, value):
        """Store the widget, unwrapping the admin's related-field wrapper."""
        wrapper_class = related_field_widget_wrapper_class()
        if wrapper_class is not None and isinstance(value, wrapper_class):
            value = value.widget
        self._widget = value


# The extra base makes mypy check the whole MRO, which surfaces a django_tomselect/Django clash
# over `queryset` and `to_field_name` that is not ours to fix.
class ConceptChoiceField(DeclinesAdminRelatedWrapperMixin, TomSelectModelChoiceField):  # type: ignore[misc]
    """The form field :class:`~controlled_vocabularies.fields.ConceptField` renders as.

    Args:
        *args: Passed to ``TomSelectModelChoiceField``.
        model_field: The model field this form field was built from, handed to the
            widget so it can restrict its choices.
        **kwargs: Passed to ``TomSelectModelChoiceField``.

    Attributes:
        widget_class: The widget the field renders with.
    """

    widget_class = ConceptWidget

    def __init__(self, *args, model_field=None, **kwargs):
        kwargs.setdefault("config", tomselect_config())
        super().__init__(*args, **kwargs)
        self.widget.model_field = model_field


class MultiConceptChoiceField(  # type: ignore[misc]
    DeclinesAdminRelatedWrapperMixin, TomSelectModelMultipleChoiceField
):
    """The form field :class:`~controlled_vocabularies.fields.MultiConceptField` renders as.

    Args:
        *args: Passed to ``TomSelectModelMultipleChoiceField``.
        model_field: The model field this form field was built from, handed to the
            widget so it can restrict its choices.
        **kwargs: Passed to ``TomSelectModelMultipleChoiceField``.

    Attributes:
        widget_class: The widget the field renders with.
    """

    widget_class = MultiConceptWidget

    def __init__(self, *args, model_field=None, **kwargs):
        kwargs.setdefault("config", tomselect_config())
        super().__init__(*args, **kwargs)
        self.widget.model_field = model_field


# --- Prototype: one search box per vocabulary, saved to one concept field -------------------


class VocabularyBoxWidget(MultiConceptWidget):
    """One box of :class:`ConceptsByVocabularyField`: the concepts of a single vocabulary."""

    vocabulary_uri = None

    def get_queryset(self):
        """Return the concepts of this box's vocabulary the model field also admits."""
        if self.model_field is not None:
            queryset = Record.objects.complex_filter(
                self.model_field.get_limit_choices_to()
            )
        else:
            queryset = Record.objects.filter(type=Record.Type.CONCEPT)
        return queryset.filter(scheme__uri=self.vocabulary_uri)

    def get_autocomplete_params(self) -> str:
        """Name the model field, when there is one, and this box's vocabulary."""
        params = {"vocabulary": self.vocabulary_uri}
        if self.model_field is not None:
            meta = self.model_field.model._meta
            params["field"] = (
                f"{meta.app_label}.{meta.model_name}.{self.model_field.name}"
            )
        return urlencode(params)


class ConceptsByVocabularyWidget(forms.MultiWidget):
    """Draw one labelled search box for each vocabulary a field lists."""

    template_name = "controlled_vocabularies/widgets/concepts_by_vocabulary.html"

    def __init__(self, vocabulary_uris, attrs=None):
        self.vocabulary_uris = tuple(vocabulary_uris)
        widgets = []
        for uri in self.vocabulary_uris:
            widget = VocabularyBoxWidget(config=tomselect_config())
            widget.vocabulary_uri = uri
            widgets.append(widget)
        super().__init__(widgets, attrs)

    def decompress(self, value):
        """Sort a list of concepts into one list of URIs per vocabulary."""
        return split_by_vocabulary(value, self.vocabulary_uris)

    def get_context(self, name, value, attrs):
        """Render each box with its own widget and pair it with its vocabulary's name."""
        context = super().get_context(name, value, attrs)
        names = vocabulary_names(self.vocabulary_uris)
        boxes = []
        for uri, subwidget, widget in zip(
            self.vocabulary_uris,
            context["widget"]["subwidgets"],
            self.widgets,
            strict=True,
        ):
            boxes.append(
                {
                    "label": names.get(uri, uri),
                    "uri": uri,
                    "id": subwidget["attrs"].get("id", ""),
                    "html": widget.render(
                        subwidget["name"], subwidget["value"], subwidget["attrs"]
                    ),
                }
            )
        context["widget"]["boxes"] = boxes
        return context


def vocabulary_names(uris):
    """Return each loaded vocabulary's display name, keyed by URI."""
    from .models import ConceptScheme

    return {
        scheme.uri: scheme.display_label()
        for scheme in ConceptScheme.objects.filter(uri__in=uris)
    }


def concept_uris(value):
    """Return the URIs of a list of concepts given as records or as URIs."""
    uris = []
    for item in value or ():
        if isinstance(item, Record):
            uris.append(item.uri)
        elif item not in (None, ""):
            uris.append(str(item))
    return uris


def split_by_vocabulary(value, vocabulary_uris):
    """Sort concepts into one list of URIs per vocabulary, in ``vocabulary_uris`` order."""
    uris = concept_uris(value)
    scheme_of = dict(
        Record.objects.filter(uri__in=uris).values_list("uri", "scheme__uri")
    )
    return [
        [uri for uri in uris if scheme_of.get(uri) == vocabulary]
        for vocabulary in vocabulary_uris
    ]


class ConceptsByVocabularyField(forms.MultiValueField):
    """Choose concepts for one concept field from a separate search box per vocabulary.

    Declared on a form by hand, never built by a model field. Every box's choices are
    saved together. A concept the field already holds from a vocabulary the form does
    not list is kept, because the form never shows it and so cannot have removed it.

    Args:
        vocabularies: The vocabularies to draw a box for, by URI or
            :class:`~controlled_vocabularies.fields.Vocabulary`, in the order shown.
        **kwargs: Passed to ``MultiValueField``.
    """

    def __init__(self, vocabularies, **kwargs):
        self.vocabulary_uris = tuple(getattr(v, "uri", v) for v in vocabularies)
        self.model_field = None
        self.kept = []
        fields = [MultiConceptChoiceField(required=False) for _ in self.vocabulary_uris]
        kwargs.setdefault("required", False)
        super().__init__(
            fields=fields,
            widget=ConceptsByVocabularyWidget(self.vocabulary_uris),
            require_all_fields=False,
            **kwargs,
        )
        # Each box's field validates against its box's widget, which knows the vocabulary.
        for field, widget in zip(self.fields, self.widget.widgets, strict=True):
            field.widget = widget

    def __deepcopy__(self, memo):
        result = super().__deepcopy__(memo)
        result.widget = copy.deepcopy(self.widget, memo)
        for field, widget in zip(result.fields, result.widget.widgets, strict=True):
            field.widget = widget
        return result

    def get_bound_field(self, form, field_name):
        """Find the model field this form field saves to and what it already holds."""
        model = getattr(getattr(form, "_meta", None), "model", None)
        self.model_field = None
        if model is not None:
            from .fields import ConceptFieldMixin

            try:
                candidate = model._meta.get_field(field_name)
            except FieldDoesNotExist:
                candidate = None
            if isinstance(candidate, ConceptFieldMixin):
                self.model_field = candidate
        for widget in self.widget.widgets:
            widget.model_field = self.model_field
        listed = set(self.vocabulary_uris)
        held = concept_uris(form.get_initial_for_field(self, field_name))
        self.kept = list(
            Record.objects.filter(uri__in=held).exclude(scheme__uri__in=listed)
        )
        return super().get_bound_field(form, field_name)

    def prepare_value(self, value):
        """Sort a field's concepts into boxes, unless they already arrive sorted."""
        if self.is_sorted(value):
            return value
        return split_by_vocabulary(value, self.vocabulary_uris)

    def is_sorted(self, value):
        """Say whether ``value`` is already one list per box."""
        return (
            isinstance(value, (list, tuple))
            and len(value) == len(self.vocabulary_uris)
            and all(isinstance(item, (list, tuple)) for item in value)
        )

    def compress(self, data_list):
        """Join every box's choices with the concepts the form does not show."""
        chosen = []
        for queryset in data_list or ():
            chosen.extend(queryset)
        return [*self.kept, *chosen]

    def has_changed(self, initial, data):
        """Compare box by box, after sorting the field's current concepts into boxes."""
        initial = self.prepare_value(initial)
        data = self.prepare_value(data or [[] for _ in self.vocabulary_uris])
        return any(
            set(map(str, before or [])) != set(map(str, after or []))
            for before, after in zip(initial, data, strict=True)
        )
