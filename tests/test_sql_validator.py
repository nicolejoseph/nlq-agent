from src.schema_inspector import get_connection
from src.sql_validator import validate_sql


TEST_QUERIES = [
    {
        "name": "Valid SELECT",
        "sql": """
            SELECT event_name
            FROM events
            LIMIT 10
        """,
        "tables": ["events"],
    },

    {
        "name": "Missing LIMIT",
        "sql": """
            SELECT event_name
            FROM events
        """,
        "tables": ["events"],
    },

    {
        "name": "Excessive LIMIT",
        "sql": """
            SELECT event_name
            FROM events
            LIMIT 500
        """,
        "tables": ["events"],
    },

    {
        "name": "Unsafe UPDATE",
        "sql": """
            UPDATE events
            SET event_name = 'Test'
        """,
        "tables": ["events"],
    },

    {
        "name": "Multiple statements",
        "sql": """
            SELECT * FROM events;
            DELETE FROM events;
        """,
        "tables": ["events"],
    },

    {
        "name": "Unknown table",
        "sql": """
            SELECT *
            FROM customers
        """,
        "tables": ["events"],
    },

    {
        "name": "Invalid column",
        "sql": """
            SELECT fake_column
            FROM events
        """,
        "tables": ["events"],
    },
]


def main():

    with get_connection() as conn:

        for test in TEST_QUERIES:

            print("\n" + "=" * 70)
            print(test["name"])
            print("=" * 70)

            result = validate_sql(
                sql=test["sql"],
                allowed_tables=test["tables"],
                conn=conn,
            )

            print(f"Valid: {result.is_valid}")

            if result.sql:
                print("\nValidated SQL:")
                print(result.sql)

            if result.warnings:
                print("\nWarnings:")

                for warning in result.warnings:
                    print(f"- {warning}")

            if result.errors:
                print("\nErrors:")

                for error in result.errors:
                    print(f"- {error}")


if __name__ == "__main__":
    main()