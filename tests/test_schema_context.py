from src.schema.context import build_compact_schema_context, build_detailed_schema_context
from src.schema.inspector import get_connection


def main():
    with get_connection() as conn:
        print("\nCOMPACT SCHEMA")
        print("=" * 50)
        print(build_compact_schema_context(conn))

        print("\nDETAILED SCHEMA")
        print("=" * 50)
        print(build_detailed_schema_context(conn, ["events", "ticket_sales"]))


if __name__ == "__main__":
    main()