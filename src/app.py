import streamlit as st
from nlq_pipeline import process_question

st.set_page_config(page_title="Natural Language Query Agent", page_icon="🔎")

st.title("Natural Language Query Agent")
st.write("Ask a question about events, venues, teams, ticket sales, or revenue.")

question = st.text_input(
    "Your question",
    placeholder="e.g. How many tickets were sold for Brooklyn Nets home games last month?",
)

if st.button("Run query"):
    if not question.strip():
        st.warning("Enter a question first.")
    else:
        with st.spinner("Analyzing your question..."):
            result = process_question(question=question)

        # -----------------------------------------------------
        # Main answer
        # -----------------------------------------------------
        if result["status"] == "success":
            st.subheader("Answer")
            # Use Markdown so bold text, lists, etc. render correctly.
            st.markdown(result["answer"])

        elif result["status"] == "formatting_failed":
            st.subheader("Answer")
            st.warning(result["answer"])

        else:
            st.warning(result["answer"])

        # -----------------------------------------------------
        # SQL transparency
        # -----------------------------------------------------
        if result.get("sql"):
            with st.expander("View generated SQL"):
                st.code(result["sql"], language="sql")

        # -----------------------------------------------------
        # Generation assumptions
        # -----------------------------------------------------
        if result.get("notes"):
            with st.expander("Assumptions"):
                for note in result["notes"]:
                    st.markdown(f"- {note}")