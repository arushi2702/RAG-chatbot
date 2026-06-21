from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
VECTORSTORE_DIR = DATA_DIR / "vectorstores"

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_LLM_MODEL = "llama3.2"


@dataclass(slots=True)
class IngestionConfig:
    chunk_size: int = 800
    chunk_overlap: int = 120
    embedding_model: str = DEFAULT_EMBEDDING_MODEL


@dataclass(slots=True)
class RetrievalConfig:
    top_k: int = 5
    llm_model: str = DEFAULT_LLM_MODEL
