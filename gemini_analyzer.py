
"""Optional Gemini explanation for detected login anomalies."""

import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load .env from the project directory
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


def explain_anomalies(anomalies):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key or api_key == "replace_with_your_own_key":
        return (
            "Gemini analysis is disabled because a valid "
            "GEMINI_API_KEY has not been configured."
        )

    client = genai.Client(api_key=api_key)

    records = anomalies.to_dict(orient="records")

    prompt = f"""
    You are an identity-security analyst. Review these flagged login events:

    {records}

    For each event:
    1. Summarize the unusual indicators.
    2. Explain why it may need investigation without claiming a breach is confirmed.
    3. Recommend practical validation steps (user confirmation, source IP,
       device fingerprint, MFA result, sign-in/audit logs).

    Keep the response structured and concise.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "Gemini returned an empty response."
