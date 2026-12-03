"""Prototype pages for the search-box-per-vocabulary field."""

from django.urls import reverse
from mvp.views import MVPCreateView, MVPDetailView, MVPListView, MVPUpdateView

from controlled_vocabularies.checks import (
    CHECK_ID_BOX_OUTSIDE_MODEL_FIELD,
    check_concepts_by_vocabulary_fields,
)
from demo.forms import DatasetForm, DatasetMethodsForm
from demo.models import Dataset


class DatasetListView(MVPListView):
    model = Dataset
    template_name = "demo/dataset_list.html"
    list_item_template = "demo/dataset_list_item.html"
    show_create_action = True
    page_title = "Datasets"
    page_lead = "A demo record whose keywords come from several vocabularies."


class DatasetCreateView(MVPCreateView):
    model = Dataset
    form_class = DatasetForm


class DatasetUpdateView(MVPUpdateView):
    model = Dataset
    show_delete_action = False
    form_class = DatasetForm
    page_lead = (
        "Each vocabulary has its own box. Every box saves to the one keywords field."
    )


class DatasetDetailView(MVPDetailView):
    model = Dataset
    show_list_action = True
    show_update_action = True
    show_delete_action = False

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        groups = {}
        for concept in self.object.keywords.select_related("scheme"):
            groups.setdefault(concept.scheme.display_label(), []).append(concept)
        context["keyword_groups"] = sorted(groups.items())
        context["methods"] = list(self.object.methods.all())
        return context


class DatasetMethodsView(MVPUpdateView):
    model = Dataset
    form_class = DatasetMethodsForm
    template_name = "demo/dataset_methods_form.html"
    show_delete_action = False
    page_lead = "A form with a mistake in it: a box for a vocabulary the methods field does not accept."

    def get_page_title(self):
        return f"Methods of {self.object}"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["check_messages"] = [
            message
            for message in check_concepts_by_vocabulary_fields(None)
            if message.id == CHECK_ID_BOX_OUTSIDE_MODEL_FIELD
            and message.obj is DatasetMethodsForm
        ]
        return context

    def get_success_url(self):
        return reverse("dataset-detail", args=[self.object.pk])
