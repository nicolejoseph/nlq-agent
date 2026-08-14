from src.question_analyzer import analyze_question
from src.schema_context import build_detailed_schema_context
from src.schema_inspector import get_connection
from src.sql_generator import generate_sql
from src.sql_validator import validate_sql


def process_question(question, current_date=None):
    """
    Run the NLQ pipeline through SQL validation.

    SQL execution and response formatting will be added later.
    """
    with get_connection() as conn:
        # Step 1: Analyze the question and select tables.
        analysis = analyze_question(question, conn=conn)

        # Stop early if the database cannot reliably answer the question.
        if analysis.status != "answerable":
            return {
                "status": analysis.status,
                "user_message": analysis.user_message,
                "analysis_reason": analysis.reason,
                "tables": [],
                "generated_sql": None,
                "sql": None,
                "notes": [],
                "validation_errors": [],
                "validation_warnings": [],
            }

        # Step 2: Load detailed schema only for the tables selected by the analyzer.
        schema_context = build_detailed_schema_context(conn, analysis.tables)

        # Step 3: Generate SQL.
        sql_result = generate_sql(
            question=question,
            schema_context=schema_context,
            current_date=current_date,
        )
        generated_sql = sql_result.sql

        # Step 4: Validate SQL.
        validation = validate_sql(
            sql=generated_sql,
            allowed_tables=analysis.tables,
            conn=conn,
        )

        # Stop if SQL validation fails.
        if not validation.is_valid:
            return {
                "status": "validation_failed",
                "user_message": "I wasn't able to generate a safe, valid query for that request.",
                "analysis_reason": analysis.reason,
                "tables": analysis.tables,
                "generated_sql": generated_sql,
                "sql": None,
                "notes": sql_result.notes,
                "validation_errors": validation.errors,
                "validation_warnings": validation.warnings,
            }

        # SQL passed validation.
        return {
            "status": "sql_validated",
            "user_message": None,
            "analysis_reason": analysis.reason,
            "tables": analysis.tables,
            "generated_sql": generated_sql,
            "sql": validation.sql,
            "notes": sql_result.notes,
            "validation_errors": [],
            "validation_warnings": validation.warnings,
        }