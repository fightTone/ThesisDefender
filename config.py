import os

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
CHROMA_DB_PATH = os.path.join(os.path.dirname(__file__), "chroma_db")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
CHUNK_SIZE = 500  # characters per chunk
CHUNK_OVERLAP = 50
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max upload

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CHROMA_DB_PATH, exist_ok=True)
