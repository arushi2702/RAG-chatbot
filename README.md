# Local PDF Chatbot Using LLM and Vector Database

This project is a fully local Retrieval-Augmented Generation (RAG) application that lets a user upload a PDF and ask questions about its contents. The app extracts text from the uploaded PDF, splits it into chunks, creates embeddings locally, stores them in a local Chroma vector database, retrieves the most relevant chunks for a user query, and sends the retrieved context to a local LLM running through Ollama.

The system does not use any external paid API for question answering.

## Features

- Upload a PDF through a Streamlit web interface
- Extract text locally with `PyMuPDF`
- Split text into chunks with LangChain
- Generate embeddings locally with `SentenceTransformers`
- Store and persist vectors locally with `ChromaDB`
- Answer questions with a local Ollama model such as `llama3.2`, `mistral`, or `gemma`
- Return a strict fallback when the answer is not present in the document

## Python Version

Use **Python 3.11** for this project.

This repository is intentionally standardized on Python 3.11 because the Streamlit, LangChain, and local embedding stack used here was more reliable there than Python 3.13 during development.

## Project Structure

```text
IITB_proj3/
├── app/
│   └── streamlit_app.py
├── data/
│   ├── uploads/
│   └── vectorstores/
├── docs/
│   ├── presentation_outline.md
│   └── technical_report.md
├── outputs/
│   ├── local_pdf_chatbot_final_presentation.pptx
│   └── local_pdf_chatbot_technical_report.docx
├── src/
│   └── pdf_chatbot/
│       ├── __init__.py
│       ├── config.py
│       ├── pdf_utils.py
│       └── rag_pipeline.py
├── tools/
│   ├── build_presentation.mjs
│   └── build_report.py
├── .streamlit/
│   └── config.toml
├── .gitignore
├── .python-version
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Architecture

1. The user uploads a PDF in the Streamlit interface.
2. `PyMuPDF` extracts page-wise text from the document.
3. LangChain splits the text into overlapping chunks.
4. `SentenceTransformers` creates embeddings locally.
5. Chroma stores the embeddings in a persistent local vector database.
6. For each question, the app retrieves the top relevant chunks.
7. The retrieved context is sent to an Ollama-hosted local LLM.
8. The response is shown in the chat interface.

## Setup

### 1. Create a Python 3.11 virtual environment

```powershell
py -3.11 -m venv .venv311
.\.venv311\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Install and run Ollama

Install Ollama from [ollama.com/download/windows](https://ollama.com/download/windows).

Then pull a local model:

```powershell
ollama pull llama3.2
```

If `ollama` is not on `PATH`, you can run:

```powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" run llama3.2
```

Keep Ollama running while using the chatbot.

### 4. Run the Streamlit app

```powershell
python -m streamlit run app/streamlit_app.py --server.fileWatcherType none
```

If the app is launched on an unsupported Python version, the Streamlit page shows a setup message that guides the user back to Python 3.11.

## Supported Models

### Embedding models

- `sentence-transformers/all-MiniLM-L6-v2`
- `BAAI/bge-small-en-v1.5`

### LLM models via Ollama

- `llama3.2`
- `mistral`
- `gemma:2b`

## Fallback Behavior

The prompt instructs the LLM to answer only from the retrieved PDF context. If the answer is not clearly present in the retrieved chunks, the assistant returns:

```text
The information is not available in the uploaded document.
```

## Example Questions

- What is the main objective of this document?
- Summarize the introduction section.
- What method is proposed on page 3?
- What is this PDF about?
- List the conclusions mentioned in the PDF.

## Submission Artifacts

The repository also includes the final project deliverables:

- Technical report: [local_pdf_chatbot_technical_report.docx](outputs/local_pdf_chatbot_technical_report.docx)
- Final presentation: [local_pdf_chatbot_final_presentation.pptx](outputs/local_pdf_chatbot_final_presentation.pptx)
- Report draft source: [technical_report.md](docs/technical_report.md)
- Presentation outline source: [presentation_outline.md](docs/presentation_outline.md)

## Notes

- The app is designed for short to medium PDFs such as reports, notes, and frameworks.
- Streamlit file watching is disabled for this repo to avoid noisy optional-import warnings from large ML packages.
- The first run can be slower because embedding models may need to download and cache locally.

## Future Improvements

- Add support for multiple PDFs in one knowledge base
- Add citation-style answers with exact page references
- Add OCR for scanned PDFs
- Add answer confidence checks
- Add FAISS as an optional vector store backend
- Add chat history export

## GitHub Push

If you cloned or created the repository locally, the typical final Git steps are:

```powershell
git add .
git commit -m "Add local PDF chatbot project"
git push -u origin main
```
