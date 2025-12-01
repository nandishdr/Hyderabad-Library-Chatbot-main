# main.py

import streamlit as st
import langchain_helper

st.set_page_config(
    page_title="Hyderabad Libraries & Study Spaces",
    page_icon="📚",
)

st.title("Hyderabad Library & Study Space Chatbot 📚🤖")
st.write(
    "Ask me for libraries and study places in any area of Hyderabad.\n\n"
    "**Examples:**\n"
    "- `Libraries in Madhapur`\n"
    "- `Study places near KPHB`\n"
    "- `Silent library around Gachibowli`"
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {
            "role": "assistant",
            "content": "Hi! Tell me an area in Hyderabad and I'll find libraries & study spaces for you. 😊",
        }
    ]

# Show previous messages
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
user_input = st.chat_input("Type your area or question about libraries in Hyderabad...")

if user_input:
    # Add user message to history
    st.session_state["messages"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Get assistant answer (call LangChain helper)
    with st.chat_message("assistant"):
        with st.spinner("Searching libraries & study spaces for you..."):
            answer = langchain_helper.generate_chatbot_answer(user_input)
            st.markdown(answer)

    # Save assistant message
    st.session_state["messages"].append({"role": "assistant", "content": answer})
