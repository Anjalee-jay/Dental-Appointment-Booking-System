from __future__ import annotations

from html import escape

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from dental_agent.chat import run_turn


st.set_page_config(page_title="Dental Assistant", page_icon=":hospital:", layout="wide")


SPECIALISTS = [
    "General Dentist",
    "Orthodontist",
    "Oral Surgeon",
    "Cosmetic",
    "Pediatric",
    "Emergency",
]

QUICK_ACTIONS = {
    "Available slots": "Show available slots for an orthodontist",
    "Book appointment": "Book patient 1000082 with Emily Johnson on 5/10/2026 9:00",
    "Check my bookings": "What appointments does patient 1000048 have?",
    "Cancel visit": "Cancel appointment for patient 1000082 at 5/10/2026 9:00",
    "Reschedule": "Reschedule patient 1000082 from 5/10/2026 9:00 to 5/12/2026 10:00",
}


def ensure_state() -> None:
    if "history" not in st.session_state:
        st.session_state.history = []
    if "chat_rows" not in st.session_state:
        st.session_state.chat_rows = []
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None


def submit_prompt(prompt: str) -> None:
    prompt = prompt.strip()
    if not prompt:
        return

    st.session_state.chat_rows.append(("user", prompt))
    try:
        answer, updated_history = run_turn(st.session_state.history, prompt)
        st.session_state.history = updated_history
        st.session_state.chat_rows.append(("assistant", answer or "I could not generate a response."))
    except Exception as exc:
        st.session_state.chat_rows.append(("assistant", f"Error: {exc}"))


def seed_from_history() -> None:
    if st.session_state.chat_rows:
        return

    for message in st.session_state.history:
        if isinstance(message, HumanMessage):
            st.session_state.chat_rows.append(("user", str(message.content)))
        elif isinstance(message, AIMessage) and getattr(message, "content", ""):
            content = str(message.content).strip()
            if content:
                st.session_state.chat_rows.append(("assistant", content))


ensure_state()
seed_from_history()

if st.session_state.pending_prompt:
    queued_prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None
    submit_prompt(queued_prompt)


st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f4f1e8 0%, #ede7d7 100%);
    }
    .block-container {
        max-width: 920px;
        padding-top: 1.4rem;
        padding-bottom: 1rem;
    }
    .shell {
        border: 1px solid #bcc7be;
        border-radius: 14px;
        overflow: hidden;
        background: #f6f1e7;
        box-shadow: 0 14px 30px rgba(31, 62, 43, 0.08);
    }
    .topbar {
        background: #157455;
        color: #f7f8f6;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 18px 22px;
    }
    .brand {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .logo {
        width: 40px;
        height: 40px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.16);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
    }
    .title {
        font-size: 1.65rem;
        line-height: 1.1;
        font-weight: 700;
        letter-spacing: -0.03em;
    }
    .subtitle {
        font-size: 0.95rem;
        color: rgba(247, 248, 246, 0.8);
    }
    .status {
        font-size: 0.95rem;
        color: #d8f2e3;
    }
    .action-panel {
        padding: 14px 18px 12px 18px;
        border-bottom: 1px solid #cfd7cc;
        background: #f4efe5;
    }
    .chat-panel {
        background: #fffefd;
        min-height: 430px;
        max-height: 430px;
        overflow-y: auto;
        padding: 22px 20px;
    }
    .empty-state {
        color: #657268;
        font-size: 1rem;
        padding-top: 0.4rem;
    }
    .message {
        max-width: 78%;
        padding: 12px 14px;
        border-radius: 16px;
        margin-bottom: 14px;
        white-space: pre-wrap;
        line-height: 1.45;
        font-size: 0.98rem;
        box-shadow: 0 4px 12px rgba(28, 40, 33, 0.05);
    }
    .message.user {
        margin-left: auto;
        background: #e4f2ea;
        border: 1px solid #bddac9;
        color: #173927;
    }
    .message.assistant {
        margin-right: auto;
        background: #f5f1e6;
        border: 1px solid #ddd5c6;
        color: #2d352f;
    }
    .composer {
        padding: 14px 16px 10px 16px;
        border-top: 1px solid #d4dbcf;
        background: #f5f1e8;
    }
    .chips {
        padding: 10px 16px 8px 16px;
        border-top: 1px solid #d7ddd4;
        background: #f0ece2;
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
        color: #4f5e54;
        font-size: 0.95rem;
    }
    .chip {
        border: 1px solid #ccd5ca;
        border-radius: 999px;
        background: #fbfaf6;
        color: #57645b;
        padding: 4px 12px;
        font-size: 0.88rem;
    }
    div[data-testid="stButton"] > button {
        width: 100%;
        background: #fbfaf6;
        border: 1px solid #b8c3b8;
        border-radius: 12px;
        color: #27332c;
        min-height: 2.65rem;
        box-shadow: none;
    }
    div[data-testid="stButton"] > button:hover {
        border-color: #157455;
        color: #157455;
    }
    div[data-testid="stTextArea"] textarea {
        border-radius: 14px;
        border: 1px solid #cad2c6;
        background: #fffefb;
        min-height: 86px;
        font-size: 1rem;
    }
    .send-wrap div[data-testid="stButton"] > button {
        min-height: 86px;
        border-radius: 14px;
        background: #f7f5ef;
        font-size: 1.1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="shell">
      <div class="topbar">
        <div class="brand">
                    <div class="logo">D</div>
          <div>
            <div class="title">Dental Assistant</div>
                        <div class="subtitle">Appointments - Booking - Scheduling</div>
          </div>
        </div>
                <div class="status">AI Online</div>
      </div>
      <div class="action-panel"></div>
    """,
    unsafe_allow_html=True,
)

action_columns = st.columns([1, 1.15, 1.2, 0.95, 0.8])
for (label, prompt), column in zip(QUICK_ACTIONS.items(), action_columns):
    with column:
        if st.button(label, use_container_width=True):
            st.session_state.pending_prompt = prompt
            st.rerun()

st.markdown('<div class="chat-panel">', unsafe_allow_html=True)
if st.session_state.chat_rows:
    for role, content in st.session_state.chat_rows:
        safe_role = "user" if role == "user" else "assistant"
    safe_content = escape(content)
    st.markdown(f'<div class="message {safe_role}">{safe_content}</div>', unsafe_allow_html=True)
else:
    st.markdown(
        '<div class="empty-state">Start with a quick action above or ask a question about appointments, bookings, cancellations, or rescheduling.</div>',
        unsafe_allow_html=True,
    )
st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="composer">', unsafe_allow_html=True)
with st.form("chat_form", clear_on_submit=True):
    composer_col, send_col = st.columns([14, 1])
    with composer_col:
        message_text = st.text_area(
            "Message",
            value="",
            placeholder="Ask about appointments, booking, cancellations...",
            label_visibility="collapsed",
        )
    with send_col:
        st.markdown('<div class="send-wrap">', unsafe_allow_html=True)
        send_clicked = st.form_submit_button(">",
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="chips"><span>Specialists:</span>', unsafe_allow_html=True)
st.markdown(
    "".join(f'<span class="chip">{specialist}</span>' for specialist in SPECIALISTS),
    unsafe_allow_html=True,
)
st.markdown("</div></div>", unsafe_allow_html=True)

if send_clicked and message_text.strip():
    submit_prompt(message_text)
    st.rerun()