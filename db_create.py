from pathlib import Path
import sqlite3
from contextlib import closing


def initialize_database(database_path="social.db"):
    """Create a missing database or update an existing one."""
    database = Path(database_path)

    if not database.exists():
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        clubs = Path(__file__).with_name("clubs.sql").read_text(encoding="utf-8")
        sample_posts = Path(__file__).with_name("sample_posts.sql").read_text(encoding="utf-8")
        with closing(sqlite3.connect(database)) as connection:
            connection.executescript(schema)
            connection.executescript(clubs)
            connection.executescript(sample_posts)

    with closing(sqlite3.connect(database)) as connection:
        columns = [
            row[1] for row in connection.execute("PRAGMA table_info(users)")
        ]

        if "is_club" not in columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN is_club INTEGER NOT NULL DEFAULT 0"
            )

        if "display_name" not in columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN display_name TEXT NOT NULL DEFAULT ''"
            )

        if "avatar" not in columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN avatar TEXT NOT NULL DEFAULT ''"
            )

        connection.commit()


if __name__ == "__main__":
    initialize_database()
