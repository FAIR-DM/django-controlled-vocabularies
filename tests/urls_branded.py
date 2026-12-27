"""URL configuration routing subclasses of the browsing views that change only the row."""

from django.urls import include, path

from controlled_vocabularies.ui.views import VocabularyDetailView, VocabularyListView


class BrandedVocabularyListView(VocabularyListView):
    """The list, drawing each vocabulary with a row of its own."""

    list_item_template = "testapp/branded_list_row.html"


class BrandedVocabularyDetailView(VocabularyDetailView):
    """A vocabulary's page, drawing each concept with a row of its own."""

    list_item_template = "testapp/branded_concept_row.html"


urlpatterns = [
    path("branded/", BrandedVocabularyListView.as_view(), name="branded-list"),
    path(
        "branded/<slug:slug>/",
        BrandedVocabularyDetailView.as_view(),
        name="branded-detail",
    ),
    path("vocabularies/", include("controlled_vocabularies.ui.urls")),
    path("widget/", include("controlled_vocabularies.urls")),
]
