import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RAG Assistant",
    page_icon="🦇",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ── Backend URL ─────────────────────────────────────────────────────────────────
# When deployed on Streamlit Cloud, backend must also be deployed (e.g. Render)
# For local dev, keep localhost
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")

st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* ── Global Reset ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background: #f5f5f5 !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    color: #1a1a1a !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }

/* Remove default padding */
.block-container {
    padding: 2rem 1rem !important;
    max-width: 860px !important;
}

/* ── Header ── */
.rag-header {
    text-align: center;
    margin-bottom: 2.5rem;
    padding: 2rem 0 1rem;
}
.rag-logo {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
    margin-bottom: 0.4rem;
}
.rag-logo h1 {
    font-size: 2rem;
    font-weight: 700;
    color: #1a1a1a;
    letter-spacing: -0.5px;
}
.rag-tagline {
    color: #666;
    font-size: 1rem;
}

/* ── Upload Card ── */
.upload-card {
    background: #fff;
    border-radius: 16px;
    padding: 2.5rem 2rem;
    box-shadow: 0 4px 16px rgba(0,0,0,0.12);
    text-align: center;
    max-width: 500px;
    margin: 0 auto;
    border: 2px solid transparent;
    transition: border 0.3s ease, box-shadow 0.3s ease;
}
.upload-card:hover {
    border-color: #ffd700;
    box-shadow: 0 8px 24px rgba(0,0,0,0.15);
}
.upload-card h2 { font-size: 1.6rem; color: #1a1a1a; margin-bottom: 0.4rem; }
.upload-card p  { color: #666; font-size: 0.95rem; margin-bottom: 1.5rem; }

/* ── Streamlit file uploader override ── */
[data-testid="stFileUploader"] {
    background: #fafafa !important;
    border: 2px dashed #e0e0e0 !important;
    border-radius: 10px !important;
    padding: 1rem !important;
    transition: border-color 0.3s ease;
}
[data-testid="stFileUploader"]:hover { border-color: #ffd700 !important; }

/* FIX 4: File uploader dropzone has a dark background — force white text */
[data-testid="stFileUploaderDropzone"] {
    background: #1a1a1a !important;
    border-radius: 8px !important;
}
[data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] small,
[data-testid="stFileUploaderDropzoneInstructions"] div,
[data-testid="stFileUploaderDropzone"] span,
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] div,
[data-testid="stFileUploaderDropzone"] p {
    color: #ffffff !important;
    opacity: 1 !important;
    visibility: visible !important;
}
[data-testid="stFileUploaderDropzone"] button {
    color: #1a1a1a !important;
    border: 2px solid #ffd700 !important;
    background: #ffd700 !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

/* ── Buttons ── */
.stButton > button {
    width: 100% !important;
    background: #1a1a1a !important;
    color: #ffd700 !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.875rem 2rem !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    cursor: pointer !important;
    transition: background 0.3s ease, transform 0.2s ease, box-shadow 0.2s ease !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08) !important;
    letter-spacing: 0.3px !important;
}
.stButton > button:hover {
    background: #000 !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 16px rgba(0,0,0,0.18) !important;
}
.stButton > button:disabled {
    opacity: 0.5 !important;
    cursor: not-allowed !important;
    transform: none !important;
}

/* FIX 3: Center the Process Document button */
.upload-btn-wrapper {
    display: flex;
    justify-content: center;
    margin-top: 1rem;
}
.upload-btn-wrapper .stButton > button {
    width: auto !important;
    min-width: 220px !important;
    padding: 0.875rem 2.5rem !important;
}

/* ── Secondary button (Upload New Doc) ── */
.secondary-btn > button {
    background: #fafafa !important;
    color: #1a1a1a !important;
    border: 2px solid #e0e0e0 !important;
    font-size: 0.875rem !important;
    padding: 0.65rem 1.25rem !important;
    width: auto !important;
}
.secondary-btn > button:hover {
    background: #1a1a1a !important;
    color: #ffd700 !important;
    border-color: #1a1a1a !important;
    transform: none !important;
}

/* ── Status messages ── */
.status-success {
    background: #e8f5e9; color: #2e7d32;
    border: 1px solid #a5d6a7;
    border-radius: 8px; padding: 0.9rem 1rem;
    margin-top: 1rem; font-size: 0.9rem;
}
.status-error {
    background: #ffebee; color: #c62828;
    border: 1px solid #ef9a9a;
    border-radius: 8px; padding: 0.9rem 1rem;
    margin-top: 1rem; font-size: 0.9rem;
}
.status-info {
    background: #e3f2fd; color: #1565c0;
    border: 1px solid #90caf9;
    border-radius: 8px; padding: 0.9rem 1rem;
    margin-top: 1rem; font-size: 0.9rem;
}

/* ── Chat container ── */
.chat-container {
    background: #fff;
    border-radius: 16px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.12);
    border: 2px solid #ffd700;
    overflow: hidden;
    animation: fadeIn 0.4s ease;
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Chat header ── */
.chat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1.25rem 1.75rem;
    border-bottom: 2px solid #e0e0e0;
    background: #fafafa;
}
.chat-header h2 { font-size: 1.4rem; color: #1a1a1a; }

/* ── Message bubbles ── */
.msg-wrap-user { display: flex; justify-content: flex-end; margin-bottom: 1.25rem; }
.msg-wrap-bot  { display: flex; justify-content: flex-start; margin-bottom: 1.25rem; }

.bubble-user {
    background: #1a1a1a;
    color: #ffd700;
    padding: 0.9rem 1.25rem;
    border-radius: 16px 16px 4px 16px;
    max-width: 70%;
    line-height: 1.6;
    font-size: 0.97rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    word-wrap: break-word;
    white-space: pre-wrap;
    animation: slideIn 0.3s ease;
}
.bubble-bot {
    background: #fff;
    color: #1a1a1a;
    padding: 0.9rem 1.25rem;
    border-radius: 16px 16px 16px 4px;
    max-width: 70%;
    border: 2px solid #e0e0e0;
    line-height: 1.6;
    font-size: 0.97rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    word-wrap: break-word;
    white-space: pre-wrap;
    animation: slideIn 0.3s ease;
}
@keyframes slideIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Welcome message ── */
.welcome-msg {
    text-align: center;
    padding: 3rem 2rem;
    color: #666;
    font-size: 1rem;
}

/* ── Thinking dots ── */
.thinking {
    display: flex;
    gap: 6px;
    padding: 0.9rem 1.25rem;
    background: #fff;
    border-radius: 16px 16px 16px 4px;
    border: 2px solid #e0e0e0;
    max-width: fit-content;
}
.dot {
    width: 8px; height: 8px;
    background: #ffd700;
    border-radius: 50%;
    animation: bounce 1.4s infinite ease-in-out both;
}
.dot:nth-child(1) { animation-delay: -0.32s; }
.dot:nth-child(2) { animation-delay: -0.16s; }
.dot:nth-child(3) { animation-delay: 0s; }
@keyframes bounce {
    0%, 80%, 100% { transform: scale(0); }
    40%           { transform: scale(1); }
}

/* FIX 1: Restore cursor and interactivity on text input */
.stTextInput > div > div > input {
    background: #fafafa !important;
    border: 2px solid #e0e0e0 !important;
    border-radius: 8px !important;
    padding: 0.875rem 1.25rem !important;
    font-size: 1rem !important;
    color: #1a1a1a !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color 0.3s ease, background 0.3s ease !important;
    cursor: text !important;
    caret-color: #1a1a1a !important;
    pointer-events: auto !important;
    position: relative !important;
    z-index: 10 !important;
}
.stTextInput > div > div > input:focus {
    border-color: #ffd700 !important;
    background: #fff !important;
    outline: none !important;
    box-shadow: none !important;
    caret-color: #1a1a1a !important;
}
/* Ensure no overlay is blocking the input */
.stTextInput > div > div {
    pointer-events: auto !important;
    position: relative !important;
    z-index: 10 !important;
}
.stTextInput label { display: none !important; }

/* ── Divider ── */
.chat-divider {
    border: none;
    border-top: 2px solid #e0e0e0;
    margin: 0;
}

/* ── Scrollable messages area ── */
.messages-area {
    background: #f5f5f5;
    padding: 1.75rem;
    min-height: 380px;
    max-height: 500px;
    overflow-y: auto;
}
</style>
""", unsafe_allow_html=True)

# ── Session State ───────────────────────────────────────────────────────────────
if "doc_uploaded" not in st.session_state:
    st.session_state.doc_uploaded = False
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thinking" not in st.session_state:
    st.session_state.thinking = False
# FIX 2: Track last submitted value to detect Enter key and avoid duplicates
if "last_submitted" not in st.session_state:
    st.session_state.last_submitted = ""
# Used to force-clear the text input by remounting it with a new key
if "input_key" not in st.session_state:
    st.session_state.input_key = 0

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="rag-header">
    <div class="rag-logo">
        <svg width="38" height="38" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M20 5L5 15V25L20 35L35 25V15L20 5Z" fill="#1a1a1a" stroke="#ffd700" stroke-width="2"/>
            <path d="M20 12L12 17V23L20 28L28 23V17L20 12Z" fill="#ffd700"/>
        </svg>
        <h1>RAG Assistant</h1>
    </div>
    <p class="rag-tagline">Upload. Ask. Discover.</p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# UPLOAD SECTION
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.doc_uploaded:

    st.markdown("""
    <div class="upload-card">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="margin-bottom:1rem">
            <path d="M7 18C7 18 6 18 6 17C6 16 7 13 12 13C17 13 18 16 18 17C18 18 17 18 17 18H7Z"
                  stroke="#1a1a1a" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M12 11C13.6569 11 15 9.65685 15 8C15 6.34315 13.6569 5 12 5C10.3431 5 9 6.34315 9 8C9 9.65685 10.3431 11 12 11Z"
                  stroke="#1a1a1a" stroke-width="1.5"/>
            <path d="M12 2V5M12 19V22M2 12H5M19 12H22" stroke="#ffd700" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        <h2>Upload Document</h2>
        <p>PDF, DOCX, or TXT files accepted</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "txt"],
        label_visibility="collapsed"
    )

    status_placeholder = st.empty()

    if uploaded_file:
        # FIX 3: Center the button using a flex wrapper
        st.markdown('<div class="upload-btn-wrapper">', unsafe_allow_html=True)
        clicked = st.button("Process Document", key="upload_btn")
        st.markdown('</div>', unsafe_allow_html=True)

        if clicked:
            status_placeholder.markdown(
                '<div class="status-info">⏳ Processing document...</div>',
                unsafe_allow_html=True
            )
            try:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                response = requests.post(f"{BACKEND_URL}/upload", files=files, timeout=120)
                data = response.json()

                if "error" in data:
                    status_placeholder.markdown(
                        f'<div class="status-error">❌ Error: {data["error"]}</div>',
                        unsafe_allow_html=True
                    )
                else:
                    status_placeholder.markdown(
                        f'<div class="status-success">✅ Document processed! {data["chunks"]} chunks created.</div>',
                        unsafe_allow_html=True
                    )
                    st.session_state.doc_uploaded = True
                    st.session_state.messages = []
                    st.rerun()

            except requests.exceptions.ConnectionError:
                status_placeholder.markdown(
                    f'<div class="status-error">❌ Cannot connect to backend at <b>{BACKEND_URL}</b>. Is it running?</div>',
                    unsafe_allow_html=True
                )
            except Exception as e:
                status_placeholder.markdown(
                    f'<div class="status-error">❌ {str(e)}</div>',
                    unsafe_allow_html=True
                )

# ══════════════════════════════════════════════════════════════════════════════
# CHAT SECTION
# ══════════════════════════════════════════════════════════════════════════════
else:

    # ── Chat header row
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("<h2 style='font-size:1.4rem;color:#1a1a1a;padding-top:0.4rem'>Ask Questions</h2>", unsafe_allow_html=True)
    with col2:
        with st.container():
            st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
            if st.button("↑ New Document", key="new_doc_btn"):
                st.session_state.doc_uploaded = False
                st.session_state.messages = []
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<hr class='chat-divider'>", unsafe_allow_html=True)

    # ── Messages area ─────────────────────────────────────────────────────────
    messages_html = '<div class="messages-area">'

    if not st.session_state.messages:
        messages_html += """
        <div class="welcome-msg">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="display:block;margin:0 auto 0.75rem">
                <path d="M12 2L2 7V17L12 22L22 17V7L12 2Z" fill="none" stroke="#ffd700" stroke-width="2"/>
                <circle cx="12" cy="12" r="3" fill="#f5f5f5"/>
            </svg>
            Document processed successfully. Ask me anything!
        </div>
        """
    else:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                messages_html += f'<div class="msg-wrap-user"><div class="bubble-user">{msg["content"]}</div></div>'
            else:
                messages_html += f'<div class="msg-wrap-bot"><div class="bubble-bot">{msg["content"]}</div></div>'

        if st.session_state.thinking:
            messages_html += """
            <div class="msg-wrap-bot">
                <div class="thinking">
                    <div class="dot"></div>
                    <div class="dot"></div>
                    <div class="dot"></div>
                </div>
            </div>
            """

    messages_html += '</div>'
    st.markdown(messages_html, unsafe_allow_html=True)

    st.markdown("<hr class='chat-divider'>", unsafe_allow_html=True)

    # ── Input row ─────────────────────────────────────────────────────────────
    input_col, btn_col = st.columns([5, 1])

    with input_col:
        # on_change fires when Enter is pressed — capture value, bump input_key
        # to remount the widget (clears it), then trigger the send flow.
        def handle_enter():
            input_key = f"question_input_{st.session_state.input_key}"
            val = st.session_state[input_key].strip()
            if val and val != st.session_state.last_submitted:
                st.session_state.last_submitted = val
                st.session_state.messages.append({"role": "user", "content": val})
                st.session_state.thinking = True
                st.session_state.input_key += 1  # remounts widget = clears text

        question = st.text_input(
            "question",
            placeholder="Type your question here...",
            label_visibility="collapsed",
            key=f"question_input_{st.session_state.input_key}",
            on_change=handle_enter
        )

    with btn_col:
        send = st.button("➤ Send", key="send_btn")

    # ── Handle Send button click ───────────────────────────────────────────────
    if send and question.strip() and question.strip() != st.session_state.last_submitted:
        st.session_state.last_submitted = question.strip()
        st.session_state.messages.append({"role": "user", "content": question.strip()})
        st.session_state.thinking = True
        st.session_state.input_key += 1  # clears the input field
        st.rerun()

    # ── Fetch answer when thinking is True ────────────────────────────────────
    if st.session_state.thinking:
        last_user_msg = next(
            (m["content"] for m in reversed(st.session_state.messages) if m["role"] == "user"),
            None
        )
        if last_user_msg:
            try:
                response = requests.post(
                    f"{BACKEND_URL}/ask",
                    json={"question": last_user_msg},
                    timeout=60
                )
                data = response.json()
                answer = data.get("answer", data.get("error", "Something went wrong."))
            except requests.exceptions.ConnectionError:
                answer = f"❌ Cannot connect to backend at {BACKEND_URL}"
            except Exception as e:
                answer = f"❌ Error: {str(e)}"

            st.session_state.messages.append({"role": "assistant", "content": answer})
            st.session_state.thinking = False
            st.rerun()