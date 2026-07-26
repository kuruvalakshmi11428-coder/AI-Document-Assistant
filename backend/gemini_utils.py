import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY was not found. Add it to the project's .env file."
    )

client = genai.Client(api_key=API_KEY)


def summarize_text(text: str) -> str:
    """Generate a simple summary from extracted document text."""

    if not text or not text.strip():
        raise ValueError("The document contains no readable text.")

    # Temporary safety limit for the first version.
    limited_text = text[:30_000]

    prompt = f"""
You are an AI document assistant.

Summarize the document below in simple English.

Include:
1. Main topic
2. Important points
3. Important names and dates, if present
4. A short conclusion

Keep the answer under 200 words.

Document:
{limited_text}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            max_output_tokens=500,
            temperature=0.5,
        ),
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text