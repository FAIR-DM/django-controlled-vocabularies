"""Rendering an import report as translated terminal lines (FS-005 US-11)."""

from __future__ import annotations

from collections.abc import Collection, Iterator
from dataclasses import replace

from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext_lazy

from controlled_vocabularies.exchange.exceptions import (
    SkosImportError,
    SkosImportFailed,
)
from controlled_vocabularies.exchange.report import ImportReport
from controlled_vocabularies.models import ConceptScheme


class ReportRenderer:
    """Turn an :class:`ImportReport` into translated lines a curator reads at a terminal.

    Every count prints, because a count reading zero and a line silently missing mean
    different things to a reader.

    Args:
        report: The report to render.
        dry_run: Add a line stating that nothing was kept, so a dry run's counts are never
            mistaken for a completed import.
        verbosity: Django's ``--verbosity``. At 0 nothing prints.
        vocabularies: The URIs in the report that are vocabularies. They are counted on
            their own, so the record counts are of concepts and collections only.
    """

    @staticmethod
    def vocabulary_uris(report: ImportReport) -> set[str]:
        """Return which of the URIs a run created or updated are vocabularies.

        The report lists vocabularies and records together. Read this before a dry run's
        transaction is rolled back, while the vocabulary is still held.

        Args:
            report: The run's report.

        Returns:
            The URIs in ``created`` and ``updated`` that belong to a vocabulary.
        """
        return set(
            ConceptScheme.objects.filter(
                uri__in=[*report.created, *report.updated]
            ).values_list("uri", flat=True)
        )

    @staticmethod
    def refusal_message(
        exc: SkosImportError | SkosImportFailed, *, served: str | None, typed: str
    ) -> str:
        """Return a refused import as plain sentences, naming the address typed.

        A redirected address is read from where it was served, so the import names that
        address. An operator who typed a PURL is told about the address they typed
        (docs/adr/0006-a-document-identity-comes-from-where-it-was-published.md).

        Args:
            exc: The import's refusal.
            served: The address the document was served from, ``None`` for a local file.
            typed: The source as the operator gave it.

        Returns:
            One line per finding, or the refusal's message, with no list brackets.
        """
        if isinstance(exc, SkosImportFailed):
            findings = [
                replace(finding, subject=typed)
                if finding.subject == served
                else finding
                for finding in exc.report.fatal
            ]
            return "\n".join(finding.render() for finding in findings)
        message = "\n".join(exc.messages)
        if served is None:
            return message
        return message.replace(f"'{served}'", f"'{typed}'")

    def __init__(
        self,
        report: ImportReport,
        *,
        dry_run: bool = False,
        verbosity: int = 1,
        vocabularies: Collection[str] = (),
    ) -> None:
        self.report = report
        self.vocabularies = set(vocabularies)
        self.dry_run = dry_run
        self.verbosity = verbosity

    def render(self) -> Iterator[str]:
        """Yield the report's lines: the counts, each untouched record, then any notice.

        Yields:
            str: One translated line at a time, and none at all at ``--verbosity 0``.
        """
        # Django's contract for --verbosity 0 is no output. A refusal is unaffected, since
        # it is raised as a CommandError rather than rendered here.
        if self.verbosity == 0:
            return
        created = [uri for uri in self.report.created if uri not in self.vocabularies]
        updated = [uri for uri in self.report.updated if uri not in self.vocabularies]
        if len(created) < len(self.report.created):
            yield str(_("1 vocabulary created."))
        if len(updated) < len(self.report.updated):
            yield str(_("1 vocabulary updated."))
        yield str(
            ngettext_lazy(
                "%(count)d record created.",
                "%(count)d records created.",
                len(created),
            )
        ) % {"count": len(created)}
        yield str(
            ngettext_lazy(
                "%(count)d record updated.",
                "%(count)d records updated.",
                len(updated),
            )
        ) % {"count": len(updated)}
        yield str(
            ngettext_lazy(
                "%(count)d record absent from the source.",
                "%(count)d records absent from the source.",
                len(self.report.absent_from_source),
            )
        ) % {"count": len(self.report.absent_from_source)}
        # Left untouched, so they are named apart from anything the run did.
        for subject in self.report.absent_from_source:
            yield str(
                _("'%(subject)s' is present but no longer mentioned by the source.")
            ) % {"subject": subject}
        yield str(
            ngettext_lazy(
                "%(count)d record belonging to another vocabulary left untouched.",
                "%(count)d records belonging to another vocabulary left untouched.",
                len(self.report.held_elsewhere),
            )
        ) % {"count": len(self.report.held_elsewhere)}
        for subject in self.report.held_elsewhere:
            yield str(
                _("'%(subject)s' belongs to another vocabulary and was left untouched.")
            ) % {"subject": subject}
        if self.dry_run:
            yield str(_("This was a dry run: nothing was kept."))
