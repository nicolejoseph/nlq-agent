import streamlit as st

from src.config.openai_key import get_openai_api_key
from src.nlq_pipeline import process_question

AVATARS = {"assistant": "🤖", "user": "👤"}


def set_styles():
    st.markdown(
        """
        <style>
        .stApp {
            background: #f6f8fc;
        }

        [data-testid="stHeader"] {
            background: rgba(246, 248, 252, 0);
        }

        .app-title {
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
            color: #172033;
        }

        .app-subtitle {
            color: #667085;
            margin-top: 0;
            margin-bottom: 1.5rem;
        }

        div[data-testid="stChatMessage"] {
            border-radius: 14px;
        }

        div[data-testid="stChatInput"] > div:focus-within {
            border-color: #4967d1 !important;
            box-shadow: 0 0 0 2px rgba(73, 103, 209, 0.18) !important;
        }

        div[data-testid="stExpander"] {
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_assistant_message(message):
    """
    Render an assistant response along with optional SQL
    and generation notes.
    """
    status = message.get("status")
    if status == "success":
        st.markdown(message["content"])
    else:
        st.warning(message["content"])

    if message.get("sql"):
        with st.expander("View generated SQL"):
            st.code(message["sql"], language="sql")

    if message.get("notes"):
        with st.expander("Assumptions"):
            for note in message["notes"]:
                st.markdown(f"- {note}")

    if message.get("sql"):
        st.caption(
            "This tool is powered by generative AI. Responses and generated SQL "
            "may contain errors, so please review important results before relying on them."
        )


def main():
    st.set_page_config(page_title="Natural Language Query Agent", page_icon="🔎", layout="centered")

    if not get_openai_api_key():
        st.error("OPENAI_API_KEY is not configured. Ensure it is added to Streamlit Cloud secrets.")
        st.stop()

    set_styles()

    with st.sidebar:
        st.header("About this data")
        st.write(
            "Ask about events, venues, teams, ticket sales, ticket prices, "
            "and revenue in the available sports and entertainment database."
        )
        st.info("For best results, include a clear team, venue, metric, or time period.")

        st.subheader("Example questions")
        st.markdown(
            """
            - How many tickets were sold for Brooklyn Nets home games last year?
            - Which events at Barclays Center had the highest average ticket price in 2025?
            - Show me the top 5 event categories by total revenue.
            """
        )

    st.markdown('<div class="app-title">🔎 Natural Language Query Agent</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <p class="app-subtitle">
        Ask questions in plain English about events, venues, teams,
        ticket sales, ticket prices, and revenue. Each question is processed independently.
        </p>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # Chat history for display only.
    # ---------------------------------------------------------
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hi! 👋 Ask me a question about the sports and entertainment database, "
                    "or check the sidebar for a few examples to get started."
                ),
                "status": "success",
                "sql": None,
                "notes": [],
            }
        ]

    # Render previous messages.
    for message in st.session_state.messages:
        with st.chat_message(message["role"], avatar=AVATARS.get(message["role"])):
            if message["role"] == "assistant":
                render_assistant_message(message)
            else:
                st.markdown(message["content"])

    # ---------------------------------------------------------
    # User input
    # ---------------------------------------------------------
    user_question = st.chat_input("Try: Which 5 events generated the most ticket revenue last year?")

    if user_question:
        # Display and save user question.
        st.session_state.messages.append({"role": "user", "content": user_question})

        with st.chat_message("user", avatar=AVATARS["user"]):
            st.markdown(user_question)

        # -----------------------------------------------------
        # Run NLQ pipeline
        # -----------------------------------------------------
        with st.chat_message("assistant", avatar=AVATARS["assistant"]):
            with st.spinner("Analyzing your question..."):
                try:
                    result = process_question(question=user_question)
                except Exception:
                    result = {
                        "status": "error",
                        "answer": "Something went wrong while processing your request. Please try again.",
                        "sql": None,
                        "notes": [],
                    }

            assistant_message = {
                "role": "assistant",
                "content": result["answer"],
                "status": result["status"],
                "sql": result.get("sql"),
                "notes": result.get("notes", []),
            }
            render_assistant_message(assistant_message)

        # Save assistant response so it remains after reruns.
        st.session_state.messages.append(assistant_message)


if __name__ == "__main__":
    main()
