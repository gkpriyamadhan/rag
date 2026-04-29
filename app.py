import streamlit as st
from rag_core import process_document, get_vectorstore, get_rag_chain

st.set_page_config(page_title="Smart Document QA System", page_icon="📄", layout="wide")

st.title("📄 Smart Document Question Answering System")
st.markdown("Upload a PDF and ask questions about it using RAG.")

# Sidebar
with st.sidebar:
    st.header("Configuration")
    api_key_input = st.text_input("Enter Google Gemini API Key", type="password")

    if api_key_input:
        st.session_state.api_key = api_key_input

    api_key = st.session_state.get("api_key")

    if not api_key:
        st.warning("Please enter your API Key.")
        st.markdown("[Get API Key](https://aistudio.google.com/app/apikey)")

    st.header("Upload Document")
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    if uploaded_file and api_key:
        if st.button("Process Document"):
            with st.spinner("Processing..."):
                try:
                    splits = process_document(uploaded_file)
                    st.session_state.vectorstore = get_vectorstore(splits, api_key)
                    st.session_state.rag_chain = get_rag_chain(
                        st.session_state.vectorstore, api_key
                    )
                    st.success("Document processed successfully!")
                except Exception as e:
                    st.error(f"Error: {e}")

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask a question..."):
    if "rag_chain" not in st.session_state:
        st.error("Please process a document first.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = st.session_state.rag_chain.invoke({"input": prompt})
                    answer = response.get("answer", "No answer found.")
                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })
                except Exception as e:
                    st.error(f"Error: {e}")