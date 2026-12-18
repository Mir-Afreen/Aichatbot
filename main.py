from dataprocessing import preprocess_text
from chatbot import recognize_intent , generate_response

from storage import load_chats, save_chats
from contextmanager import add_message
from gemini_client import generate_ai_response


# Load existing conversations
chats = load_chats()


# Create a new conversation if chat 1 doesn't exist
chat_id = "1"

if chat_id not in chats:
    chats[chat_id] = {
        "title": "New conversation",
        "messages": []
    }


# Get messages from selected conversation
messages = chats[chat_id]["messages"]


print("\n================================")
print("       Welcome to NEURA")
print("  Your Friendly AI Assistant")
print("================================")

print("\nType 'exit' to end the conversation.\n")


while True:

    user_message = input("You: ").strip()

    if not user_message:
        continue

    if user_message.lower() == "exit":
        print("\nNeura: Goodbye! Have a wonderful day!")
        break

    # Save user message
    add_message(messages, "user", user_message)

    try:
        # Generate response using conversation history
        reply = generate_ai_response(messages)

        print("\nNeura:", reply, "\n")

        # Save assistant response
        add_message(messages, "assistant", reply)

        # Save updated conversation
        save_chats(chats)

    except Exception as error:
        # Remove the unanswered user message from history
        messages.pop()

        print("\nNeura: Sorry, something went wrong.")
        print("Error:", error, "\n")


print("Conversation saved successfully!")

# print("BOT: Hello! I am your rule-based chatbot.")
# print("BOT: You can ask me about programming, AI and ML.")


# while True: 
#     user= input('YOU : ')
#      # Step 1: Preprocessing
#     tokens = preprocess_text(user)

#     # Step 2: Intent recognition
#     intent = recognize_intent(tokens)

#     # Step 3: Response generation
#     response = generate_response(intent)

#     print("BOT:", response)

#     # Step 4: Exit condition
#     if intent == "goodbye":
#         break

