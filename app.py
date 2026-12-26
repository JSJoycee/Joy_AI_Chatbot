
import streamlit as st
from google import genai
from google.genai import types
import os

st.set_page_config(
    page_title="Joy",
    page_icon="🤖",
    layout="centered"
)

# Vanilla & Champagne theme — visual styling only; chatbot logic is unchanged.
st.markdown(
    """
    <style>
    :root {
        --vanilla-bg: #FFFCF7;
        --champagne: #F8F0DF;
        --sand: #EBD9AE;
        --gold: #D9BD7A;
        --deep-gold: #786747;
        --ink: #37332B;
        --muted: #8B806B;
        --white: #FFFFFF;
    }

    /* Main canvas */
    .stApp {
        background: var(--vanilla-bg);
        color: var(--ink);
    }
    [data-testid="stHeader"] {
        background: rgba(255, 252, 247, 0.92);
    }
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2rem;
        max-width: 900px;
    }
    h1, h2, h3, p, label, [data-testid="stMarkdownContainer"] {
        color: var(--ink);
    }
    h1 { letter-spacing: -0.035em; }

    /* Sidebar keeps the original structure */
    [data-testid="stSidebar"] {
        background: var(--champagne);
        border-right: 1px solid #E8DCC2;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--deep-gold);
    }

    /* Buttons */
    .stButton > button {
        background: var(--white);
        color: var(--deep-gold);
        border: 1px solid var(--sand);
        border-radius: 12px;
        transition: background .18s ease, border-color .18s ease, transform .18s ease;
    }
    .stButton > button:hover {
        background: #F4E8C9;
        border-color: var(--gold);
        color: #5E4D2D;
        transform: translateY(-1px);
    }
    .stButton > button:focus:not(:active) {
        border-color: var(--gold);
        box-shadow: 0 0 0 0.15rem rgba(217, 189, 122, .22);
    }

    /* Chat area and message cards */
    [data-testid="stChatMessage"] {
        background: var(--white);
        border: 1px solid #EFE7D8;
        border-radius: 16px;
        padding: 1rem 1.1rem;
        box-shadow: 0 3px 12px rgba(120, 103, 71, .045);
        margin-bottom: .8rem;
    }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: #F8F0DF;
        border-color: #EBD9AE;
    }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background: var(--white);
    }

    /* Message composer */
    [data-testid="stChatInput"] {
        background: var(--white);
        border: 1px solid var(--sand);
        border-radius: 16px;
        box-shadow: 0 4px 18px rgba(120, 103, 71, .07);
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: var(--gold);
        box-shadow: 0 0 0 2px rgba(217, 189, 122, .18);
    }
    [data-testid="stChatInput"] textarea {
        color: var(--ink);
    }

    /* Inputs, expanders and dividers */
    .stTextInput input, [data-testid="stTextInputRootElement"] input {
        background: var(--white);
        border-color: var(--sand);
        border-radius: 10px;
        color: var(--ink);
    }
    [data-testid="stExpander"] {
        background: rgba(255,255,255,.68);
        border: 1px solid #EBD9AE;
        border-radius: 12px;
    }
    hr { border-color: #E8DCC2; }
    [data-testid="stCaptionContainer"] { color: var(--muted); }

    /* Keep links and icons in the warm gold palette */
    a { color: var(--deep-gold); }
    [data-testid="stChatInput"] button { color: var(--deep-gold); }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🤖 Joy")
st.caption("Your intelligent assistant | Powered by Gemini")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        st.info("Gemini API access is not configured yet.")

import sqlite3
import uuid

if "chat_db" not in st.session_state:
    st.session_state.chat_db = sqlite3.connect(
        ":memory:",
        check_same_thread=False
    )

db = st.session_state.chat_db

db.execute("""
CREATE TABLE IF NOT EXISTS chats (
    id TEXT PRIMARY KEY,
    title TEXT
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id TEXT,
    role TEXT,
    content TEXT
)
""")

db.commit()


def new_chat():
    cid = str(uuid.uuid4())
    db.execute(
        "INSERT INTO chats VALUES (?, ?)",
        (cid, "New Chat")
    )
    db.commit()
    return cid


def get_chats():
    return db.execute(
        "SELECT id, title FROM chats ORDER BY rowid DESC"
    ).fetchall()


def load_messages(cid):
    return [
        {"role": role, "content": content}
        for role, content in db.execute(
            """SELECT role, content FROM messages
            WHERE chat_id=? ORDER BY id""",
            (cid,)
        ).fetchall()
    ]


def save_history():
    messages = st.session_state.messages

    db.execute(
        "DELETE FROM messages WHERE chat_id=?",
        (st.session_state.current_chat,)
    )

    db.executemany(
        """INSERT INTO messages
        (chat_id, role, content) VALUES (?, ?, ?)""",
        [
            (
                st.session_state.current_chat,
                msg["role"],
                msg["content"]
            )
            for msg in messages
        ]
    )

    if messages:
        db.execute(
            """UPDATE chats SET title=?
            WHERE id=? AND title='New Chat'""",
            (
                messages[0]["content"][:35],
                st.session_state.current_chat
            )
        )

    db.commit()


if "current_chat" not in st.session_state:
    chats = get_chats()

    st.session_state.current_chat = (
        chats[0][0] if chats else new_chat()
    )

    st.session_state.messages = load_messages(
        st.session_state.current_chat
    )

if "messages" not in st.session_state:
    st.session_state.messages = load_messages(
        st.session_state.current_chat
    )

save_history()

chat_id = st.session_state.current_chat


with st.sidebar:
    st.header("🤖 Joy")
    st.caption("Your Intelligent Assistant")

    if st.button("➕ New Chat", use_container_width=True):
        save_history()
        st.session_state.current_chat = new_chat()
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader("💬 Chat History")

    for cid, title in get_chats():
        if st.button(
            title,
            key=cid,
            use_container_width=True
        ):
            save_history()
            st.session_state.current_chat = cid
            st.session_state.messages = load_messages(cid)
            st.rerun()

    st.divider()

    with st.expander("✏️ Rename Chat"):
        title = st.text_input(
            "New title",
            key=f"rename_{chat_id}"
        )

        if st.button("Save Title") and title.strip():
            db.execute(
                "UPDATE chats SET title=? WHERE id=?",
                (title.strip(), chat_id)
            )
            db.commit()
            st.rerun()

    with st.expander("🗑️ Delete Chat"):
        confirm = st.checkbox(
            "Confirm deletion",
            key=f"delete_{chat_id}"
        )

        if st.button("Delete Chat", disabled=not confirm):
            db.execute(
                "DELETE FROM messages WHERE chat_id=?",
                (chat_id,)
            )

            db.execute(
                "DELETE FROM chats WHERE id=?",
                (chat_id,)
            )

            db.commit()

            chats = get_chats()

            st.session_state.current_chat = (
                chats[0][0] if chats else new_chat()
            )

            st.session_state.messages = load_messages(
                st.session_state.current_chat
            )

            st.rerun()

    st.divider()
    st.caption("Built using Python and Streamlit")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask me anything..."):

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if not api_key:
            st.warning("Authorized Gemini API access is required.")
        else:
            try:
                client = genai.Client(api_key=api_key)

                history = [
                    types.Content(
                        role="model" if msg["role"] == "assistant" else "user",
                        parts=[types.Part(text=msg["content"])]
                    )
                    for msg in st.session_state.messages[-6:]
                ]

                with st.spinner("Thinking..."):
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=history,
                        config=types.GenerateContentConfig(
                            max_output_tokens=1024,
                            temperature=0.7
                        )
                    )

                    answer = response.text
                    st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
            except Exception as e:
                st.error(f"Error type: {type(e).__name__}")
                st.error(f"Status code: {getattr(e, 'code', 'Unknown')}")
                st.error(f"API status: {getattr(e, 'status', 'Unknown')}")
                st.error(getattr(e, "message", "No details"))
save_history()