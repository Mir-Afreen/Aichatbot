
from dataprocessing import preprocess_text
from chatbot import recognize_intent, generate_response

from intent import intents
from storage import load_chats, save_chats
from contextmanager import add_message
from gemini_client import generate_ai_response


# ---------------------------------
# 1. Load Existing Conversations
# ---------------------------------

chats = load_chats()

chat_id = "1"

if chat_id not in chats:
    chats[chat_id] = {
        "title": "New conversation",
        "messages": []
    }

messages = chats[chat_id]["messages"]


# ---------------------------------
# 2. Define Rule-Based Intents
# ---------------------------------

rule_based_intents = [
    "greeting",
    "goodbye",
    "thanks",
    "bot_identity",
    "help",
    "good_mood"
]


# ---------------------------------
# 3. Welcome Message
# ---------------------------------

print("\n================================")
print("       Welcome to NEURA")
print("  Your Friendly AI Assistant")
print("================================")

print("\nType 'exit' to end the conversation.\n")


# ---------------------------------
# 4. Main Chat Loop
# ---------------------------------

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

        # Step 1: Preprocess user message
        tokens = preprocess_text(user_message)

        # Step 2: Recognize intent
        intent = recognize_intent(
            tokens,
            original_text=user_message
        )

        print(f"\nDetected Intent: {intent}")

        # Step 3: Check whether intent exists
        if intent not in intents:
            reply = generate_ai_response(messages)
            print("Response Source: Gemini")

        # Step 4: Generate rule-based response
        elif intent in rule_based_intents:
            reply = generate_response(intent)
            print("Response Source: Rule-Based")

        # Step 5: Generate AI response
        else:
            reply = generate_ai_response(messages)
            print("Response Source: Gemini")

        # Step 6: Display response
        print("\nNeura:", reply, "\n")

        # Step 7: Save assistant response
        add_message(messages, "assistant", reply)

        # Step 8: Save conversation
        save_chats(chats)

    except Exception as error:

        # Remove unanswered user message
        messages.pop()

        print("\nNeura: Sorry, something went wrong.")
        print("Error:", error, "\n")


# ---------------------------------
# 5. Final Save
# ---------------------------------

save_chats(chats)

print("\nConversation saved successfully!")
