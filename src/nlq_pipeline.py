from src.question_analyzer import analyze_question
from src.schema_context import build_detailed_schema_context
from src.schema_inspector import get_connection
from src.sql_generator import generate_sql


def process_question(question, current_date=None):
    """
    Run the NLQ pipeline through SQL generation.

    SQL validation and execution will be added later.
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
                "sql": None,
                "notes": [],
            }

        # Step 2: Load detailed schema only for the tables selected by the analyzer.
        schema_context = build_detailed_schema_context(conn, analysis.tables)

    # Step 3: Generate SQL.
    sql_result = generate_sql(
        question=question,
        schema_context=schema_context,
        current_date=current_date,
    )

    return {
        "status": "sql_generated",
        "user_message": None,
        "analysis_reason": analysis.reason,
        "tables": analysis.tables,
        "sql": sql_result.sql,
        "notes": sql_result.notes,
    }