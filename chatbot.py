
from intent import intents
from response import responses
import random
import re


def recognize_intent(tokens, original_text=""):

    # Original user message
    original_text = original_text.lower().strip()

    # Preprocessed user message
    text = " ".join(tokens).lower()

    for intent, keywords in intents.items():

        for keyword in keywords:

            keyword = keyword.lower()

            pattern = r"\b" + re.escape(keyword) + r"\b"

            # Search in original and processed messages
            if (re.search(pattern, original_text) or
                    re.search(pattern, text)):

                return intent

    return "unknown"


def generate_response(intent):

    possible_responses = responses.get(
        intent,
        responses["unknown"]
    )

    return random.choice(possible_responses)
