# Technical Report

## Title

Local PDF Chatbot Using a Local LLM and Vector Database

## Abstract

This project presents a local document question-answering system that enables users to upload a PDF and interact with it through a chatbot. The objective is to answer user questions only from the content of the uploaded document without relying on external APIs or cloud-based large language models. The system combines PDF text extraction, text chunking, local embedding generation, persistent vector storage, retrieval of relevant chunks, and local answer generation through an Ollama-hosted language model. The final application is implemented with Python 3.11 and Streamlit, making it accessible through a web interface while preserving privacy and low operational cost. The project demonstrates the practical application of Retrieval-Augmented Generation (RAG), vector databases, local inference, and prompt engineering in an end-to-end AI system.

## 1. Introduction

Large language models are powerful for conversational tasks, summarization, and question answering, but they often hallucinate when asked about information that is not present in their internal training distribution or current context. A common solution to this limitation is Retrieval-Augmented Generation, in which relevant external knowledge is retrieved and injected into the model prompt at inference time. In this project, the external knowledge source is a user-uploaded PDF document.

The aim of the system is simple and practical: a user uploads a PDF file and asks natural language questions about it. The chatbot should answer only from the content of that document. If the answer is absent, the system must clearly indicate that the information is unavailable in the uploaded file. This behavior is especially useful in academic, administrative, legal, and enterprise settings where grounded answers are more important than fluent but unsupported responses.

Another major goal of the project is complete locality. The embeddings, vector storage, and language generation all happen on the user’s machine. This design preserves document privacy and avoids dependency on paid APIs.

## 2. Problem Statement

Traditional keyword search in PDFs is limited because it depends on exact term matching and does not understand semantic similarity. Users often phrase their questions differently from the source text, which reduces the usefulness of simple search tools. On the other hand, directly passing an entire document to a language model is inefficient and frequently impossible because of context window limits. Therefore, the challenge is to build a pipeline that retrieves only the most relevant segments of the document and uses them to generate grounded answers.

The project addresses the following problem:

1. Accept a PDF document through a user-friendly interface.
2. Extract readable text from the file.
3. Split the content into manageable chunks.
4. Convert each chunk into a semantic vector representation.
5. Store vectors in a searchable local database.
6. Retrieve the most relevant chunks for a user query.
7. Generate an answer from those chunks using a local language model.
8. Return a fallback response when the answer is not supported by the document.

## 3. Objectives

The major objectives of the project are:

1. Build a working PDF upload interface.
2. Perform accurate text extraction from PDF pages.
3. Implement semantic chunking for efficient retrieval.
4. Use local embedding models for vector generation.
5. Persist embeddings in a local vector database.
6. Use a local LLM via Ollama for answer generation.
7. Restrict responses to the uploaded document.
8. Demonstrate the full Retrieval-Augmented Generation workflow.

## 4. System Architecture

The system follows a modular RAG architecture with five main stages:

1. **Input Layer**  
   The user uploads a PDF through a Streamlit-based web interface.

2. **Preprocessing Layer**  
   The application extracts text page by page using PyMuPDF. The extracted text is normalized and cleaned to remove excessive empty lines.

3. **Chunking and Embedding Layer**  
   A LangChain recursive character text splitter divides the document into overlapping chunks. Each chunk is embedded locally using a SentenceTransformers model such as `all-MiniLM-L6-v2` or `bge-small-en-v1.5`.

4. **Vector Storage and Retrieval Layer**  
   ChromaDB stores the chunk embeddings on disk. When a user asks a question, the system embeds the query and performs similarity search to retrieve the top relevant chunks.

5. **Generation Layer**  
   The retrieved chunks are passed to an Ollama-hosted LLM such as Llama 3.2 or Mistral. A carefully written prompt instructs the model to answer only from the provided context and to avoid guessing.

## 5. Methodology

### 5.1 PDF Upload

The application uses Streamlit’s file uploader to accept PDF files from the user. Uploaded files are stored in a local `data/uploads` directory. This step keeps the workflow simple and reproducible.

### 5.2 Text Extraction

PyMuPDF is used to open the PDF and extract text from each page independently. Each page becomes a structured document object containing the page content and metadata such as page number and source filename. Page-level metadata is later useful for source display and citation.

### 5.3 Text Chunking

The extracted text is divided into chunks using LangChain’s `RecursiveCharacterTextSplitter`. Chunking is necessary because embedding large documents directly is inefficient and retrieval becomes less precise when text blocks are too large. Overlap between chunks helps preserve local context across chunk boundaries. In the implemented system, chunk size and overlap are configurable through the sidebar of the Streamlit app.

### 5.4 Embedding Generation

Each text chunk is converted into a dense vector using a local SentenceTransformers model. These embeddings capture semantic similarity, which allows the system to retrieve text based on meaning rather than exact word overlap. The default model is `sentence-transformers/all-MiniLM-L6-v2`, which is lightweight and suitable for local execution.

### 5.5 Vector Database Storage

The generated embeddings are stored using ChromaDB. A separate persistent directory is created for each document and embedding-model combination. This persistence means the vector store does not need to be rebuilt every time the application restarts, which improves usability.

### 5.6 Question Answering

When the user enters a question, the system embeds the query using the same embedding model used during indexing. The vector database returns the top `k` most similar chunks. These chunks form the context supplied to the local LLM. The LLM is accessed through Ollama using LangChain’s `ChatOllama` integration.

### 5.7 Grounded Answer Generation

The prompt provided to the model contains strict rules:

1. Answer only from the retrieved context.
2. Do not use outside knowledge.
3. Do not guess.
4. If the answer cannot be supported by the context, return the exact fallback sentence.

This prompt design reduces hallucination and enforces document grounding.

## 6. Technologies Used

The project uses the following tools and libraries:

1. **Python 3.11** for application development.
2. **Streamlit** for the web-based user interface.
3. **PyMuPDF** for PDF text extraction.
4. **LangChain** for orchestration, chunking, and model integration.
5. **SentenceTransformers** for local embeddings.
6. **ChromaDB** for persistent local vector storage.
7. **Ollama** for local LLM hosting.

## 7. Implementation Details

The implementation is divided into modular source files:

1. `streamlit_app.py` manages the user interface, app settings, document upload, and chat display.
2. `pdf_utils.py` handles PDF saving, filename sanitization, hashing, and page-wise text extraction.
3. `rag_pipeline.py` handles chunking, embedding model loading, vector store creation, and response generation.
4. `config.py` centralizes defaults such as model names, chunk size, and storage paths.

This modular design improves maintainability and makes future enhancements easier to add.

For dependable local execution, the project is standardized on Python 3.11. During development, Python 3.13 produced avoidable compatibility issues in the Streamlit and transformer-based embedding stack. Locking the project to Python 3.11 improves reproducibility and makes the live demonstration more reliable.

## 8. Results and Working

The final application successfully supports the following workflow:

1. A user uploads a PDF.
2. The PDF is processed into page-level text.
3. The text is chunked and indexed into ChromaDB.
4. The user asks questions through a chat-style interface.
5. The system retrieves relevant chunks and answers based on them.
6. Retrieved source previews are displayed for transparency.

The system works well for short to medium-sized PDFs such as assignment sheets, project reports, lecture notes, and policy documents. Since all operations are local, document privacy is preserved.

## 9. Advantages

The proposed system offers several advantages:

1. It is fully local and privacy-preserving.
2. It avoids external API costs.
3. It is easy to run on a personal laptop.
4. It demonstrates the complete RAG lifecycle.
5. It is modular and can be extended with more features.

## 10. Limitations

Despite working well for text-based PDFs, the system has some limitations:

1. It may struggle with scanned PDFs that require OCR.
2. Retrieval quality depends on chunking strategy and embedding model quality.
3. Local LLM response speed depends on hardware capability.
4. The fallback depends partly on prompt obedience from the model.
5. The current version processes one PDF at a time in the interface.

## 11. Future Scope

The project can be extended in several directions:

1. Add OCR support for image-based PDFs.
2. Support multiple documents in a shared knowledge base.
3. Add citation-style answers with exact page references.
4. Introduce answer confidence scoring or relevance thresholds.
5. Allow users to export chat history.
6. Add FAISS as a selectable vector database option.
7. Improve the UI with document preview and analytics.

## 12. Learning Outcomes

This project provides hands-on understanding of:

1. Retrieval-Augmented Generation
2. Vector databases
3. Text embeddings
4. Local LLM deployment
5. Prompt engineering
6. End-to-end AI application design

## 13. Conclusion

The Local PDF Chatbot demonstrates how modern AI components can be integrated into a practical, privacy-preserving application. By combining PDF text extraction, local embeddings, vector retrieval, and local language generation, the system answers questions grounded in a user-provided document. The project is a strong example of Retrieval-Augmented Generation implemented without external APIs, making it suitable for academic demonstrations and real-world private-document workflows.

## References

1. LangChain Documentation
2. Streamlit Documentation
3. ChromaDB Documentation
4. SentenceTransformers Documentation
5. PyMuPDF Documentation
6. Ollama Documentation
