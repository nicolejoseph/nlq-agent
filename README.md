# nlq-agent
Natural Language Query (NLQ) agent that allows a non-technical user to query a structured dataset using plain English.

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

