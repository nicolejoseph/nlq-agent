from src.schema.inspector import build_schema_catalog, get_connection, get_foreign_keys, get_table_schema, list_tables


# Change this accordingly, depending on which functions I want to test
def main():
    with get_connection() as conn:
        # print("Tables:")
        # print(list_tables(conn))
        # print("\nEvents schema:")
        # print(get_table_schema(conn, "events"))
        # print("\nEvents foreign keys:")
        # print(get_foreign_keys(conn, "events"))

        catalog = build_schema_catalog(conn)
        print("Database schema\n")

        for table_name, metadata in catalog.items():
            print(f"TABLE: {table_name}")
            print("  Columns:")

            for column in metadata["columns"]:
                attributes = []
                if column["primary_key"]:
                    attributes.append("PRIMARY KEY")
                if column["not_null"]:
                    attributes.append("NOT NULL")

                attribute_text = f" ({', '.join(attributes)})" if attributes else ""
                print(f"    - {column['name']}: {column['type']}{attribute_text}")

            foreign_keys = metadata["foreign_keys"]
            if foreign_keys:
                print("  Foreign keys:")
                for fk in foreign_keys:
                    print(f"    - {table_name}.{fk['from_column']} -> {fk['to_table']}.{fk['to_column']}")

            print()


if __name__ == "__main__":
    main()