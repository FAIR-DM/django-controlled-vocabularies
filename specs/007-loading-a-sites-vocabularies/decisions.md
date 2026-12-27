# FS-007 decisions

Built from:

- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/008-import-from-command-line/decisions.md (D3, D8, D10, D15, D16, D20 and D21, on sources and fetching, which `sync_vocabularies` shares with `import_skos`; the whole file is FS-005's, which carries these seven too)
- https://github.com/FAIR-DM/django-controlled-vocabularies/blob/6c8353c218b192ecbc33d7848ca4dd8faf88763b/specs/008-import-from-command-line/spec.md (no clarifications: it had no Clarifications section; its User Stories 7 to 9 are this specification's stories, and its assumptions are in [spec.md](spec.md))

Each section below keeps its own numbers, and every one comes from 008, the old specification for running an import from the command line. Most of 008 is now FS-005 (importing a vocabulary), which carries these same sections, because `import_skos` and `sync_vocabularies` fetch through one source resolver. An R-number or D-number, and an FR-, SC- or US-number, belongs to 008: R2 to R4 are in [research.md](research.md), D3, D8, D10, D15, D16, D20 and D21 in [decisions.md](decisions.md), and any other R- or D-number of 008 (R1, R5 to R8, D1, D2, D4 to D7, D9, D11 to D14, D17 to D19, D22, D23) is in FS-005's `research.md` and `decisions.md`. A T-number names a task in 008's task list, its `tasks.md`, and `plan.md` its plan. #49 and #50 are this repository's issues for identifiers and for the import. 008's User Stories 7 to 9, the declared vocabularies, the vocabularies fields name and the vocabulary cache, which are this specification, were added to 008 after these sections were written and have no research or decisions of their own in it; ADR 0026 records why a field names its vocabulary by URI and may say where it is published. The text was written before the fetch sent an `Accept` header and before it could keep what it fetched; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Sources and fetching

From 008. These sections bear on both commands, `sync_vocabularies` here and `import_skos` (FS-005), since both fetch through the same source resolver.

### D3 — A source is a path or a URL, told apart by the value

No flag chooses between the two forms. A value beginning `http://` or `https://` is fetched, and
anything else is opened from disk. A value carrying any other scheme is refused as unsupported.

A flag was rejected as making the operator restate what the value already carries.

The classification is a prefix test on `http://` and `https://`, not "does this value parse as
having a scheme". Planning research found the looser test wrong: `urlsplit("C:/vocab/skos.ttl")`
reports a scheme of `"c"`, so a Windows path would be sent down the network path. The refusal of
other schemes therefore applies only to a parsed scheme longer than one character, which is what
keeps a drive letter a path (`research.md` R3).

Refusing an unrecognised scheme, rather than falling through to the filesystem, is the one place
this spec adds a check rather than removing one, and it is not a guard against operator error. A
value like `ftp://example.org/vocab.ttl` is a clearly stated intention that this feature does not
serve. Handing it to the filesystem produces "no such file or directory: ftp://example.org/vocab.ttl",
which is true, useless, and points the operator at the wrong problem. Naming the real reason costs
one branch.

**ADR:** none — the classification rule is sealed inside `SourceResolver.classify`, and the Windows drive-letter trap is recorded at the code that avoids it.

### D8 — Retrieval is assumed to need no new runtime dependency

The package's runtime dependencies are Django, `rdflib` and `defusedxml`. Article VII asks for a
stated justification before a fourth, and the standard library covers fetching bytes over HTTP for
one call site.

This is recorded as an assumption rather than a decision because it is a planning question, and it
has one real constraint attached: the bytes must reach the existing safety scan before anything
parses them, so handing a URL straight to `rdflib`'s own remote parsing is not available — that
would skip the scan `UnsafeRdfXmlError` and `UnsafeJsonLdError` exist to raise. Whatever fetches
must return bytes to the path a local file already takes.

**ADR:** none — an assumption that held. No dependency was added, so there is nothing for a future engineer to relitigate.

### D10 — A fetched document's identifiers resolve against the address it came from

Found during planning research, after the approval of the specification, and it corrects text drafted here rather than
anything the maintainer approved.

`rdflib` resolves relative identifiers against the base URI, and the base URI is wherever the
document was read from. Published SKOS routinely uses relative forms — `<>` for the scheme,
`<concept-a>` for a concept — so the choice is load-bearing. Measured on the project's own rdflib,
the same bytes give `file:///tmp/tmpa1b2c3/concept-a` when parsed from a temporary file and
`https://example.org/concept-a` when parsed with the publisher's address as base.

The first is wrong in a way this package cannot tolerate. Article IX makes a concept's URI its
identity, #49 built every matching path on the identifier a publisher assigned, and a temporary
directory name is neither stable across runs nor meaningful to any other system. A re-import would
create a second copy of every concept rather than updating the first.

So the fetch is not merely "download, then import the file". The address has to travel with the
bytes into the parse. `rdflib.Graph.parse` takes `publicID` for exactly this, which means
`SkosGraph.from_file` gains an optional base-URI argument threaded through `SkosImporter` and
`import_skos`. It defaults to today's behaviour, so no existing caller changes and a local file
still takes its base from its own location, which is #50's D13 and stays true.

This is the one place the feature touches the exchange layer, and the spec's "adds no import
behaviour" line survives it: what a source *means* is unchanged, and what is added is the ability
to tell the reader where a source came from when the reader cannot work it out for itself.

The same keyword also decides what a refusal calls the source, which the design review caught. Every
`SkosImportError` in `from_file` names `str(path)`, and `SkosImporter.run` builds `source_label` from
the same value, so without this a fetched document's every refusal — not found, unsupported
serialization, unparsable, ambiguous scheme, undetermined scheme — would name a temporary file that
no longer exists by the time the operator reads the message. Both take `base_uri or file`, which is
today's value whenever no base URI is given. FR-014 asks for a refusal that names the source, and
this is where that is delivered rather than in the fetch.

SC-002 was amended in the same pass. As approved it required a URL import and a disk import of
identical bytes to produce identical records, which is precisely false for a relative-URI document
and false in the direction where the URL form is the correct one. It now requires the publisher's
URIs either way, and identical results only where the identifiers are absolute.

**ADR:** docs/adr/0006-a-document-identity-comes-from-where-it-was-published.md

### D15 — `build_opener` does not give an http/https-only opener; `OpenerDirector` built by hand does

Found implementing T008. `research.md` R3 and `plan.md` "Source resolution" both name
`urllib.request.build_opener(HTTPHandler, HTTPSHandler, HTTPRedirectHandler, HTTPErrorProcessor)`
as the opener that carries no handler for any scheme but http/https, so a redirect onto `ftp`
fails before a connection is attempted. Built exactly as written and inspected
(`opener.handlers`), it still carries a live `FTPHandler`, `FileHandler`, `DataHandler` and
`UnknownHandler` — `build_opener`'s own docstring says why: "If any of the handlers passed as
arguments are subclasses of the default handlers, the default handlers will not be used," and it
always adds its own defaults for every default class not matched that way. None of the four
handlers named override `FTPHandler`.

Confirmed the consequence directly, once as a spike and once as this task's own failing test: a
`SourceResolver` fetch of a stub URL that 302-redirects to `ftp://10.255.255.1/vocab.ttl` (a
non-routable address, chosen so a real connection attempt would hang rather than fail
immediately) took 2.0s — the fetch's own socket timeout — meaning `FTPHandler.ftp_open` really
ran and really opened `ftplib`'s connection. That is the exact real network call this feature's
one security-motivated check exists to prevent (plan.md "Design", Article V), made worse by
`build_opener` supplying it silently.

The opener that matches the stated design is `OpenerDirector()` with only
`HTTPHandler`, `HTTPSHandler`, `HTTPRedirectHandler` and `HTTPErrorProcessor` added via
`add_handler(...)`, bypassing `build_opener`'s default-class merging entirely. That opener alone
returns `None` from `.open()` for an unhandled protocol instead of raising (`OpenerDirector._open`
falls through to an empty `unknown_open` chain and returns nothing), so `UnknownHandler` is added
too — its `unknown_open` only raises `URLError('unknown url type: ...')`, never opens a socket.
Confirmed against the same redirect target: `URLError` raised in under a millisecond, not 2s.

**A second, related gap found implementing T010's own failing test.** The same hand-built opener,
still missing `HTTPDefaultErrorHandler`, turns a non-2xx response into `.open()` returning `None`
rather than raising `HTTPError`: `HTTPErrorProcessor.http_response` delegates to
`OpenerDirector.error()`, which calls a chain keyed on `self.handle_error` — empty for both the
`http` and `default` buckets with no `HTTPDefaultErrorHandler` registered — and returns `None`
when nothing in the chain handles it. `_fetch()`'s `with response:` on a `None` then raised
`TypeError`, caught immediately by `call_command("import_skos", <500-status URL>, ...)` in T010's
own test rather than the intended `CommandError`. `HTTPDefaultErrorHandler` opens no connection
of its own — it only turns a completed response's non-2xx status into `HTTPError` — so adding it
does not reopen the hole the rest of this decision closes. Final handler set: `HTTPHandler`,
`HTTPSHandler`, `HTTPRedirectHandler`, `HTTPErrorProcessor`, `UnknownHandler`,
`HTTPDefaultErrorHandler`.

**Revisit if:** a later change to this opener re-introduces `build_opener` for convenience —
`OpenerDirector` + explicit `add_handler` calls has to stay the shape as long as excluding a
scheme's handler is the control.

**ADR:** docs/adr/0007-outbound-fetches-are-restricted-by-removing-handlers.md — corrects a factual claim in `research.md`
R3, `plan.md` "Source resolution" and `tasks.md` T008, which name `build_opener` for this and
should be corrected alongside.

### D16 — The fetch timeout and byte ceiling are set against published vocabularies, not fixtures

**Stage:** verification during implementation, US-2 · **Status:** accepted

T008 landed `_TIMEOUT_SECONDS = 2` and `_MAX_RESPONSE_BYTES = 10 MiB`. `plan.md` and `tasks.md`
both say "one constant, no configuration surface" and name no number, so these were chosen while implementing and were flagged for a maintainer decision in its report.

Both were set to what the tests needed rather than to what the feature is for. The command exists
to vendor a *published* vocabulary, and the published thesauri operators actually point it at fail
on both values: a large vocabulary is commonly serialized per request, so first-byte latency over
two seconds is ordinary rather than a fault, and the widely-vendored thesauri run to tens of
megabytes in RDF/XML. Shipping those numbers would have refused ordinary sources with a message
about a server that had stopped answering.

Raised to **30 seconds** and **50 MiB**. Both still bound what the remote server chooses — a
server that has stopped answering, or one that does not intend to stop sending — which is the
control's stated purpose, and neither is a guard against operator error.

The one test that consumed the real timeout (a non-responding socket) now monkeypatches it to
0.5s, as the byte-ceiling test already did for its own constant. A test's convenience is not a
reason to ship a value that is wrong in production.

**Revisit if:** an operator reports a legitimate source refused by either ceiling, which is the
signal that this should become configurable rather than a larger constant.

**ADR:** no — an internal constant, recorded here.

### D20 — A fetched document's base URI is the address it was served from, not the one typed

**Decided by:** the code review, correctness lens (a correctness finding) · **Files:** `management/sources.py`

`resolve()` returned `base_uri=self.source`, the raw argument, and `_resolve_serialization`
guessed the extension from it. Both now come from `response.url`, the address urllib actually
landed on.

RFC 3986 §5.1.3 makes the final URL the base a relative identifier resolves against, and a
published vocabulary is very often behind a redirecting address — a PURL, a w3id, a `/latest`
alias. Taking the typed address stored every relative identifier under a URI its publisher never
assigned, so a later import from the canonical address created a second copy of the whole
vocabulary: exactly the outcome D10 exists to prevent, reintroduced along a path D10 never
covered. The existing redirect test asserted only on the returned bytes, so nothing pinned which
of the two addresses a redirected fetch reported.

The serialization ladder moves for the same reason and gains something: an extensionless PURL
redirecting to a `.ttl` used to fall through the extension rung to `Content-Type` or a refusal,
and now reads the extension straight off the served address.

Error messages still name `self.source`. An operator who typed an address should be told about
the address they typed, and that is unchanged.

**Revisit if:** a publisher is found whose canonical identity is the alias rather than the target.
The choice would then be per-source and would need an option, which no evidence yet asks for.

**ADR:** no — an RFC-conformance fix inside D10's existing decision, recorded here.

### D21 — A total transfer deadline, because neither existing bound catches a trickle

**Decided by:** the code review, security lens (a security finding) · **Files:** `management/sources.py`

`_TIMEOUT_SECONDS` is a per-socket-read timeout and `_MAX_RESPONSE_BYTES` counts bytes, so a
server that answers continuously but slowly resets the read timeout forever and never approaches
the ceiling. Measured: a stub trickling one byte every 20 seconds was still being read after 65
seconds having transferred 3 bytes, and would never have stopped. ADR 0007 named the byte ceiling
as the answer to a slow server, which was wrong in the one case where slowness is deliberate; the
ADR is corrected in the same change.

`_MAX_TOTAL_SECONDS = 600` bounds elapsed time in the same place the byte ceiling is checked. It
is generous against the same real vocabularies D16 sized the other two against — 50 MiB inside
ten minutes is 85 KiB/s — and it is a stop, not a rate limit. The reachable consequence was a
hung deployment or CI step rather than anything worse, which is why this is a low finding fixed
with one constant and one comparison.

**Revisit if:** a legitimate publisher is found that cannot deliver inside ten minutes. The
constant moves; the bound stays.

**ADR:** no — an amendment to ADR 0007, made in the ADR itself.

## Where the code differs

Checked against `controlled_vocabularies/management/sources.py` and `controlled_vocabularies/management/commands/sync_vocabularies.py` at the source commit.

### Sources and fetching

- **The fetch is as 008's D3, D8, D10, D15, D16, D20 and D21 describe**: `SourceResolver.classify()` tells a path from an address by its value and treats a one-letter scheme as a Windows drive; `OPENER` is an `OpenerDirector` given `HTTPHandler`, `HTTPSHandler`, `HTTPRedirectHandler`, `HTTPErrorProcessor`, `UnknownHandler` and `HTTPDefaultErrorHandler` by hand; `TIMEOUT_SECONDS` is 30, `MAX_RESPONSE_BYTES` 50 MiB and `MAX_TOTAL_SECONDS` 600; and `SourceResolver.download()` takes the base URI, and `resolve_serialization()` the extension, from `response.url`, the address the document was served from. The constants have lost the leading underscore D16 and D21 give them.
- **The fetch sends an `Accept` header** (added with ADR 0026, after R3 and R4): `SourceResolver.accept()` sends `ACCEPT`, which names Turtle, RDF/XML and JSON-LD before `*/*`, or `ACCEPT_NAMED_FILE`, `*/*`, for an address ending in an RDF file's extension. A vocabulary's own URI often serves an HTML page by default, and `sync_vocabularies` reads a URI when a field gives no source.
- **A fetched document need not land in a throwaway temporary file** (R2's "downloading to a temporary file"). With `CONTROLLED_VOCABULARIES_CACHE_DIR` set, `sync_vocabularies` hands `SourceResolver` a `SourceCache`; the body is written to a temporary file in the cache directory and moved into the cache when the download completes, and `cleanup()` removes only a file that was not kept. `import_skos` never passes a cache, so its fetch still writes and removes a temporary file.
- **A transfer that fails after the response began raises `TransferFailed`**, a `CommandError` subclass, so a kept copy can cover a failed or over-long transfer exactly as it covers a server error. A response over the byte ceiling raises a plain `CommandError` and is never covered.
- **A refusal after a redirect names the served address, not the typed one** (D20: "Error messages still name `self.source`"). `SourceResolver`'s own errors name the address as typed, but the import's errors, which `sync_vocabularies` reports as they come, name the base URI, the served address. FS-005's "Where the code differs" records the same for `import_skos`.
- **The base URI reaches the import through `import_skos(base_uri=...)`.** `SkosGraph.from_file`, which R2 and D10 name and ADR 0006 still names, no longer exists; `SkosImporter.read_graph` reads the file.

### Declared vocabularies, field vocabularies and the cache

- **No section here describes them.** `sync_vocabularies`, `field_vocabularies()`, `SourceCache` and the settings `CONTROLLED_VOCABULARIES` and `CONTROLLED_VOCABULARIES_CACHE_DIR` were added to 008 as its User Stories 7 to 9 after these sections were written; [spec.md](spec.md) states what they do, and ADR 0026 why a field names its vocabulary by URI.
