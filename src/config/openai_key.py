from dotenv import load_dotenv

load_dotenv()

def get_openai_api_key() -> str | None:
    import os

    try:
        import streamlit as st
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return os.getenv("OPENAI_API_KEY")