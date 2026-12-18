def add_message(messages, role, content):
    messages.append({
        "role": role,
        "content": content
    })


def prepare_history(messages):
    history = []

    for message in messages:
        role = message["role"]

        if role == "assistant":
            role = "model"

        history.append({
            "role": role,
            "parts": [
                {"text": message["content"]}
            ]
        })

    return history