from datetime import date
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

from src.config.model_config import SQL_GENERATOR_LLM
from src.config.openai_key import get_openai_api_key

client = OpenAI(api_key=get_openai_api_key())

# TO DO: Move all pydantic models elsewhere
class SQLGeneration(BaseModel):
    sql: str
    notes: list[str] = Field(default_factory=list)


# TO DO: Move this to a config file
SQL_GENERATOR_PROMPT = """
You generate SQL for a Natural Language Query application.

Generate exactly one valid SQLite query that answers the user's question.

Rules:
- Use only tables and columns provided in the schema context.
- Use the provided business definitions when interpreting metrics.
- Generate read-only SQL only.
- Do not generate INSERT, UPDATE, DELETE, ALTER, DROP, CREATE, TRUNCATE, PRAGMA, or other database-modifying operations.
- Use the provided current date when interpreting relative dates. "Last month" means the previous calendar month.
- For any query that may return multiple rows, if the user does not specify a result count, add LIMIT 10 and mention the default limit
  in notes. Do not add a LIMIT to single-value aggregate queries such as COUNT, SUM, or AVG.

Text matching:
- User-provided text may be a partial version of the value stored in the database.
- When appropriate, use case-insensitive substring matching with LOWER(column) and LIKE.
- Use the meaningful identifying portion of the user's text and ignore unimportant words such as "the" when appropriate.
- Do not invent a full database value that was not provided in the schema or user question.

Examples:

User:
"How many events were held at Barclays in 2024?"
Appropriate text filter:
LOWER(v.venue_name) LIKE '%barclays%'

User:
"How many tickets were sold for the Nets home games in 2024?"
Appropriate text filter:
LOWER(e.home_team) LIKE '%nets%'

User:
"How many tickets were sold last month?"
Current date: 2026-08-12
Appropriate date filter:
sale_date >= '2026-07-01'
AND sale_date < '2026-08-01'

Notes:
- Use notes only for meaningful assumptions or defaults made while generating the query.
- If no assumptions or defaults were necessary, return an empty notes list.
"""


def generate_sql(question, schema_context, current_date=None):
    """
    Generate a SQLite query from a natural-language question.

    The question should already have been classified as answerable by the question analyzer.
    """
    if current_date is None:
        current_date = date.today().isoformat()

    user_context = f"""
Current date:
{current_date}

Database schema and business context:

{schema_context}

User question:
{question}
"""

    completion = client.chat.completions.parse(
        model=SQL_GENERATOR_LLM,
        messages=[
            {"role": "system", "content": SQL_GENERATOR_PROMPT},
            {"role": "user", "content": user_context},
        ],
        response_format=SQLGeneration,
    )

    result = completion.choices[0].message.parsed
    if result is None:
        raise RuntimeError("SQL generator did not return a parsed result.")

    return result