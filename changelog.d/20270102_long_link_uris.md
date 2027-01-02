### Fixed

- Importing a vocabulary on PostgreSQL no longer fails with a database error when a concept links to a URI, or states a predicate with no known prefix, longer than 500 characters. The statement is kept in the record's document and published as before. It gives no row in the `Link` table, so `linking_to()` does not find it. No record on the site can have such a URI.
