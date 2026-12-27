"""Tests for controlled_vocabularies.management.commands.import_skos."""

import importlib
import inspect
import os
import re
import socket
import tempfile
from io import StringIO
from pathlib import Path
from unittest import mock

import pytest
from django.apps import apps
from django.core.management import CommandError, call_command
from django.utils.functional import Promise

from controlled_vocabularies.exchange.report import FatalReason
from controlled_vocabularies.exchange.skos import import_skos
from controlled_vocabularies.management import sources
from controlled_vocabularies.management.commands import (
    import_skos as import_skos_command,
)
from controlled_vocabularies.management.commands.import_skos import Command
from controlled_vocabularies.models import ConceptScheme, Record
from tests.factories import RecordFactory, labelled
from tests.i18n_sweep import visit_management_source

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "skos"
SECURITY_FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "security"
ROCKS_URI = "http://example.org/rocks/"


class TestManagementPackageSkeleton:
    def test_management_package_is_importable(self):
        module = importlib.import_module("controlled_vocabularies.management")
        assert module.__file__ is not None

    def test_management_commands_package_is_importable(self):
        module = importlib.import_module("controlled_vocabularies.management.commands")
        assert module.__file__ is not None


def count_lines(output: str) -> list[int]:
    """Read the leading integer of every count line: created first, updated second."""
    return [
        int(match.group().strip())
        for line in output.splitlines()
        if (match := re.match(r"\s*\d+", line))
    ]


class TestImportSkosCommandCreatesAndUpdates:
    def test_importing_into_an_empty_database_creates_the_vocabulary_and_names_the_count(
        self, db
    ):
        out = StringIO()
        call_command("import_skos", str(FIXTURES / "rocks.ttl"), stdout=out)
        scheme = ConceptScheme.objects.get(uri=ROCKS_URI)
        assert scheme.label("en") == "Rock types"
        assert Record.objects.filter(type=Record.Type.CONCEPT).count() == 5
        assert Record.objects.filter(type__in=Record.COLLECTION_TYPES).count() == 2
        output = out.getvalue()
        assert "1 vocabulary created." in output
        assert count_lines(output)[:3] == [1, 7, 0]

    def test_reimporting_the_same_file_updates_the_rows_in_place_and_reports_updates(
        self, db
    ):
        call_command("import_skos", str(FIXTURES / "rocks.ttl"), stdout=StringIO())
        keys_before = dict(Record.objects.values_list("uri", "pk"))
        scheme_pk = ConceptScheme.objects.get(uri=ROCKS_URI).pk
        out = StringIO()
        call_command("import_skos", str(FIXTURES / "rocks.ttl"), stdout=out)
        assert ConceptScheme.objects.filter(uri=ROCKS_URI).count() == 1
        assert dict(Record.objects.values_list("uri", "pk")) == keys_before
        assert ConceptScheme.objects.get(uri=ROCKS_URI).pk == scheme_pk
        output = out.getvalue()
        assert "1 vocabulary updated." in output
        assert count_lines(output)[:3] == [1, 0, 7]


class TestImportSkosCommandHelpIsTranslatable:
    def test_command_help_is_lazily_translatable_at_its_source(self):
        # The class attribute stays lazy. Only the parser's own copy is forced, in
        # create_parser, with the active language already set.
        assert isinstance(Command.help, Promise)

    def test_help_output_renders(self):
        # argparse lays help out through re.sub, which rejects a gettext_lazy proxy, so
        # a proxy left in the parser makes --help raise instead of print.
        parser = Command().create_parser("manage.py", "import_skos")
        rendered = parser.format_help()
        assert "--dry-run" in rendered
        assert "--format" in rendered

    def test_every_argument_help_reaches_the_parser_as_a_real_string(self):
        # Only this command's own arguments: Django's base arguments carry its plain-str
        # help.
        parser = Command().create_parser("manage.py", "import_skos")
        ours = {
            action.dest: action
            for action in parser._actions
            if action.dest in ("source", "format", "dry_run")
        }
        assert set(ours) == {"source", "format", "dry_run"}
        for dest, action in ours.items():
            assert action.help, f"{dest} has no help text"
            assert isinstance(action.help, str), (
                f"{dest} help reaches argparse as a proxy, which breaks --help"
            )
        assert isinstance(parser.description, str)


class TestImportSkosCommandRefusesABadPath:
    def test_a_missing_path_is_refused_naming_the_path_and_writes_nothing(self, db):
        missing = str(FIXTURES / "does-not-exist.ttl")
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", missing, stdout=StringIO())
        assert missing in str(exc_info.value)
        assert ConceptScheme.objects.count() == 0

    def test_a_missing_path_is_refused_in_one_plain_sentence(self, db):
        missing = str(FIXTURES / "does-not-exist.ttl")
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", missing, stdout=StringIO())
        assert str(exc_info.value) == f"'{missing}' could not be found."

    @pytest.mark.skipif(
        hasattr(os, "geteuid") and os.geteuid() == 0,
        reason="root ignores file permissions",
    )
    def test_an_unreadable_path_is_reported_distinctly_from_a_missing_one(
        self, db, tmp_path
    ):
        unreadable = tmp_path / "vocab.ttl"
        unreadable.write_bytes((FIXTURES / "rocks.ttl").read_bytes())
        unreadable.chmod(0o000)
        try:
            with pytest.raises(CommandError) as missing_exc:
                call_command(
                    "import_skos",
                    str(FIXTURES / "does-not-exist.ttl"),
                    stdout=StringIO(),
                )
            with pytest.raises(CommandError) as unreadable_exc:
                call_command("import_skos", str(unreadable), stdout=StringIO())
        finally:
            unreadable.chmod(0o644)
        assert str(missing_exc.value) != str(unreadable_exc.value)
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandFormatOption:
    def test_a_file_whose_extension_names_no_format_imports_when_format_is_given(
        self, db, tmp_path
    ):
        # Built under tmp_path so the fixtures directory walk never sweeps it.
        mystery = tmp_path / "vocab.mysteryext"
        mystery.write_bytes((FIXTURES / "rocks.ttl").read_bytes())
        call_command("import_skos", str(mystery), format="turtle", stdout=StringIO())
        assert ConceptScheme.objects.filter(uri=ROCKS_URI).exists()

    def test_the_same_file_without_format_is_refused(self, db, tmp_path):
        mystery = tmp_path / "vocab.mysteryext"
        mystery.write_bytes((FIXTURES / "rocks.ttl").read_bytes())
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", str(mystery), stdout=StringIO())
        assert str(mystery) in str(exc_info.value)
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandURLFailureModes:
    def test_an_unreachable_host_is_refused_naming_the_url(self, db):
        # A closed local socket: connecting to it fails immediately with "connection
        # refused" — a local failure, not a real network call.
        closed = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        closed.bind(("127.0.0.1", 0))
        port = closed.getsockname()[1]
        closed.close()
        url = f"http://127.0.0.1:{port}/vocab.ttl"
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", url, stdout=StringIO())
        assert url in str(exc_info.value)
        assert ConceptScheme.objects.count() == 0

    def test_a_non_2xx_status_is_refused_naming_the_url(self, db, http_stub):
        http_stub.set_response("/vocab.ttl", status=500, body=b"boom")
        url = http_stub.url + "/vocab.ttl"
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", url, stdout=StringIO())
        assert url in str(exc_info.value)
        assert ConceptScheme.objects.count() == 0

    def test_an_html_body_fails_as_unreadable_content_not_an_empty_vocabulary(
        self, db, http_stub
    ):
        http_stub.set_response(
            "/vocab.ttl",
            status=200,
            body=b"<html><body>Not a vocabulary</body></html>",
            content_type="text/html",
        )
        url = http_stub.url + "/vocab.ttl"
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", url, stdout=StringIO())
        assert url in str(exc_info.value)
        assert ConceptScheme.objects.count() == 0

    def test_a_connection_that_never_answers_fails_on_a_timeout_rather_than_hanging(
        self, db, hanging_socket, monkeypatch
    ):
        # The shipped timeout is set for real publishers, which is far longer than a
        # test should wait to prove the same behaviour.
        monkeypatch.setattr(sources, "TIMEOUT_SECONDS", 0.5)
        url = hanging_socket
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", url, stdout=StringIO())
        assert url in str(exc_info.value)
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandURLParity:
    RELATIVE_URIS_TURTLE = """
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

<>
    a skos:ConceptScheme ;
    skos:prefLabel "Relative vocabulary"@en ;
    skos:hasTopConcept <concept-a> .

<concept-a>
    a skos:Concept ;
    skos:inScheme <> ;
    skos:topConceptOf <> ;
    skos:prefLabel "Concept A"@en .
"""

    def test_a_url_import_and_a_disk_import_of_absolute_identifiers_produce_the_same_records_and_report(
        self, db, http_stub
    ):
        rocks_bytes = (FIXTURES / "rocks.ttl").read_bytes()
        http_stub.set_response(
            "/rocks.ttl", status=200, body=rocks_bytes, content_type="text/turtle"
        )

        url_out = StringIO()
        call_command("import_skos", http_stub.url + "/rocks.ttl", stdout=url_out)
        url_records = set(Record.objects.values_list("uri", flat=True))
        url_scheme_name = ConceptScheme.objects.get(uri=ROCKS_URI).pref_label
        url_report = url_out.getvalue()

        Record.objects.all().delete()
        ConceptScheme.objects.all().delete()

        disk_out = StringIO()
        call_command("import_skos", str(FIXTURES / "rocks.ttl"), stdout=disk_out)
        disk_records = set(Record.objects.values_list("uri", flat=True))
        disk_scheme_name = ConceptScheme.objects.get(uri=ROCKS_URI).pref_label

        assert url_records == disk_records
        assert url_scheme_name == disk_scheme_name
        assert url_report == disk_out.getvalue()

    def test_relative_identifiers_are_stored_under_the_stubs_address_not_a_file_path(
        self, db, http_stub
    ):
        http_stub.set_response(
            "/relative.ttl",
            status=200,
            body=self.RELATIVE_URIS_TURTLE.encode(),
            content_type="text/turtle",
        )
        scheme_uri = http_stub.url + "/relative.ttl"
        concept_uri = http_stub.url + "/concept-a"
        call_command("import_skos", scheme_uri, stdout=StringIO())
        assert ConceptScheme.objects.filter(uri=scheme_uri).exists()
        assert Record.objects.filter(uri=concept_uri).exists()
        assert not ConceptScheme.objects.filter(uri__startswith="file://").exists()
        assert not Record.objects.filter(uri__startswith="file://").exists()


class TestImportSkosCommandDryRun:
    # transactional_db, not db: under db the test's own transaction is rolled back at
    # the end, so a dry run that never rolled back would pass anyway
    # (docs/adr/0005-a-preview-is-the-real-operation-rolled-back.md).

    @staticmethod
    def snapshot() -> dict[str, list[dict[str, object]]]:
        """Return every row of every model this app defines, field values included.

        Returns:
            The rows of each model, keyed by the model's label.
        """
        return {
            model._meta.label: list(model.objects.order_by("pk").values())  # type: ignore[attr-defined]
            for model in apps.get_app_config("controlled_vocabularies").get_models()
        }

    def test_a_dry_run_against_a_populated_database_leaves_every_table_unchanged(
        self, transactional_db
    ):
        import_skos(FIXTURES / "rocks.ttl")
        before = self.snapshot()

        call_command(
            "import_skos",
            str(FIXTURES / "rocks_updated.ttl"),
            dry_run=True,
            stdout=StringIO(),
        )

        assert self.snapshot() == before

    def test_a_dry_run_of_a_new_vocabulary_against_an_empty_database_creates_nothing(
        self, transactional_db
    ):
        before = self.snapshot()

        call_command(
            "import_skos", str(FIXTURES / "rocks.ttl"), dry_run=True, stdout=StringIO()
        )

        assert self.snapshot() == before
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandDryRunFidelity:
    def test_a_dry_run_and_a_live_run_against_the_same_state_produce_equal_reports(
        self, transactional_db, monkeypatch
    ):
        import_skos(FIXTURES / "rocks.ttl")

        captured = []
        real_import_skos = import_skos_command.import_skos

        def spy(*args, **kwargs):
            report = real_import_skos(*args, **kwargs)
            captured.append(report)
            return report

        monkeypatch.setattr(import_skos_command, "import_skos", spy)

        call_command(
            "import_skos",
            str(FIXTURES / "rocks_updated.ttl"),
            dry_run=True,
            stdout=StringIO(),
        )
        dry_run_report = captured.pop()

        call_command(
            "import_skos", str(FIXTURES / "rocks_updated.ttl"), stdout=StringIO()
        )
        live_report = captured.pop()

        assert dry_run_report.created == live_report.created
        assert dry_run_report.updated == live_report.updated
        assert dry_run_report.absent_from_source == live_report.absent_from_source
        assert dry_run_report.fatal == live_report.fatal == []

    def test_a_refused_source_is_reported_as_refused_when_dry_run_and_still_exits_non_zero(
        self, transactional_db
    ):
        with pytest.raises(CommandError):
            call_command(
                "import_skos",
                str(FIXTURES / "no_scheme_declared.ttl"),
                dry_run=True,
                stdout=StringIO(),
            )
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandDryRunLine:
    def test_a_dry_run_prints_one_line_more_than_a_live_run_of_the_same_source(
        self, db
    ):
        dry_run_out = StringIO()
        call_command(
            "import_skos", str(FIXTURES / "rocks.ttl"), dry_run=True, stdout=dry_run_out
        )

        live_out = StringIO()
        call_command("import_skos", str(FIXTURES / "rocks.ttl"), stdout=live_out)

        dry_run_lines = dry_run_out.getvalue().splitlines()
        assert len(dry_run_lines) == len(live_out.getvalue().splitlines()) + 1


class TestImportSkosCommandRefusalPrintsEveryFatalFinding:
    def test_every_fatal_finding_prints_not_just_the_first(self, db, tmp_path):
        # A blank-node concept and a concept whose identifier uses a refused scheme,
        # beside an ordinary one that the refusal must roll back too.
        two_problems = tmp_path / "two_problems.ttl"
        two_problems.write_text(
            """
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

<http://example.org/mixed/>
    a skos:ConceptScheme ;
    skos:prefLabel "Mixed problems"@en .

<http://example.org/mixed/ordinary>
    a skos:Concept ;
    skos:inScheme <http://example.org/mixed/> ;
    skos:prefLabel "Ordinary"@en .

[]
    a skos:Concept ;
    skos:inScheme <http://example.org/mixed/> ;
    skos:prefLabel "Nameless"@en .

<javascript:alert(1)>
    a skos:Concept ;
    skos:inScheme <http://example.org/mixed/> ;
    skos:prefLabel "Refused"@en .
"""
        )
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", str(two_problems), stdout=StringIO())
        message = str(exc_info.value)
        findings = exc_info.value.__cause__.report.fatal
        assert len(findings) == 2
        for finding in findings:
            assert finding.render() in message
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0
        assert Record.objects.count() == 0


class TestImportSkosCommandNamesTheTypedAddressInARefusal:
    def test_a_redirect_to_a_document_declaring_no_vocabulary_names_the_typed_address(
        self, db, http_stub
    ):
        http_stub.set_response(
            "/purl",
            status=302,
            headers={"Location": http_stub.url + "/served.ttl"},
        )
        http_stub.set_response(
            "/served.ttl",
            body=(FIXTURES / "no_scheme_declared.ttl").read_bytes(),
            content_type="text/turtle",
        )
        typed = http_stub.url + "/purl"

        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", typed, format="turtle", stdout=StringIO())

        assert f"'{typed}'" in str(exc_info.value)
        assert "served.ttl" not in str(exc_info.value)


class TestImportSkosCommandRefusesAnUndeterminedVocabulary:
    def test_a_source_declaring_no_concept_scheme_is_refused_as_not_skos(self, db):
        with pytest.raises(CommandError) as exc_info:
            call_command(
                "import_skos",
                str(FIXTURES / "no_scheme_declared.ttl"),
                stdout=StringIO(),
            )
        findings = exc_info.value.__cause__.report.fatal
        assert [finding.reason for finding in findings] == [
            FatalReason.VOCABULARY_UNDETERMINED
        ]
        assert findings[0].render() in str(exc_info.value)
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0

    def test_an_empty_file_is_refused_rather_than_importing_an_empty_vocabulary(
        self, db, tmp_path
    ):
        empty = tmp_path / "empty.ttl"
        empty.write_text("")
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", str(empty), stdout=StringIO())
        findings = exc_info.value.__cause__.report.fatal
        assert [finding.reason for finding in findings] == [
            FatalReason.VOCABULARY_UNDETERMINED
        ]
        assert findings[0].render() in str(exc_info.value)
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0

    def test_a_graph_with_no_skos_content_is_refused_rather_than_importing_an_empty_vocabulary(
        self, db, tmp_path
    ):
        no_skos = tmp_path / "no_skos.ttl"
        no_skos.write_text(
            '@prefix dc: <http://purl.org/dc/elements/1.1/> .\n<http://example.org/thing> dc:title "Just a thing" .\n'
        )
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", str(no_skos), stdout=StringIO())
        findings = exc_info.value.__cause__.report.fatal
        assert [finding.reason for finding in findings] == [
            FatalReason.VOCABULARY_UNDETERMINED
        ]
        assert findings[0].render() in str(exc_info.value)
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandSafetyScanRefusalReachedFromBothSourceForms:
    def test_an_unsafe_rdf_xml_document_is_refused_from_a_path(self, db):
        with pytest.raises(CommandError) as exc_info:
            call_command(
                "import_skos",
                str(SECURITY_FIXTURES / "entity_bomb.rdf"),
                stdout=StringIO(),
            )
        assert "e0" in str(exc_info.value)
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0

    def test_an_unsafe_rdf_xml_document_is_refused_from_a_url(self, db, http_stub):
        body = (SECURITY_FIXTURES / "entity_bomb.rdf").read_bytes()
        http_stub.set_response(
            "/entity_bomb.rdf",
            status=200,
            body=body,
            content_type="application/rdf+xml",
        )
        url = http_stub.url + "/entity_bomb.rdf"
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", url, stdout=StringIO())
        assert "e0" in str(exc_info.value)
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0

    def test_an_unsafe_json_ld_document_is_refused_from_a_path(self, db):
        with pytest.raises(CommandError) as exc_info:
            call_command(
                "import_skos",
                str(SECURITY_FIXTURES / "remote_context_string.jsonld"),
                stdout=StringIO(),
            )
        assert "http://127.0.0.1:1/x.json" in str(exc_info.value)
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0

    def test_an_unsafe_json_ld_document_is_refused_from_a_url(self, db, http_stub):
        body = (SECURITY_FIXTURES / "remote_context_string.jsonld").read_bytes()
        http_stub.set_response(
            "/remote_context_string.jsonld",
            status=200,
            body=body,
            content_type="application/ld+json",
        )
        url = http_stub.url + "/remote_context_string.jsonld"
        with pytest.raises(CommandError) as exc_info:
            call_command("import_skos", url, stdout=StringIO())
        assert "http://127.0.0.1:1/x.json" in str(exc_info.value)
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandSurfacesAnAmbiguousVocabularyRefusalUnchanged:
    def test_a_source_declaring_more_than_one_concept_scheme_is_refused_unchanged(
        self, db
    ):
        with pytest.raises(CommandError) as exc_info:
            call_command(
                "import_skos", str(FIXTURES / "two_vocabularies.ttl"), stdout=StringIO()
            )
        message = str(exc_info.value)
        assert "http://example.org/alpha/" in message
        assert "http://example.org/beta/" in message
        assert exc_info.value.returncode != 0
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandExitsZeroOnACompletedRun:
    # call_command bypasses run_from_argv, the one call site that turns a refusal's
    # returncode into sys.exit, so these go through run_from_argv, the real command-line
    # entry point.

    def test_a_completed_run_exits_zero(self, db):
        command = Command(stdout=StringIO())
        with mock.patch("sys.exit") as mock_exit:
            command.run_from_argv(
                ["manage.py", "import_skos", str(FIXTURES / "rocks.ttl")]
            )
        mock_exit.assert_not_called()
        assert Record.objects.filter(uri="http://example.org/rocks/granite").exists()

    def test_a_completed_run_that_leaves_records_absent_from_the_source_exits_zero(
        self, db
    ):
        call_command("import_skos", str(FIXTURES / "rocks.ttl"), stdout=StringIO())
        absent = RecordFactory(scheme=ConceptScheme.objects.get(uri=ROCKS_URI))
        command = Command(stdout=StringIO())
        with mock.patch("sys.exit") as mock_exit:
            command.run_from_argv(
                ["manage.py", "import_skos", str(FIXTURES / "rocks.ttl")]
            )
        mock_exit.assert_not_called()
        assert Record.objects.filter(pk=absent.pk).exists()

    def test_a_refused_run_exits_non_zero_through_the_same_call_site(self, db):
        # The counterpart that gives assert_not_called above its meaning.
        command = Command(stdout=StringIO(), stderr=StringIO())
        with mock.patch("sys.exit") as mock_exit:
            command.run_from_argv(
                ["manage.py", "import_skos", str(FIXTURES / "no_scheme_declared.ttl")]
            )
        mock_exit.assert_called_once()
        assert mock_exit.call_args.args[0] != 0
        assert ConceptScheme.objects.count() == 0


class TestImportSkosCommandNamesRecordsHeldElsewhere:
    def test_each_record_left_untouched_for_another_vocabulary_is_named(
        self, db, tmp_path
    ):
        RecordFactory(uri="http://a.org/granite", data=labelled("Granite"))
        RecordFactory(uri="http://a.org/basalt", data=labelled("Basalt"))
        path = tmp_path / "maps.ttl"
        path.write_text(
            "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .\n"
            "<http://b.org/vocab> a skos:ConceptScheme ;\n"
            '    skos:prefLabel "B"@en .\n'
            "<http://b.org/rock> a skos:Concept ; "
            "skos:inScheme <http://b.org/vocab> ;\n"
            '    skos:prefLabel "Rock"@en .\n'
            "<http://a.org/granite> a skos:Concept ;\n"
            "    skos:inScheme <http://a.org/vocab> ;\n"
            '    skos:prefLabel "Granit"@de .\n'
            "<http://a.org/basalt> a skos:Concept ;\n"
            "    skos:inScheme <http://a.org/vocab> ;\n"
            '    skos:prefLabel "Basalt"@de .\n'
        )
        out = StringIO()

        call_command("import_skos", str(path), stdout=out)

        lines = out.getvalue().splitlines()
        for held in ("http://a.org/granite", "http://a.org/basalt"):
            assert [line for line in lines if held in line]
        assert not [line for line in lines if "http://b.org/rock" in line]


class TestImportSkosCommandRemovesTheFetchedTemporaryFile:
    # The resolver's own cleanup tests call cleanup() themselves, so only these prove
    # the command's finally block does. The success path leaks on a misplaced call, the
    # raise path only when the finally is lost. Temporary files are redirected into
    # tmp_path, so what is left in it is what the command failed to remove.

    def test_a_completed_url_import_leaves_no_temporary_file(
        self, db, http_stub, monkeypatch, tmp_path
    ):
        monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
        http_stub.set_response(
            "/rocks.ttl",
            status=200,
            body=(FIXTURES / "rocks.ttl").read_bytes(),
            content_type="text/turtle",
        )
        call_command("import_skos", http_stub.url + "/rocks.ttl", stdout=StringIO())
        assert ConceptScheme.objects.filter(uri=ROCKS_URI).exists()
        assert list(tmp_path.iterdir()) == []

    def test_a_refused_url_import_leaves_no_temporary_file(
        self, db, http_stub, monkeypatch, tmp_path
    ):
        # The fetch succeeds and the import is what fails, so the file exists at the
        # moment the refusal is raised: the case a cleanup outside the finally would
        # leak.
        monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
        http_stub.set_response(
            "/vocab.ttl",
            status=200,
            body=b"<html><body>Not found</body></html>",
            content_type="text/turtle",
        )
        with pytest.raises(CommandError):
            call_command("import_skos", http_stub.url + "/vocab.ttl", stdout=StringIO())
        assert list(tmp_path.iterdir()) == []

    def test_a_local_path_import_deletes_nothing(self, db, tmp_path):
        # The file the operator named is theirs, not a temporary the command may remove.
        named = tmp_path / "rocks.ttl"
        named.write_bytes((FIXTURES / "rocks.ttl").read_bytes())
        call_command("import_skos", str(named), stdout=StringIO())
        assert named.exists()


class TestImportSkosCommandI18nSweep:
    def test_every_output_string_is_translatable_with_named_placeholders(self):
        source = Path(inspect.getfile(import_skos_command)).read_text()
        visitor = visit_management_source(source)
        assert visitor.positional_placeholders == [], (
            f"{import_skos_command.__name__} passes a positional placeholder to a translation call: "
            f"{visitor.positional_placeholders}"
        )
        assert visitor.bare_literals == [], (
            f"{import_skos_command.__name__} passes a bare, untranslated literal to an output sink: {visitor.bare_literals}"
        )


class TestManagementI18nVisitorCatchesAViolation:
    def test_catches_a_positional_placeholder_in_a_translation_call(self):
        visitor = visit_management_source(
            'from django.utils.translation import gettext_lazy as _\n_("%s changed")\n'
        )
        assert visitor.positional_placeholders == ["%s changed"]

    def test_catches_a_bare_literal_raised_as_a_command_error(self):
        visitor = visit_management_source(
            "from django.core.management.base import CommandError\nraise CommandError('boom')\n"
        )
        assert visitor.bare_literals == ["boom"]

    def test_catches_a_bare_literal_written_to_stdout(self):
        visitor = visit_management_source("self.stdout.write('boom')\n")
        assert visitor.bare_literals == ["boom"]

    def test_catches_a_bare_literal_as_an_argument_help(self):
        visitor = visit_management_source("parser.add_argument('--x', help='boom')\n")
        assert visitor.bare_literals == ["boom"]

    def test_catches_a_bare_literal_as_the_command_help_attribute(self):
        visitor = visit_management_source(
            "class Command(BaseCommand):\n    help = 'boom'\n"
        )
        assert visitor.bare_literals == ["boom"]

    def test_catches_a_bare_literal_yielded_as_a_rendered_line(self):
        visitor = visit_management_source("def render():\n    yield 'boom'\n")
        assert visitor.bare_literals == ["boom"]

    def test_does_not_flag_a_named_placeholder_or_a_translated_sink(self):
        visitor = visit_management_source(
            "from django.utils.translation import gettext_lazy as _\n"
            "from django.core.management.base import CommandError\n"
            "raise CommandError(str(_(\"'%(file)s' is fine.\")) % {'file': 'x'})\n"
        )
        assert visitor.positional_placeholders == []
        assert visitor.bare_literals == []
