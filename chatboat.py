# app.py

import os
import streamlit as st
from groq import Groq

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Fatima AI Chatbot",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

# =========================
# CUSTOM CSS & UI OVERHAUL
# =========================
custom_css = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Hide Streamlit default UI elements */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}

    /* App background: deep space navy with soft violet / cyan glows */
    .stApp {
        background:
            radial-gradient(circle at 15% 0%, rgba(139,92,246,0.16) 0%, transparent 45%),
            radial-gradient(circle at 85% 15%, rgba(34,211,238,0.12) 0%, transparent 40%),
            radial-gradient(circle at 50% 100%, rgba(236,72,153,0.08) 0%, transparent 50%),
            linear-gradient(180deg, #0b0e1a 0%, #0a0c16 100%);
        background-attachment: fixed;
    }

    /* Clean up the padding */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 7rem;
        max-width: 800px;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar { width: 10px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #8b5cf6, #22d3ee);
        border-radius: 10px;
    }

    /* Header card */
    .header-card {
        position: relative;
        background: linear-gradient(135deg, rgba(139,92,246,0.16), rgba(34,211,238,0.08));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 22px;
        padding: 1.9rem 1.8rem;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 10px 40px rgba(76,29,149,0.25), inset 0 1px 0 rgba(255,255,255,0.06);
        backdrop-filter: blur(12px);
        overflow: hidden;
    }
    .header-card::before {
        content: "";
        position: absolute;
        inset: 0;
        border-radius: 22px;
        padding: 1px;
        background: linear-gradient(120deg, rgba(139,92,246,0.6), rgba(34,211,238,0.3), rgba(236,72,153,0.4));
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }
    .header-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 52px;
        height: 52px;
        border-radius: 16px;
        font-size: 1.6rem;
        background: linear-gradient(135deg, #8b5cf6, #22d3ee);
        box-shadow: 0 6px 22px rgba(139,92,246,0.45);
        margin-bottom: 0.7rem;
    }
    .custom-title {
        font-family: 'Sora', sans-serif;
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #c4b5fd, #93c5fd 45%, #67e8f9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .custom-subtitle {
        font-size: 0.88rem;
        color: rgba(255,255,255,0.5);
        margin-top: 0.4rem;
        font-weight: 400;
        letter-spacing: 0.02em;
    }

    /* Chat bubbles */
    div[data-testid="stChatMessage"] {
        border-radius: 18px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(255,255,255,0.07);
        box-shadow: 0 6px 20px rgba(0,0,0,0.25);
        backdrop-filter: blur(10px);
        animation: rise 0.35s ease-out;
    }
    @keyframes rise {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background: linear-gradient(135deg, rgba(139,92,246,0.22), rgba(99,102,241,0.08));
        border-left: 3px solid #a78bfa;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
        background: rgba(255,255,255,0.035);
        border-left: 3px solid #22d3ee;
    }

    /* Avatars as glowing gradient badges */
    div[data-testid="stChatMessageAvatarUser"] {
        background: linear-gradient(135deg, #8b5cf6, #6366f1) !important;
        box-shadow: 0 0 0 3px rgba(139,92,246,0.15), 0 4px 14px rgba(99,102,241,0.4);
    }
    div[data-testid="stChatMessageAvatarAssistant"] {
        background: linear-gradient(135deg, #22d3ee, #0ea5e9) !important;
        box-shadow: 0 0 0 3px rgba(34,211,238,0.15), 0 4px 14px rgba(14,165,233,0.4);
    }

    /* Chat input box */
    div[data-testid="stChatInput"] {
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.12);
        background: rgba(21,26,46,0.85);
        backdrop-filter: blur(14px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.35);
        transition: box-shadow 0.2s ease, border-color 0.2s ease;
    }
    div[data-testid="stChatInput"]:focus-within {
        border-color: rgba(139,92,246,0.6);
        box-shadow: 0 0 0 3px rgba(139,92,246,0.18), 0 8px 30px rgba(0,0,0,0.35);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #10142470, #0b0e1a);
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    section[data-testid="stSidebar"] h3 {
        font-family: 'Sora', sans-serif;
        background: linear-gradient(90deg, #c4b5fd, #67e8f9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 12px;
        border: 1px solid rgba(139,92,246,0.4);
        background: linear-gradient(135deg, rgba(139,92,246,0.18), rgba(34,211,238,0.10));
        color: #e5e7eb;
        font-weight: 600;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .stButton > button:hover 
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(139,92,246,0.35);
        border-color: rgba(139,92,246,0.7);
        color: #fff;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.markdown(
    """
    <div class="header-card">
        <div class="header-badge">🤖</div>
        <p class="custom-title">Peak Solution AI</p>
        <p class="custom-subtitle">Powered by Groq &nbsp;·&nbsp; Llama 3.1</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================
# SIDEBAR
# =========================
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    model_choice = st.selectbox(
        "Model",
        ["llama-3.1-8b-instant", "llama-3.3-70b-versatile"],
        index=0,
    )
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.05)
    st.divider()
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = [
            {"role": "system", "content": "You are a helpful AI assistant."}
        ]
        st.rerun()
    st.caption("Built with Streamlit + Groq")

# =========================
# GROQ API KEY
# =========================
api_key = os.environ.get("GROQ_API_KEY") or st.secrets.get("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", None)

if not api_key:
    st.error(
        "No Groq API key found. Set the `GROQ_API_KEY` environment variable "
        "or add it to `.streamlit/secrets.toml`.",
        icon="🚫",
    )
    st.stop()

client = Groq(api_key=api_key)

# =========================
# SESSION STATE
# =========================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "system",
            "content": "You are a helpful AI assistant."
        }
    ]

# =========================
# DISPLAY CHAT HISTORY
# =========================
for message in st.session_state.messages[1:]:
    avatar = "👤" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# =========================
# USER INPUT
# =========================
prompt = st.chat_input("Ask something...")

if prompt:

    # Show user message
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    # Save user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    # =========================
    # AI RESPONSE
    # =========================
    with st.chat_message("assistant", avatar="🤖"):

        message_placeholder = st.empty()
        full_response = ""

        stream = client.chat.completions.create(
            model=model_choice,
            messages=st.session_state.messages,
            temperature=temperature,
            max_tokens=1024,
            stream=True
        )

        for chunk in stream:

            content = chunk.choices[0].delta.content

            if content:
                full_response += content
                message_placeholder.markdown(full_response + "▌")

        message_placeholder.markdown(full_response)

    # Save assistant response
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": full_response
        }
    )
