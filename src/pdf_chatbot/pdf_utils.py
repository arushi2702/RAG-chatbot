from __future__ import annotations

import hashlib
import re
from pathlib import Path

import fitz
from langchain_core.documents import Document

from pdf_chatbot.config import UPLOAD_DIR


def sanitize_name(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", filename.strip())
    return cleaned or "uploaded_document.pdf"


def save_uploaded_pdf(uploaded_file) -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = sanitize_name(uploaded_file.name)
    pdf_path = UPLOAD_DIR / safe_name
    pdf_path.write_bytes(uploaded_file.getbuffer())
    return pdf_path


def compute_file_hash(pdf_path: Path) -> str:
    return hashlib.sha256(pdf_path.read_bytes()).hexdigest()


def extract_pdf_documents(pdf_path: Path) -> list[Document]:
    documents: list[Document] = []

    with fitz.open(pdf_path) as pdf_file:
        for index, page in enumerate(pdf_file, start=1):
            text = page.get_text("text")
            normalized_text = re.sub(r"\n{3,}", "\n\n", text).strip()

            if not normalized_text:
                continue

            documents.append(
                Document(
                    page_content=normalized_text,
                    metadata={
                        "source": pdf_path.name,
                        "page": index,
                    },
                )
            )

    return documents
