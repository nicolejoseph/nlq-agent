from src.llm.question_analyzer import analyze_question
from src.llm.result_formatter import format_results
from src.llm.sql_generator import generate_sql
from src.schema.context import build_detailed_schema_context
from src.schema.inspector import get_connection
from src.sql.executor import execute_query
from src.sql.validator import validate_sql


def process_question(question, current_date=None):
    """Run the complete Natural Language Query pipeline."""
    with get_connection() as conn:
        # -----------------------------------------------------
        # Step 1: Analyze question
        # -----------------------------------------------------
        analysis = analyze_question(question, conn=conn)

        if analysis.status != "answerable":
            return {
                "status": analysis.status,
                "answer": analysis.user_message,
                "sql": None,
                "notes": [],
                "tables": [],
            }

        # -----------------------------------------------------
        # Step 2: Retrieve detailed schema
        # -----------------------------------------------------
        schema_context = build_detailed_schema_context(conn, analysis.tables)

        # -----------------------------------------------------
        # Step 3: Generate SQL
        # -----------------------------------------------------
        sql_result = generate_sql(
            question=question,
            schema_context=schema_context,
            current_date=current_date,
        )
        generated_sql = sql_result.sql

        # -----------------------------------------------------
        # Step 4: Validate SQL
        # -----------------------------------------------------
        validation = validate_sql(
            sql=generated_sql,
            allowed_tables=analysis.tables,
            conn=conn,
        )

        if not validation.is_valid:
            return {
                "status": "validation_failed",
                "answer": "I wasn't able to generate a safe, valid query for that request. Please try again.",
                "sql": generated_sql,
                "notes": sql_result.notes,
                "tables": analysis.tables,
                "validation_errors": validation.errors,
            }

        validated_sql = validation.sql

        # -----------------------------------------------------
        # Step 5: Execute SQL
        # -----------------------------------------------------
        try:
            query_results = execute_query(conn, validated_sql)
        except Exception as error:
            return {
                "status": "execution_failed",
                "answer": "I wasn't able to run the generated query successfully. Please try again.",
                "sql": validated_sql,
                "notes": sql_result.notes,
                "tables": analysis.tables,
                "execution_error": str(error),
            }

    # ---------------------------------------------------------
    # Step 6: Format results
    # ---------------------------------------------------------
    try:
        formatted_response = format_results(
            question=question,
            query_results=query_results,
        )
    except Exception as error:
        return {
            "status": "formatting_failed",
            "answer": "The query ran successfully, but I wasn't able to format the results into an answer. Please try again.",
            "sql": validated_sql,
            "notes": sql_result.notes,
            "tables": analysis.tables,
            "query_results": query_results,
            "formatting_error": str(error),
        }

    # ---------------------------------------------------------
    # Success
    # ---------------------------------------------------------
    return {
        "status": "success",
        "answer": formatted_response.answer,
        "sql": validated_sql,
        "notes": sql_result.notes,
        "tables": analysis.tables,
        "query_results": query_results,
        "validation_warnings": validation.warnings,
    }