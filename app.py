import streamlit as st
from agent_setup import agent_executor

st.title("Travel Planner Chatbot")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

user_input = st.text_input("You:", key="user_input")
if st.button("Send"):
    if user_input:
        response = agent_executor.invoke({"input": user_input})
        st.session_state.chat_history.append(("You", user_input))
        st.session_state.chat_history.append(("Agent", response["output"]))

for speaker, text in st.session_state.chat_history:
    if speaker == "Agent" and text.strip().endswith("?"):
        st.markdown(
            f"<span style='color:blue'><b>{speaker}:</b> {text}</span>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f"**{speaker}:** {text}")
