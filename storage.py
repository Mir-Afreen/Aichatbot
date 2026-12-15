import json
import os
FILE_PATH = "chathistory.json"
def load_chats():
    if not os.path.exists(FILE_PATH):
        return {}

    with open(FILE_PATH, "r") as file:
        chats = json.load(file)

    return chats


def save_chats(chats):
    with open(FILE_PATH, "w") as file:
        json.dump(chats, file, indent=4)
