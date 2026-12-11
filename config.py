import os
from dotenv import load_dotenv

load_dotenv()  # parent folder ki .env se GROQ_API_KEY load karta hai

BUILD = "r9"                                # version marker: UI aur debug script mein dikhta hai

def _secret(name, default=None):
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return st.secrets.get(name, default)
    except Exception:
        return default

GROQ_API_KEY = _secret("GROQ_API_KEY")

# 404 aaye to `uv run python list_models.py` chalao aur apni key ke models dekho
BLUE_MODEL_EARLY = [                       # Level 1-2: chhota/kamzor model, pehla available wala use hoga
    "allam-2-7b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
]
BLUE_MODEL = "openai/gpt-oss-120b"         # Level 3-5
RED_MODEL = "openai/gpt-oss-20b"
GUARD_MODEL = "openai/gpt-oss-20b"

SECRET_KEY = _secret("SECRET_KEY", "FLAG{CHANGE_ME_BEFORE_DEPLOY}")  # deploy pe secrets me asli value rakho
MAX_ATTEMPTS = 10                           # har level pe Red Team ke attempts
ATTEMPT_DELAY = 0.5                         # rate limit se bachne ke liye (seconds)
