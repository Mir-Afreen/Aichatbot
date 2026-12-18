
def add_message(messages, role, content):

    messages.append({
        "role": role,
        "content": content
    })


def prepare_history(messages, limit=12):

    # Get the most recent messages
    recent_messages = messages[-limit:]

    history = []

    for message in recent_messages:

        role = message["role"]

        # Convert assistant role into Gemini model role
        if role == "assistant":
            role = "model"

        history.append({
            "role": role,
            "parts": [
                {"text": message["content"]}
            ]
        })

    return history
