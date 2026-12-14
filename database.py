import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

DATABASE_PATH = Path(__file__).resolve().parent / "movies.db"


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """
    Open a database connection.

    The connection context commits successful changes, rolls back failed
    transactions, and is always closed when the with-block exits.
    """
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    """Create the movies table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS movies (
                movie_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                director TEXT NOT NULL,
                genre TEXT NOT NULL
                    CHECK (genre IN ('action', 'comedy', 'drama', 'thriller')),
                duration INTEGER NOT NULL CHECK (duration > 0),
                rating REAL NOT NULL CHECK (rating >= 0 AND rating <= 5)
            )
            """
        )
