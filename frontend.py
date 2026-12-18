
import streamlit as st
import html

from dataprocessing import preprocess_text
from chatbot import recognize_intent, generate_response
from storage import load_chats, save_chats
from gemini_client import generate_ai_response


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Neura Chatbot",
    page_icon="🤖",
    layout="wide"
)


# ---------------- SESSION STATE ----------------

if "chats" not in st.session_state:
    st.session_state.chats = load_chats()

if "active_chat" not in st.session_state:
    st.session_state.active_chat = None

if "chat_number" not in st.session_state:
    st.session_state.chat_number = max(
        (int(chat_id) for chat_id in st.session_state.chats),
        default=0
    )


# ---------------- CREATE NEW CHAT ----------------

def create_new_chat():

    st.session_state.chat_number += 1

    chat_id = str(st.session_state.chat_number)

    st.session_state.chats[chat_id] = {
        "title": "New conversation",
        "messages": []
    }

    st.session_state.active_chat = chat_id

    save_chats(st.session_state.chats)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #102A43;
    color: #FFFFFF;
}

[data-testid="stSidebar"] {
    background-color: #1F4E79;
}

h1, h2, h3, p, label, span {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] button {
    background-color: #1F4E79 !important;
    color: #FFFFFF !important;
    border: 1px solid #FFFFFF !important;
    border-radius: 10px !important;
}

[data-testid="stSidebar"] button:hover {
    background-color: #3B82F6 !important;
}

.user-message {
    background-color: #3B82F6;
    color: #FFFFFF;
    padding: 12px 18px;
    border-radius: 18px 18px 2px 18px;
    margin: 8px 0 8px auto;
    width: fit-content;
    max-width: 75%;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.bot-message {
    background-color: #1F4E79;
    color: #FFFFFF;
    padding: 12px 18px;
    border-radius: 18px 18px 18px 2px;
    margin: 8px auto 8px 0;
    width: fit-content;
    max-width: 75%;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

div[data-testid="stChatInput"] {
    background-color: #102A43 !important;
    border: none !important;
    box-shadow: none !important;
}

div[data-testid="stChatInput"] > div {
    background-color: #1F4E79 !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 18px !important;
}

div[data-testid="stChatInput"] textarea {
    background-color: #1F4E79 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    caret-color: #FFFFFF !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #FFFFFF !important;
    opacity: 0.8 !important;
}

div[data-testid="stChatInput"] button {
    background-color: #3B82F6 !important;
    color: #FFFFFF !important;
    border-radius: 12px !important;
}

div[data-testid="stChatInput"] button:hover {
    background-color: #1F4E79 !important;
}

[data-testid="stMain"] {
    background-color: #102A43 !important;
}

[data-testid="stHeader"] {
    background-color: #102A43 !important;
}

[data-testid="stBottom"] {
    background-color: #102A43 !important;
    background-image: none !important;
}

[data-testid="stBottom"] > div {
    background-color: #102A43 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("💬 Neura")

    if st.button("＋ New Chat", use_container_width=True):

        create_new_chat()
        st.rerun()

    st.divider()

    st.subheader("Chat History")

    for chat_id, chat in reversed(
        list(st.session_state.chats.items())
    ):

        if st.button(
            f"💬 {chat['title']}",
            key=f"chat_{chat_id}",
            use_container_width=True
        ):

            st.session_state.active_chat = chat_id
            st.rerun()


# ---------------- MAIN CHAT SCREEN ----------------

st.title("AI-chatbot Assistant")

if st.session_state.active_chat is None:

    st.markdown(
        "<p style='color:#AAB2C5'>Start a new conversation!</p>",
        unsafe_allow_html=True
    )

else:

    active_id = st.session_state.active_chat

    current_chat = st.session_state.chats[active_id]

    # Display previous messages

    for message in current_chat["messages"]:

        safe_content = html.escape(message["content"])

        if message["role"] == "user":

            st.markdown(
                f'<div class="user-message">{safe_content}</div>',
                unsafe_allow_html=True
            )

        else:

            st.markdown(
                f'<div class="bot-message">{safe_content}</div>',
                unsafe_allow_html=True
            )


# ---------------- USER INPUT ----------------

user_input = st.chat_input("Message...")

if user_input:

    # Create a chat if no chat is selected
    if st.session_state.active_chat is None:
        create_new_chat()

    active_id = st.session_state.active_chat

    current_chat = st.session_state.chats[active_id]

    # Set conversation title from first message
    if len(current_chat["messages"]) == 0:
        current_chat["title"] = user_input[:30]

    # Save user message
    current_chat["messages"].append({
        "role": "user",
        "content": user_input
    })

    # ---------------- INTENT RECOGNITION ----------------

    try:

        # Step 1: NLTK preprocessing
        tokens = preprocess_text(user_input)

        # Step 2: Recognize intent
        intent = recognize_intent(
            tokens,
            original_text=user_input
        )

        # Step 3: Choose response system

        simple_intents = {
            "greeting",
            "goodbye",
            "thanks",
            "bot_identity",
            "help",
            "good_mood"
        }

        if intent in simple_intents:

            # Rule-based response
            reply = generate_response(intent)

        else:

            # Gemini response
            reply = generate_ai_response(
                current_chat["messages"]
            )

    except Exception as error:

        st.error(f"Something went wrong: {error}")

        reply = (
            "Sorry, I'm having trouble responding right now. "
            "Please try again."
        )

    # ---------------- SAVE RESPONSE ----------------

    current_chat["messages"].append({
        "role": "assistant",
        "content": reply
    })

    save_chats(st.session_state.chats)

    st.rerun()
