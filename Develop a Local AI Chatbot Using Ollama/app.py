
import streamlit as st

from chatbot import get_ai_response
from session_manager import create_session, load_all_sessions, make_title, save_session

st.set_page_config(page_title="Local AI Chatbot", page_icon="💬")
st.title("Local AI Chatbot")

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None


sessions, invalid_files = load_all_sessions()

current_session = None
for session in sessions:
    if session["session_id"] == st.session_state.current_session_id:
        current_session = session

with st.sidebar:
    st.header("Conversations")

    if st.button("➕ New Chat"):
        if current_session is None or len(current_session["messages"]) > 0:
            new_session = create_session()
            st.session_state.current_session_id = new_session["session_id"]
        st.rerun()

    st.divider()

    if not sessions:
        st.caption("No conversations yet.")

    for session in sessions:
        is_selected = session["session_id"] == st.session_state.current_session_id
        button_type = "primary" if is_selected else "secondary"
        if st.button(session["title"], key=session["session_id"], type=button_type):
            st.session_state.current_session_id = session["session_id"]
            st.rerun()

    if invalid_files:
        st.warning(
            "These conversation files are empty or broken and were skipped: "
            + ", ".join(invalid_files)
        )


if current_session is None:
    st.info("Click **New Chat** in the sidebar, or just type a message below to start.")
elif len(current_session["messages"]) == 0:
    st.info("This conversation is empty. Type a message below to start.")
else:
    for message in current_session["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


user_text = st.chat_input("Type your message here...")

if user_text:
    if current_session is None:
        current_session = create_session()
        st.session_state.current_session_id = current_session["session_id"]

    if len(current_session["messages"]) == 0:
        current_session["title"] = make_title(user_text)

    current_session["messages"].append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                ai_reply = get_ai_response(current_session["messages"])
        except RuntimeError as error:
            st.error(str(error))
            st.stop()

        st.markdown(ai_reply)

    current_session["messages"].append({"role": "assistant", "content": ai_reply})
    save_session(current_session)

    st.rerun()