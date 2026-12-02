"""Nastavenia aplikácie – dajú sa prepísať premennými prostredia (napr. v docker-compose.yml)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "gemma3:4b")      # generátor (odpovede)
EMBED_MODEL = os.getenv("EMBED_MODEL", "bge-m3")     # viacjazyčné embeddingy (SK, CZ, PL, EN)

ONTOLOGY_PATH = Path(os.getenv("ONTOLOGY_PATH", ROOT / "data" / "ontology" / "eshop-bicykle-final.owl"))
PDF_DIR = Path(os.getenv("PDF_DIR", ROOT / "data" / "pdfs"))
SOURCES_FILE = PDF_DIR / "zdroje.json"
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", ROOT / "chroma_db"))
# HNSW index ChromaDB sa na Windows nevie načítať z cesty s diakritikou
# (napr. "Multimodálna analýza") – vtedy sa index uloží do %LOCALAPPDATA%.
if "CHROMA_DIR" not in os.environ and not str(CHROMA_DIR).isascii() and os.name == "nt":
    CHROMA_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "eshop-bicykle-rag" / "chroma_db"
COLLECTION = "eshop_bicykle"

# Parametre RAG – rovnaký postup ako vo freeCodeCamp článku, hodnoty upravené pre dlhšie manuály.
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 150))
TOP_K = int(os.getenv("TOP_K", 4))              # počet úryvkov z celej kolekcie
TOP_K_ENTITY = int(os.getenv("TOP_K_ENTITY", 2))  # ďalšie úryvky z dokumentov rozpoznanej značky
TEMPERATURE = float(os.getenv("TEMPERATURE", 0.1))
NUM_CTX = int(os.getenv("NUM_CTX", 4096))        # kontextové okno LLM (prompt má cca 2 000 tokenov)
MAX_TOKENS = int(os.getenv("MAX_TOKENS", 400))   # maximálna dĺžka odpovede
