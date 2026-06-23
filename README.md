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
├── outputs/
│   ├── pdf_chatbot_final_presentation.pptx
│   └── pdf_chatbot_technical_report.docx
├── src/
│   └── pdf_chatbot/
│       ├── __init__.py
│       ├── config.py
│       ├── pdf_utils.py
│       └── rag_pipeline.py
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

### Which embedding model to use?

`sentence-transformers/all-MiniLM-L6-v2`
- Smaller and lighter
- Faster on most laptops
- Good general-purpose semantic search
- Best when you want quicker PDF processing and stable local performance

`BAAI/bge-small-en-v1.5`
- Usually a bit stronger for retrieval quality
- Slightly heavier and slower than MiniLM
- Often better at matching semantic meaning more accurately
- Best when answer quality matters more than processing speed

Simple rule:
- Use `all-MiniLM-L6-v2` for speed and stability
- Use `bge-small-en-v1.5` for slightly better retrieval quality

### LLM models via Ollama

- `llama3.2`
- `mistral`
- `gemma:2b`
- `custom`

Important distinction:
- The embedding model controls retrieval quality.
- The Ollama model controls the final answer-generation step.
- Changing the Ollama model does not change PDF parsing, chunking, embedding creation, or vector search.

## Meaning Of App Settings

The Streamlit sidebar includes a few tuning options. These control how the RAG pipeline behaves.

### `Embedding model`

This model converts each text chunk into a numeric vector. The user's question is also converted into a vector, and the vector database compares them to find the most relevant chunks.

This affects retrieval quality before the LLM generates the final answer.

### `Ollama model`

This is the local LLM used to generate the final response after relevant chunks have been retrieved.

The app includes a dropdown for common models such as `llama3.2`, `mistral`, and `gemma:2b`. You can also choose `Custom...` and type any other Ollama model that is installed locally.

The only requirement is that the model must already be installed in Ollama.

### `Chunk size`

This controls how much text goes into one chunk before embedding. In this project, chunk size is measured in characters.

Smaller chunk size:
- More precise retrieval
- More chunks created
- Slightly higher chance of losing broader context

Larger chunk size:
- More context per chunk
- Fewer chunks
- Higher chance of retrieving extra irrelevant text

The default value `800` is a balanced setting for short and medium PDFs.

### `Chunk overlap`

This controls how much text is repeated between neighboring chunks.

Overlap helps when important information sits near the boundary of two chunks. Without overlap, a sentence may be split awkwardly and lose context.

Smaller overlap:
- Less duplication
- Slightly faster processing
- More risk of losing context at chunk boundaries

Larger overlap:
- Better continuity across chunks
- More redundancy
- Slightly more storage and computation

The default value `120` is a sensible middle ground.

### `Retrieved chunks`

This controls how many chunks are fetched from the vector database for each question. These retrieved chunks are then passed to the LLM as context.

Smaller value:
- Faster
- Less noise
- May miss useful supporting context

Larger value:
- More context for the LLM
- Higher chance of containing the answer
- Can also add irrelevant text and reduce answer quality

The default value `5` is a good balance for this project.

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
