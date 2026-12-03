"""The demo's dataset pages."""

from django.urls import reverse
from mvp.views import MVPCreateView, MVPDetailView, MVPListView, MVPUpdateView

from controlled_vocabularies.checks import (
    CHECK_ID_BOX_OUTSIDE_MODEL_FIELD,
    check_concepts_by_vocabulary_fields,
)
from demo.forms import DatasetForm, methods_form_class
from demo.models import Dataset


class DatasetListView(MVPListView):
    """List the datasets with their keywords."""

    model = Dataset
    template_name = "demo/dataset_list.html"
    list_item_template = "demo/dataset_list_item.html"
    show_create_action = True
    page_title = "Datasets"
    page_lead = "A demo record whose keywords come from several vocabularies."


class DatasetCreateView(MVPCreateView):
    """Create a dataset, choosing its keywords from a box for each vocabulary."""

    model = Dataset
    form_class = DatasetForm


class DatasetUpdateView(MVPUpdateView):
    """Edit a dataset, choosing its keywords from a box for each vocabulary."""

    model = Dataset
    show_delete_action = False
    form_class = DatasetForm
    page_lead = (
        "Each vocabulary has its own box. Every box saves to the one keywords field."
    )


class DatasetDetailView(MVPDetailView):
    """Show a dataset with its keywords grouped by vocabulary."""

    model = Dataset
    show_list_action = True
    show_update_action = True
    show_delete_action = False

    def get_context_data(self, **kwargs):
        """Add the keywords grouped by vocabulary and the methods."""
        context = super().get_context_data(**kwargs)
        groups = {}
        for concept in self.object.keywords.select_related("scheme"):
            groups.setdefault(concept.scheme.display_label(), []).append(concept)
        context["keyword_groups"] = sorted(groups.items())
        context["methods"] = list(self.object.methods.all())
        return context


class DatasetMethodsView(MVPUpdateView):
    """Edit a dataset's methods through a form that has a mistake, and show its warning."""

    model = Dataset
    template_name = "demo/dataset_methods_form.html"
    show_delete_action = False
    page_lead = (
        "A form with a mistake in it: a box for a vocabulary the methods field "
        "does not accept."
    )

    def get_form_class(self):
        """Build the form with the mistake, and keep it for the warning."""
        self.mistaken_form = methods_form_class()
        return self.mistaken_form

    def get_page_title(self):
        """Name the dataset whose methods are edited."""
        return f"Methods of {self.object}"

    def get_context_data(self, **kwargs):
        """Add what ``manage.py check`` reports for this page's form."""
        context = super().get_context_data(**kwargs)
        context["check_messages"] = [
            message
            for message in check_concepts_by_vocabulary_fields(None)
            if message.id == CHECK_ID_BOX_OUTSIDE_MODEL_FIELD
            and message.obj is self.mistaken_form
        ]
        return context

    def get_success_url(self):
        """Return to the dataset's page."""
        return reverse("dataset-detail", args=[self.object.pk])
