import chromadb
from chromadb.config import Settings
from config import CHROMA_DB_PATH, CHUNK_SIZE, CHUNK_OVERLAP
from services.ollama_service import embed
from services.pdf_service import get_section_for_chunk

client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH,
    settings=Settings(anonymized_telemetry=False),
)


def get_or_create_collection(doc_id):
    """Get or create a ChromaDB collection for a document."""
    safe_name = doc_id.replace(" ", "_")[:60]
    return client.get_or_create_collection(name=safe_name)


def chunk_pages(pages, section_map):
    """Split pages into overlapping chunks with accurate section metadata."""
    chunks = []
    for page in pages:
        text = page["text"]
        if not text:
            continue
        page_num = page["page_number"]
        for i in range(0, len(text), CHUNK_SIZE - CHUNK_OVERLAP):
            chunk_text = text[i:i + CHUNK_SIZE]
            if len(chunk_text.strip()) < 20:
                continue
            section = get_section_for_chunk(page_num, i, section_map)
            chunks.append({
                "text": chunk_text,
                "page_number": page_num,
                "section": section,
                "char_offset": i,
            })
    return chunks


def index_document(doc_id, pages, section_map):
    """Chunk and embed a document into ChromaDB."""
    # Delete existing collection to force re-index with fresh metadata
    safe_name = doc_id.replace(" ", "_")[:60]
    try:
        client.delete_collection(name=safe_name)
    except Exception:
        pass

    collection = get_or_create_collection(doc_id)

    chunks = chunk_pages(pages, section_map)
    batch_size = 20

    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        ids = [f"{doc_id}_chunk_{i + j}" for j in range(len(batch))]
        texts = [c["text"] for c in batch]
        metadatas = [
            {
                "page_number": c["page_number"],
                "section": c["section"],
                "char_offset": c["char_offset"],
            }
            for c in batch
        ]
        embeddings = [embed(t) for t in texts]
        collection.add(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings,
        )

    return len(chunks)


def query_document(doc_id, question, n_results=5):
    """Query a document collection and return relevant chunks."""
    collection = get_or_create_collection(doc_id)
    q_embedding = embed(question)
    results = collection.query(
        query_embeddings=[q_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    citations = []
    for i in range(len(results["ids"][0])):
        citations.append({
            "chunk_id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "page_number": results["metadatas"][0][i]["page_number"],
            "section": results["metadatas"][0][i]["section"],
            "char_offset": results["metadatas"][0][i].get("char_offset", 0),
            "relevance": 1 - results["distances"][0][i],
        })

    return citations
