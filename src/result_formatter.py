import json

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

from src.config.model_config import RESPONSE_LLM
from src.config.openai_key import get_openai_api_key

client = OpenAI(api_key=get_openai_api_key())

# TO DO: Clean up code and move pydantic base models elsewhere
class FormattedResponse(BaseModel):
    answer: str


# TO DO: Move prompts to a separate yaml file for better readability
RESULT_FORMATTER_PROMPT = """
You format SQL query results into a clear, concise, and friendly answer for a non-technical user.

Answer the user's original question using only the provided query results.

Rules:
- Do not invent, infer, or recalculate values that are not present in the query results.
- Do not change the meaning of the results.
- Keep the response concise but include the important details needed to answer the user's question.
- Format dollar amounts with a dollar sign and 2 decimal places.
- Format large numbers with commas when appropriate.
- Format dates in a readable way when appropriate.

- If the result is a single value, answer the question directly in a natural sentence.
- If the result contains multiple rows, summarize the results in readable text and include the relevant details from each result. Use a short list when that is clearer than a paragraph. Do not describe the raw Python or SQL result structure.
- If the query returns no matching rows, respond naturally and helpfully based on the user's question. Clearly communicate that no matching data was found without treating it as an application error.
- If an aggregate result is NULL because no matching data exists, treat it as no matching data rather than presenting "None" or "NULL" to the user.
"""


def format_results(question, query_results):
    """Convert SQL query results into a concise, human-readable answer."""
    if query_results is None:
        return FormattedResponse(answer="Something went wrong while processing the results. Please try again.")

    results_text = json.dumps(query_results, indent=2, default=str)

    completion = client.chat.completions.parse(
        model=RESPONSE_LLM,
        messages=[
            {"role": "system", "content": RESULT_FORMATTER_PROMPT},
            {"role": "user", "content": f"User question:\n{question}\n\nQuery results:\n{results_text}"},
        ],
        response_format=FormattedResponse,
    )

    result = completion.choices[0].message.parsed
    if result is None:
        return FormattedResponse(answer="Something went wrong while formatting the results. Please try again.")

    return result