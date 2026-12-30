"""Tests for controlled_vocabularies.forms."""

import copy
import inspect
import logging
from pathlib import Path

import pytest
from django import forms
from django.conf import settings
from django.contrib.admin.sites import AdminSite
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ImproperlyConfigured
from django.test import RequestFactory, override_settings
from django.utils import translation
from django.utils.datastructures import MultiValueDict
from django.utils.functional import Promise
from django_tomselect.middleware import TomSelectMiddleware

from controlled_vocabularies import forms as forms_module
from controlled_vocabularies.forms import (
    ConceptChoiceField,
    ConceptsByVocabularyField,
    ConceptWidget,
    MultiConceptChoiceField,
)
from tests.factories import (
    ConceptSchemeFactory,
    OutcropFactory,
    RecordFactory,
    SampleFactory,
    collection_with_members,
    labelled,
)
from tests.i18n_sweep import visit_fields_checks_source
from tests.testapp.models import (
    MINERAL,
    ROCK_TYPE,
    CoreSample,
    Deposit,
    FieldNote,
    Outcrop,
    Sample,
)


def rendered_under_an_ambient_request(build):
    """Render ``build()`` under an ambient request, as ``TomSelectMiddleware`` does.

    ``tests/settings.py`` installs no middleware, and without an ambient request
    ``TomSelectModelWidget.get_context()`` returns its base context.

    Args:
        build: Callable returning the string to render.

    Returns:
        What ``build()`` returned.
    """
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    return TomSelectMiddleware(lambda r: build())(request)


def bilingual(english, german):
    """Return a document naming its subject in English and in German.

    Args:
        english: The English preferred label.
        german: The German preferred label.

    Returns:
        The document.
    """
    return {
        "skos:prefLabel": [
            {"@value": english, "@language": "en"},
            {"@value": german, "@language": "de"},
        ]
    }


class SampleForm(forms.ModelForm):
    class Meta:
        model = Sample
        fields = ["name", "mineral"]


class DepositForm(forms.ModelForm):
    class Meta:
        model = Deposit
        fields = ["name", "rock_types"]


class OutcropForm(forms.ModelForm):
    class Meta:
        model = Outcrop
        fields = ["name", "minerals"]


class FieldNoteForm(forms.ModelForm):
    class Meta:
        model = FieldNote
        fields = ["keywords"]


class CoreSampleForm(forms.ModelForm):
    class Meta:
        model = CoreSample
        fields = ["name", "rock_type"]


class TestConceptFieldRendersAsTheControl:
    def test_a_concept_field_binds_this_packages_form_field_and_widget(self):
        bound_field = SampleForm().fields["mineral"]

        assert isinstance(bound_field, ConceptChoiceField)

    def test_a_multi_concept_field_binds_this_packages_form_field_and_widget(self):
        bound_field = DepositForm().fields["rock_types"]

        assert isinstance(bound_field, MultiConceptChoiceField)


@pytest.mark.django_db
class TestConceptFieldRenderingIsBoundedByVocabularySize:
    def test_rendered_length_and_absence_of_labels_hold_for_a_small_vocabulary(self):
        scheme = ConceptSchemeFactory(name="Mineral")
        labels = [f"Small vocab concept {i}" for i in range(5)]
        for label in labels:
            RecordFactory(scheme=scheme, label=label)

        rendered = str(SampleForm())

        assert not any(label in rendered for label in labels)

    def test_rendered_length_is_identical_for_a_large_vocabulary(self):
        scheme = ConceptSchemeFactory(name="Mineral")
        for i in range(5):
            RecordFactory(scheme=scheme, label=f"Small vocab concept {i}")
        small_rendered = str(SampleForm())

        large_labels = [f"Large vocab concept {i}" for i in range(500)]
        for label in large_labels:
            RecordFactory(scheme=scheme, label=label)
        large_rendered = str(SampleForm())

        assert len(large_rendered) == len(small_rendered)
        assert not any(label in large_rendered for label in large_labels)


# The widget's get_queryset() builds the validation queryset from the model field, not
# from an ambient request, whose GET is empty during a POST.
@pytest.mark.django_db
class TestConceptFieldSubmissionSurvives:
    def test_a_legitimate_concept_is_valid_and_saves_for_a_concept_field(self):
        concept = RecordFactory(scheme=ConceptSchemeFactory(name="Mineral"))

        form = SampleForm(data={"name": "Sample A", "mineral": concept.uri})

        assert form.is_valid(), form.errors
        instance = form.save()
        assert instance.mineral_id == concept.uri

    def test_a_foreign_concept_is_still_refused_for_a_concept_field(self):
        foreign_concept = RecordFactory(scheme=ConceptSchemeFactory(name="Rock Type"))

        form = SampleForm(data={"name": "Sample B", "mineral": foreign_concept.uri})

        assert not form.is_valid()
        assert form.has_error("mineral")

    def test_a_collection_is_refused_for_a_concept_field(self):
        collection, members = collection_with_members(
            scheme=ConceptSchemeFactory(name="Mineral")
        )

        form = SampleForm(data={"name": "Sample C", "mineral": collection.uri})

        assert not form.is_valid()
        assert form.has_error("mineral")

    def test_a_legitimate_concept_is_valid_and_saves_for_a_multi_concept_field(self):
        # Outcrop (blank=True), not Deposit: editing a saved row whose required
        # relation is still empty is refused for an unrelated reason (#124).
        concept = RecordFactory(scheme=ConceptSchemeFactory(name="Mineral"))
        outcrop = OutcropFactory()

        form = OutcropForm(
            data={"name": "Outcrop A", "minerals": [concept.uri]}, instance=outcrop
        )

        assert form.is_valid(), form.errors
        instance = form.save()
        assert list(instance.minerals.values_list("pk", flat=True)) == [concept.pk]

    def test_a_foreign_concept_is_still_refused_for_a_multi_concept_field(self):
        foreign_concept = RecordFactory(scheme=ConceptSchemeFactory(name="Rock Type"))
        outcrop = OutcropFactory()

        form = OutcropForm(
            data={"name": "Outcrop B", "minerals": [foreign_concept.uri]},
            instance=outcrop,
        )

        assert not form.is_valid()
        assert form.has_error("minerals")


@pytest.mark.django_db
class TestConceptFieldCollectionRestrictionFormChoices:
    def test_the_modelforms_own_queryset_is_exactly_the_members(self):
        scheme = ConceptSchemeFactory(name="Rock Type")
        collection, members = collection_with_members(
            scheme=scheme, name="Core Samples", labels=("Granite", "Basalt")
        )
        outsider = RecordFactory(scheme=scheme, label="Marble")

        choices = list(CoreSampleForm().fields["rock_type"].queryset)

        assert set(choices) == set(members)
        assert len(choices) == len(members)
        assert outsider not in choices

    def test_the_widgets_own_queryset_is_exactly_the_members(self):
        scheme = ConceptSchemeFactory(name="Rock Type")
        collection, members = collection_with_members(
            scheme=scheme, name="Core Samples", labels=("Granite", "Basalt")
        )
        outsider = RecordFactory(scheme=scheme, label="Marble")

        widget = CoreSampleForm().fields["rock_type"].widget
        choices = list(widget.get_queryset())

        assert set(choices) == set(members)
        assert len(choices) == len(members)
        assert outsider not in choices

    def test_a_member_added_to_the_collection_appears_on_the_next_read(self):
        scheme = ConceptSchemeFactory(name="Rock Type")
        collection, members = collection_with_members(
            scheme=scheme, name="Core Samples", labels=("Granite",)
        )
        assert set(CoreSampleForm().fields["rock_type"].queryset) == set(members)

        newcomer = RecordFactory(scheme=scheme, label="Basalt")
        collection.data["skos:member"].append({"@id": newcomer.uri})
        collection.save()

        choices = set(CoreSampleForm().fields["rock_type"].queryset)
        assert choices == {*members, newcomer}


class TestConceptFieldRenderingWithoutTheRouteIncluded:
    @override_settings(ROOT_URLCONF=())
    @pytest.mark.parametrize("form_class", [SampleForm, DepositForm])
    def test_rendering_raises_improperlyconfigured(self, form_class):
        with pytest.raises(ImproperlyConfigured):
            str(form_class())


@pytest.mark.django_db
class TestConceptFieldShowsWhatARowAlreadyHolds:
    def test_a_concept_field_shows_the_attached_concept_under_its_active_language_label(
        self,
    ):
        concept = RecordFactory(
            scheme=ConceptSchemeFactory(name="Mineral"),
            data=bilingual("Quartz", "Quarz"),
        )
        sample = SampleFactory(mineral=concept)

        with translation.override("de"):
            rendered = rendered_under_an_ambient_request(
                lambda: str(SampleForm(instance=sample))
            )

        assert "Quarz" in rendered
        assert "Quartz" not in rendered

    def test_a_multi_concept_field_shows_every_attached_concept_under_its_active_language_label(
        self,
    ):
        scheme = ConceptSchemeFactory(name="Mineral")
        concepts = [
            RecordFactory(scheme=scheme, data=bilingual(f"Concept {i}", f"Begriff {i}"))
            for i in range(3)
        ]
        outcrop = OutcropFactory()
        outcrop.minerals.add(*concepts)

        with translation.override("de"):
            rendered = rendered_under_an_ambient_request(
                lambda: str(OutcropForm(instance=outcrop))
            )

        for i in range(3):
            assert f"Begriff {i}" in rendered
            assert f"Concept {i}" not in rendered

    def test_submitting_the_multi_concept_field_form_untouched_leaves_all_three_attached(
        self,
    ):
        scheme = ConceptSchemeFactory(name="Mineral")
        concepts = [RecordFactory(scheme=scheme) for _ in range(3)]
        outcrop = OutcropFactory()
        outcrop.minerals.add(*concepts)

        form = OutcropForm(
            data={
                "name": outcrop.name,
                "minerals": [concept.uri for concept in concepts],
            },
            instance=outcrop,
        )

        assert form.is_valid(), form.errors
        instance = form.save()
        assert set(instance.minerals.values_list("pk", flat=True)) == {
            concept.pk for concept in concepts
        }

    def test_removing_one_attached_concept_and_saving_removes_exactly_that_one(self):
        scheme = ConceptSchemeFactory(name="Mineral")
        concepts = [RecordFactory(scheme=scheme) for _ in range(3)]
        outcrop = OutcropFactory()
        outcrop.minerals.add(*concepts)
        kept = concepts[:2]

        form = OutcropForm(
            data={"name": outcrop.name, "minerals": [concept.uri for concept in kept]},
            instance=outcrop,
        )

        assert form.is_valid(), form.errors
        instance = form.save()
        assert set(instance.minerals.values_list("pk", flat=True)) == {
            concept.pk for concept in kept
        }

    def test_a_concept_field_still_shows_an_attached_concept_outside_the_current_vocabulary(
        self,
    ):
        # The stock widget drops it: _get_selected_options() resolves the value
        # through the same narrowed get_queryset() that validation uses.
        outside_concept = RecordFactory(
            scheme=ConceptSchemeFactory(name="Rock Type"), label="Basalt"
        )
        sample = SampleFactory(mineral=outside_concept)

        rendered = rendered_under_an_ambient_request(
            lambda: str(SampleForm(instance=sample))
        )

        assert "Basalt" in rendered

    def test_a_multi_concept_field_still_shows_an_attached_concept_outside_the_current_vocabulary(
        self,
    ):
        # Attaching a foreign concept is refused, so the state is reached the way an
        # editor recategorising a concept reaches it: reassign its scheme afterwards.
        concept = RecordFactory(
            scheme=ConceptSchemeFactory(name="Mineral"), label="Basalt"
        )
        outcrop = OutcropFactory()
        outcrop.minerals.add(concept)

        concept.scheme = ConceptSchemeFactory(name="Rock Type")
        concept.save()

        rendered = rendered_under_an_ambient_request(
            lambda: str(OutcropForm(instance=outcrop))
        )

        assert "Basalt" in rendered


@pytest.mark.django_db
# Every other render test asserts an absence or a form field class, and none would
# notice a page with no search control, which is what a project without
# TomSelectMiddleware gets.
class TestTheControlIsActuallyInstantiated:
    @pytest.mark.parametrize("form_class", [SampleForm, DepositForm])
    def test_the_page_carries_the_instantiated_control(self, form_class):
        rendered = rendered_under_an_ambient_request(lambda: str(form_class()))

        assert "new TomSelect" in rendered

    @pytest.mark.parametrize("form_class", [SampleForm, DepositForm])
    def test_the_page_carries_no_control_without_the_ambient_request(self, form_class):
        rendered = str(form_class())

        assert "new TomSelect" not in rendered


class TestBuildingTheControlLogsNoWarning:
    def test_django_tomselect_logs_no_warning_when_the_control_is_built(self, caplog):
        with caplog.at_level(logging.WARNING, logger="django_tomselect"):
            rendered_under_an_ambient_request(lambda: str(SampleForm()))

        assert [record.getMessage() for record in caplog.records] == []


@pytest.mark.django_db
# The search box hides the select, so a required attribute would let the browser
# block the submit while pointing at a control nobody can see.
class TestARequiredConceptFieldLeavesTheCheckToTheForm:
    @pytest.mark.parametrize(
        "field_class", [ConceptChoiceField, MultiConceptChoiceField]
    )
    def test_the_control_asks_the_browser_for_nothing(self, field_class):
        form_class = type("RequiredForm", (forms.Form,), {"concept": field_class()})

        rendered = rendered_under_an_ambient_request(
            lambda: str(form_class()["concept"])
        )

        select = rendered[rendered.index("<select") :].split(">", 1)[0]
        assert " required" not in select
        assert 'aria-required="true"' in select

    @pytest.mark.parametrize(
        "field_class", [ConceptChoiceField, MultiConceptChoiceField]
    )
    def test_an_empty_submission_is_the_forms_own_required_error(self, field_class):
        form_class = type("RequiredForm", (forms.Form,), {"concept": field_class()})

        form = form_class(data={})

        assert [e.code for e in form["concept"].errors.as_data()] == ["required"]


@pytest.mark.django_db
# ConceptWidgetDisplayMixin widens get_queryset() for one library call. Without the
# restore the widget would validate later submissions against every concept.
class TestDisplayingAnAttachedConceptLeavesValidationNarrow:
    @pytest.mark.parametrize(
        ("form_class", "field_name", "instance_factory"),
        [
            (SampleForm, "mineral", SampleFactory),
            (OutcropForm, "minerals", OutcropFactory),
        ],
    )
    def test_the_widget_queryset_is_narrow_again_after_a_render(
        self, form_class, field_name, instance_factory
    ):
        attached = RecordFactory(scheme=ConceptSchemeFactory(name="Mineral"))
        foreign = RecordFactory(scheme=ConceptSchemeFactory(name="Rock Type"))
        instance = instance_factory()
        if field_name == "mineral":
            instance.mineral = attached
            instance.save()
        else:
            instance.minerals.add(attached)

        form = form_class(instance=instance)
        widget = form.fields[field_name].widget
        rendered_under_an_ambient_request(lambda: str(form))

        assert "get_queryset" not in widget.__dict__
        assert not widget.get_queryset().filter(pk=foreign.pk).exists()


@pytest.mark.django_db
class TestConceptWidgetNarrowedToOneVocabulary:
    def test_with_a_model_field_it_offers_that_vocabularys_concepts_the_field_accepts(
        self,
    ):
        rock_scheme = ConceptSchemeFactory(name="Rock type")
        wanted = RecordFactory(scheme=rock_scheme)
        RecordFactory(scheme=ConceptSchemeFactory(name="Mineral"))
        widget = FieldNoteForm().fields["keywords"].widget
        widget.vocabulary = rock_scheme.uri

        assert list(widget.get_queryset()) == [wanted]

    def test_the_model_fields_own_restriction_still_applies(self):
        mineral_scheme = ConceptSchemeFactory(name="Mineral")
        RecordFactory(scheme=mineral_scheme)
        widget = DepositForm().fields["rock_types"].widget
        widget.vocabulary = mineral_scheme.uri

        assert not widget.get_queryset().exists()

    def test_without_a_model_field_it_offers_that_vocabularys_concepts(self):
        scheme = ConceptSchemeFactory()
        wanted = RecordFactory(scheme=scheme)
        RecordFactory()
        widget = MultiConceptChoiceField().widget
        widget.vocabulary = scheme.uri

        assert list(widget.get_queryset()) == [wanted]

    def test_without_a_vocabulary_or_a_model_field_it_offers_nothing(self):
        RecordFactory()

        assert not MultiConceptChoiceField().widget.get_queryset().exists()

    def test_its_autocomplete_params_carry_the_vocabulary(self):
        widget = MultiConceptChoiceField().widget
        widget.vocabulary = "https://example.org/rocks"

        assert "vocabulary=https%3A%2F%2Fexample.org%2Frocks" in (
            widget.get_autocomplete_params()
        )

    def test_a_widget_without_a_vocabulary_is_unchanged(self):
        widget = DepositForm().fields["rock_types"].widget

        assert widget.get_autocomplete_params() == ("field=testapp.deposit.rock_types")


@pytest.mark.django_db
class TestConceptsByVocabularyFieldBuilding:
    rocks = "https://example.org/vocabularies/rock-type"
    minerals = "https://example.org/vocabularies/mineral"

    def test_it_builds_one_optional_box_per_vocabulary_in_order_each_narrowed(self):
        field = ConceptsByVocabularyField([self.minerals, self.rocks])

        assert [type(box) for box in field.fields] == [MultiConceptChoiceField] * 2
        assert [box.required for box in field.fields] == [False, False]
        assert [box.widget.vocabulary for box in field.fields] == [
            self.minerals,
            self.rocks,
        ]
        assert field.widget.widgets == [box.widget for box in field.fields]

    def test_a_vocabulary_is_named_by_uri_or_by_an_object_with_a_uri(self):
        field = ConceptsByVocabularyField([ROCK_TYPE, self.minerals])

        assert [box.widget.vocabulary for box in field.fields] == [
            self.rocks,
            self.minerals,
        ]

    def test_a_vocabulary_listed_twice_is_refused(self):
        with pytest.raises(ImproperlyConfigured):
            ConceptsByVocabularyField([ROCK_TYPE, self.rocks])

    def test_building_it_runs_no_query(self, django_assert_num_queries):
        with django_assert_num_queries(0):
            ConceptsByVocabularyField([self.rocks, self.minerals])

    def test_a_declared_field_is_copied_and_narrowed_and_makes_the_field_required(self):
        declared = ConceptChoiceField(required=True)
        field = ConceptsByVocabularyField(
            [self.rocks, self.minerals], fields={ROCK_TYPE: declared}
        )

        assert field.fields[0] is not declared
        assert isinstance(field.fields[0], ConceptChoiceField)
        assert field.fields[0].widget.vocabulary == self.rocks
        assert declared.widget.vocabulary is None
        assert field.required is True

    def test_a_declared_fields_widget_that_is_not_a_concept_widget_is_left_alone(self):
        class OtherWidget(forms.Select):
            """Stands in for a widget that is not one of the package's own."""

        declared = ConceptChoiceField(widget=OtherWidget)
        field = ConceptsByVocabularyField([self.rocks], fields={ROCK_TYPE: declared})

        assert not hasattr(field.fields[0].widget, "vocabulary")

    def test_a_subclass_of_a_concept_widget_is_narrowed(self):
        class OwnWidget(ConceptWidget):
            """A project's own concept widget."""

        declared = ConceptChoiceField(widget=OwnWidget)
        field = ConceptsByVocabularyField([self.rocks], fields={ROCK_TYPE: declared})

        assert field.fields[0].widget.vocabulary == self.rocks

    def test_a_declared_field_for_an_unlisted_vocabulary_is_refused(self):
        with pytest.raises(ValueError, match="does not list"):
            ConceptsByVocabularyField(
                [self.rocks], fields={self.minerals: ConceptChoiceField()}
            )

    def test_a_declared_field_that_is_not_a_concept_field_is_refused(self):
        with pytest.raises(TypeError, match="not a concept field"):
            ConceptsByVocabularyField(
                [self.rocks], fields={self.rocks: forms.CharField()}
            )

    def test_a_form_copy_of_the_field_keeps_each_box_paired_with_its_widget(self):
        field = copy.deepcopy(ConceptsByVocabularyField([self.rocks, self.minerals]))

        assert field.widget.widgets == [box.widget for box in field.fields]
        assert [box.widget.vocabulary for box in field.fields] == [
            self.rocks,
            self.minerals,
        ]


@pytest.mark.django_db
class TestConceptsByVocabularyFieldDrawing:
    def draw(self, *vocabularies):
        class Form(forms.Form):
            keywords = ConceptsByVocabularyField(vocabularies)

        return str(Form()["keywords"])

    def boxes(self, html):
        """Return each box's markup by vocabulary URI."""
        parts = html.split('<div data-vocabulary="')[1:]
        return {part.split('"', 1)[0]: part for part in parts}

    def scheme(self, name, definitions=(), descriptions=()):
        statements = {}
        if definitions:
            statements["skos:definition"] = [
                {"@value": value, "@language": language}
                for language, value in definitions
            ]
        if descriptions:
            statements["dcterms:description"] = [
                {"@value": value, "@language": language}
                for language, value in descriptions
            ]
        return ConceptSchemeFactory(
            data=labelled(name, "en", statements), default_language="en"
        )

    def test_each_box_is_labelled_with_its_vocabularys_name_and_its_definition(
        self,
    ):
        rocks = self.scheme("Rock type", definitions=[("en", "Kinds of rock.")])
        minerals = self.scheme("Mineral", definitions=[("en", "Kinds of mineral.")])

        boxes = self.boxes(self.draw(minerals.uri, rocks.uri))

        assert list(boxes) == [minerals.uri, rocks.uri]
        assert ">Mineral</label>" in boxes[minerals.uri]
        assert "Kinds of mineral." in boxes[minerals.uri]
        assert ">Rock type</label>" in boxes[rocks.uri]
        assert "Kinds of rock." in boxes[rocks.uri]

    def draw_declared(self, scheme, **declared):
        class Form(forms.Form):
            keywords = ConceptsByVocabularyField(
                [scheme.uri],
                fields={
                    scheme.uri: MultiConceptChoiceField(required=False, **declared)
                },
            )

        return self.boxes(str(Form()["keywords"]))[scheme.uri]

    def test_a_declared_label_replaces_the_vocabularys_name(self):
        scheme = self.scheme("Rock type")

        box = self.draw_declared(scheme, label="Main rock")

        assert ">Main rock</label>" in box
        assert "Rock type" not in box

    def test_a_declared_help_text_replaces_the_definition(self):
        scheme = self.scheme("Rock type", definitions=[("en", "Kinds of rock.")])

        box = self.draw_declared(scheme, help_text="Pick the main one.")

        assert "Pick the main one." in box
        assert "Kinds of rock." not in box
        assert 'aria-describedby="id_keywords_0_helptext"' in box

    def test_the_default_empty_help_text_shows_the_definition(self):
        scheme = self.scheme("Rock type", definitions=[("en", "Kinds of rock.")])

        assert "Kinds of rock." in self.draw_declared(scheme)

    @pytest.mark.parametrize("none", [False, None])
    def test_help_text_false_or_none_shows_no_help_text(self, none):
        scheme = self.scheme("Rock type", definitions=[("en", "Kinds of rock.")])

        box = self.draw_declared(scheme, help_text=none)

        assert "Kinds of rock." not in box
        assert "helptext" not in box
        assert "aria-describedby" not in box

    def test_the_help_text_is_linked_to_the_box_by_aria_describedby(self):
        scheme = self.scheme("Rock type", definitions=[("en", "Kinds of rock.")])

        html = self.draw(scheme.uri)

        assert 'aria-describedby="id_keywords_0_helptext"' in html
        assert 'id="id_keywords_0_helptext"' in html

    def test_a_vocabulary_without_a_definition_shows_its_description(self):
        scheme = self.scheme("Rock type", descriptions=[("en", "Described only.")])

        assert "Described only." in self.draw(scheme.uri)

    def test_a_vocabulary_with_neither_shows_no_help_text(self):
        scheme = self.scheme("Rock type")

        html = self.draw(scheme.uri)

        assert "helptext" not in html
        assert "aria-describedby" not in html

    def test_the_definition_is_shown_in_the_active_language(self):
        scheme = self.scheme(
            "Rock type",
            definitions=[("en", "Kinds of rock."), ("de", "Gesteinsarten.")],
        )

        with translation.override("de"):
            html = self.draw(scheme.uri)

        assert "Gesteinsarten." in html
        assert "Kinds of rock." not in html

    def test_a_missing_language_falls_back_to_the_default_then_to_no_language(
        self,
    ):
        default = self.scheme("Rock type", definitions=[("en", "Kinds of rock.")])
        plain = ConceptSchemeFactory(
            data=labelled(
                "Mineral", "en", {"skos:definition": [{"@value": "Kinds of mineral."}]}
            ),
            default_language="en",
        )

        with translation.override("fr"):
            assert default.definition() == "Kinds of rock."
            assert plain.definition() == "Kinds of mineral."

    def test_an_unloaded_vocabulary_is_labelled_with_its_uri_and_offers_nothing(
        self,
    ):
        uri = "https://example.org/vocabularies/not-imported"
        RecordFactory()

        boxes = self.boxes(self.draw(uri))

        assert f">{uri}</label>" in boxes[uri]
        field = ConceptsByVocabularyField([uri])
        assert not field.fields[0].widget.get_queryset().exists()

    def test_markup_in_a_name_or_a_definition_is_drawn_escaped(self):
        scheme = self.scheme(
            "<b>Rocks</b>", definitions=[("en", "<script>alert(1)</script>")]
        )

        html = self.draw(scheme.uri)

        assert "<b>Rocks" not in html
        assert "<script>alert(1)" not in html
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html

    def test_drawing_reads_the_vocabularies_in_one_query(
        self, django_assert_num_queries
    ):
        schemes = [self.scheme(f"Vocabulary {n}") for n in range(3)]
        field = ConceptsByVocabularyField([scheme.uri for scheme in schemes])

        with django_assert_num_queries(1):
            field.widget.render("keywords", None, {"id": "id_keywords"})


class ConceptsByVocabularyNoteForm(forms.ModelForm):
    keywords = ConceptsByVocabularyField(
        ["https://example.org/vocabularies/rock-type", MINERAL]
    )

    class Meta:
        model = FieldNote
        fields = ["name", "keywords"]


@pytest.mark.django_db
class TestConceptsByVocabularyFieldSavesToTheModelField:
    def concepts(self):
        rock = RecordFactory(scheme=ConceptSchemeFactory(name="Rock type"))
        mineral = RecordFactory(scheme=ConceptSchemeFactory(name="Mineral"))
        return rock, mineral

    def note_holding(self, *concepts):
        note = FieldNote.objects.create(name="Note")
        note.keywords.set(concepts)
        return note

    def submission(self, rocks=(), minerals=(), **extra):
        return MultiValueDict(
            {
                "name": ["Note"],
                "keywords_0": [concept.uri for concept in rocks],
                "keywords_1": [concept.uri for concept in minerals],
                **{key: [value] for key, value in extra.items()},
            }
        )

    def test_the_field_hands_the_model_field_to_every_box(self):
        form = ConceptsByVocabularyNoteForm()
        form["keywords"]

        assert [box.widget.model_field for box in form.fields["keywords"].fields] == [
            FieldNote._meta.get_field("keywords")
        ] * 2

    def test_drawing_sorts_the_records_concepts_into_their_boxes(self):
        rock, mineral = self.concepts()
        form = ConceptsByVocabularyNoteForm(instance=self.note_holding(rock, mineral))

        assert form["keywords"].value() == [[rock.uri], [mineral.uri]]

    def test_saving_writes_every_boxs_choices_to_the_model_field_once(self):
        rock, mineral = self.concepts()
        note = self.note_holding(rock)
        form = ConceptsByVocabularyNoteForm(
            self.submission(rocks=[rock], minerals=[mineral]), instance=note
        )

        assert form.is_valid(), form.errors
        form.save()

        assert sorted(note.keywords.values_list("pk", flat=True)) == sorted(
            [rock.pk, mineral.pk]
        )

    def test_a_concept_chosen_in_two_boxes_is_saved_once(self):
        rock, _ = self.concepts()

        field = ConceptsByVocabularyField(["a", "b"])

        assert field.compress([[rock], [rock]]) == [rock]

    def test_saving_with_a_box_emptied_removes_what_it_held(self):
        rock, mineral = self.concepts()
        note = self.note_holding(rock, mineral)
        form = ConceptsByVocabularyNoteForm(
            self.submission(rocks=[rock]), instance=note
        )

        assert form.is_valid(), form.errors
        form.save()

        assert list(note.keywords.all()) == [rock]

    def test_a_plain_form_cleans_to_the_chosen_concepts(self):
        rock, mineral = self.concepts()

        class PlainForm(forms.Form):
            keywords = ConceptsByVocabularyField(
                ["https://example.org/vocabularies/rock-type", MINERAL]
            )

        form = PlainForm(self.submission(rocks=[rock], minerals=[mineral]))

        assert form.is_valid(), form.errors
        assert sorted(r.pk for r in form.cleaned_data["keywords"]) == sorted(
            [rock.pk, mineral.pk]
        )

    def test_a_submission_left_untouched_reports_no_change(self):
        rock, mineral = self.concepts()
        note = self.note_holding(rock, mineral)

        form = ConceptsByVocabularyNoteForm(
            self.submission(rocks=[rock], minerals=[mineral]), instance=note
        )

        assert "keywords" not in form.changed_data

    def test_a_submission_that_adds_a_concept_reports_a_change(self):
        rock, mineral = self.concepts()
        note = self.note_holding(rock)

        form = ConceptsByVocabularyNoteForm(
            self.submission(rocks=[rock], minerals=[mineral]), instance=note
        )

        assert "keywords" in form.changed_data

    def test_a_disabled_field_draws_the_records_concepts_and_saving_keeps_them(self):
        rock, mineral = self.concepts()
        note = self.note_holding(rock, mineral)

        class DisabledForm(ConceptsByVocabularyNoteForm):
            keywords = ConceptsByVocabularyField(
                ["https://example.org/vocabularies/rock-type", MINERAL],
                disabled=True,
            )

        form = DisabledForm(self.submission(), instance=note)

        assert form["keywords"].value() == [[rock.uri], [mineral.uri]]
        assert form.is_valid(), form.errors
        form.save()
        assert sorted(note.keywords.values_list("pk", flat=True)) == sorted(
            [rock.pk, mineral.pk]
        )
        assert "keywords" not in form.changed_data


@pytest.mark.django_db
class TestConceptsByVocabularyFieldKeepsWhatNoBoxShows:
    def test_a_concept_of_an_unlisted_vocabulary_is_still_held_after_saving(self):
        rock = RecordFactory(scheme=ConceptSchemeFactory(name="Rock type"))
        unlisted = RecordFactory(scheme=ConceptSchemeFactory(name="Mineral"))
        note = FieldNote.objects.create(name="Note")
        note.keywords.set([rock, unlisted])

        class RocksOnlyForm(forms.ModelForm):
            keywords = ConceptsByVocabularyField([ROCK_TYPE])

            class Meta:
                model = FieldNote
                fields = ["keywords"]

        form = RocksOnlyForm(MultiValueDict({"keywords_0": []}), instance=note)

        assert form.is_valid(), form.errors
        form.save()

        assert list(note.keywords.all()) == [unlisted]

    def test_a_second_concept_in_a_box_that_takes_one_is_still_held_after_saving(self):
        scheme = ConceptSchemeFactory(name="Rock type")
        first, second = RecordFactory(scheme=scheme), RecordFactory(scheme=scheme)
        note = FieldNote.objects.create(name="Note")
        note.keywords.set([first, second])

        class OneRockForm(forms.ModelForm):
            keywords = ConceptsByVocabularyField(
                [ROCK_TYPE], fields={ROCK_TYPE: ConceptChoiceField(required=False)}
            )

            class Meta:
                model = FieldNote
                fields = ["keywords"]

        form = OneRockForm(MultiValueDict({"keywords_0": [first.uri]}), instance=note)

        assert form.is_valid(), form.errors
        form.save()

        assert sorted(note.keywords.values_list("pk", flat=True)) == sorted(
            [first.pk, second.pk]
        )


@pytest.mark.django_db
class TestConceptsByVocabularySingleBox:
    def held(self):
        scheme = ConceptSchemeFactory(name="Rock type")
        first, second = RecordFactory(scheme=scheme), RecordFactory(scheme=scheme)
        note = FieldNote.objects.create(name="Note")
        note.keywords.set([first, second])
        return scheme, first, second, note

    def form_class(self):
        class OneRockForm(forms.ModelForm):
            keywords = ConceptsByVocabularyField(
                [ROCK_TYPE], fields={ROCK_TYPE: ConceptChoiceField(required=False)}
            )

            class Meta:
                model = FieldNote
                fields = ["keywords"]

        return OneRockForm

    def test_the_box_shows_the_first_concept_the_record_holds(self):
        _, first, second, note = self.held()
        form = self.form_class()(instance=note)

        [shown] = form["keywords"].value()
        assert shown == min(first.uri, second.uri)

    def test_the_box_shows_the_same_concept_whatever_order_the_record_returns(self):
        _, first, second, _ = self.held()
        widget = self.form_class()().fields["keywords"].widget

        assert widget.sort([first, second]) == widget.sort([second, first])

    def test_choosing_another_concept_replaces_only_the_one_shown(self):
        scheme, first, second, note = self.held()
        shown = self.form_class()(instance=note)["keywords"].value()[0]
        other = RecordFactory(scheme=scheme)

        form = self.form_class()(
            MultiValueDict({"keywords_0": [other.uri]}), instance=note
        )
        assert form.is_valid(), form.errors
        form.save()

        kept = {first.uri, second.uri} - {shown}
        assert set(note.keywords.values_list("uri", flat=True)) == kept | {other.uri}


@pytest.mark.django_db
class TestConceptsByVocabularyRequiredBoxes:
    def setup_method(self):
        self.rocks = ConceptSchemeFactory(name="Rock type")
        self.minerals = ConceptSchemeFactory(name="Mineral")
        self.rock = RecordFactory(scheme=self.rocks)
        self.mineral = RecordFactory(scheme=self.minerals)

    def form(self, data, required_box=True, **kwargs):
        rocks_box = ConceptChoiceField(required=required_box, **kwargs.pop("box", {}))

        class Form(forms.Form):
            keywords = ConceptsByVocabularyField(
                [self.rocks.uri, self.minerals.uri],
                fields={self.rocks.uri: rocks_box},
                **kwargs,
            )

        return Form(MultiValueDict(data))

    def codes(self, form):
        return [error.code for error in form.errors.as_data()["keywords"]]

    def test_a_required_box_makes_the_field_required_unless_told_otherwise(self):
        required = ConceptsByVocabularyField(
            [self.rocks.uri], fields={self.rocks.uri: ConceptChoiceField()}
        )
        optional = ConceptsByVocabularyField(
            [self.rocks.uri],
            fields={self.rocks.uri: ConceptChoiceField()},
            required=False,
        )

        assert required.required is True
        assert optional.required is False

    def test_an_empty_required_box_with_another_filled_names_the_box(self):
        form = self.form({"keywords_1": [self.mineral.uri]})

        assert not form.is_valid()
        [error] = form.errors.as_data()["keywords"]
        assert error.code == "box"
        assert error.params == {"box": "Rock type"}
        assert isinstance(error.message, Promise)
        assert "%(box)s" in str(error.message)

    def test_the_box_is_named_by_its_declared_label(self):
        form = self.form({"keywords_1": [self.mineral.uri]}, box={"label": "Main rock"})

        form.is_valid()

        assert form.errors.as_data()["keywords"][0].params == {"box": "Main rock"}

    def test_the_fields_own_incomplete_message_is_used_when_given(self):
        form = self.form(
            {"keywords_1": [self.mineral.uri]},
            box={"error_messages": {"incomplete": "Pick a rock."}},
        )

        form.is_valid()

        [error] = form.errors.as_data()["keywords"]
        assert (error.code, str(error.message)) == ("box", "Pick a rock.")

    def test_everything_empty_on_a_required_field_is_the_fields_own_error(self):
        form = self.form({})

        assert not form.is_valid()
        assert self.codes(form) == ["required"]

    def test_everything_empty_is_accepted_when_the_field_is_not_required(self):
        form = self.form({}, required=False)

        assert form.is_valid(), form.errors
        assert form.cleaned_data["keywords"] == []

    def test_a_filled_required_box_is_accepted(self):
        form = self.form({"keywords_0": [self.rock.uri]})

        assert form.is_valid(), form.errors
        assert form.cleaned_data["keywords"] == [self.rock]


@pytest.mark.django_db
class TestConceptsByVocabularyBoxErrors:
    ASSET = "controlled_vocabularies/js/concept-box-aria.js"

    def setup_method(self):
        self.rocks = ConceptSchemeFactory(name="Rock type")
        self.minerals = ConceptSchemeFactory(name="Mineral")
        self.rock = RecordFactory(scheme=self.rocks)
        self.mineral = RecordFactory(scheme=self.minerals, label="Quartz")

    def form(self, data, **kwargs):
        rocks_box = ConceptChoiceField(required=True, help_text="Pick one rock.")

        class Form(forms.Form):
            keywords = ConceptsByVocabularyField(
                [self.rocks.uri, self.minerals.uri],
                fields={self.rocks.uri: rocks_box},
                **kwargs,
            )

        form = Form(MultiValueDict(data))
        form.is_valid()
        return form

    def box(self, html, scheme):
        """Return the markup of one box."""
        parts = html.split('data-vocabulary="')[1:]
        return {part.split('"', 1)[0]: part for part in parts}[scheme.uri]

    def select_tag(self, box):
        start = box.index("<select")
        return box[start : box.index(">", start)]

    def demo_renderer(self):
        return forms.renderers.TemplatesSetting()

    def demo_html(self, data):
        templates = [
            {
                **settings.TEMPLATES[0],
                "DIRS": [Path(__file__).resolve().parent.parent / "demo" / "templates"],
            }
        ]
        with override_settings(TEMPLATES=templates):
            form = self.form(data)
            form.renderer = self.demo_renderer()
            return str(form["keywords"])

    def test_a_boxs_error_is_drawn_in_its_box_and_marks_the_box_invalid(self):
        form = self.form({"keywords_1": [self.mineral.uri]})

        html = str(form["keywords"])

        rocks = self.box(html, self.rocks)
        assert "data-invalid" in rocks.split(">", 1)[0]
        assert '<ul id="id_keywords_0_error"' in rocks
        minerals = self.box(html, self.minerals)
        assert "data-invalid" not in minerals.split(">", 1)[0]
        assert "_error" not in minerals

    def test_a_box_that_has_no_error_keeps_its_value(self):
        form = self.form({"keywords_1": [self.mineral.uri]})

        minerals = self.box(
            rendered_under_an_ambient_request(lambda: str(form["keywords"])),
            self.minerals,
        )

        assert "Quartz" in minerals

    def test_a_boxs_error_leaves_the_bound_fields_errors_and_stays_in_the_forms(self):
        form = self.form({"keywords_1": [self.mineral.uri]})

        assert [e.code for e in form["keywords"].errors.as_data()] == []
        assert [e.code for e in form.errors.as_data()["keywords"]] == ["box"]

    def test_a_boxs_own_clean_error_is_a_box_error(self):
        form = self.form({"keywords_0": ["urn:not-a-concept"]})

        assert form.errors.as_data()["keywords"][0].code == "box"
        assert form["keywords"].errors.as_data() == []
        assert "id_keywords_0_error" in str(form["keywords"])

    def test_an_error_about_the_whole_field_stays_with_the_field(self):
        form = self.form({})

        assert [e.code for e in form["keywords"].errors.as_data()] == ["required"]
        assert "data-invalid" not in str(form["keywords"])

    def test_the_demos_override_draws_the_error_list_too(self):
        html = self.demo_html({"keywords_1": [self.mineral.uri]})

        rocks = self.box(html, self.rocks)
        assert "data-invalid" in rocks.split(">", 1)[0]
        assert '<ul id="id_keywords_0_error"' in rocks

    def test_a_box_with_an_error_is_marked_invalid_and_described_by_both_texts(self):
        form = self.form({"keywords_1": [self.mineral.uri]})

        html = str(form["keywords"])

        rocks = self.select_tag(self.box(html, self.rocks))
        assert 'aria-invalid="true"' in rocks
        assert 'aria-describedby="id_keywords_0_error id_keywords_0_helptext"' in rocks
        minerals = self.select_tag(self.box(html, self.minerals))
        assert "aria-invalid" not in minerals

    def test_no_box_asks_the_browser_to_require_it(self):
        form = self.form({})

        assert form["keywords"].field.widget.use_required_attribute(None) is False
        assert " required" not in str(form["keywords"])

    def test_the_widget_ships_the_script_that_copies_the_aria_attributes(self):
        from django.contrib.staticfiles.finders import find

        widget = ConceptsByVocabularyField([self.rocks.uri]).widget

        assert find(self.ASSET) is not None
        assert self.ASSET in widget.media._js


# Each test mirrors ModelAdmin: wrap the field's own widget, then assign the wrapper
# back.
class TestConceptFieldDeclinesTheAdminWrapper:
    def test_a_concept_field_unwraps_a_related_field_widget_wrapper_to_its_own_widget(
        self,
    ):
        model_field = Sample._meta.get_field("mineral")
        field = ConceptChoiceField(model_field=model_field, required=False)
        original_widget = field.widget
        wrapper = RelatedFieldWidgetWrapper(
            field.widget, model_field.remote_field, AdminSite()
        )

        field.widget = wrapper

        assert field.widget is original_widget
        assert field.widget.model_field is model_field

    def test_a_concept_field_holds_an_ordinary_widget_as_given(self):
        model_field = Sample._meta.get_field("mineral")
        field = ConceptChoiceField(model_field=model_field, required=False)
        ordinary_widget = forms.TextInput()

        field.widget = ordinary_widget

        assert field.widget is ordinary_widget

    def test_a_multi_concept_field_unwraps_a_related_field_widget_wrapper_to_its_own_widget(
        self,
    ):
        model_field = Outcrop._meta.get_field("minerals")
        field = MultiConceptChoiceField(model_field=model_field, required=False)
        original_widget = field.widget
        wrapper = RelatedFieldWidgetWrapper(
            field.widget, model_field.remote_field, AdminSite()
        )

        field.widget = wrapper

        assert field.widget is original_widget
        assert field.widget.model_field is model_field

    def test_a_multi_concept_field_holds_an_ordinary_widget_as_given(self):
        model_field = Outcrop._meta.get_field("minerals")
        field = MultiConceptChoiceField(model_field=model_field, required=False)
        ordinary_widget = forms.SelectMultiple()

        field.widget = ordinary_widget

        assert field.widget is ordinary_widget


# The listener in concept-inline.js is browser behaviour, so these tests check only that
# it ships.
class TestConceptWidgetsShipTheInlineInitialisationScript:
    ASSET = "controlled_vocabularies/js/concept-inline.js"

    def test_the_asset_is_discoverable_as_a_static_file(self):
        from django.contrib.staticfiles.finders import find

        assert find(self.ASSET) is not None

    def test_the_concept_widget_declares_the_asset_in_its_media(self):
        widget = ConceptChoiceField(
            model_field=Sample._meta.get_field("mineral"), required=False
        ).widget

        assert self.ASSET in widget.media._js

    def test_the_concepts_widget_declares_the_asset_in_its_media(self):
        widget = MultiConceptChoiceField(
            model_field=Outcrop._meta.get_field("minerals"), required=False
        ).widget

        assert self.ASSET in widget.media._js


class TestFormsI18nSweep:
    def test_module_carries_no_bare_user_visible_literal(self):
        source = Path(inspect.getfile(forms_module)).read_text()
        visitor = visit_fields_checks_source(source)
        assert visitor.bare_literals == [], (
            f"{forms_module.__name__} passes a bare, untranslated literal to a user-visible sink: {visitor.bare_literals}"
        )
        assert visitor.positional_placeholders == [], (
            f"{forms_module.__name__} passes a positional placeholder to a translation call: "
            f"{visitor.positional_placeholders}"
        )


class TestMissingRouteMessage:
    def test_missing_route_message_is_a_lazy_translation(self):
        assert isinstance(forms_module.MISSING_ROUTE_MESSAGE, Promise), (
            "MISSING_ROUTE_MESSAGE is not lazily translatable"
        )
