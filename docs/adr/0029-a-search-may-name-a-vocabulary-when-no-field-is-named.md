# 29. A search may name a vocabulary when no field is named

Date: 2026-12-03

## Status

Accepted. Supersedes one sentence of ADR 0008: the rule that the set of concepts a search
covers is never taken from the request's own values. That rule still holds, except as set out
here. ADR 0008 otherwise stands.

## Context

ADR 0008 derives the concepts the search endpoint will serve from the field declaration named in
the request, and from nothing the request supplies itself. That works for a concept field on a
model, which can be named.

A box on a plain form has no model field to name. It searches one vocabulary, and the only thing
that can say which is the request.

## Decision

The search endpoint accepts a `vocabulary` parameter holding a vocabulary's URI.

- With a `field` reference, the field's own restriction applies first and the vocabulary narrows
  it further. The request can ask for less than the field admits, never more.
- With no `field` reference, the request returns the concepts of that vocabulary, and never a
  collection.
- A `field` reference that resolves to nothing returns nothing, with or without a vocabulary.

The response carries the same fields as before, and the filter and ordering allowlists stay empty.

## Consequences

- A vocabulary's concepts are already public through its pages, so naming one in a search reveals
  nothing a visitor could not read there.
- Including the search route remains the lever a project uses to expose or withhold concept
  search.
- A search that names a field and a vocabulary the field does not admit returns nothing, where
  the parameter used to be ignored.
