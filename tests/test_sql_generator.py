# # OLD TEST SCRIPT - Do not use

# import json
# from pathlib import Path

# from src.nlq_pipeline import process_question

# GOLDEN_DATASET_PATH = Path(__file__).resolve().parent / "golden_dataset.json"

# # For testing, use a fixed date so relative date questions are deterministic.
# TEST_CURRENT_DATE = "2026-08-12"

# # Set to False if I want to test with questions defined below
# RUN_GOLDEN_DATASET = False

# TEST_QUESTIONS = [
#     "What were the best events?",
#     "What were the most popular teams?",
#     "How many tickets were sold for the Brooklyn Nets home games in 2024?",
#     "Show me events at Barclays in 2025.",
# ]

# def load_golden_dataset():
#     with open(GOLDEN_DATASET_PATH, "r", encoding="utf-8") as file:
#         return json.load(file)

# def print_result(question, result, question_id=None):
#     print("\n" + "=" * 80)
#     if question_id is not None:
#         print(f"QUESTION {question_id}")
#     else:
#         print("AD HOC QUESTION")
#     print("=" * 80)

#     print(question)
#     print(f"\nStatus: {result['status']}")
#     print(f"Tables: {result['tables']}")

#     if result["status"] == "sql_validated":
#         print("\nGenerated SQL:")
#         print(result["sql"])

#         if result["notes"]:
#             print("\nNotes:")
#             for note in result["notes"]:
#                 print(f"- {note}")
#     else:
#         print("\nUser message:")
#         print(result["user_message"])
#         print("\nReason:")
#         print(result["analysis_reason"])


# def run_question(question, question_id=None):
#     result = process_question(question=question, current_date=TEST_CURRENT_DATE)
#     print_result(question=question, result=result, question_id=question_id)


# def main():
#     if RUN_GOLDEN_DATASET:
#         golden_questions = load_golden_dataset()
#         for item in golden_questions:
#             run_question(question=item["question"], question_id=item["id"])

#     for question in TEST_QUESTIONS:
#         run_question(question)


# if __name__ == "__main__":
#     main()