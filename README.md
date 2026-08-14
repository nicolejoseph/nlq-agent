# NLQ Agent

A Natural Language Query (NLQ) agent that allows non-technical users to query a structured sports and entertainment dataset using plain English. The application translates a user's question into SQL, validates and executes the query against a SQLite database, and returns a concise natural language answer alongside the generated SQL for transparency.

**Live Demo:** [Try the Streamlit app](https://nlq-agent-poc.streamlit.app/)

## Architecture & Request Flow

The application uses a modular, single turn pipeline that separates LLM based reasoning from deterministic database and safety operations.

```text
User Question
     │
     ▼
Question Analyzer (LLM Based)
     │  Classifies the user question and selects relevant tables
     ▼
Schema Context Builder
     │  Loads detailed schema only for the selected tables
     ▼
SQL Generator (LLM Based)
     │  Generates SQL using table schema + business context
     ▼
SQL Validator
     │  Enforces read-only access, valid tables/columns, syntax, and row limits
     ▼
SQL Executor
     │  Executes validated SQL against SQLite
     ▼
Result Formatter (LLM Based)
     │  Converts query results into a concise natural language response
     ▼
Streamlit UI
```

### Pipeline Components

* **Question Analyzer** — Determines whether a question is answerable using the available data and selects the minimum set of relevant tables. Ambiguous or unsupported requests are stopped before SQL generation.
* **Schema Context Builder** — Uses SQLite schema inspection plus human authored metadata to provide the SQL generator with detailed context only for the selected tables.
* **SQL Generator** — Translates the user's question into a single read-only SQL query using the selected schema, business definitions, and current date.
* **SQL Validator** — Parses the generated query and applies deterministic safety checks before it can reach the database.
* **SQL Executor** — Runs validated SQL using the application's read-only SQLite connection.
* **Result Formatter** — Converts the returned rows into a concise, user friendly answer.
* **Streamlit UI** — Provides a lightweight chat style interface. 

### Design Choice: Deterministic Pipeline vs. Tool Calling Agent

This design intentionally uses a sequential orchestration pipeline rather than a free-running tool calling agent. The individual stages are easier to test independently, and deterministic controls are used where LLM reasoning is unnecessary.

The schema inspection and database operations are implemented as modular functions, so they could be exposed as agent tools in a larger or less predictable environment. For example, a future tool-calling agent could dynamically use functions such as `list_tables()`, `get_table_schema()`, and `execute_query()` to explore the database and decide which steps to take.


## LLM Testing & Evaluation

I used a small golden dataset of representative user questions to test the NLQ pipeline incrementally, including question analysis, SQL generation, validation/execution, and the final user facing response.

Testing was performed at both the component and end to end levels. I also ran an initial baseline experiment using the full database schema directly in the LLM context before introducing schema discovery and table selection.

Detailed test cases, generated SQL, execution results, and pass/fail notes are documented here: **[NLQ Agent - Golden Dataset & Agent Testing/Evaluation](https://docs.google.com/spreadsheets/d/1bUZ4vAHswDctqXfChKQQVJJrwGp3Hdgu8gK6GHeMAkQ/edit?usp=sharing)**

The evaluation spreadsheet includes:

* Golden dataset and evaluation criteria
* Baseline NLQ-to-SQL testing
* Question analyzer evaluation
* SQL generator evaluation
* SQL validation and execution testing
* End to end application evaluation

