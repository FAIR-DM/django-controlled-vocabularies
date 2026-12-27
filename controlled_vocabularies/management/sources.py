"""Classifying a command source and fetching it when it is a URL.

Specified in FS-005 US-9 and FS-007 US-5.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from http import HTTPStatus
from http.client import HTTPResponse
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import (
    HTTPDefaultErrorHandler,
    HTTPErrorProcessor,
    HTTPHandler,
    HTTPRedirectHandler,
    HTTPSHandler,
    OpenerDirector,
    Request,
    UnknownHandler,
)

import rdflib.util
from django.core.management.base import CommandError
from django.utils.translation import gettext_lazy as _

URL_PREFIXES = ("http://", "https://")

# rdflib.util.guess_format knows nothing about media types.
CONTENT_TYPE_SERIALIZATIONS = {
    "text/turtle": "turtle",
    "application/rdf+xml": "xml",
    "application/ld+json": "json-ld",
}

# Sent with a fetch, so an address that serves several representations, as a vocabulary's
# own URI often does, answers with one the importer reads rather than its HTML page. The
# trailing */* keeps a server that negotiates strictly from refusing a file it serves as text.
ACCEPT = "text/turtle, application/rdf+xml;q=0.9, application/ld+json;q=0.8, */*;q=0.1"

# Sent instead for an address that names a file: it has one representation, and a server that
# negotiates on Accept may treat the address as a resource and look for the file beneath it.
ACCEPT_NAMED_FILE = "*/*"

# Neither is configurable: they bound what the remote server chooses, sized for real
# published vocabularies (tens of megabytes, seconds to first byte), not for test fixtures
# (docs/adr/0007-outbound-fetches-are-restricted-by-removing-handlers.md).
TIMEOUT_SECONDS = 30
CHUNK_SIZE = 64 * 1024
MAX_RESPONSE_BYTES = 50 * 1024 * 1024  # 50 MiB

# A server trickling one byte every few seconds resets the read timeout forever and never
# nears the byte ceiling, so the transfer also has a total deadline (docs/adr/0007-outbound-fetches-are-restricted-by-removing-handlers.md).
MAX_TOTAL_SECONDS = 600  # 10 minutes

# Built by hand, not with build_opener, which merges FTPHandler and other default handlers
# back in. UnknownHandler and HTTPDefaultErrorHandler make an unhandled scheme or a non-2xx
# status raise instead of open() returning None (docs/adr/0007-outbound-fetches-are-restricted-by-removing-handlers.md).
OPENER = OpenerDirector()
for handler_class in (
    HTTPHandler,
    HTTPSHandler,
    HTTPRedirectHandler,
    HTTPErrorProcessor,
    UnknownHandler,
    HTTPDefaultErrorHandler,
):
    OPENER.add_handler(handler_class())


@dataclass
class ResolvedSource:
    """What :class:`SourceResolver` hands the importer.

    Attributes:
        path: The local path to read.
        base_uri: The address a fetched document was served from, or ``None`` for a local
            path, which keeps ``from_file``'s own defaults.
        serialization: The serialization to read it as, or ``None`` for a local path with
            none named.
    """

    path: str
    base_uri: str | None
    serialization: str | None


@dataclass
class Fetched:
    """A document fetched to a temporary file.

    Attributes:
        path: The temporary file holding the body.
        content_type: The response's media type, if it named one.
        final_url: The address the document was served from, which differs from the one
            typed whenever a redirect was followed.
    """

    path: Path
    content_type: str | None
    final_url: str


class TransferFailed(CommandError):
    """A response began but its body could not be read in full or in time."""


@dataclass
class CachedCopy:
    """A fetched document kept by :class:`SourceCache`.

    Attributes:
        path: The file holding the body.
        content_type: The media type it was served with, if any.
        final_url: The address it was served from.
        etag: The ``ETag`` it was served with, if any.
        last_modified: The ``Last-Modified`` it was served with, if any.
        checked_at: When the server last sent it or confirmed it unchanged.
    """

    path: Path
    content_type: str | None
    final_url: str
    etag: str | None
    last_modified: str | None
    checked_at: datetime

    def conditional_headers(self) -> dict[str, str]:
        """Return the headers that ask the server whether this copy has changed."""
        headers = {}
        if self.etag:
            headers["If-None-Match"] = self.etag
        if self.last_modified:
            headers["If-Modified-Since"] = self.last_modified
        return headers

    def fetched(self) -> Fetched:
        """Return this copy in the form a fresh fetch takes."""
        return Fetched(
            path=self.path, content_type=self.content_type, final_url=self.final_url
        )


class SourceCache:
    """The documents ``sync_vocabularies`` fetched, kept between runs by address.

    Each address has a body file and a metadata file, named by a hash of the
    address. Both are written to a temporary file first and moved into place, so a
    run reading the directory alongside another never sees half a file.

    Args:
        directory: Where the copies are kept. It is created on first use.
    """

    def __init__(self, directory: str | os.PathLike[str]) -> None:
        self.directory = Path(directory)

    def paths(self, source: str) -> tuple[Path, Path]:
        """Return the body and metadata files for an address."""
        key = hashlib.sha256(source.encode()).hexdigest()
        return self.directory / f"{key}.body", self.directory / f"{key}.json"

    def get(self, source: str) -> CachedCopy | None:
        """Return the copy kept for an address.

        Args:
            source: The address it was fetched from.

        Returns:
            The copy, or ``None`` when none is kept or its files cannot be read.
        """
        body, meta = self.paths(source)
        try:
            data = json.loads(meta.read_text())
            checked_at = datetime.fromisoformat(data["checked_at"])
            final_url = data["final_url"]
        except (OSError, ValueError, KeyError, TypeError):
            return None
        if not body.is_file():
            return None
        return CachedCopy(
            path=body,
            content_type=data.get("content_type"),
            final_url=final_url,
            etag=data.get("etag"),
            last_modified=data.get("last_modified"),
            checked_at=checked_at,
        )

    def temporary_file(self) -> tuple[int, str]:
        """Open a temporary file in the cache directory, creating it if needed.

        Returns:
            What :func:`tempfile.mkstemp` returns.
        """
        self.directory.mkdir(parents=True, exist_ok=True)
        return tempfile.mkstemp(dir=self.directory, suffix=".part")

    def store(self, source: str, copy: CachedCopy) -> Path:
        """Keep a copy for an address, replacing any kept before.

        Args:
            source: The address it was fetched from.
            copy: The copy. Its file is moved into the cache unless it is already there.

        Returns:
            The file now holding the body.
        """
        body, meta = self.paths(source)
        if copy.path != body:
            os.replace(copy.path, body)
        fd, name = self.temporary_file()
        with os.fdopen(fd, "w") as tmp:
            json.dump(
                {
                    "content_type": copy.content_type,
                    "final_url": copy.final_url,
                    "etag": copy.etag,
                    "last_modified": copy.last_modified,
                    "checked_at": copy.checked_at.isoformat(),
                },
                tmp,
            )
        os.replace(name, meta)
        return body


@dataclass
class Fallback:
    """Why a cached copy was imported in place of a fresh fetch.

    Attributes:
        reason: The error the fetch failed with.
        checked_at: When the server last sent the copy or confirmed it unchanged.
    """

    reason: str
    checked_at: datetime


class SourceResolver:
    """Classify a command's ``source`` and, for a URL, fetch it into a local file.

    Args:
        source: The raw ``source`` argument: a local path or an http(s) URL.
        serialization: The serialization named with ``--format``, if any.
        cache: Where to keep fetched documents between runs, if anywhere.
        refresh: Fetch afresh without consulting :attr:`cache`, then keep the
            result in it.

    Attributes:
        fallback: Set when the fetch failed and the cached copy was imported instead.
    """

    def __init__(
        self,
        source: str,
        *,
        serialization: str | None = None,
        cache: SourceCache | None = None,
        refresh: bool = False,
    ) -> None:
        self.source = source
        self.serialization = serialization
        self.cache = cache
        self.refresh = refresh
        self.temp_path: Path | None = None
        self.fallback: Fallback | None = None

    def classify(self) -> str:
        """Classify :attr:`source` as a URL or a path.

        A value starting ``http://`` or ``https://``, in any case, is a URL. Anything else is
        a path, unless its parsed scheme is longer than one character. A one-character scheme
        is a Windows drive letter such as ``C:``, not a protocol.

        Returns:
            ``"url"`` or ``"path"``.

        Raises:
            CommandError: The source names a scheme other than http or https.
        """
        if self.source.lower().startswith(URL_PREFIXES):
            return "url"
        scheme = urlsplit(self.source).scheme
        if len(scheme) <= 1:
            return "path"
        raise CommandError(
            str(
                _(
                    "'%(source)s' names a source this command does not support ('%(scheme)s' is not http or https)."
                )
            )
            % {"source": self.source, "scheme": scheme}
        )

    def resolve(self) -> ResolvedSource:
        """Classify :attr:`source` and, for a URL, fetch it and settle its serialization.

        The caller must call :meth:`cleanup` once done with the result, whether or not the
        import that follows succeeds.

        Returns:
            The local path to import, with the base URI and serialization
            a fetched document carries.
        """
        if self.classify() == "path":
            return ResolvedSource(
                path=self.source, base_uri=None, serialization=self.serialization
            )
        fetched = self.fetch()
        serialization = self.resolve_serialization(fetched)
        return ResolvedSource(
            path=str(fetched.path),
            base_uri=fetched.final_url,
            serialization=serialization,
        )

    def retrieval_error(self, exc: OSError) -> CommandError:
        """Build the one error for a retrieval that could not complete.

        Opening the connection and reading the body fail the same way from the operator's
        side, so both raise through here.

        Args:
            exc: The underlying failure.

        Returns:
            The error to raise.
        """
        return CommandError(
            str(_("'%(source)s' could not be retrieved: %(error)s"))
            % {"source": self.source, "error": exc}
        )

    def accept(self) -> str:
        """Choose the ``Accept`` header for :attr:`source`.

        Returns:
            :data:`ACCEPT_NAMED_FILE` when the address ends in an RDF file's extension,
            otherwise :data:`ACCEPT`.
        """
        if rdflib.util.guess_format(urlsplit(self.source).path):
            return ACCEPT_NAMED_FILE
        return ACCEPT

    def fetch(self) -> Fetched:
        """Fetch :attr:`source`, through :attr:`cache` when there is one.

        With a copy cached, the request asks whether it has changed, and the copy is
        used when the server says it has not. It is also used when the server cannot be
        reached, answers with a server error, or the transfer fails, and
        :attr:`fallback` records why. Any other refusal, such as a 404, is never masked
        by the copy.

        Returns:
            The fetched or cached document, with its media type and final URL.

        Raises:
            CommandError: The document could not be retrieved and no copy covers for it,
                or the response was too large.
        """
        cached = None
        if self.cache is not None and not self.refresh:
            cached = self.cache.get(self.source)
        headers = {"Accept": self.accept()}
        if cached is not None:
            headers.update(cached.conditional_headers())
        try:
            response = OPENER.open(
                # S310: classify() admitted only http(s), and OPENER has no other handler.
                Request(self.source, headers=headers),  # noqa: S310
                timeout=TIMEOUT_SECONDS,
            )
        except HTTPError as exc:
            exc.close()
            if cached is not None and exc.code == HTTPStatus.NOT_MODIFIED:
                self.keep(replace(cached, checked_at=datetime.now(UTC)))
                return cached.fetched()
            if cached is not None and exc.code >= HTTPStatus.INTERNAL_SERVER_ERROR:
                return self.fall_back(cached, self.retrieval_error(exc))
            raise self.retrieval_error(exc) from exc
        except OSError as exc:
            if cached is not None:
                return self.fall_back(cached, self.retrieval_error(exc))
            raise self.retrieval_error(exc) from exc
        with response:
            try:
                fetched = self.download(response)
            except TransferFailed as exc:
                if cached is not None:
                    return self.fall_back(cached, exc)
                raise
            fetched.path = self.keep(
                CachedCopy(
                    path=fetched.path,
                    content_type=fetched.content_type,
                    final_url=fetched.final_url,
                    etag=response.headers.get("ETag"),
                    last_modified=response.headers.get("Last-Modified"),
                    checked_at=datetime.now(UTC),
                )
            )
        return fetched

    def keep(self, copy: CachedCopy) -> Path:
        """Keep a fetched document in :attr:`cache`, when there is one.

        Args:
            copy: The document. A freshly fetched one is moved out of its temporary
                file.

        Returns:
            The file now holding the body: the cached one, or the same one with no
            cache.
        """
        if self.cache is None:
            return copy.path
        body = self.cache.store(self.source, copy)
        if copy.path == self.temp_path:
            self.temp_path = None
        return body

    def fall_back(self, cached: CachedCopy, error: CommandError) -> Fetched:
        """Use the cached copy because the fetch failed, recording why.

        The reason is kept in :attr:`fallback`.

        Args:
            cached: The copy to use.
            error: Why the fetch failed.

        Returns:
            The copy in the form a fetch takes.
        """
        self.fallback = Fallback(reason=str(error), checked_at=cached.checked_at)
        return cached.fetched()

    def download(self, response: HTTPResponse) -> Fetched:
        """Read a response's body to a temporary file, under a size cap and a deadline.

        The file is in :attr:`cache`'s directory when there is one, so keeping it is a
        move.

        Args:
            response: The open response.

        Returns:
            The temporary file with the response's media type and final URL.

        Raises:
            CommandError: The response was too large.
            TransferFailed: Reading the body failed or took too long.
        """
        content_type = response.headers.get_content_type()
        # The final URL is the base a relative identifier resolves against (RFC 3986
        # section 5.1.3,
        # docs/adr/0006-a-document-identity-comes-from-where-it-was-published.md).
        final_url = response.url
        if self.cache is None:
            fd, name = tempfile.mkstemp()
        else:
            fd, name = self.cache.temporary_file()
        self.temp_path = Path(name)
        written = 0
        started = time.monotonic()
        with os.fdopen(fd, "wb") as tmp:
            while True:
                try:
                    chunk = response.read(CHUNK_SIZE)
                except OSError as exc:
                    raise TransferFailed(str(self.retrieval_error(exc))) from exc
                if not chunk:
                    break
                written += len(chunk)
                if written > MAX_RESPONSE_BYTES:
                    raise CommandError(
                        str(
                            _(
                                "'%(source)s' exceeded the maximum response size "
                                "and was abandoned."
                            )
                        )
                        % {"source": self.source}
                    )
                if time.monotonic() - started > MAX_TOTAL_SECONDS:
                    raise TransferFailed(
                        str(
                            _(
                                "'%(source)s' took too long to transfer and was "
                                "abandoned."
                            )
                        )
                        % {"source": self.source}
                    )
                tmp.write(chunk)
        return Fetched(
            path=self.temp_path, content_type=content_type, final_url=final_url
        )

    def resolve_serialization(self, fetched: Fetched) -> str:
        """Settle a fetched document's serialization.

        Order: explicit ``--format``, the URL path's extension, the response ``Content-Type``,
        then a refusal. ``from_file``'s own extension guess is never consulted.

        Args:
            fetched: The fetched document.

        Returns:
            The serialization name to pass to rdflib.

        Raises:
            CommandError: None of the sources names a serialization.
        """
        if self.serialization:
            return self.serialization
        # Guessed from the served address, not the typed one: an extensionless PURL often
        # redirects to a ".ttl" (docs/adr/0006-a-document-identity-comes-from-where-it-was-published.md).
        guessed = rdflib.util.guess_format(urlsplit(fetched.final_url).path)
        if guessed:
            return guessed
        mapped = CONTENT_TYPE_SERIALIZATIONS.get(fetched.content_type or "")
        if mapped:
            return mapped
        raise CommandError(
            str(
                _(
                    "'%(source)s' does not name a serialization this application recognises "
                    "(Turtle, RDF/XML, or JSON-LD). Pass --format to state it."
                )
            )
            % {"source": self.source}
        )

    def cleanup(self) -> None:
        """Remove the temporary file a fetch wrote, if any.

        A no-op for a local path, and safe to call more than once.
        """
        if self.temp_path is not None:
            self.temp_path.unlink(missing_ok=True)
