import streamlit as st
import random

from dataprocessing import preprocess_text
from chatbot import recognize_intent , generate_response

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Neura Chat",
    page_icon="💬",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #101624;
    color: #F1F2F8;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 1rem;
}

section[data-testid="stSidebar"] {
    background-color: #171F30;
    border-right: 1px solid #303A50;
}

.chat-title {
    font-size: 25px;
    font-weight: 700;
    color: #C4B5FD;
    padding-bottom: 12px;
}

.chat-subtitle {
    color: #9CA3B8;
    font-size: 13px;
}
/* Entire chat input container */
div[data-testid="stChatInput"] {
    background-color: #252F43 !important;
    border: 2px solid #6651B9 !important;
    border-radius: 18px !important;
    box-shadow: none !important;
}

/* Input text area */
div[data-testid="stChatInput"] textarea {
    background-color: #252F43 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    caret-color: #FFFFFF !important;
    border: none !important;
}

/* Focused input border */
div[data-testid="stChatInput"]:focus-within {
    border: 2px solid #4266C5 !important;
    box-shadow: 0 0 8px rgba(102, 81, 185, 0.4) !important;
}

/* Send button */
div[data-testid="stChatInput"] button {
    background-color: #4266C5 !important;
    color: white !important;
    border-radius: 12px !important;
}

/* Send button hover */
div[data-testid="stChatInput"] button:hover {
    background-color: #6651B9 !important;
}

/* Placeholder */
div[data-testid="stChatInput"] textarea::placeholder {
    color: #AAB2C5 !important;
    opacity: 1 !important;
}
.user-chat {
    background: linear-gradient(135deg, #6651B9, #4266C5);
    color: white;
    padding: 12px 17px;
    border-radius: 18px 18px 4px 18px;
    margin: 8px 0 12px auto;
    width: fit-content;
    max-width: 75%;
    overflow-wrap: anywhere;
}

.bot-chat {
    background: #252F43;
    color: #F1F2F8;
    padding: 12px 17px;
    border-radius: 18px 18px 18px 4px;
    margin: 8px auto 12px 0;
    width: fit-content;
    max-width: 75%;
    overflow-wrap: anywhere;
}

div[data-testid="stChatInput"] {
    border: 1px solid #514779;
    border-radius: 18px;
}

div[data-testid="stChatInput"] textarea {
    color: white;
}

div.stButton > button {
    background-color: transparent;
    color: #E5E7EB;
    border: none;
    border-radius: 10px;
    text-align: left;
    width: 100%;
}

div.stButton > button:hover {
    background-color: #343052;
    color: white;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "chats" not in st.session_state:
    st.session_state.chats = {}

if "active_chat" not in st.session_state:
    st.session_state.active_chat = None

if "chat_number" not in st.session_state:
    st.session_state.chat_number = 0


# ---------------- NEW CHAT ----------------

def create_new_chat():

    st.session_state.chat_number += 1

    chat_id = st.session_state.chat_number

    st.session_state.chats[chat_id] = {
        "title": "New conversation",
        "messages": []
    }

    st.session_state.active_chat = chat_id


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown(
        '<div class="chat-title">💬 Neura</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Chat history")

    if st.button("＋ New chat", key="new_chat",
                 use_container_width=True):
        create_new_chat()
        st.rerun()

    st.divider()

    for chat_id, chat in reversed(
        list(st.session_state.chats.items())
    ):

        title = chat["title"]

        if st.button(
            f"💬 {title}",
            key=f"chat_{chat_id}",
            use_container_width=True
        ):
            st.session_state.active_chat = chat_id
            st.rerun()


# ---------------- MAIN CHAT SCREEN ----------------

if st.session_state.active_chat is None:

    st.markdown(
        "<h2 style='text-align:center; color:#C4B5FD;'>Neura</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center; color:#9CA3B8;'>"
        "Start a new conversation.</p>",
        unsafe_allow_html=True
    )

    # Create first conversation when user sends a message

else:

    active_id = st.session_state.active_chat
    current_chat = st.session_state.chats[active_id]

    st.markdown(
        f"<h3 style='color:#C4B5FD;'>{current_chat['title']}</h3>",
        unsafe_allow_html=True
    )

    st.divider()

    # Display previous messages

    for message in current_chat["messages"]:

        if message["role"] == "user":

            st.markdown(
                f'<div class="user-chat">{message["content"]}</div>',
                unsafe_allow_html=True
            )

        else:

            st.markdown(
                f'<div class="bot-chat">{message["content"]}</div>',
                unsafe_allow_html=True
            )


# ---------------- MESSAGE INPUT ----------------

user_input = st.chat_input("Message Neura...")

if user_input:

    # Create a conversation if none is active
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

    # Run your existing chatbot
    tokens = preprocess_text(user_input)

    intent = recognize_intent(tokens)

    reply = generate_response(intent)

    # Save bot response
    current_chat["messages"].append({
        "role": "assistant",
        "content": reply
    })

    st.rerun()
