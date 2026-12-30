"""The autocomplete endpoint behind the concept search control."""

from typing import TYPE_CHECKING

from django.apps import apps
from django.core.exceptions import FieldDoesNotExist
from django.db.models import Case, IntegerField, Q, QuerySet, Value, When
from django.db.models.functions import Lower
from django_tomselect.autocompletes import AutocompleteModelView

from .fields import ConceptFieldMixin
from .models import ConceptScheme, Record

if TYPE_CHECKING:
    # Guarded the same way as the base view's import of it.
    from django_tomselect._types import PaginatedResponse


class ConceptAutocompleteView(AutocompleteModelView):
    """Search-as-you-type endpoint for the concepts of a vocabulary.

    Serves :class:`~controlled_vocabularies.models.Record` rows.
    """

    model = Record
    page_size = 20
    # The order a vocabulary's page lists its concepts in, which the composite index on
    # Record serves. The base annotates field names only, though it passes the value to
    # order_by(), which takes expressions as well.
    ordering = (Lower("pref_label"), "pk")  # type: ignore[assignment]
    allow_anonymous = True
    allowed_filter_fields = []
    allowed_ordering_fields = []
    # display_label is listed here because the widget checks its label field against
    # value_fields; virtual_fields keeps it out of the values() query.
    value_fields = ["uri", "display_label"]
    virtual_fields = ["display_label", "vocabulary"]

    def search(self, queryset: QuerySet, query: str) -> QuerySet:
        """Match the query against every label of a concept and its preferred label."""
        # Replaces search_lookups, a flat list of lookups that cannot say "either
        # column".
        if not query:
            return queryset
        return queryset.filter(
            Q(search_text__icontains=query) | Q(pref_label__icontains=query)
        )

    def hook_queryset(self, queryset):
        """Preload what results need, then narrow to the requested field declaration's restriction."""
        return self.restrict_to_declaration(queryset.select_related("scheme"))

    def declared_field(self) -> ConceptFieldMixin | None:
        """Return the concept field the request's ``field=`` reference names.

        The reference identifies a declaration and carries no restriction of its own, so
        altering it can only name a different declaration, whose restriction then applies.

        Returns:
            The field, or ``None`` when the reference is absent, does not resolve or names
            a field that is not a concept field.
        """
        reference = self.request.GET.get("field")
        if not reference:
            return None
        try:
            app_label, model_name, field_name = reference.split(".", 2)
            model = apps.get_model(app_label, model_name)
            field = model._meta.get_field(field_name)
        except (ValueError, LookupError, FieldDoesNotExist):
            return None
        if not isinstance(field, ConceptFieldMixin):
            return None
        return field

    def restrict_to_declaration(self, queryset: QuerySet) -> QuerySet:
        """Narrow a queryset to what the requested field declaration admits.

        Args:
            queryset: The records to narrow.

        Returns:
            The narrowed queryset, or an empty one when the declaration does not resolve,
            which is indistinguishable from a search that matched nothing.
        """
        field = self.declared_field()
        vocabulary = self.request.GET.get("vocabulary")
        if vocabulary:
            return self.restrict_to_vocabulary(queryset, field, vocabulary)
        if field is None:
            return queryset.none()
        # The mixin is not a RelatedField, so mypy cannot see get_limit_choices_to() after narrowing.
        queryset = queryset.complex_filter(field.get_limit_choices_to())  # type: ignore[attr-defined]
        if not field.vocabulary:
            return queryset
        # The restriction names vocabularies by URI, through a join. Naming them by id as
        # well lets PostgreSQL read a page off the record index in its sort order, rather
        # than sorting every concept of the vocabulary first.
        schemes = ConceptScheme.objects.filter(uri__in=field.vocabulary_uris())
        return queryset.filter(scheme__in=list(schemes.values_list("pk", flat=True)))

    def restrict_to_vocabulary(
        self, queryset: QuerySet, field: ConceptFieldMixin | None, vocabulary: str
    ) -> QuerySet:
        """Narrow a queryset to one vocabulary named in the request.

        Args:
            queryset: The records to narrow.
            field: The declared field the request names, or ``None`` if it names none.
            vocabulary: The URI of the vocabulary to search.

        Returns:
            With a field, the field's restriction narrowed to the vocabulary. With no
            field, the vocabulary's concepts, never a collection. A ``field``
            reference that does not resolve returns nothing.
        """
        if field is not None:
            # The mixin is not a RelatedField: mypy cannot see get_limit_choices_to().
            restriction = field.get_limit_choices_to()  # type: ignore[attr-defined]
            queryset = queryset.complex_filter(restriction)
        elif self.request.GET.get("field"):
            return queryset.none()
        else:
            queryset = queryset.filter(type=Record.Type.CONCEPT)
        # By id rather than through the join, for the same reason as above: PostgreSQL
        # can then read a page off the record index in its sort order.
        schemes = ConceptScheme.objects.filter(uri=vocabulary).values_list(
            "pk", flat=True
        )
        return queryset.filter(scheme__in=list(schemes))

    def order_queryset(self, queryset: QuerySet) -> QuerySet:
        """Order by an ordered collection's own sequence while the search box is empty."""
        # A typed query comes back in the search's own order, by name, not the curator's
        # browsing sequence.
        if self.query:
            return super().order_queryset(queryset)

        field = self.declared_field()
        if field is None or field.collection is None:
            return super().order_queryset(queryset)

        (vocabulary,) = field.vocabulary
        collection = Record.objects.filter(
            scheme__uri=vocabulary.uri,
            uri=field.collection,
            type=Record.Type.ORDERED_COLLECTION,
        ).first()
        if collection is None:
            return super().order_queryset(queryset)

        position = Case(
            *(
                When(uri=uri, then=Value(index))
                for index, uri in enumerate(collection.linked_uris("skos:memberList"))
            ),
            default=Value(-1),
            output_field=IntegerField(),
        )
        # Annotated so mypy can resolve the ``Self`` that QuerySet.annotate() returns.
        annotated: QuerySet = queryset.annotate(collection_position=position)
        return annotated.order_by("collection_position", "pk")

    def paginate_queryset(self, queryset: QuerySet) -> "PaginatedResponse":
        """Return an empty last page for a page number past the end instead of page 1."""
        # Reads the base's answer rather than copying its body, which would fork code that goes on
        # looking correct after the original changes. The base returns page 1 past the end.
        response = super().paginate_queryset(queryset)
        try:
            page_number = max(1, int(self.page))
        except (TypeError, ValueError):
            return response

        if page_number <= int(response["total_pages"]):
            return response
        return {
            "results": [],
            "page": page_number,
            "has_more": False,
            "next_page": None,
            "total_pages": int(response["total_pages"]),
        }

    def prepare_results(self, results):
        """Shape each result to its URI, display label and vocabulary name only."""
        # Overridden outright: display_label and vocabulary are virtual fields with no queryset
        # annotation behind them, and the base would add permission and URL keys.
        return [
            {
                "uri": concept.uri,
                "display_label": concept.display_label(),
                "vocabulary": concept.scheme.display_label(),
            }
            for concept in results
        ]
