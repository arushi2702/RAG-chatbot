# Final Presentation Outline

## Slide 1: Title Slide

- Project title
- Student name
- Institute or course name
- Submission date

## Slide 2: Problem Statement

- PDFs are difficult to query semantically
- Keyword search is limited
- Need a local, privacy-friendly solution

## Slide 3: Objective

- Upload a PDF
- Ask natural language questions
- Answer only from the document
- Avoid external APIs

## Slide 4: Technology Stack

- Python 3.11
- Streamlit
- LangChain
- PyMuPDF
- SentenceTransformers
- ChromaDB
- Ollama

## Slide 5: Runtime Choice

- Project standardized on Python 3.11
- Better compatibility for Streamlit and embedding libraries
- More reliable classroom or viva demonstration

## Slide 6: Workflow

1. Upload PDF
2. Extract text
3. Chunk text
4. Generate embeddings
5. Store in vector DB
6. Retrieve relevant chunks
7. Generate grounded answer

## Slide 7: System Architecture

- Frontend: Streamlit
- Processing: PyMuPDF + LangChain
- Retrieval: ChromaDB
- LLM: Ollama

## Slide 8: Implementation Highlights

- Page-wise text extraction
- Overlapping chunking
- Local embedding generation
- Persistent vector storage
- Prompt-based answer restriction

## Slide 9: Demo Screens

- PDF upload screen
- Successful indexing
- Chat interaction
- Retrieved sources view

## Slide 10: Results and Benefits

- Works fully offline after model download
- Maintains data privacy
- Gives faster, grounded document search
- Demonstrates practical RAG

## Slide 11: Limitations

- Scanned PDFs may need OCR
- Large models need good hardware
- Single-document workflow in current version

## Slide 12: Future Enhancements

- Multi-PDF support
- OCR integration
- Better citations
- FAISS backend option
- Chat export

## Slide 13: Conclusion

- End-to-end local RAG application
- Combines document retrieval with local LLMs
- Useful for academic and private-document use cases
