import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "ticketing.db"


def get_connection(db_path=DB_PATH):
    """Open the SQLite database in read-only mode."""
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")

    conn = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def list_tables(conn):
    """Return the names of all user-created tables in the database."""
    query = "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name;"
    return [row["name"] for row in conn.execute(query).fetchall()]


def validate_table_name(conn, table_name):
    """Make sure the requested table actually exists to prevent arbitrary table access."""
    tables = list_tables(conn)
    if table_name not in tables:
        raise ValueError(f"Unknown table: {table_name}. Available tables: {', '.join(tables)}")


def get_table_schema(conn, table_name):
    """Return column metadata for a table."""
    validate_table_name(conn, table_name)
    rows = conn.execute(f'PRAGMA table_info("{table_name}");').fetchall()
    return [
        {
            "name": row["name"],
            "type": row["type"],
            "not_null": bool(row["notnull"]),
            "default_value": row["dflt_value"],
            "primary_key": bool(row["pk"]),
        }
        for row in rows
    ]


def get_foreign_keys(conn, table_name):
    """Return foreign-key relationships defined on a table."""
    validate_table_name(conn, table_name)
    rows = conn.execute(f'PRAGMA foreign_key_list("{table_name}");').fetchall()
    return [
        {"from_column": row["from"], "to_table": row["table"], "to_column": row["to"]}
        for row in rows
    ]


def build_schema_catalog(conn):
    """Build a structured snapshot of the database schema."""
    return {
        table_name: {
            "columns": get_table_schema(conn, table_name),
            "foreign_keys": get_foreign_keys(conn, table_name),
        }
        for table_name in list_tables(conn)
    }
