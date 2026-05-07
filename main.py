import streamlit as st
from app.graph.orchestrator import build_graph


st.set_page_config(page_title="Nexus AI", layout="centered")

st.title("🧠 NexusCorp AI Assistant")

graph = build_graph()


if "messages" not in st.session_state:
    st.session_state.messages = []


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


user_input = st.chat_input("Ask anything...")

if user_input:

   
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

   
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):

            result = graph.invoke({
                "query": user_input,
                "retry_count": 0
            })

            answer = result["answer"]

            st.markdown(answer)

    
    st.session_state.messages.append({"role": "assistant", "content": answer})