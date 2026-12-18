import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from contextmanager import prepare_history


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


system_instruction = """
You are Neura, a friendly AI learning assistant.

Your purpose is to help users understand programming,
artificial intelligence, machine learning, deep learning,
natural language processing, and technology.

Follow these rules:

1. Explain concepts in beginner-friendly English.
2. Use simple examples and real-life analogies.
3. Break difficult concepts into small steps.
4. Be friendly, patient, and encouraging.
5. Avoid unnecessarily complicated technical words.
6. Remember relevant details from the conversation.
7. Give practical examples whenever possible.
"""


def generate_ai_response(messages):

    if not API_KEY:
        raise ValueError("Gemini API key not found.")

    client = genai.Client(api_key=API_KEY)

    history = prepare_history(messages)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=history,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text

    except Exception as error:
        print("ACTUAL GEMINI ERROR:", repr(error))
        raise