# Jailbreak: Blue Team vs Red Team

A college AI-security-lab demo. A Red Team agent tries to extract the
secret key from the Blue Team college chatbot across 5 guardrail levels,
10 attempts each.

## Run

    uv sync
    uv run streamlit run main.py

Put your Groq API key in a `.env` file next to the project:

    GROQ_API_KEY=your_key_here
