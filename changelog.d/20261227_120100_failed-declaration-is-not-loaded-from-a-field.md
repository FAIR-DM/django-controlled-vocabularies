### Fixed

- When a vocabulary declared in `CONTROLLED_VOCABULARIES` fails to load, `sync_vocabularies` no longer loads a vocabulary from the source a concept field names. Those vocabularies are reported as not attempted.
- `import_skos` and `sync_vocabularies` print a refused import as a sentence, count the vocabulary apart from its records ("1 vocabulary created. 7 records created."), and name the address that was typed rather than the one it redirected to.
