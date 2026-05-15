# Thesis Defender

AI-powered PDF assistant that helps you defend your thesis or research papers. Upload a PDF, ask questions, and get precise answers with page numbers, chapter/section references, and highlighted excerpts.

Built with Flask + Ollama (fully local, no cloud APIs).

## Features

### Phase 1 — Core Backend & PDF Processing
- Connect to local Ollama API with model selection
- PDF upload and text extraction with page/chapter/section metadata
- RAG pipeline: chunking, embeddings, and semantic search
- Q&A endpoint that returns answers with precise citations (page, chapter, section)
- Multi-excerpt extraction for building comprehensive defenses

### Phase 2 — Frontend & PDF Viewer
- PDF.js viewer with highlight support
- Floating chat UI (open/close while viewing PDF)
- Clickable citation references that scroll to highlighted sections
- Chat history persistence

### Phase 3 — Voice & Polish
- Voice transcription for panelist questions (Whisper)
- Session management for multiple PDFs
- Export defense notes

## Tech Stack

- **Backend:** Flask, Python 3.10+
- **AI:** Ollama (local LLM + embeddings)
- **PDF Processing:** PyMuPDF (fitz)
- **Vector Store:** ChromaDB
- **Frontend:** HTML/CSS/JS, PDF.js (Phase 2)

## Setup

```bash
# Clone and install
pip install -r requirements.txt

# Make sure Ollama is running
ollama serve

# Pull a model (e.g.)
ollama pull qwen3-vl:latest
ollama pull nomic-embed-text

# Run the app
python app.py
```

The app runs at `http://localhost:8080`.

## API Endpoints (Phase 1)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/models` | List available Ollama models |
| POST | `/api/upload` | Upload a PDF |
| POST | `/api/ask` | Ask a question about an uploaded PDF |
| GET | `/api/documents` | List uploaded documents |

## Project Structure

```
thesis-defender/
├── app.py                 # Flask app entry point
├── config.py              # Configuration
├── requirements.txt
├── services/
│   ├── ollama_service.py  # Ollama API client
│   ├── pdf_service.py     # PDF parsing + metadata extraction
│   └── rag_service.py     # Chunking, embeddings, retrieval
├── routes/
│   ├── api.py             # API routes
│   └── __init__.py
├── uploads/               # Uploaded PDFs
└── chroma_db/             # Vector store data
```

## Sample Panelist Questions (for testing)

Use these with the `/api/ask` endpoint after uploading the sample thesis:

```json
{"doc_id": "attention_is_all_you_need", "question": "What is the main contribution of this paper?", "model": "qwen3-vl:latest"}
```

Here are typical panelist-style questions to test with:

1. "What is the main contribution of this paper and how does it differ from prior work?"
2. "What evidence supports that the Transformer architecture outperforms recurrent models?"
3. "What are the limitations of the proposed approach?"
4. "How does the self-attention mechanism work and why is it better than convolution?"
5. "What datasets were used for evaluation and are they sufficient to support the claims?"
6. "How does the model handle long-range dependencies compared to LSTMs?"
7. "What is multi-head attention and why is it necessary?"
8. "Can you explain the positional encoding scheme and its impact on performance?"
9. "What are the computational costs of this approach versus existing methods?"
10. "How generalizable are these results to other NLP tasks beyond translation?"

### Example curl commands

```bash
# List available models
curl http://localhost:8080/api/models

# Upload the sample thesis
curl -X POST -F "file=@sample_thesis/attention_is_all_you_need.pdf" http://localhost:8080/api/upload

# Ask a question
curl -X POST http://localhost:8080/api/ask \
  -H "Content-Type: application/json" \
  -d '{"doc_id": "attention_is_all_you_need", "question": "What is the main contribution of this paper?", "model": "qwen3-vl:latest"}'
```

## License

MIT
