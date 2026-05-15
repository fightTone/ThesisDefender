import os
from flask import Blueprint, request, jsonify
from config import UPLOAD_FOLDER
from services.ollama_service import list_models, generate
from services.pdf_service import process_pdf
from services.rag_service import index_document, query_document

api = Blueprint("api", __name__, url_prefix="/api")

# In-memory doc registry (doc_id -> metadata)
documents = {}


@api.route("/models", methods=["GET"])
def get_models():
    """List available Ollama models."""
    try:
        models = list_models()
        return jsonify({"models": models})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@api.route("/upload", methods=["POST"])
def upload_pdf():
    """Upload and process a PDF."""
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if not file.filename.endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported"}), 400

    try:
        # Save file
        filename = file.filename
        doc_id = os.path.splitext(filename)[0]
        path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(path)

        # Extract and process
        pages, section_map = process_pdf(path)
        num_chunks = index_document(doc_id, pages, section_map)

        documents[doc_id] = {
            "filename": filename,
            "path": path,
            "pages": len(pages),
            "chunks": num_chunks,
        }

        return jsonify({
            "doc_id": doc_id,
            "filename": filename,
            "pages": len(pages),
            "chunks_indexed": num_chunks,
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@api.route("/documents", methods=["GET"])
def get_documents():
    """List uploaded documents."""
    return jsonify({"documents": documents})


@api.route("/ask", methods=["POST"])
def ask_question():
    """Ask a question about an uploaded PDF."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body"}), 400

    doc_id = data.get("doc_id")
    question = data.get("question")
    model = data.get("model", "qwen3-vl:latest")
    n_results = data.get("n_results", 5)

    if not doc_id or not question:
        return jsonify({"error": "doc_id and question are required"}), 400

    if doc_id not in documents:
        return jsonify({"error": f"Document '{doc_id}' not found"}), 404

    try:
        # Retrieve relevant chunks
        citations = query_document(doc_id, question, n_results=n_results)

        # Build context for the LLM
        context_parts = []
        for i, c in enumerate(citations, 1):
            context_parts.append(
                f"[Excerpt {i}] (Page {c['page_number']}, "
                f"Section: {c['section']}):\n{c['text']}"
            )
        context = "\n\n".join(context_parts)

        system_prompt = (
            "You are Thesis Defender, an AI assistant that helps users defend "
            "their thesis or research paper. When answering:\n"
            "1. Reference specific page numbers, chapters, and sections\n"
            "2. Quote relevant excerpts from the paper\n"
            "3. Provide your own analysis of how the findings support the answer\n"
            "4. Suggest how to defend this point to a panel\n"
            "5. Format references as [Page X, Section Y] so they can be linked\n"
            "Always base your answer on the provided excerpts."
        )

        prompt = (
            f"Based on the following excerpts from the paper, answer this "
            f"question:\n\nQuestion: {question}\n\n{context}\n\n"
            f"Provide a thorough answer with citations to specific pages and "
            f"sections. Then give your analysis on how to defend this point."
        )

        answer = generate(model, prompt, system=system_prompt)

        return jsonify({
            "answer": answer,
            "citations": citations,
            "model": model,
            "question": question,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
