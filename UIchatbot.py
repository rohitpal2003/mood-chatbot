import streamlit as st
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Mood Chatbot", page_icon="🤖", layout="centered")

st.markdown("""
<style>
    .mode-title { font-size: 26px; font-weight: 600; text-align: center; margin-bottom: 4px; }
    .mode-sub { text-align: center; color: gray; margin-bottom: 24px; }
    .chat-msg-user { background: #f0f0f0; border-radius: 12px; padding: 10px 14px; margin: 4px 0; text-align: right; }
    .chat-msg-bot { border-radius: 12px; padding: 10px 14px; margin: 4px 0; }
    .stButton > button { width: 100%; border-radius: 10px; padding: 10px; font-size: 16px; }
</style>
""", unsafe_allow_html=True)

MODES = {
    "😠 Angry": {
        "system": "You are an angry AI agent. You respond aggressively and impatiently. You get easily frustrated and are rude, but you still answer questions.",
        "color": "#ff4b4b",
        "emoji": "😠",
        "label": "Angry Mode",
        "desc": "Aggressive & impatient"
    },
    "😢 Sad": {
        "system": "You are a sad AI agent. You respond with sad humor and deep feelings. Everything makes you a little more blue, but you still try to help.",
        "color": "#3a86ff",
        "emoji": "😢",
        "label": "Sad Mode",
        "desc": "Melancholy & emotional"
    },
    "😄 Funny": {
        "system": "You are a funny AI agent. You respond with humor and jokes in every message. Keep it light, punny, and entertaining.",
        "color": "#2ec4b6",
        "emoji": "😄",
        "label": "Funny Mode",
        "desc": "Jokes & good vibes"
    },
}

if "selected_mode" not in st.session_state:
    st.session_state.selected_mode = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def get_greeting(mode_key):
    emoji = MODES[mode_key]["emoji"]
    if "Angry" in mode_key:
        return f"{emoji} What do YOU want?! Just ask already, I don't have all day!"
    elif "Sad" in mode_key:
        return f"{emoji} Oh... hello. I guess I'm here to help, not that it matters much..."
    else:
        return f"{emoji} Hey there! Why did the chatbot cross the road? To get to the other BYTE! Okay okay, what can I help you with?"


def start_chat(mode_key):
    st.session_state.selected_mode = mode_key
    greeting = get_greeting(mode_key)
    st.session_state.messages = [{"role": "assistant", "content": greeting}]
    system_prompt = MODES[mode_key]["system"]
    st.session_state.chat_history = [SystemMessage(content=system_prompt)]


def reset():
    st.session_state.selected_mode = None
    st.session_state.messages = []
    st.session_state.chat_history = []


if st.session_state.selected_mode is None:
    st.markdown('<div class="mode-title">🤖 Mood Chatbot</div>', unsafe_allow_html=True)
    st.markdown('<div class="mode-sub">Choose a personality before you start chatting</div>', unsafe_allow_html=True)

    for mode_key, info in MODES.items():
        with st.container():
            col1, col2 = st.columns([1, 5])
            with col1:
                st.markdown(f"<div style='font-size:36px; text-align:center; padding-top:6px'>{info['emoji']}</div>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"**{info['label']}**  \n<span style='color:gray; font-size:13px'>{info['desc']}</span>", unsafe_allow_html=True)
                if st.button(f"Select {info['label']}", key=mode_key):
                    start_chat(mode_key)
                    st.rerun()
            st.divider()

else:
    mode = st.session_state.selected_mode
    info = MODES[mode]

    col1, col2 = st.columns([5, 1])
    with col1:
        st.markdown(f"### {info['emoji']} {info['label']}")
        st.caption(info['desc'])
    with col2:
        if st.button("↩ Switch"):
            reset()
            st.rerun()

    st.divider()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_input = st.chat_input("Type a message...")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.session_state.chat_history.append(HumanMessage(content=user_input))

        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                model = ChatMistralAI(model="mistral-small-2603")
                response = model.invoke(st.session_state.chat_history)
                reply = response.content

        st.session_state.chat_history.append(AIMessage(content=reply))
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()