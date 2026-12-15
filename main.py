from dataprocessing import preprocess_text
from chatbot import recognize_intent , generate_response


print("BOT: Hello! I am your rule-based chatbot.")
print("BOT: You can ask me about programming, AI and ML.")


while True: 
    user= input('YOU : ')
     # Step 1: Preprocessing
    tokens = preprocess_text(user)

    # Step 2: Intent recognition
    intent = recognize_intent(tokens)

    # Step 3: Response generation
    response = generate_response(intent)

    print("BOT:", response)

    # Step 4: Exit condition
    if intent == "goodbye":
        break

