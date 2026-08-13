import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parents[1] / "src" / "data" / "ticketing.db"


def run_query(conn, query, params=None):
    """Run a SELECT query and return all rows."""
    cursor = conn.execute(query, params or [])
    return cursor.fetchall()


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. "
            "Run scripts/create_database.py first."
        )

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        print(f"Connected to: {DB_PATH}\n")

        # Test 1: Make sure expected tables exist
        tables = run_query(
            conn,
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name;
            """
        )

        print("Tables:")
        for row in tables:
            print(f"  - {row['name']}")

        # Test 2: Count rows in each table
        print("\nRow counts:")

        for table_name in ["venues", "events", "ticket_sales"]:
            result = run_query(
                conn,
                f"SELECT COUNT(*) AS count FROM {table_name};"
            )

            print(f"  {table_name}: {result[0]['count']}")

        # Test 3: Preview some venues
        print("\nSample venues:")

        venues = run_query(
            conn,
            """
            SELECT venue_id, venue_name, city, state, capacity
            FROM venues
            ORDER BY venue_id
            LIMIT 5;
            """
        )

        for row in venues:
            print(dict(row))

        # Test 4: Preview some events
        print("\nSample events:")

        events = run_query(
            conn,
            """
            SELECT
                e.event_id,
                e.event_name,
                e.event_date,
                e.event_category,
                v.venue_name
            FROM events e
            JOIN venues v
                ON e.venue_id = v.venue_id
            ORDER BY e.event_date
            LIMIT 5;
            """
        )

        for row in events:
            print(dict(row))


        print("\nGolden Question 1:")
        print("How many events were held at Barclays Center in 2024?")

        result = run_query(
            conn,
            """
            SELECT COUNT(*) AS event_count
            FROM events e
            JOIN venues v
                ON e.venue_id = v.venue_id
            WHERE v.venue_name = 'Barclays Center'
            AND e.event_date >= '2024-01-01'
            AND e.event_date < '2025-01-01';
            """
        )
        for row in result:
            print(dict(row))


if __name__ == "__main__":
    main()