"""Indexovanie PDF dokumentov do vektorovej databázy ChromaDB.

Kroky (podľa schémy RAG): načítanie PDF → rozdelenie na úseky (chunking)
→ embeddingy (Ollama, bge-m3) → uloženie do ChromaDB.
Každý úsek dostane metadáta zo súboru data/pdfs/zdroje.json – hlavne značku,
ktorá zodpovedá triede v ontológii. Vďaka tomu vie retriever pri otázke
o konkrétnej značke prehľadať aj jej vlastné dokumenty.

Spustenie:  python -m rag.ingest          (znovu vytvorí index)
"""
from __future__ import annotations

import json
import re
import shutil
import time

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from . import config

DONE_MARKER = "index_hotovy.txt"  # zapíše sa až po úspešnom zaindexovaní všetkých PDF


def load_sources() -> list[dict]:
    return json.loads(config.SOURCES_FILE.read_text(encoding="utf-8"))


def embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(model=config.EMBED_MODEL, base_url=config.OLLAMA_BASE_URL)


def open_store() -> Chroma:
    return Chroma(collection_name=config.COLLECTION, embedding_function=embeddings(),
                  persist_directory=str(config.CHROMA_DIR))


# Symboly z fontov Wingdings (privátna oblasť Unicode) a odrážky z kódovania cp1252, ktoré PDF používajú
# namiesto bežných znakov – napr. kontrolky batérie v návode Kellys ("● LED zapnuté, ○ LED vypnuté").
SYMBOLS = {"": "●", "": "○", "": "◐", "": "", "": "▲", "": "▼",
           "": "①", "": "②", "": "③", "": "④", "": "⑤", "\x84": "•"}


def clean(text: str) -> str:
    text = re.sub(r"\xad\s*\n\s*", "", text).replace("\xad", "")  # mäkký rozdeľovač (nariadenie EÚ)
    text = "".join(SYMBOLS.get(c, "" if "" <= c <= "" else c) for c in text)
    text = re.sub(r"-\n(\w)", r"\1", text)      # rozdelené slová na konci riadku
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


# Niektoré PDF (návod Marin) majú časť textu vo fontoch bez tabuľky /ToUnicode – extrakcia potom
# vráti čísla glyfov namiesto písmen ("ZKHQ" namiesto "when"). Pri fontoch Arial je číslo glyfu
# o 29 menšie ako kód znaku, ligatúry a typografické znaky majú vlastné glyfy.
GLYPH_SHIFT = 29
GLYPH_SPECIAL = {"¿": "fi", "À": "fl", "³": "“", "´": "”", "¶": "’", "·": "‘", "µ": "‘",
                 "²": "—", "±": "–", "\x95": "•", "\x87": "•", "\u0306": "•"}


def decode_glyphs(text: str) -> str:
    return "".join(GLYPH_SPECIAL.get(c) or (chr(ord(c) + GLYPH_SHIFT) if ord(c) < 0x80 and c not in "\r\n" else c)
                   for c in text)


def load_pages_fixed(path) -> list[Document]:
    """Ako PyPDFLoader, ale text z fontov Identity-H bez /ToUnicode sa dekóduje z čísel glyfov."""
    pages = []
    for i, page in enumerate(PdfReader(str(path)).pages):
        parts: list[str] = []

        def visit(text, cm, tm, font, size):
            broken = font is not None and "/ToUnicode" not in font and font.get("/Encoding") == "/Identity-H"
            parts.append(decode_glyphs(text) if broken else text)

        page.extract_text(visitor_text=visit)
        pages.append(Document(page_content="".join(parts), metadata={"page": i}))
    return pages


def build_index(verbose: bool = True) -> int:
    if config.CHROMA_DIR.exists():
        # maže sa len obsah – v Dockeri je priečinok bod pripojenia volume a sám sa zmazať nedá
        for child in config.CHROMA_DIR.iterdir():
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    splitter = RecursiveCharacterTextSplitter(chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP)
    store = open_store()
    total = 0
    for src in load_sources():
        path = config.PDF_DIR / src["subor"]
        if not path.exists():
            print(f"  ! chýba súbor {path.name}, preskakujem")
            continue
        start = time.time()
        pages = load_pages_fixed(path) if src.get("oprava_kodovania") else PyPDFLoader(str(path)).load()
        if src.get("strany"):  # viacjazyčné návody – indexuje sa len slovenská časť
            od, do = src["strany"]
            pages = [p for p in pages if od <= p.metadata.get("page", 0) + 1 <= do]
        for p in pages:
            p.page_content = clean(p.page_content)
            p.metadata = {  # Chroma neprijíma None, preto prázdne reťazce
                "zdroj_id": src["id"], "nazov": src["nazov"], "subor": src["subor"],
                "vydavatel": src.get("vydavatel", ""), "jazyk": src.get("jazyk", ""),
                "url": src.get("url", ""), "znacka": src.get("znacka") or "",
                "tema": src.get("tema", ""), "strana": int(p.metadata.get("page", 0)) + 1,
            }
        chunks = [c for c in splitter.split_documents(pages) if len(c.page_content) > 80]
        for i in range(0, len(chunks), 64):           # po dávkach, aby sa Ollama nezahltila
            store.add_documents(chunks[i:i + 64])
        total += len(chunks)
        if verbose:
            print(f"  [{src['id']:>2}] {src['nazov'][:60]:<60} {len(pages):>4} strán → "
                  f"{len(chunks):>4} úsekov ({time.time() - start:.0f} s)")
    (config.CHROMA_DIR / DONE_MARKER).write_text(str(total), encoding="utf-8")
    if verbose:
        print(f"Hotovo: {total} úsekov v kolekcii '{config.COLLECTION}' ({config.CHROMA_DIR})")
    return total


def index_size() -> int:
    """Počet úsekov v indexe; 0, ak index ešte nebol (úspešne) dokončený.

    Databáza sa pri kontrole neotvára – inak by ju build_index mazal, kým je otvorená.
    """
    marker = config.CHROMA_DIR / DONE_MARKER
    return int(marker.read_text(encoding="utf-8")) if marker.exists() else 0


if __name__ == "__main__":
    print(f"Indexujem PDF z {config.PDF_DIR} (embeddingy: {config.EMBED_MODEL} @ {config.OLLAMA_BASE_URL})")
    build_index()
