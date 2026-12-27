"""Tests for controlled_vocabularies.migrations.0002_indexed_concept_search."""

import os

import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.db.utils import ConnectionHandler

INDEX_NAMES = {"record_pref_label_trgm", "record_search_text_trgm"}
BEFORE = [("controlled_vocabularies", "0001_initial")]
AFTER = [("controlled_vocabularies", "0002_indexed_concept_search")]


def migrate(database, targets):
    """Migrate ``database`` to ``targets``."""
    MigrationExecutor(database).migrate(targets)


def latest(database):
    """Return the app's newest migration as a migration target."""
    graph = MigrationExecutor(database).loader.graph
    return [node for node in graph.leaf_nodes() if node[0] == "controlled_vocabularies"]


def index_names(database):
    """Return the names of the indexes on the record table."""
    with database.cursor() as cursor:
        constraints = database.introspection.get_constraints(
            cursor, "controlled_vocabularies_record"
        )
    return {name for name, details in constraints.items() if details["index"]}


@pytest.mark.django_db(transaction=True)
class TestTrigramMigrationOnSQLite:
    def test_migrating_to_it_and_back_succeeds_and_creates_no_trigram_index(self):
        target = latest(connection)
        try:
            migrate(connection, BEFORE)
            migrate(connection, AFTER)
            after_migrating = index_names(connection)
            migrate(connection, BEFORE)
            after_reversing = index_names(connection)
        finally:
            migrate(connection, target)

        assert not INDEX_NAMES & after_migrating
        assert not INDEX_NAMES & after_reversing


@pytest.fixture
def postgres():
    """A connection to the PostgreSQL database the environment names, left empty."""
    if not os.environ.get("PGDATABASE"):
        pytest.skip("no PostgreSQL database named by PGDATABASE")
    pytest.importorskip("psycopg")
    handler = ConnectionHandler(
        {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": os.environ["PGDATABASE"],
            }
        }
    )
    database = handler["default"]
    try:
        yield database
    finally:
        migrate(database, [("controlled_vocabularies", None)])
        database.close()


class TestTrigramMigrationOnPostgreSQL:
    def test_it_builds_both_indexes_and_reversing_drops_them_but_keeps_the_extension(
        self, postgres
    ):
        migrate(postgres, AFTER)
        after_migrating = index_names(postgres)
        migrate(postgres, BEFORE)
        after_reversing = index_names(postgres)
        with postgres.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_extension WHERE extname = 'pg_trgm'")
            extension_kept = cursor.fetchone() is not None

        assert after_migrating >= INDEX_NAMES
        assert not INDEX_NAMES & after_reversing
        assert extension_kept
