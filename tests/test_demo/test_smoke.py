"""Tests for the assertion logic in demo.smoke."""

import pytest
from django.core.management import call_command
from django.urls import reverse
from django.utils import translation

from controlled_vocabularies.models import ConceptScheme
from demo import smoke
from demo.management.commands.seed_demo import Command as SeedDemoCommand
from demo.smoke import (
    AUTHORED_COLLECTION,
    AUTHORED_CONCEPT,
    AUTHORED_CONCEPT_COUNT,
    AUTHORED_CONCEPT_SHORT_FORM,
    AUTHORED_NAME,
    AUTHORED_RELATED_CONCEPT_SHORT_FORM,
    ENGLISH_FALLBACK_DEFINITION,
    GERMAN_SCOPE_NOTE,
    HIDDEN_LABEL_SEARCH_TERM,
    IMPORTED_NAME,
    VOCABULARY_CONCEPT,
    SmokeCheckFailed,
    check_authored_vocabulary_page,
    check_collection_page,
    check_concept_page,
    check_concept_page_in_a_second_language,
    check_concept_search,
    check_list,
    check_search,
    check_vocabulary_page,
    extract_vocabulary_url,
)


@pytest.fixture
def seeded_list_response(client, db):
    call_command(SeedDemoCommand())
    list_url = reverse("controlled_vocabularies_ui:vocabulary-list")
    response = client.get(list_url)
    return list_url, response


class TestCheckList:
    def test_passes_against_the_real_seeded_list(self, seeded_list_response):
        list_url, response = seeded_list_response

        check_list(list_url, response.status_code, response.content.decode())

    def test_fails_when_a_seeded_vocabulary_did_not_load(self, seeded_list_response):
        list_url, response = seeded_list_response
        body = response.content.decode().replace(IMPORTED_NAME, "")

        with pytest.raises(SmokeCheckFailed):
            check_list(list_url, response.status_code, body)

    def test_fails_when_a_concept_count_is_missing_from_the_page(
        self, seeded_list_response
    ):
        list_url, response = seeded_list_response
        body = response.content.decode().replace(
            f"{AUTHORED_CONCEPT_COUNT} concept", ""
        )

        with pytest.raises(SmokeCheckFailed):
            check_list(list_url, response.status_code, body)

    def test_fails_on_a_non_200_status(self, seeded_list_response):
        list_url, response = seeded_list_response

        with pytest.raises(SmokeCheckFailed):
            check_list(list_url, 500, response.content.decode())


@pytest.mark.django_db
class TestCheckSearch:
    def test_passes_when_a_search_narrows_to_one_vocabulary(self, client):
        call_command(SeedDemoCommand())
        search_url = reverse("controlled_vocabularies_ui:vocabulary-list") + "?q=DCMI"

        response = client.get(search_url)

        check_search(search_url, response.status_code, response.content.decode())

    def test_fails_when_the_search_does_not_narrow(self, client):
        # The unsearched list carries both names, so this exercises the half of
        # check_search that requires the other vocabulary to be excluded.
        call_command(SeedDemoCommand())
        list_url = reverse("controlled_vocabularies_ui:vocabulary-list")

        response = client.get(list_url)

        with pytest.raises(SmokeCheckFailed):
            check_search(list_url, response.status_code, response.content.decode())


class TestExtractVocabularyUrl:
    def test_extracts_the_href_of_the_anchor_naming_the_vocabulary(self):
        body = '<a href="/browse/dcmi-type-vocabulary/">DCMI Type Vocabulary</a>'

        assert (
            extract_vocabulary_url(body, IMPORTED_NAME)
            == "/browse/dcmi-type-vocabulary/"
        )

    def test_fails_when_no_link_names_the_vocabulary(self):
        with pytest.raises(SmokeCheckFailed):
            extract_vocabulary_url("<p>Nothing here names it.</p>", IMPORTED_NAME)


@pytest.fixture
def seeded_vocabulary_page_response(client, db):
    call_command(SeedDemoCommand())
    slug = ConceptScheme.objects.get(pref_label=IMPORTED_NAME).slug
    url = reverse("controlled_vocabularies_ui:vocabulary-detail", kwargs={"slug": slug})
    response = client.get(url)
    return url, response


class TestCheckVocabularyPage:
    def test_passes_against_the_real_seeded_page(self, seeded_vocabulary_page_response):
        url, response = seeded_vocabulary_page_response

        check_vocabulary_page(url, response.status_code, response.content.decode())

    def test_fails_when_the_seeded_concept_did_not_load(
        self, seeded_vocabulary_page_response
    ):
        url, response = seeded_vocabulary_page_response
        body = response.content.decode().replace(VOCABULARY_CONCEPT, "")

        with pytest.raises(SmokeCheckFailed):
            check_vocabulary_page(url, response.status_code, body)

    def test_fails_on_a_non_200_status(self, seeded_vocabulary_page_response):
        url, response = seeded_vocabulary_page_response

        with pytest.raises(SmokeCheckFailed):
            check_vocabulary_page(url, 500, response.content.decode())


@pytest.mark.django_db
class TestCheckConceptSearch:
    def test_passes_when_a_search_by_hidden_label_narrows_to_one_concept(self, client):
        call_command(SeedDemoCommand())
        slug = ConceptScheme.objects.get(pref_label=IMPORTED_NAME).slug
        detail_url = reverse(
            "controlled_vocabularies_ui:vocabulary-detail", kwargs={"slug": slug}
        )
        search_url = f"{detail_url}?q={HIDDEN_LABEL_SEARCH_TERM}"

        response = client.get(search_url)

        check_concept_search(
            search_url, response.status_code, response.content.decode()
        )

    def test_fails_when_the_search_does_not_narrow(self, client):
        # The unsearched page carries both concepts, so this exercises the half of
        # check_concept_search that requires the other concept to be excluded.
        call_command(SeedDemoCommand())
        slug = ConceptScheme.objects.get(pref_label=IMPORTED_NAME).slug
        detail_url = reverse(
            "controlled_vocabularies_ui:vocabulary-detail", kwargs={"slug": slug}
        )

        response = client.get(detail_url)

        with pytest.raises(SmokeCheckFailed):
            check_concept_search(
                detail_url, response.status_code, response.content.decode()
            )

    def test_fails_when_the_matching_concept_did_not_load(self, client):
        call_command(SeedDemoCommand())
        slug = ConceptScheme.objects.get(pref_label=IMPORTED_NAME).slug
        detail_url = reverse(
            "controlled_vocabularies_ui:vocabulary-detail", kwargs={"slug": slug}
        )
        search_url = f"{detail_url}?q={HIDDEN_LABEL_SEARCH_TERM}"

        response = client.get(search_url)
        body = response.content.decode().replace(VOCABULARY_CONCEPT, "")

        with pytest.raises(SmokeCheckFailed):
            check_concept_search(search_url, response.status_code, body)


def seeded_pages(client):
    """Seed the demo and fetch the pages the walk checks after the vocabulary list.

    Args:
        client: The test client.

    Returns:
        A dict of ``(url, response)`` pairs keyed by ``authored``, ``concept``,
        ``concept_de`` and ``collection``.
    """
    call_command(SeedDemoCommand())
    list_body = client.get(reverse("controlled_vocabularies_ui:vocabulary-list"))
    authored_url = extract_vocabulary_url(list_body.content.decode(), AUTHORED_NAME)
    authored = client.get(authored_url)
    authored_body = authored.content.decode()
    concept_url = extract_vocabulary_url(authored_body, AUTHORED_CONCEPT)
    collection_url = extract_vocabulary_url(authored_body, AUTHORED_COLLECTION)
    with translation.override("de"):
        concept_de = client.get(concept_url)
    return {
        "authored": (authored_url, authored),
        "concept": (concept_url, client.get(concept_url)),
        "concept_de": (concept_url, concept_de),
        "collection": (collection_url, client.get(collection_url)),
    }


# Each check, the page it reads, and one thing its page must carry that, once removed,
# makes it fail.
WALK_CHECKS = [
    pytest.param(
        check_authored_vocabulary_page, "authored", AUTHORED_CONCEPT, id="authored"
    ),
    pytest.param(
        check_concept_page,
        "concept",
        AUTHORED_RELATED_CONCEPT_SHORT_FORM,
        id="concept-narrower",
    ),
    pytest.param(check_concept_page, "concept", AUTHORED_COLLECTION, id="concept-set"),
    pytest.param(
        check_concept_page_in_a_second_language,
        "concept_de",
        GERMAN_SCOPE_NOTE,
        id="german-note",
    ),
    pytest.param(
        check_concept_page_in_a_second_language,
        "concept_de",
        ENGLISH_FALLBACK_DEFINITION,
        id="english-fallback",
    ),
    pytest.param(
        check_collection_page,
        "collection",
        AUTHORED_CONCEPT_SHORT_FORM,
        id="collection",
    ),
]


@pytest.mark.django_db
class TestTheLiveWalksOtherChecks:
    @pytest.mark.parametrize(("check", "page", "needed"), WALK_CHECKS)
    def test_each_check_passes_against_the_real_seeded_page(
        self, client, check, page, needed
    ):
        url, response = seeded_pages(client)[page]

        check(url, response.status_code, response.content.decode())

    @pytest.mark.parametrize(("check", "page", "needed"), WALK_CHECKS)
    def test_each_check_fails_when_what_the_seed_provides_is_missing(
        self, client, check, page, needed
    ):
        url, response = seeded_pages(client)[page]
        body = response.content.decode()
        assert needed in body

        with pytest.raises(SmokeCheckFailed):
            check(url, response.status_code, body.replace(needed, ""))

    @pytest.mark.parametrize(
        ("check", "page"),
        [
            (check_authored_vocabulary_page, "authored"),
            (check_concept_page, "concept"),
            (check_concept_page_in_a_second_language, "concept_de"),
            (check_collection_page, "collection"),
        ],
    )
    def test_each_check_fails_on_a_non_200_status(self, client, check, page):
        url, response = seeded_pages(client)[page]

        with pytest.raises(SmokeCheckFailed):
            check(url, 500, response.content.decode())


@pytest.fixture
def served_by_the_test_client(client, monkeypatch):
    """Answer the walk's requests from the test client, as a running server would.

    Returns:
        The base address the walk is given.
    """
    base = "http://demo.test"

    def get(url, headers=None):
        # The test settings carry no locale middleware, so the language is activated here.
        language = (headers or {}).get("Accept-Language", "en")
        # The walk asks for the demo's mount point; the test URL configuration mounts the
        # pages elsewhere.
        path = url.removeprefix(base).replace(
            "/browse/", reverse("controlled_vocabularies_ui:vocabulary-list"), 1
        )
        with translation.override(language):
            response = client.get(path)
        return response.status_code, response.content.decode()

    monkeypatch.setattr(smoke, "get", get)
    return base


@pytest.mark.django_db
class TestMain:
    def test_a_walk_that_holds_exits_zero_and_says_ok(
        self, served_by_the_test_client, capsys
    ):
        call_command(SeedDemoCommand())
        capsys.readouterr()

        status = smoke.main(["smoke", served_by_the_test_client])

        assert status == 0
        assert capsys.readouterr().out.startswith("OK:")

    def test_a_failed_check_exits_one_naming_the_address_status_and_an_excerpt(
        self, served_by_the_test_client, capsys
    ):
        # Nothing is seeded, so the list does not carry the vocabularies.
        status = smoke.main(["smoke", served_by_the_test_client])

        captured = capsys.readouterr()
        assert status == 1
        assert captured.err.startswith("FAILED:")
        assert f"{served_by_the_test_client}/browse/ [200]" in captured.err
        assert "<html" in captured.err
