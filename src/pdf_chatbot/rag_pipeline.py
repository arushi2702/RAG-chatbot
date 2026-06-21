from __future__ import annotations

import hashlib
import os
import re
from dataclasses import asdict
from pathlib import Path

# Keep sentence-transformers on the PyTorch path and avoid optional TF/Keras imports.
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from pdf_chatbot.config import IngestionConfig, RetrievalConfig, VECTORSTORE_DIR
from pdf_chatbot.pdf_utils import compute_file_hash, extract_pdf_documents


FALLBACK_ANSWER = "The information is not available in the uploaded document."
OVERVIEW_PATTERNS = (
    "what is this pdf about",
    "what is this document about",
    "summarize",
    "summary",
    "overview",
    "main idea",
    "main topic",
    "what is this about",
)


class LocalPdfChatbot:
    def __init__(self) -> None:
        self._embedding_cache: dict[str, HuggingFaceEmbeddings] = {}

    def get_embeddings(self, model_name: str) -> HuggingFaceEmbeddings:
        if model_name not in self._embedding_cache:
            encode_kwargs = {"normalize_embeddings": True}
            self._embedding_cache[model_name] = HuggingFaceEmbeddings(
                model_name=model_name,
                encode_kwargs=encode_kwargs,
            )

        return self._embedding_cache[model_name]

    def ingest_pdf(self, pdf_path: Path, config: IngestionConfig) -> dict:
        documents = extract_pdf_documents(pdf_path)
        if not documents:
            raise ValueError("No readable text was found in the uploaded PDF.")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        chunks = splitter.split_documents(documents)

        if not chunks:
            raise ValueError("The PDF text could not be split into chunks.")

        for chunk_index, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = chunk_index

        file_hash = compute_file_hash(pdf_path)
        index_key = (
            f"{file_hash}:{config.embedding_model}:{config.chunk_size}:{config.chunk_overlap}"
        )
        index_hash = hashlib.sha256(index_key.encode("utf-8")).hexdigest()
        model_slug = re.sub(r"[^A-Za-z0-9_-]+", "-", config.embedding_model)
        collection_name = f"pdf_chat_{index_hash[:12]}"
        persist_directory = VECTORSTORE_DIR / model_slug / index_hash[:12]
        persist_directory.mkdir(parents=True, exist_ok=True)

        vectorstore = Chroma(
            collection_name=collection_name,
            persist_directory=str(persist_directory),
            embedding_function=self.get_embeddings(config.embedding_model),
        )

        if not vectorstore.get(limit=1)["ids"]:
            vectorstore.add_documents(chunks)

        return {
            "pdf_path": str(pdf_path),
            "file_name": pdf_path.name,
            "file_hash": file_hash,
            "index_hash": index_hash,
            "collection_name": collection_name,
            "persist_directory": str(persist_directory),
            "chunk_count": len(chunks),
            "page_count": len(documents),
            "ingestion_config": asdict(config),
        }

    def _is_overview_question(self, question: str) -> bool:
        normalized = question.strip().lower()
        return any(pattern in normalized for pattern in OVERVIEW_PATTERNS)

    def _get_overview_documents(self, vectorstore: Chroma, limit: int = 3) -> list[Document]:
        raw_result = vectorstore.get(limit=limit, include=["documents", "metadatas"])
        documents = raw_result.get("documents", [])
        metadatas = raw_result.get("metadatas", [])
        overview_docs: list[Document] = []

        for page_content, metadata in zip(documents, metadatas):
            overview_docs.append(Document(page_content=page_content, metadata=metadata or {}))

        overview_docs.sort(
            key=lambda doc: (
                doc.metadata.get("page", 10**9),
                doc.metadata.get("chunk_index", 10**9),
            )
        )
        return overview_docs

    def _deduplicate_documents(self, documents: list[Document]) -> list[Document]:
        seen_keys: set[tuple] = set()
        unique_docs: list[Document] = []

        for doc in documents:
            doc_key = (
                doc.metadata.get("page"),
                doc.metadata.get("chunk_index"),
                doc.page_content,
            )
            if doc_key not in seen_keys:
                seen_keys.add(doc_key)
                unique_docs.append(doc)

        return unique_docs

    def answer_question(self, question: str, index_info: dict, config: RetrievalConfig) -> dict:
        vectorstore = Chroma(
            collection_name=index_info["collection_name"],
            persist_directory=index_info["persist_directory"],
            embedding_function=self.get_embeddings(
                index_info["ingestion_config"]["embedding_model"]
            ),
        )
        is_overview_question = self._is_overview_question(question)
        retrieval_k = max(config.top_k, 6 if is_overview_question else config.top_k)

        try:
            retrieved_docs = vectorstore.max_marginal_relevance_search(
                question,
                k=retrieval_k,
                fetch_k=max(12, retrieval_k * 3),
            )
        except Exception:
            retrieved_docs = vectorstore.similarity_search(question, k=retrieval_k)

        if is_overview_question:
            leading_docs = self._get_overview_documents(vectorstore, limit=3)
            retrieved_docs = leading_docs + retrieved_docs

        if not retrieved_docs:
            return {
                "answer": FALLBACK_ANSWER,
                "sources": [],
            }

        retrieved_docs = self._deduplicate_documents(retrieved_docs)
        max_context_docs = 6 if is_overview_question else max(4, config.top_k)
        retrieved_docs = retrieved_docs[:max_context_docs]

        context_parts = []
        sources = []
        cited_pages: list[str] = []

        for doc in retrieved_docs:
            page_number = doc.metadata.get("page", "?")
            snippet = doc.page_content.strip()
            context_parts.append(f"[Page {page_number}]\n{snippet}")
            if str(page_number) not in cited_pages:
                cited_pages.append(str(page_number))
            sources.append(
                {
                    "page": page_number,
                    "preview": snippet[:220].replace("\n", " "),
                }
            )

        task_instruction = (
            "Provide a short summary of the document's topic, purpose, and main points using only the context."
            if is_overview_question
            else "Answer the question using only the context."
        )

        prompt = f"""
You are a PDF question-answering assistant.
Use only the provided context.
If the answer is missing, unclear, or cannot be supported directly by the context,
respond with exactly this sentence:
{FALLBACK_ANSWER}

Rules:
- Do not use outside knowledge.
- Do not guess.
- Keep the answer concise and factual.
- For overview or summary questions, combine the key points from the context into a brief grounded summary.
- When the answer is available, end with page references in this format: (Pages 1, 2)

Question:
{question}

Task:
{task_instruction}

Context:
{chr(10).join(context_parts)}
""".strip()

        llm = ChatOllama(model=config.llm_model, temperature=0)
        response = llm.invoke(prompt)
        answer_text = response.content.strip() if hasattr(response, "content") else str(response).strip()

        if not answer_text:
            answer_text = FALLBACK_ANSWER
        elif answer_text != FALLBACK_ANSWER and "(Pages" not in answer_text and cited_pages:
            answer_text = f"{answer_text} (Pages {', '.join(cited_pages)})"

        return {
            "answer": answer_text,
            "sources": sources,
        }
