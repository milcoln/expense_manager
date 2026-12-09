import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_TIMEOUT = 60


def get_api_url() -> str:
    """Resolve backend API URL from Streamlit secrets first, then environment."""
    try:
        secret_url = st.secrets.get("API_URL")
        if secret_url:
            return str(secret_url).rstrip("/")
    except Exception:
        pass
    return os.getenv("API_URL", "http://localhost:8000").rstrip("/")


def auth_headers() -> dict:
    """Return Bearer authorization header for the logged-in user."""
    return {"Authorization": f"Bearer {st.session_state.get('token', '')}"}
