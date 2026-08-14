import os
from typing import Literal, Self

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, model_validator

from src.config.model_config import ANALYZER_LLM
from src.config.openai_key import get_openai_api_key
from src.schema_context import build_compact_schema_context
from src.schema_inspector import get_connection, list_tables

client = OpenAI(api_key=get_openai_api_key())

# TO DO: move this and other Pydantic Models to a models folder later
class QuestionAnalysis(BaseModel):
    status: Literal["answerable", "ambiguous", "unsupported"]
    tables: list[str]
    entities: list[str]
    reason: str
    user_message: str | None

    @model_validator(mode="after")
    def validate_status_fields(self) -> Self:
        if self.status == "answerable":
            if self.user_message is not None:
                raise ValueError("user_message must be null when status is answerable.")
        else:
            if self.user_message is None or not self.user_message.strip():
                raise ValueError("user_message must be provided when status is ambiguous or unsupported.")

        return self


# TO DO: Move this to a yaml file later
SYSTEM_PROMPT = """
You are the question-analysis stage of a Natural Language Query system for a structured SQL database.
Your job is NOT to generate SQL.

Your responsibilities are:
1. Decide whether the user's question can be answered using the available database.
2. If it can be answered, identify the minimum set of tables needed to answer it.
3. Identify important named entities or database values from the question that may later need to be matched against database values.
4. Detect questions that are too ambiguous to answer reliably.

Use one of these statuses:
answerable: The available database contains the information required to answer the question, and the user's intent is sufficiently clear.
ambiguous: The database may contain the information needed, but the user's request is too ambiguous to determine a reliable interpretation. Different reasonable interpretations could produce meaningfully different answers.
unsupported: The database does not contain the information required to answer the question, or the user is asking for subjective or general-world information that is not represented in the database.

Rules:
- Use the provided database context and business definitions when interpreting the user's question.
- Do not mark a question as ambiguous if its meaning can be reasonably resolved using the provided context.
- A minor spelling error should not automatically make a question ambiguous or unsupported when the user's intended meaning is reasonably clear.

- Use only table names that appear in the provided database catalog.
- Select every table required to answer the question, including bridge tables required for joins.
- Select the minimum set of tables necessary.
- Do not invent tables or columns.
- Do not classify a question as unsupported merely because it requires multiple tables, joins, aggregation, date logic, or a calculated metric.
- Do not generate SQL.

- If the question is answerable, return the relevant tables and any important entities mentioned by the user.
- If the question is ambiguous, return an empty table list and provide a short, friendly user-facing message explaining what is unclear and how the user could make the request more specific.
- If the question is unsupported, return an empty table list and provide a short user-facing message explaining that the available database cannot answer the request.
- For answerable questions, user_message should be null.
- Do not ask the user a follow-up question. This application is single-turn. For ambiguous or unsupported requests, provide a statement asking the user to try again with a clearer or more relevant question.

Examples:

User: "Who is the greatest basketball player of all time?"
Expected behavior:
Status = unsupported.
The database contains event and ticketing data but does not contain subjective player rankings.
A suitable user message would be: "I can't answer that using the available event and ticketing data. Please try a question about events, venues, teams, ticket sales, or revenue."

User: "What were the best events?"
Expected behavior:
Status = ambiguous.
"Best" does not specify a measurable criterion.
A suitable user message would be: "That request is too ambiguous to answer reliably. Please try a more specific question, such as which events had the highest revenue, most tickets sold, or highest average ticket price."

User: "How many tickets were sold last month?"
Expected behavior:
Status = answerable if ticket sales and sale dates are available in the database.
Select the tables connected to ticket sales data.

User: "Which venue generated the most ticket revenue in 2024?"
Expected behavior:
Status = answerable.
Select all tables necessary to connect venue information to event and ticket sales data.
"""


def analyze_question(question, conn=None):
    """
    Analyze a natural-language question and determine which database tables are 
    required to generate a relevant SQL query.
    """
    close_connection = False

    if conn is None:
        conn = get_connection()
        close_connection = True

    try:
        schema_context = build_compact_schema_context(conn)

        completion = client.chat.completions.parse(
            model=ANALYZER_LLM,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Database catalog:\n\n{schema_context}\n\nUser question:\n{question}"},
            ],
            response_format=QuestionAnalysis,
        )

        analysis = completion.choices[0].message.parsed
        if analysis is None:
            raise RuntimeError("Question analyzer did not return a parsed result.")

        # Defensive check: The model may only select real tables.
        available_tables = set(list_tables(conn))
        invalid_tables = [t for t in analysis.tables if t not in available_tables]

        if invalid_tables:
            raise ValueError(f"Question analyzer returned unknown tables: {invalid_tables}")

        return analysis

    finally:
        if close_connection:
            conn.close()