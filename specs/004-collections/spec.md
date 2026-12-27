# FS-004: Collections

**Serves**: G4 (Faithful round-trip of managed vocabularies — vocabularies you author and manage here export as complete, valid SKOS, with nothing lost), G8 (External vocabularies as read-only references — import pre-published vocabularies to browse and consume without editing them)

A collection is a named grouping of concepts inside one vocabulary, capturing how a publisher organises or presents its concepts apart from the broader/narrower hierarchy. It is a record whose `type` is `skos:Collection` or `skos:OrderedCollection`, and its members are the URIs in its own document: under `skos:member` for a plain set, or in a deliberate sequence under `skos:memberList` for an ordered collection. A developer reads a collection's members with `member_uris()`, an ordered collection's in their sequence, and finds the collections that hold a concept through the `Link` table. A concept may sit in several collections, and listing concepts in a collection asserts no relation between them. Members are kept as the publisher listed them: a concept of another vocabulary, a URI the site does not hold, a repeated member and a member that is itself a collection are stored, and nothing expands a nested collection. A collection's URI, slug and address are FS-002; its page, and the collections named on a concept's page, are FS-012.

## User stories

### US-1 — A developer reads a collection's members — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** a vocabulary with "Granite", "Basalt" and "Quartz", and a collection "Common igneous rocks" whose document lists "Granite" and "Basalt" under `skos:member`, **When** `member_uris()` is read, **Then** it returns the URIs of "Granite" and "Basalt" in stored order, and not "Quartz".
2. **Given** a collection with no members, **When** `member_uris()` is read, **Then** the result is an empty list.
3. **Given** a concept, **When** `member_uris()` is read, **Then** the result is an empty list.
4. **Given** "Granite" listed by two collections, **When** it is removed from one collection's document and that collection is saved, **Then** the other still returns it.
5. **Given** a collection with members, **When** one member is removed from its document and it is saved, **Then** `member_uris()` no longer returns it and returns the others unchanged.

### US-2 — A developer reads an ordered collection's members in their sequence — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** an ordered collection whose document lists "Basalt", "Granite" and "Gabbro" under `skos:memberList`, **When** `member_uris()` is read, **Then** it returns them in that sequence.
2. **Given** that collection, **When** its list is reordered so "Gabbro" comes first and it is saved, **Then** later reads return the new sequence.
3. **Given** an ordered collection of three members, **When** the middle one is removed and it is saved, **Then** the other two are returned in their original relative order.
4. **Given** an ordered collection that lists a member both in `skos:memberList` and under `skos:member`, **When** `member_uris()` is read, **Then** the member is returned once, in its place in the sequence.
5. **Given** an ordered collection that lists a member only under `skos:member`, **When** `member_uris()` is read, **Then** it is returned after the members of the sequence.

### US-3 — A developer finds the collections that hold a concept — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** "Granite" listed by a collection under `skos:member` and by an ordered collection in `skos:memberList`, **When** the vocabulary's collections are narrowed with `linking_to(granite.uri, "skos:member", "skos:memberList")`, **Then** both collections are returned, and no collection that does not list it.
2. **Given** a collection that mentions "Granite"'s URI only in a literal, **When** the same query is made, **Then** that collection is not returned.

### US-4 — A developer's collection asserts no relation and keeps its members as listed — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/django-controlled-vocabularies/pull/288

**Acceptance scenarios**

1. **Given** two concepts with no relation between them, **When** a collection lists both, **Then** neither states, or is read as having, a broader, narrower or related link to the other, and neither concept's document changes.
2. **Given** two concepts joined by a broader link, **When** a collection lists both, **Then** the broader link is unchanged.
3. **Given** a collection in one vocabulary listing a concept of another vocabulary, **When** `member_uris()` is read, **Then** it returns that concept's URI.
4. **Given** a collection listing a URI no record of the site holds, **When** `member_uris()` is read, **Then** it returns that URI.
5. **Given** a collection listing another collection's URI, **When** `member_uris()` is read, **Then** it returns that URI and not the other collection's members.
6. **Given** a collection whose document lists the same concept twice under `skos:member`, **When** it is saved and read, **Then** its document keeps both entries and `member_uris()` returns the concept once.

## Behaviour

### A collection is a record

- A collection is a `Record` of type `Record.Type.COLLECTION` (`skos:Collection`) or `Record.Type.ORDERED_COLLECTION` (`skos:OrderedCollection`); `Record.COLLECTION_TYPES` holds both, and `is_collection` says whether a record is one (FS-001). It belongs to exactly one vocabulary, is deleted with it, and is named, read and saved like any record.
- Whether a collection is ordered is its type. An ordered collection's sequence is the order of its `skos:memberList` entries. An unordered collection's members are a set: `member_uris()` returns them in stored order, which carries no meaning.
- A collection's URI and slug are made as any record's are, its slug unique among all the records of its vocabulary, concepts included, and a collection created without a URI gets one under a `collection` segment, as its page's address has (FS-002, ADR 0017).

### Reading the members

- `Record.member_uris()` returns the `@id` of each link entry under `skos:memberList`, in stored order, then of each entry under `skos:member`, each URI once, the first time it appears. It reads the record's own document and costs no query. On a concept it returns an empty list.
- Membership is changed by editing the collection's document and saving it; there is no method that adds, removes or reorders a member. Saving rebuilds the collection's `Link` rows, so the collections holding a concept follow the new document (FS-003).
- An import replaces a collection's document with what the file now says, so a member the file no longer lists is dropped and a new sequence replaces the old one, and it writes each distinct statement a file makes once, so it never repeats a `skos:member` entry (FS-005).

### Finding a concept's collections

- `RecordQuerySet.linking_to(uri, "skos:member", "skos:memberList")` over a vocabulary's collections returns those that list the concept, once each, read from the `Link` table: a collection that holds the URI only as a literal is not one of them (FS-003). A concept's page names the collections of its own vocabulary found this way, in a section of their own and never as a property row (`ConceptDetailView`, FS-012).

### What a collection does not do

- Membership asserts no relation. A collection's members gain no broader, narrower or related link from it, and a relation between two members is untouched; collections and relations share nothing but the `Link` table each record's links are copied into.
- Members are kept as listed, however many there are, up to every concept of the vocabulary. Nothing refuses a member of another vocabulary, a URI the site does not hold, a repeated member or a member that is a collection, and `validate_document` checks only the document's shape (FS-001).
- No collection is expanded into another. A member that names a collection stands for that URI, so a field restricted to the outer collection offers only the concepts it lists itself (FS-008).
- A deleted member's URI stays in the collection's document. A record a consuming model references cannot be deleted (FS-006).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A collection is a record whose members are links in its own document** (ADR 0024). The `Collection` and `CollectionMember` models of 0.1.0, which held each membership once, kept an integer `position` and refused a member of another vocabulary, were replaced in 0.2.0.
- **Ordered or not is the collection's type, and the sequence is the order of its `skos:memberList`.** No ordering library: `django-ordered-model` was rejected for lacking support for the Django versions the package supports.
- **Membership asserts no relation**: a collection is an organising overlay, kept apart from the hierarchy and the related association.
- **Members are kept as the publisher listed them**, and `member_uris()` returns each once. What is wrong in a published collection is the publisher's to correct.
- **Nested collections are not provided as behaviour**: a member that is a collection is kept as a URI and never expanded.
- **A collection keeps its own address segment** beside a concept's (ADR 0017, restated by ADR 0024; FS-002).

## Out of scope

- The `type` column and `is_collection`: FS-001. A collection's URI, slug, address and the `collection` segment: FS-002.
- The `Link` table and `linking_to()`: FS-003.
- What the import stores from a file's collections, including a refused blank-node collection and a `skos:memberList` that loops: FS-005.
- Restricting a field to a collection, and an ordered collection's sequence reaching the field's choices: FS-008.
- The collections named on a vocabulary's page with their member counts: FS-011. A collection's own page, and the collections named on a concept's page: FS-012. A collection's RDF, with `skos:memberList` as an RDF list: FS-013.
- The test factory `collection_with_members`: FS-014.
- Creating or editing a collection through a page or the admin: not part of the package (`GOALS.md` G1).

## Code

- `controlled_vocabularies/models.py` (`Record.member_uris`; `Record.Type.COLLECTION`, `Record.Type.ORDERED_COLLECTION`, `Record.COLLECTION_TYPES`, `Record.is_collection`; `RecordQuerySet.linking_to`)
- Docs: `docs/reference/reading-a-row.md`, `CONTEXT.md` (**Collection**), and `docs/adr/0017-a-collection-keeps-its-own-address-segment.md`, `0024-a-vocabulary-is-stored-as-documents-of-its-published-statements.md`
