import json
from pathlib import Path
from src.schema_inspector import get_foreign_keys, get_table_schema, list_tables

METADATA_PATH = Path(__file__).resolve().parent / "config" / "schema_metadata.json"


def load_schema_metadata(metadata_path=METADATA_PATH):
    """Load human-authored business metadata for the database."""
    with open(metadata_path, "r", encoding="utf-8") as file:
        return json.load(file)


def build_compact_schema_context(conn):
    """
    Build a compact database catalog for question analysis and table selection.
    Includes:
    - database description
    - business definitions
    - table descriptions
    - key concepts
    - relationships

    Detailed column metadata is intentionally excluded.
    """
    metadata = load_schema_metadata()
    tables_metadata = metadata.get("tables", {})

    lines = [f"Database: {metadata.get('database_description', '')}"]

    business_definitions = metadata.get("business_definitions", {})
    if business_definitions:
        lines.append("\nBusiness definitions:")
        for name, description in business_definitions.items():
            lines.append(f"- {name}: {description}")

    lines.append("\nAvailable tables:")

    for table_name in list_tables(conn):
        table_metadata = tables_metadata.get(table_name, {})
        description = table_metadata.get("description", "No business description provided.")
        key_concepts = table_metadata.get("key_concepts", [])

        lines.append(f"\nTABLE: {table_name}")
        lines.append(f"Purpose: {description}")

        if key_concepts:
            lines.append(f"Key concepts: {', '.join(key_concepts)}")

        foreign_keys = get_foreign_keys(conn, table_name)
        if foreign_keys:
            lines.append("Relationships:")
            for fk in foreign_keys:
                lines.append(f"- {table_name}.{fk['from_column']} -> {fk['to_table']}.{fk['to_column']}")

    return "\n".join(lines)


def build_detailed_schema_context(conn, table_names):
    """Build detailed schema context for selected tables (definitions, columns, keys, constraints)."""
    metadata = load_schema_metadata()
    tables_metadata = metadata.get("tables", {})
    available_tables = set(list_tables(conn))

    invalid_tables = [t for t in table_names if t not in available_tables]
    if invalid_tables:
        raise ValueError(f"Unknown table(s): {invalid_tables}")

    lines = [f"Database: {metadata.get('database_description', '')}"]

    business_definitions = metadata.get("business_definitions", {})
    if business_definitions:
        lines.append("\nBusiness definitions:")
        for name, description in business_definitions.items():
            lines.append(f"- {name}: {description}")

    for table_name in table_names:
        table_metadata = tables_metadata.get(table_name, {})
        description = table_metadata.get("description", "No business description provided.")

        lines.extend([f"\nTABLE: {table_name}", f"Purpose: {description}", "Columns:"])

        for column in get_table_schema(conn, table_name):
            attributes = []
            if column["primary_key"]:
                attributes.append("PRIMARY KEY")
            if column["not_null"]:
                attributes.append("NOT NULL")

            attributes_text = f" [{', '.join(attributes)}]" if attributes else ""
            lines.append(f"- {column['name']} {column['type']}{attributes_text}")

        foreign_keys = get_foreign_keys(conn, table_name)
        if foreign_keys:
            lines.append("Relationships:")
            for fk in foreign_keys:
                lines.append(f"- {table_name}.{fk['from_column']} -> {fk['to_table']}.{fk['to_column']}")

    return "\n".join(lines)