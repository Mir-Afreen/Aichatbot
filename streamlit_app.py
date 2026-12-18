
import streamlit as st

from dataprocessing import preprocess_text
from chatbot import recognize_intent, generate_response
from intent import intents

from storage import load_chats, save_chats
from contextmanager import add_message
from gemini_client import generate_ai_response


# -----------------------------------------
# 1. Streamlit Page Configuration
# -----------------------------------------

st.set_page_config(
    page_title="Neura Chatbot",
    page_icon="🤖",
    layout="wide"
)


# -----------------------------------------
# 2. Custom CSS
# -----------------------------------------


st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #102A43;
    color: white;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #1F4E79;
}

/* Chat message bubbles */
[data-testid="stChatMessage"] {
    background-color: #1F4E79;
    border-radius: 14px;
    padding: 15px;
}

/* CODE BLOCK BACKGROUND */
[data-testid="stChatMessage"] pre {
    background-color: #0B1929 !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 10px !important;
    padding: 16px !important;
}

/* CODE BLOCK TEXT */
[data-testid="stChatMessage"] pre code {
    color: #E2E8F0 !important;
    background-color: transparent !important;
}

/* INLINE CODE */
[data-testid="stChatMessage"] code {
    background-color: #0B1929 !important;
    color: #7DD3FC !important;
    border-radius: 4px;
    padding: 3px 5px;
}

/* Normal chat text */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #FFFFFF !important;
}

/* Chat input */
.stChatInput textarea {
    color: white !important;
}
/* Top and bottom areas - dark blue */
[data-testid="stHeader"],
[data-testid="stBottom"] {
    background-color: #102A43 !important;
}

/* Main background */
[data-testid="stAppViewContainer"] {
    background-color: #102A43 !important;
}
/* Bottom area */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottom"] > div > div {
    background-color: #102A43 !important;
}

/* Bottom chat input area */
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div {
    background-color: #102A43 !important;
}
/* Send button */
/* Send button */
[data-testid="stChatInput"] button {
    background-color: #1F4E79 !important;
    border: 1px solid #1F4E79 !important;
    color: white !important;
    border-radius: 8px !important;
}

/* Send button hover */
[data-testid="stChatInput"] button:hover {
    background-color: #3B82F6 !important;
    border-color: #3B82F6 !important;
}
</style>
""", unsafe_allow_html=True)




# -----------------------------------------
# 3. Initialize Session State
# -----------------------------------------

if "chats" not in st.session_state:
    st.session_state.chats = load_chats()

if "active_chat" not in st.session_state:
    st.session_state.active_chat = None

if "chat_number" not in st.session_state:

    existing_ids = [
        int(chat_id)
        for chat_id in st.session_state.chats
        if str(chat_id).isdigit()
    ]

    st.session_state.chat_number = max(
        existing_ids,
        default=0
    )


# -----------------------------------------
# 4. Create New Chat Function
# -----------------------------------------

def create_new_chat():

    st.session_state.chat_number += 1

    chat_id = str(st.session_state.chat_number)

    st.session_state.chats[chat_id] = {
        "title": "New conversation",
        "messages": []
    }

    st.session_state.active_chat = chat_id

    save_chats(st.session_state.chats)


# -----------------------------------------
# 5. Sidebar
# -----------------------------------------

with st.sidebar:

    st.title("🤖 Neura")

    st.write("Your Friendly AI Assistant")

    st.divider()

    # New Chat Button
    if st.button(
        "＋ New Chat",
        use_container_width=True
    ):

        create_new_chat()
        st.rerun()

    st.divider()

    st.subheader("Chat History")

    # Display Previous Conversations
    for chat_id, chat_data in reversed(
        list(st.session_state.chats.items())
    ):

        if st.button(
            chat_data.get("title", "New conversation"),
            key=f"chat_{chat_id}",
            use_container_width=True
        ):

            st.session_state.active_chat = str(chat_id)
            st.rerun()


# -----------------------------------------
# 6. Select Active Conversation
# -----------------------------------------

if st.session_state.active_chat is None:

    if st.session_state.chats:

        # Open the latest conversation
        st.session_state.active_chat = str(
            list(st.session_state.chats.keys())[-1]
        )

    else:

        create_new_chat()


active_chat = st.session_state.active_chat

current_chat = st.session_state.chats[active_chat]

messages = current_chat["messages"]


# -----------------------------------------
# 7. Main Chat Interface
# -----------------------------------------

st.title("🤖 Neura")

st.caption("Your Friendly AI Learning Assistant")

st.divider()


# Display Previous Messages
for message in messages:

    role = message["role"]

    if role == "user":
        with st.chat_message("user"):
            st.markdown(message["content"])

    elif role == "assistant":
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(message["content"])


# -----------------------------------------
# 8. User Chat Input
# -----------------------------------------

user_input = st.chat_input("Ask Neura anything...")


if user_input:

    user_input = user_input.strip()

    if user_input:

        # Set conversation title from first message
        if not messages:
            current_chat["title"] = user_input[:30]

        # Save user message
        add_message(messages, "user", user_input)

        try:

            # ---------------------------------
            # Step 1: Preprocessing
            # ---------------------------------

            tokens = preprocess_text(user_input)


            # ---------------------------------
            # Step 2: Intent Recognition
            # ---------------------------------

            intent = recognize_intent(
                tokens,
                original_text=user_input
            )


            # ---------------------------------
            # Step 3: Response Generation
            # ---------------------------------

            if intent in intents:

                # Known intent: Rule-based response
                reply = generate_response(intent)

                response_source = "Rule-Based"

            else:

                # Unknown intent: Gemini response
                reply = generate_ai_response(messages)

                response_source = "Gemini"


            # ---------------------------------
            # Step 4: Save Assistant Response
            # ---------------------------------

            add_message(
                messages,
                "assistant",
                reply
            )


            # ---------------------------------
            # Step 5: Save Conversation
            # ---------------------------------

            save_chats(st.session_state.chats)


            # Refresh Streamlit interface
            st.rerun()


        except Exception as error:

            # Remove unanswered user message
            messages.pop()

            save_chats(st.session_state.chats)

            st.error(
                "Sorry, I'm having trouble responding right now. "
                "Please try again."
            )

            print("NEURA ERROR:", repr(error))
