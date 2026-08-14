import sqlite3

import sqlglot
from pydantic import BaseModel, Field
from sqlglot import exp
from sqlglot.errors import ParseError

MAX_ROWS = 100

# TO DO: Move pydantic models elsewhere
class SQLValidationResult(BaseModel):
    is_valid: bool
    sql: str | None = None
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


def validate_sql(sql, allowed_tables, conn=None):
    """
    Validate generated SQL before execution.

    Checks:
    - Valid SQLite syntax
    - Exactly one SQL statement
    - Read-only query only
    - Only allowed tables are referenced
    - Enforces a maximum result limit
    - Optionally checks the query against SQLite itself
    """
    errors = []
    warnings = []

    # ---------------------------------------------------------
    # 1. Parse the SQL
    # ---------------------------------------------------------

    try:
        statements = sqlglot.parse(sql, read="sqlite")
        statements = [statement for statement in statements if statement is not None]

    except ParseError as error:
        return SQLValidationResult(is_valid=False, errors=[f"Invalid SQLite SQL: {error}"])

    # ---------------------------------------------------------
    # 2. Allow exactly one statement
    # ---------------------------------------------------------

    if len(statements) != 1:
        return SQLValidationResult(is_valid=False, errors=["Exactly one SQL statement is allowed."])

    statement = statements[0]

    # ---------------------------------------------------------
    # 3. Read-only queries only
    # ---------------------------------------------------------

    if not isinstance(statement, exp.Query):
        return SQLValidationResult(is_valid=False, errors=["Only read-only SELECT queries are allowed."])

    # Prevent SELECT ... INTO style operations.
    if statement.find(exp.Into):
        return SQLValidationResult(is_valid=False, errors=["SELECT INTO is not allowed."])

    # ---------------------------------------------------------
    # 4. Check referenced tables
    # ---------------------------------------------------------

    cte_names = {cte.alias_or_name for cte in statement.find_all(exp.CTE)}
    referenced_tables = {table.name for table in statement.find_all(exp.Table) if table.name not in cte_names}

    allowed_tables = set(allowed_tables)
    unknown_tables = referenced_tables - allowed_tables

    if unknown_tables:
        errors.append(
            f"Query references table(s) that were not provided in the schema context: {sorted(unknown_tables)}"
        )

    # ---------------------------------------------------------
    # 5. Enforce safety row limit
    # ---------------------------------------------------------

    limit = statement.args.get("limit")

    if limit is None:
        statement = statement.limit(MAX_ROWS)
        warnings.append(f"Safety LIMIT {MAX_ROWS} was added.")

    else:
        limit_expression = limit.args.get("expression")

        if limit_expression is None or not limit_expression.is_int:
            errors.append("LIMIT must be a positive integer.")

        else:
            limit_value = int(limit_expression.to_py())

            if limit_value <= 0:
                errors.append("LIMIT must be greater than zero.")

            elif limit_value > MAX_ROWS:
                statement = statement.limit(MAX_ROWS)
                warnings.append(
                    f"LIMIT {limit_value} exceeded the maximum allowed result size and was changed to LIMIT {MAX_ROWS}."
                )

    if errors:
        return SQLValidationResult(is_valid=False, errors=errors, warnings=warnings)

    # Convert the validated AST back to SQLite SQL.
    validated_sql = statement.sql(dialect="sqlite")

    # ---------------------------------------------------------
    # 6. Let SQLite validate the query
    # ---------------------------------------------------------

    if conn is not None:
        try:
            conn.execute(f"EXPLAIN QUERY PLAN {validated_sql}")

        except sqlite3.Error as error:
            return SQLValidationResult(
                is_valid=False,
                errors=[f"SQLite rejected the query: {error}"],
                warnings=warnings,
            )

    return SQLValidationResult(is_valid=True, sql=validated_sql, errors=[], warnings=warnings)
