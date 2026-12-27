"""Form fields and widgets that render a concept field as a search-as-you-type control."""

import copy
from urllib.parse import urlencode

from django import forms
from django.core.exceptions import (
    FieldDoesNotExist,
    ImproperlyConfigured,
    ValidationError,
)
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
from .fields import ConceptFieldMixin
from .models import ConceptScheme, Record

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
    """Limit a widget's queryset to the restriction of its model field.

    Attributes:
        model_field: The model field the widget belongs to, if any.
        vocabulary: The URI of the one vocabulary the widget is narrowed to, if any.
    """

    model_field = None
    vocabulary = None

    def get_queryset(self):
        """Return the concepts the widget may offer.

        Those the model field's restriction admits, narrowed to ``vocabulary`` when one
        is set. Without a model field, the concepts of ``vocabulary``, or none.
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
    """Name the model field and vocabulary a widget belongs to in each search request.

    Attributes:
        model_field: The model field the widget belongs to, if any.
        vocabulary: The URI of the one vocabulary the widget is narrowed to, if any.
    """

    model_field = None
    vocabulary = None

    def get_autocomplete_params(self) -> str:
        """Return the ``field=`` reference, and ``vocabulary=`` when one is set."""
        params: dict[str, str] = {}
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

    def use_required_attribute(self, initial):
        """Leave ``required`` off the select, as the per-vocabulary boxes do.

        The search box hides the select, so the browser's own check would stop the
        form pointing at a control nobody can see. The form reports an empty required
        field instead.

        Args:
            initial: The field's initial value, which the answer does not depend on.

        Returns:
            ``False``.
        """
        return False

    # Initialises the control in an inline row added by "Add another", which
    # django-tomselect misses (FS-009 US-10).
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

    def use_required_attribute(self, initial):
        """Leave ``required`` off the select, as the per-vocabulary boxes do.

        The search box hides the select, so the browser's own check would stop the
        form pointing at a control nobody can see. The form reports an empty required
        field instead.

        Args:
            initial: The field's initial value, which the answer does not depend on.

        Returns:
            ``False``.
        """
        return False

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


class SortedValue(list):
    """A field's concepts already sorted into one entry per box.

    A box that takes several concepts holds a list of URIs. A box that takes one holds a
    URI or ``None``. Data read from a submission arrives as one, which tells it apart
    from a record's concepts, which
    :meth:`ConceptsByVocabularyField.prepare_value` sorts.
    """


class ConceptsByVocabularyWidget(forms.MultiWidget):
    """Draw one labelled search box for each vocabulary a field lists.

    The markup is plain and unstyled: a project styles it, or overrides the template.

    Args:
        vocabulary_uris: The URI of each vocabulary, one per widget, in order.
        widgets: The widget of each box, in the same order.
        attrs: Passed to ``MultiWidget``.
    """

    template_name = "controlled_vocabularies/widgets/concepts_by_vocabulary.html"

    class Media:
        js = ["controlled_vocabularies/js/concept-box-aria.js"]

    def __init__(self, vocabulary_uris, widgets, attrs=None):
        self.vocabulary_uris = tuple(vocabulary_uris)
        super().__init__(widgets, attrs)

    def use_required_attribute(self, initial):
        """Leave ``required`` off every box.

        A search box hides the select it fills, so the browser's own check on a
        required select stops the form with nothing on screen. The field reports an
        empty required box under the box instead.

        Args:
            initial: The field's initial value, which the answer does not depend on.

        Returns:
            ``False``.
        """
        return False

    @property
    def multiple(self):
        """Say, box by box, whether the box takes several concepts."""
        return [
            isinstance(widget, TomSelectModelMultipleWidget) for widget in self.widgets
        ]

    @staticmethod
    def concept_uris(value):
        """Return the URIs of concepts given as records or as URIs.

        Args:
            value: One record or URI, or a list of them. Empty entries are left out.

        Returns:
            The URIs.
        """
        if isinstance(value, (Record, str)):
            value = [value]
        uris = []
        for item in value or ():
            if isinstance(item, Record):
                uris.append(item.uri)
            elif item not in (None, ""):
                uris.append(str(item))
        return uris

    def sort(self, value):
        """Sort concepts into boxes, in the order the vocabularies are listed.

        Args:
            value: The concepts, as records or URIs.

        Returns:
            The boxes as a :class:`SortedValue`, and the URIs no box can show: every
            concept after the first, by URI, in a box that takes one.
        """
        uris = self.concept_uris(value)
        scheme_of = dict(
            Record.objects.filter(uri__in=uris).values_list("uri", "scheme__uri")
        )
        boxes, overflow = SortedValue(), []
        for vocabulary, takes_several in zip(
            self.vocabulary_uris, self.multiple, strict=True
        ):
            # Sorted, so drawing and cleaning pick the same first concept even though
            # the record's concepts come back in no fixed order.
            found = sorted(uri for uri in uris if scheme_of.get(uri) == vocabulary)
            if takes_several:
                boxes.append(found)
            else:
                boxes.append(found[0] if found else None)
                overflow.extend(found[1:])
        return boxes, overflow

    def decompress(self, value):
        """Sort a field's concepts into boxes."""
        return self.sort(value)[0]

    def value_from_datadict(self, data, files, name):
        """Read every box from the submitted data, marked as already sorted."""
        return SortedValue(super().value_from_datadict(data, files, name))

    @staticmethod
    def box_help_text(widget, scheme):
        """Return the help text a box shows.

        Args:
            widget: The box's widget, which carries the declared ``box_help_text``.
            scheme: The box's vocabulary, or ``None`` when it is not loaded.

        Returns:
            The declared help text. When that is empty, the vocabulary's definition.
            When it is ``False`` or ``None``, nothing.
        """
        declared = getattr(widget, "box_help_text", "")
        if declared is False or declared is None:
            return ""
        return declared or (scheme.definition() if scheme else "")

    @staticmethod
    def box_label(widget, scheme, uri):
        """Return the label a box is drawn with.

        Args:
            widget: The box's widget, which carries the declared ``box_label``.
            scheme: The box's vocabulary, or ``None`` when it is not loaded.
            uri: The box's vocabulary URI.

        Returns:
            The declared label, else the vocabulary's name, else its URI.
        """
        return widget.box_label or (scheme.display_label() if scheme else "") or uri

    def get_context(self, name, value, attrs):
        """Draw each box with its widget, its label and its help text."""
        context = super().get_context(name, value, attrs)
        schemes = {
            scheme.uri: scheme
            for scheme in ConceptScheme.objects.filter(uri__in=self.vocabulary_uris)
        }
        boxes = []
        for uri, subwidget, widget in zip(
            self.vocabulary_uris,
            context["widget"]["subwidgets"],
            self.widgets,
            strict=True,
        ):
            scheme = schemes.get(uri)
            box_attrs = dict(subwidget["attrs"])
            box_id = box_attrs.get("id", "")
            help_text = self.box_help_text(widget, scheme)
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
                    "label": self.box_label(widget, scheme, uri),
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


class ConceptsByVocabularyBoundField(forms.BoundField):
    """A bound field whose error list leaves out the errors each box shows itself."""

    @property
    def errors(self):
        """Return the field's errors, without those that belong to one box.

        ``form.errors`` keeps them all, so the form is still invalid.
        """
        errors = self.form.errors.get(self.name)
        own = [e for e in (errors.as_data() if errors else []) if e.code != "box"]
        return self.form.error_class(own, renderer=self.form.renderer)


class ConceptsByVocabularyField(forms.MultiValueField):
    """Choose concepts for one concept field from a separate search box per vocabulary.

    Declared on a form by hand, never built by a model field. Building it reads no
    database, so a form naming a vocabulary not yet imported still imports.

    Args:
        vocabularies: The vocabularies to draw a box for, by URI or by anything with a
            ``uri``, in the order shown.
        fields: The form field for a vocabulary's box, keyed by the vocabulary's URI or
            by anything with a ``uri``. A vocabulary not named here gets an optional
            :class:`MultiConceptChoiceField`. A field's widget is narrowed to its
            vocabulary only when it is one of the package's concept widgets or a
            subclass of one; any other widget is left as declared.
        **kwargs: Passed to ``MultiValueField``. ``required`` defaults to whether any
            box is required.

    Raises:
        ImproperlyConfigured: A vocabulary is listed twice.
        ValueError: ``fields`` names a vocabulary ``vocabularies`` does not list.
        TypeError: A field in ``fields`` is not a concept field.
    """

    def __init__(self, vocabularies, fields=None, **kwargs):
        self.vocabulary_uris = tuple(getattr(v, "uri", v) for v in vocabularies)
        if len(set(self.vocabulary_uris)) != len(self.vocabulary_uris):
            raise ImproperlyConfigured(
                _("ConceptsByVocabularyField lists a vocabulary twice: %(uris)s.")
                % {"uris": list(self.vocabulary_uris)}
            )
        fields = {getattr(k, "uri", k): v for k, v in (fields or {}).items()}
        unknown = set(fields) - set(self.vocabulary_uris)
        if unknown:
            raise ValueError(
                f"fields names vocabularies the field does not list: {sorted(unknown)}"
            )
        self.kept = []
        boxes = [self.box_field(fields.get(uri)) for uri in self.vocabulary_uris]
        for uri, box in zip(self.vocabulary_uris, boxes, strict=True):
            if isinstance(box.widget, ConceptWidgetValidationMixin):
                box.widget.vocabulary = uri
        kwargs.setdefault("required", any(box.required for box in boxes))
        super().__init__(
            fields=boxes,
            widget=ConceptsByVocabularyWidget(
                self.vocabulary_uris, [box.widget for box in boxes]
            ),
            require_all_fields=False,
            **kwargs,
        )
        self.link_boxes()

    @staticmethod
    def box_field(field):
        """Return a copy of a declared field for one box, or a default one.

        Args:
            field: The declared field, or ``None``.

        Returns:
            The box's field.

        Raises:
            TypeError: ``field`` is not a concept field.
        """
        if field is None:
            return MultiConceptChoiceField(required=False)
        if not isinstance(field, (ConceptChoiceField, MultiConceptChoiceField)):
            raise TypeError(
                f"{type(field).__name__} is not a concept field: use "
                "ConceptChoiceField, MultiConceptChoiceField or a subclass of one."
            )
        return copy.deepcopy(field)

    def link_boxes(self):
        """Pair each box's field with its widget, and hand the widget the box's text."""
        for box, widget in zip(self.fields, self.widget.widgets, strict=True):
            box.widget = widget
            widget.box_label = box.label
            widget.box_help_text = box.help_text

    def __deepcopy__(self, memo):
        """Copy the field, and pair the copied boxes with the copied widgets."""
        result = super().__deepcopy__(memo)
        result.link_boxes()
        return result

    def get_bound_field(self, form, field_name):
        """Hand the model field this form field saves to, if any, to every box."""
        model = getattr(getattr(form, "_meta", None), "model", None)
        model_field = None
        if model is not None:
            try:
                candidate = model._meta.get_field(field_name)
            except FieldDoesNotExist:
                candidate = None
            if isinstance(candidate, ConceptFieldMixin):
                model_field = candidate
        for widget in self.widget.widgets:
            widget.model_field = model_field
        return ConceptsByVocabularyBoundField(form, self, field_name)

    def _clean_bound_field(self, bf):
        """Work out the concepts no box shows, then clean the submitted boxes."""
        held = self.widget.concept_uris(bf.initial)
        _, overflow = self.widget.sort(held)
        self.kept = [
            *Record.objects.filter(uri__in=held).exclude(
                scheme__uri__in=self.vocabulary_uris
            ),
            *Record.objects.filter(uri__in=overflow),
        ]
        return super()._clean_bound_field(bf)

    def box_label_of(self, index):
        """Return the label a box is drawn with.

        Args:
            index: The box's position.

        Returns:
            Its declared label, else its vocabulary's name, else the vocabulary's URI.
        """
        uri = self.vocabulary_uris[index]
        scheme = ConceptScheme.objects.filter(uri=uri).first()
        return self.widget.box_label(self.widget.widgets[index], scheme, uri)

    def box_error(self, index):
        """Return the error for an empty required box, naming the box.

        Args:
            index: The box's position.

        Returns:
            A ``ValidationError`` with code ``box`` and the box's label in its
            parameters. The message is the box field's own ``incomplete`` message when
            the developer gave one.
        """
        message = self.fields[index].error_messages["incomplete"]
        if message == forms.MultiValueField.default_error_messages["incomplete"]:
            message = _("Choose a concept in %(box)s.")
        return ValidationError(
            message, code="box", params={"box": self.box_label_of(index)}
        )

    def clean(self, value):
        """Clean the boxes one by one, reporting an empty required box by name.

        Every box's errors are raised with the code ``box`` and kept on the box's
        widget, which draws them under the box.

        Args:
            value: The boxes' submitted values.

        Returns:
            The concepts of every box and the ones no box shows.

        Raises:
            ValidationError: A box has errors, or the whole field does.
        """
        for widget in self.widget.widgets:
            widget.box_errors = []
        if self.disabled and not isinstance(value, SortedValue):
            value = self.widget.decompress(value)
        if not isinstance(value, (list, tuple)):
            raise ValidationError(self.error_messages["invalid"], code="invalid")
        if not any(item not in self.empty_values for item in value):
            if self.required:
                raise ValidationError(self.error_messages["required"], code="required")
            return self.compress([])
        cleaned, errors = [], []
        for index, box in enumerate(self.fields):
            item = value[index] if index < len(value) else None
            if item in self.empty_values and box.required:
                box_errors = [self.box_error(index)]
            else:
                try:
                    cleaned.append(box.clean(item))
                    continue
                except ValidationError as error:
                    box_errors = [
                        ValidationError(message, code="box")
                        for message in error.messages
                    ]
            box.widget.box_errors = [
                message for e in box_errors for message in e.messages
            ]
            errors.extend(box_errors)
        if errors:
            raise ValidationError(errors)
        result = self.compress(cleaned)
        self.validate(result)
        self.run_validators(result)
        return result

    def prepare_value(self, value):
        """Sort a record's concepts into boxes, unless they already arrive sorted."""
        if isinstance(value, SortedValue):
            return value
        return self.widget.decompress(value)

    def compress(self, data_list):
        """Join every box's choices with the concepts no box shows, each once."""
        chosen = list(self.kept)
        for value in data_list or ():
            if value is None:
                continue
            chosen.extend([value] if isinstance(value, Record) else value)
        return list({record.pk: record for record in chosen}.values())

    def has_changed(self, initial, data):
        """Compare box by box, after sorting the record's concepts into boxes."""
        if self.disabled:
            return False
        before = self.prepare_value(initial)
        after = self.prepare_value(data)
        return any(
            set(self.widget.concept_uris(old)) != set(self.widget.concept_uris(new))
            for old, new in zip(before, after, strict=True)
        )
