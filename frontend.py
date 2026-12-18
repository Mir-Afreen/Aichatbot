import streamlit as st
from dataprocessing import preprocess_text
from chatbot import recognize_intent , generate_response
from storage import load_chats, save_chats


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

/* 80% - Main background */
.stApp {
    background-color: #102A43;
    color: #FFFFFF;
}

/* 20% - Sidebar */
[data-testid="stSidebar"] {
    background-color: #1F4E79;
}

/* All text */
h1, h2, h3, p, label, span {
    color: #FFFFFF !important;
}

/* Chat history buttons */
[data-testid="stSidebar"] button {
    background-color: #1F4E79 !important;
    color: #FFFFFF !important;
    border: 1px solid #FFFFFF !important;
    border-radius: 10px !important;
}

[data-testid="stSidebar"] button:hover {
    background-color: #3B82F6 !important;
}

/* 10% - User message */
.user-message {
    background-color: #3B82F6;
    color: #FFFFFF;
    padding: 12px 18px;
    border-radius: 18px 18px 2px 18px;
    margin: 8px 0 8px auto;
    width: fit-content;
    max-width: 75%;
}

/* Bot message */
.bot-message {
    background-color: #1F4E79;
    color: #FFFFFF;
    padding: 12px 18px;
    border-radius: 18px 18px 18px 2px;
    margin: 8px auto 8px 0;
    width: fit-content;
    max-width: 75%;
}

/* Chat input */
div[data-testid="stChatInput"] {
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

/* Send button */
div[data-testid="stChatInput"] button {
    background-color: #3B82F6 !important;
    color: #FFFFFF !important;
    border-radius: 12px !important;
}

div[data-testid="stChatInput"] button:hover {
    background-color: #1F4E79 !important;
}

/* Remove white background around chat input */
[data-testid="stBottom"] {
    background-color: #102A43 !important;
    background-image: none !important;
}

/* Chat input container */
[data-testid="stChatInput"] {
    background-color: #102A43 !important;
    border: none !important;
    box-shadow: none !important;
}

/* Actual input box */
div[data-testid="stChatInput"] > div {
    background-color: #1F4E79 !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 18px !important;
}

/* Typed text */
div[data-testid="stChatInput"] textarea {
    background-color: #1F4E79 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Send button */
div[data-testid="stChatInput"] button {
    background-color: #3B82F6 !important;
    color: #FFFFFF !important;
}

/* Right-side main chat area */
[data-testid="stMain"] {
    background-color: #102A43 !important;
}

/* Top header strip */
[data-testid="stHeader"] {
    background-color: #102A43 !important;
}

/* Bottom toolbar area */
[data-testid="stBottom"] {
    background-color: #102A43 !important;
    background-image: none !important;
}

/* Bottom container */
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

    for chat_id, chat in reversed(list(st.session_state.chats.items())):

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

        if message["role"] == "user":

            st.markdown(
                f'<div class="user-message">{message["content"]}</div>',
                unsafe_allow_html=True
            )

        else:

            st.markdown(
                f'<div class="bot-message">{message["content"]}</div>',
                unsafe_allow_html=True
            )

if "session_memory" not in st.session_state:

    st.session_state.session_memory = {
        "topic": None,
        "user_name": None,
        "user_level": None,
        "last_intent": None,
        "pending_question": None
    }
# ---------------- USER INPUT ----------------

user_input = st.chat_input("Message...")

if user_input:

    # Create chat automatically if none is selected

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

    # Generate chatbot response

    tokens = preprocess_text(user_input)

    intent = recognize_intent(tokens)

    reply = generate_response(intent)

    # Save chatbot response

    current_chat["messages"].append({
        "role": "assistant",
        "content": reply
    })

    # Persist all conversations

    save_chats(st.session_state.chats)

    st.rerun()
