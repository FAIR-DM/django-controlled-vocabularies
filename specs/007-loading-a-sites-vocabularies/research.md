# FS-007 research

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/008-import-from-command-line/research.md (R2, R3 and R4, on fetching a source, which `sync_vocabularies` shares with `import_skos`; the whole file is FS-005's, which carries these three too)

Each section below keeps its own numbers, and every one comes from 008, the old specification for running an import from the command line. Most of 008 is now FS-005 (importing a vocabulary), which carries these same sections, because `import_skos` and `sync_vocabularies` fetch through one source resolver. An R-number or D-number, and an FR-, SC- or US-number, belongs to 008: R2 to R4 are in [research.md](research.md), D3, D8, D10, D15, D16, D20 and D21 in [decisions.md](decisions.md), and any other R- or D-number of 008 (R1, R5 to R8, D1, D2, D4 to D7, D9, D11 to D14, D17 to D19, D22, D23) is in FS-005's `research.md` and `decisions.md`. A T-number names a task in 008's task list, its `tasks.md`, and `plan.md` its plan. #49 and #50 are this repository's issues for identifiers and for the import. 008's User Stories 7 to 9, the declared vocabularies, the vocabularies fields name and the vocabulary cache, which are this specification, were added to 008 after these sections were written and have no research or decisions of their own in it; ADR 0026 records why a field names its vocabulary by URI and may say where it is published. The text was written before the fetch sent an `Accept` header and before it could keep what it fetched; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Sources and fetching

From 008. These sections bear on both commands, `sync_vocabularies` here and `import_skos` (FS-005), since both fetch through the same source resolver.

### R2 — Base URI, and why a temporary file is not sufficient on its own

**This finding changed the spec.** Measured against `rdflib` 7.6 in the project environment.

A published vocabulary may state its identifiers relative to the document that carries them, which
is ordinary SKOS: `<>` for the scheme, `<concept-a>` for a concept. Parsing resolves those against
the base URI, and the base URI comes from where the document was read.

| Source of the same bytes | Resulting concept identity |
|---|---|
| Parsed from `/tmp/tmpXXXX/vocab.ttl` | `file:///tmp/tmpXXXX/concept-a` |
| Parsed with the publisher's address as base | `https://example.org/concept-a` |

So downloading to a temporary file and importing that path gives a relative-URI vocabulary
identities derived from a temporary directory name — different on every run, and meaningless to
every other system. Article IX makes a concept's URI its identity, and #49 built the whole matching
path on the identifier a publisher assigned. A `file:///tmp/...` identity fails both.

Two consequences:

1. **The plan must carry the fetched document's address into the parse as its base URI.** A
   temporary file alone is not enough. `rdflib.Graph.parse` accepts `publicID` for exactly this,
   and it was confirmed to produce the publisher's identities from the same bytes.
2. **SC-002 as approved was wrong.** It said importing by URL and importing the identical bytes from
   disk produce the same records. For a document using relative URIs that is false, and it is
   false in the direction where the URL form is the correct one. The criterion has been amended to
   require sameness for absolute-URI documents and to require the publisher's address to be the
   base for a fetched one. This is a correction to a criterion drafted here, not a change to what
   the maintainer approved, and it is reported at the plan notification.

**Taken into the plan:** `SkosGraph.from_file` gains an optional base-URI argument threaded through
`SkosImporter` and `import_skos`, defaulting to today's behaviour so no existing caller changes. The
command supplies the URL when it fetched one and nothing when it read a path.

### R3 — Fetching with the standard library

`urllib.request.urlopen(url, timeout=...)` covers the whole requirement: HTTPS, redirects, a
timeout, and a status that raises `HTTPError` on a non-2xx answer. No new runtime dependency is
needed, which is what the spec assumed and what Article VII prefers.

Two measured behaviours shape the plan.

**`urlopen` opens `file://` URLs.** Passing `file:///tmp/secret.txt` returned the file's contents.
An operator can already read any local file by passing its path, so this is not an escalation of
what they can do. It matters for a different reason: with redirects followed automatically, the
scheme of the *final* request is chosen by the remote server rather than by the operator. Python's
own `HTTPRedirectHandler` restricts redirect targets to `http`, `https` and `ftp`, so `file://` is
already closed, but `ftp://` is not.

Checking the final URL on the response object does not close that: the response only exists once
`urlopen` has followed the redirect and completed the transfer, so the FTP connection has already
been made and the body already pulled. The fetch therefore uses an opener carrying the
`http`/`https` handlers alone, which has no handler for any other scheme and so raises before a
connection is attempted. Removing a handler, rather than adding a check.

**`build_opener` cannot build that opener** (corrected during T008, `decisions.md` D15). It merges
its own default handlers for every protocol not overridden by an instance of the same default
class, so `build_opener(HTTPHandler, HTTPSHandler, HTTPRedirectHandler, HTTPErrorProcessor)` still
carries a live `FTPHandler`, `FileHandler` and `DataHandler`. The opener is an `OpenerDirector()`
with six handlers added by hand instead: `HTTPHandler`, `HTTPSHandler`, `HTTPRedirectHandler`,
`HTTPErrorProcessor`, `UnknownHandler`, `HTTPDefaultErrorHandler`. The last two are what make an
unhandled scheme and a non-2xx status raise, rather than `open()` returning `None`.

**`urlopen`'s timeout is per socket operation, not per transfer.** It bounds each individual read,
so a server that answers slowly but continuously never trips it, and nothing bounds the number of
bytes written to the temporary file and then read again by the safety scan — whose own module
docstring names document size as the denial-of-service route it exists for. The copy is therefore
read in chunks against a byte ceiling and abandoned when it is passed.

**A Windows drive letter parses as a URL scheme.** `urlsplit("C:/vocab/skos.ttl").scheme` is
`"c"`. A rule of "has a scheme, therefore a URL" would send a Windows path down the network path.

**Taken into the plan:** the source is classified by an explicit `http://` / `https://` prefix test,
case-insensitive. Anything else is a filesystem path, except a value whose parsed scheme is longer
than one character, which is refused as an unsupported source. The single-character exemption is
what keeps `C:\` a path.

### R4 — Choosing the serialization for a fetched document

`rdflib.util.guess_format` maps file extensions only: `.ttl` → `turtle`, `.rdf` → `xml`, `.jsonld`
→ `json-ld`, and `None` for a name with no recognised extension. It knows nothing about media
types.

A URL frequently ends in a recognisable extension, so `guess_format` can be called on the URL's own
path. When it cannot answer, the response's `Content-Type` is the only other evidence, and after
that the operator has to say. The temporary file needs no matching suffix either way: a fetched
source always reaches `import_skos` with the serialization stated explicitly, or is refused before
it gets there, so `from_file`'s own guess is never consulted for one.

**Taken into the plan:** resolution order for a fetched source is the explicit `--format` option,
then the URL path's extension, then the response `Content-Type` mapped to the three supported
serializations, then a refusal naming what is missing and how to supply it. A local path keeps
today's behaviour untouched.
