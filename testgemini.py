
from storage import load_chats, save_chats
from contentmanager import add_message

# Load existing conversations
chats = load_chats()

# Select chat number 1
chat_id = "1"

# Get its messages
messages = chats[chat_id]["messages"]

# Add a new message
add_message(messages, "user", "Explain Python functions")

# Save updated conversations
save_chats(chats)

print("Conversation saved successfully!")
print(messages)
