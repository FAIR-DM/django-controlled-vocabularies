"""Form fields and widgets that render a concept field as a search-as-you-type control."""

import copy
from urllib.parse import urlencode

from django import forms
from django.core.exceptions import FieldDoesNotExist, ImproperlyConfigured, ValidationError
from django.urls import NoReverseMatch
from django.utils.html import escape
from django.utils.translation import get_language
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
    vocabulary = None

    def get_queryset(self):
        """Return the concepts the widget may offer.

        Those the model field's restriction admits, narrowed to ``vocabulary`` when one is
        set. Without a model field, the concepts of ``vocabulary``, or none.
        """
        # Built from the model field directly: the library's own version reads an ambient request,
        # whose GET carries no `field=` reference on a form POST, so every submission would fail.
        if self.model_field is not None:
            queryset = Record.objects.complex_filter(
                self.model_field.get_limit_choices_to()
            )
        elif self.vocabulary is not None:
            queryset = Record.objects.filter(type=Record.Type.CONCEPT)
        else:
            return Record.objects.none()
        if self.vocabulary is not None:
            queryset = queryset.filter(scheme__uri=self.vocabulary)
        return queryset


class ConceptWidgetReferenceMixin:
    """Name the model field a widget belongs to in every autocomplete request it makes."""

    model_field = None
    vocabulary = None

    def get_autocomplete_params(self) -> str:
        """Return the ``field=`` reference to the model field, and ``vocabulary=`` when set."""
        params = {}
        if self.vocabulary is not None:
            params["vocabulary"] = self.vocabulary
        if self.model_field is not None:
            meta = self.model_field.model._meta
            params["field"] = (
                f"{meta.app_label}.{meta.model_name}.{self.model_field.name}"
            )
        return urlencode(params)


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


class SortedValue(list):
    """A field's concepts already sorted into one entry per box.

    A box that takes several concepts holds a list of URIs. A box that takes one holds a
    URI or ``None``.
    """


class ConceptsByVocabularyWidget(forms.MultiWidget):
    """Draw one labelled search box for each vocabulary a field lists.

    The markup is plain and unstyled: a project styles it, or overrides the template.
    """

    template_name = "controlled_vocabularies/widgets/concepts_by_vocabulary.html"

    def __init__(self, vocabulary_uris, widgets, attrs=None):
        self.vocabulary_uris = tuple(vocabulary_uris)
        super().__init__(widgets, attrs)

    @property
    def multiple(self):
        """Say, box by box, whether the box takes several concepts."""
        return [
            isinstance(widget, TomSelectModelMultipleWidget) for widget in self.widgets
        ]

    def use_required_attribute(self, initial):
        """Leave ``required`` off every box.

        The search box hides the select it fills, so the browser's own check on a required
        select stops the form with nothing on screen. The field reports an empty required
        box under the box instead.
        """
        return False

    def decompress(self, value):
        """Sort a field's concepts into boxes."""
        return split_by_vocabulary(value, self.vocabulary_uris, self.multiple)[0]

    def value_from_datadict(self, data, files, name):
        """Read every box from the submitted data, marked as already sorted."""
        return SortedValue(super().value_from_datadict(data, files, name))

    def get_context(self, name, value, attrs):
        """Render each box with its own widget, its vocabulary's name and its definition."""
        context = super().get_context(name, value, attrs)
        schemes = vocabulary_details(self.vocabulary_uris)
        boxes = []
        for uri, subwidget, widget in zip(
            self.vocabulary_uris,
            context["widget"]["subwidgets"],
            self.widgets,
            strict=True,
        ):
            name, definition = schemes.get(uri, (uri, ""))
            label = getattr(widget, "box_label", None) or name
            # Django's default help text is "": the vocabulary's definition fills it.
            # False, or None, asks for no help text at all.
            own = getattr(widget, "box_help_text", "")
            if own is False or own is None:
                help_text = ""
            else:
                help_text = own or definition
            box_attrs = dict(subwidget["attrs"])
            box_id = box_attrs.get("id", "")
            errors = getattr(widget, "box_errors", [])
            described_by = []
            if errors and box_id:
                described_by.append(f"{box_id}_error")
                box_attrs["aria-invalid"] = "true"
            if help_text and box_id:
                described_by.append(f"{box_id}_helptext")
            if described_by:
                box_attrs["aria-describedby"] = " ".join(described_by)
            boxes.append(
                {
                    "label": label,
                    "help_text": help_text,
                    "errors": errors,
                    "uri": uri,
                    "id": box_id,
                    "html": widget.render(
                        subwidget["name"], subwidget["value"], box_attrs
                    ),
                }
            )
        context["widget"]["boxes"] = boxes
        return context


def pick_language(entries, default_language=""):
    """Return the value of the entry in the active language, else the default, else the first."""
    entries = [entry for entry in entries if "@value" in entry]
    for language in (get_language() or "", default_language):
        for entry in entries:
            if language and entry.get("@language", "").lower() == language.lower():
                return str(entry["@value"])
    return str(entries[0]["@value"]) if entries else ""


def vocabulary_details(uris):
    """Return each loaded vocabulary's name and definition, keyed by URI.

    The definition is the vocabulary's ``skos:definition``, else its
    ``dcterms:description``, in the active language where there is one.
    """
    from .models import ConceptScheme

    details = {}
    for scheme in ConceptScheme.objects.filter(uri__in=uris):
        definition = pick_language(
            scheme.values("skos:definition"), scheme.default_language
        ) or pick_language(scheme.values("dcterms:description"), scheme.default_language)
        details[scheme.uri] = (scheme.display_label(), definition)
    return details


def concept_uris(value):
    """Return the URIs of a list of concepts given as records or as URIs."""
    if isinstance(value, (Record, str)):
        value = [value]
    uris = []
    for item in value or ():
        if isinstance(item, Record):
            uris.append(item.uri)
        elif item not in (None, ""):
            uris.append(str(item))
    return uris


def split_by_vocabulary(value, vocabulary_uris, multiple):
    """Sort concepts into boxes, in ``vocabulary_uris`` order.

    Returns:
        The boxes as a :class:`SortedValue`, and the URIs no box can show: every concept
        after the first in a box that takes one.
    """
    uris = concept_uris(value)
    scheme_of = dict(
        Record.objects.filter(uri__in=uris).values_list("uri", "scheme__uri")
    )
    boxes, overflow = SortedValue(), []
    for vocabulary, takes_several in zip(vocabulary_uris, multiple, strict=True):
        found = [uri for uri in uris if scheme_of.get(uri) == vocabulary]
        if takes_several:
            boxes.append(found)
        else:
            boxes.append(found[0] if found else None)
            overflow.extend(found[1:])
    return boxes, overflow


def box_field(field):
    """Return a copy of a field for one box, or a ``MultiConceptChoiceField`` for none."""
    if field is None:
        return MultiConceptChoiceField(required=False)
    if not isinstance(field, (ConceptChoiceField, MultiConceptChoiceField)):
        raise TypeError(
            f"{type(field).__name__} is not a concept field: use ConceptChoiceField, "
            "MultiConceptChoiceField or a subclass of one."
        )
    return copy.deepcopy(field)


class ConceptsByVocabularyBoundField(forms.BoundField):
    """A bound field whose error list leaves out the errors each box shows itself."""

    @property
    def errors(self):
        """Return the field's errors, without those that belong to one box."""
        errors = self.form.errors.get(self.name)
        own = [error for error in (errors.as_data() if errors else []) if error.code != "box"]
        return self.form.error_class(own, renderer=self.form.renderer)


class ConceptsByVocabularyField(forms.MultiValueField):
    """Choose concepts for one concept field from a separate search box per vocabulary.

    Declared on a form by hand, never built by a model field. Every box's choices are
    saved together. A concept the field already holds that no box shows is kept, because
    the form cannot have removed it: one from a vocabulary the form does not list, or a
    second one in a box that takes only one.

    Args:
        vocabularies: The vocabularies to draw a box for, by URI or
            :class:`~controlled_vocabularies.fields.Vocabulary`, in the order shown.
        fields: The form field for a vocabulary's box, keyed by the vocabulary's URI. A
            :class:`ConceptChoiceField` box takes one concept, a
            :class:`MultiConceptChoiceField` box several. The field's ``label`` and
            ``help_text`` replace the vocabulary's name and definition; a ``help_text``
            of ``False`` shows none. A required field makes its box required. Each
            box shows its own errors, and an empty required box is reported by name. A vocabulary not named here gets an optional
            ``MultiConceptChoiceField``.
        **kwargs: Passed to ``MultiValueField``. ``required`` defaults to whether any box
            is required.

    Raises:
        ValueError: ``fields`` names a vocabulary ``vocabularies`` does not list.
        TypeError: A field is not a concept field.
    """

    def __init__(self, vocabularies, fields=None, **kwargs):
        self.vocabulary_uris = tuple(getattr(v, "uri", v) for v in vocabularies)
        fields = {getattr(k, "uri", k): v for k, v in (fields or {}).items()}
        unknown = set(fields) - set(self.vocabulary_uris)
        if unknown:
            raise ValueError(
                f"fields names vocabularies the field does not list: {sorted(unknown)}"
            )
        self.model_field = None
        self.kept = []
        box_fields = [box_field(fields.get(uri)) for uri in self.vocabulary_uris]
        for uri, field in zip(self.vocabulary_uris, box_fields, strict=True):
            field.widget.vocabulary = uri
        kwargs.setdefault("required", any(field.required for field in box_fields))
        super().__init__(
            fields=box_fields,
            widget=ConceptsByVocabularyWidget(
                self.vocabulary_uris, [field.widget for field in box_fields]
            ),
            require_all_fields=False,
            **kwargs,
        )
        self.link_boxes()

    def link_boxes(self):
        """Pair each box's field with its widget, which carries the field's label and help."""
        for field, widget in zip(self.fields, self.widget.widgets, strict=True):
            field.widget = widget
            widget.box_label = field.label
            widget.box_help_text = field.help_text
            widget.box_errors = []

    def box_name(self, uri, field):
        """Return the name a box is shown under: its field's label, else its vocabulary's."""
        return field.label or vocabulary_details([uri]).get(uri, (uri, ""))[0]

    def clean(self, value):
        """Clean box by box, keeping each box's errors for the box to show under itself.

        Follows ``MultiValueField.clean``. An error that belongs to one box is raised on
        the field with the code ``"box"``, so the form is invalid and ``form.errors`` lists
        it, while the field's own error list leaves it to the box.
        """
        for widget in self.widget.widgets:
            widget.box_errors = []
        if self.disabled and not isinstance(value, list):
            value = self.widget.decompress(value)
        if not isinstance(value, (list, tuple)) and value:
            raise ValidationError(self.error_messages["invalid"], code="invalid")
        if not value or all(v in self.empty_values for v in value):
            if self.required:
                raise ValidationError(self.error_messages["required"], code="required")
            return self.compress([])
        clean_data, errors = [], []
        for index, (uri, field) in enumerate(
            zip(self.vocabulary_uris, self.fields, strict=True)
        ):
            field_value = value[index] if index < len(value) else None
            if field_value in self.empty_values and field.required:
                message = field.error_messages["incomplete"]
                if message == self.error_messages["incomplete"]:
                    message = _("Choose a concept in %(box)s.") % {
                        "box": self.box_name(uri, field)
                    }
                box_errors = [ValidationError(message, code="box")]
            else:
                try:
                    clean_data.append(field.clean(field_value))
                    continue
                except ValidationError as error:
                    box_errors = [
                        ValidationError(message, code="box") for message in error.messages
                    ]
            field.widget.box_errors = [error.message for error in box_errors]
            errors.extend(box_errors)
        if errors:
            raise ValidationError(errors)
        out = self.compress(clean_data)
        self.validate(out)
        self.run_validators(out)
        return out

    def __deepcopy__(self, memo):
        """Copy the boxes' widgets with the field, and link the copies to their fields."""
        result = super().__deepcopy__(memo)
        result.widget = copy.deepcopy(self.widget, memo)
        result.link_boxes()
        return result

    def get_bound_field(self, form, field_name):
        """Find the model field this form field saves to, and what no box can show."""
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
        held = concept_uris(form.get_initial_for_field(self, field_name))
        _, overflow = split_by_vocabulary(
            held, self.vocabulary_uris, self.widget.multiple
        )
        self.kept = list(
            Record.objects.filter(uri__in=held).exclude(
                scheme__uri__in=self.vocabulary_uris
            )
        ) + list(Record.objects.filter(uri__in=overflow))
        return ConceptsByVocabularyBoundField(form, self, field_name)

    def prepare_value(self, value):
        """Sort a field's concepts into boxes, unless they already arrive sorted."""
        if isinstance(value, SortedValue):
            return value
        return self.widget.decompress(value)

    def compress(self, data_list):
        """Join every box's choices with the concepts no box shows."""
        chosen = list(self.kept)
        for value in data_list or ():
            if value is None:
                continue
            chosen.extend([value] if isinstance(value, Record) else value)
        unique = {}
        for record in chosen:
            unique.setdefault(record.pk, record)
        return list(unique.values())

    def has_changed(self, initial, data):
        """Compare box by box, after sorting the field's current concepts into boxes."""
        before = self.prepare_value(initial)
        after = self.prepare_value(data) if data is not None else self.prepare_value([])
        return any(
            set(concept_uris(old)) != set(concept_uris(new))
            for old, new in zip(before, after, strict=True)
        )
