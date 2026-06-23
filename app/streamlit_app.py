from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
SUPPORTED_PYTHON = (3, 11)

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

if sys.version_info[:2] != SUPPORTED_PYTHON:
    st.set_page_config(page_title="Local PDF Chatbot", page_icon=":page_facing_up:", layout="wide")
    st.title("Local PDF Chatbot")
    st.error(
        "This project is standardized for Python 3.11 because the local Streamlit, "
        "LangChain, and embedding stack is more reliable there than on Python 3.13."
    )
    st.code(
        "py -3.11 -m venv .venv311\n"
        ".\\.venv311\\Scripts\\Activate.ps1\n"
        "python -m pip install --upgrade pip\n"
        "pip install -r requirements.txt\n"
        "streamlit run app/streamlit_app.py",
        language="powershell",
    )
    st.stop()

from pdf_chatbot.config import (  # noqa: E402
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_LLM_MODEL,
    IngestionConfig,
    RetrievalConfig,
)
from pdf_chatbot.pdf_utils import save_uploaded_pdf  # noqa: E402
from pdf_chatbot.rag_pipeline import FALLBACK_ANSWER, LocalPdfChatbot  # noqa: E402


EMBEDDING_MODELS = [
    "sentence-transformers/all-MiniLM-L6-v2",
    "BAAI/bge-small-en-v1.5",
]
OLLAMA_MODELS = [
    "llama3.2",
    "mistral",
    "gemma:2b",
    "Custom...",
]


@st.cache_resource
def get_chatbot() -> LocalPdfChatbot:
    return LocalPdfChatbot()


def reset_chat() -> None:
    st.session_state.messages = []


st.set_page_config(page_title="Local PDF Chatbot", page_icon=":page_facing_up:", layout="wide")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "index_info" not in st.session_state:
    st.session_state.index_info = None

st.title("Local PDF Chatbot")
st.caption("Ask questions about an uploaded PDF using local embeddings, a local vector database, and Ollama.")

with st.sidebar:
    st.header("Settings")
    embedding_model = st.selectbox(
        "Embedding model",
        options=EMBEDDING_MODELS,
        index=EMBEDDING_MODELS.index(DEFAULT_EMBEDDING_MODEL),
    )
    default_ollama_index = OLLAMA_MODELS.index(DEFAULT_LLM_MODEL) if DEFAULT_LLM_MODEL in OLLAMA_MODELS else 0
    selected_ollama_model = st.selectbox(
        "Ollama model",
        options=OLLAMA_MODELS,
        index=default_ollama_index,
    )
    if selected_ollama_model == "Custom...":
        llm_model = st.text_input("Custom Ollama model", value=DEFAULT_LLM_MODEL)
    else:
        llm_model = selected_ollama_model
    chunk_size = st.slider("Chunk size", min_value=500, max_value=1000, value=800, step=50)
    chunk_overlap = st.slider("Chunk overlap", min_value=50, max_value=250, value=120, step=10)
    top_k = st.slider("Retrieved chunks", min_value=2, max_value=8, value=5, step=1)
    st.button("Clear chat", on_click=reset_chat, use_container_width=True)

uploaded_file = st.file_uploader("Upload a PDF document", type=["pdf"])
chatbot = get_chatbot()

if uploaded_file is not None:
    if st.button("Process PDF", type="primary", use_container_width=True):
        ingestion_config = IngestionConfig(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            embedding_model=embedding_model,
        )
        try:
            with st.spinner("Extracting text, chunking content, and building the vector database..."):
                pdf_path = save_uploaded_pdf(uploaded_file)
                st.session_state.index_info = chatbot.ingest_pdf(pdf_path, ingestion_config)
                st.session_state.messages = []
            st.success("PDF processed successfully. You can start asking questions.")
        except Exception as exc:
            st.session_state.index_info = None
            st.error(f"Processing failed: {exc}")

if st.session_state.index_info:
    info = st.session_state.index_info
    st.info(
        f"Document: {info['file_name']} | Pages: {info['page_count']} | "
        f"Chunks: {info['chunk_count']} | Embeddings: {info['ingestion_config']['embedding_model']}"
    )
else:
    st.warning("Upload a PDF and click 'Process PDF' to start.")
    st.stop()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Retrieved sources"):
                for source in message["sources"]:
                    st.markdown(f"- Page {source['page']}: {source['preview']}...")

question = st.chat_input("Ask a question about the uploaded PDF")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    retrieval_config = RetrievalConfig(top_k=top_k, llm_model=llm_model)

    try:
        with st.chat_message("assistant"):
            with st.spinner("Searching the document and generating an answer..."):
                result = chatbot.answer_question(
                    question=question,
                    index_info=st.session_state.index_info,
                    config=retrieval_config,
                )
                st.markdown(result["answer"] or FALLBACK_ANSWER)
                if result["sources"]:
                    with st.expander("Retrieved sources"):
                        for source in result["sources"]:
                            st.markdown(f"- Page {source['page']}: {source['preview']}...")
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": result["answer"] or FALLBACK_ANSWER,
                "sources": result["sources"],
            }
        )
    except Exception as exc:
        error_message = (
            "Unable to generate an answer. Make sure Ollama is running and the model is available locally. "
            f"Details: {exc}"
        )
        with st.chat_message("assistant"):
            st.error(error_message)
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": error_message,
                "sources": [],
            }
        )
