# RAG asistent e-shopu s bicyklami

Lokálny RAG (Retrieval-Augmented Generation) systém, ktorý odpovedá na otázky zákazníkov
e-shopu s bicyklami. Odpovede skladá z dvoch zdrojov znalostí:

1. **Ontológia e-shopu** (`data/ontology/eshop-bicykle-final.owl`, OWL vytvorené vo WebProtégé):
   bicykle v ponuke, výrobcovia, typy bicyklov, cenové kategórie, ceny a elektrický pohon.
2. **10 PDF dokumentov** z domény (`data/pdfs/`): návody výrobcov všetkých 8 značiek z ontológie,
   nariadenie EÚ 168/2013 (elektrobicykle) a zákon 108/2024 Z. z. o ochrane spotrebiteľa.

Všetko beží lokálne: LLM aj embeddingy cez [Ollama](https://ollama.com), vektorová databáza ChromaDB,
rozhranie v Gradio.

## Architektúra

```
otázka ─► entity linking (ontológia) ─► fakty z ontológie (SPARQL) ─┐
       └► sémantické vyhľadávanie v ChromaDB (bge-m3) ──────────────┴─► prompt ─► LLM (gemma3:4b) ─► odpoveď + zdroje
```

| Súbor | Úloha |
|---|---|
| `rag/ontology.py` | načítanie OWL (rdflib), SPARQL dotazy, rozpoznanie entít v otázke, fakty pre prompt |
| `rag/ingest.py` | PDF → úseky (1000 znakov, presah 150) → embeddingy → ChromaDB |
| `rag/pipeline.py` | spojenie ontológie a vyhľadávania, prompt, generovanie (LangChain + Ollama) |
| `app.py` | webová aplikácia (Gradio): chat, prehľad ontológie, zoznam dokumentov |
| `evaluate.py` | vyhodnotenie na testovacích otázkach – RAG s ontológiou vs. bez nej |
| `scripts/stiahni_pdf.py` | stiahnutie PDF podľa `data/pdfs/zdroje.json` |

## Spustenie cez Docker (odporúčané)

Potrebný je Docker Desktop. Pre GPU akceleráciu NVIDIA karta (inak v `docker-compose.yml`
zmaž blok `deploy` a model pobeží na CPU).

```bash
docker compose up -d --build
```

Prvé spustenie stiahne modely `gemma3:4b` a `bge-m3` (cca 4,6 GB) a zaindexuje PDF (niekoľko minút).
Aplikácia potom beží na <http://localhost:7860>.

### Variant: Ollama nainštalovaná priamo v systéme

Na notebookoch, kde je GPU v Dockeri (cez WSL) nestabilné, je spoľahlivejšie spustiť Ollamu
priamo vo Windows ([ollama.com](https://ollama.com/download)) a v Dockeri len aplikáciu:

```bash
ollama pull gemma3:4b
ollama pull bge-m3
docker compose -f docker-compose.host-ollama.yml up -d --build
```

Ak sa kontajner k Ollame nevie pripojiť, nastav vo Windows premennú prostredia `OLLAMA_HOST=0.0.0.0`
a reštartuj Ollamu.

## Spustenie bez Dockeru (vývoj)

Ollama musí bežať na `http://localhost:11434` (napr. `docker compose up -d ollama`, alebo natívna inštalácia)
s modelmi `gemma3:4b` a `bge-m3`.

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m rag.ingest             # vytvorí vektorový index (pri prvom spustení app.py sa spraví aj sám)
python app.py                    # http://localhost:7860
python evaluate.py               # výsledky do vysledky/
```

Nastavenia (model, adresa Ollama, veľkosť úsekov, počet úryvkov…) sa menia premennými prostredia,
pozri `rag/config.py`.

## Dokumentácia a výsledky

- `docs/dokumentacia.docx` – dokumentácia projektu (teória RAG, ontológia, architektúra, vyhodnotenie)
- `vysledky/vyhodnotenie.md` – odpovede na testovacie otázky, RAG s ontológiou vs. bez nej
  (`vysledky/v1/` = prvý beh pred opravami)

## Poznámky

- Na Windows sa vektorový index pri ceste s diakritikou ukladá do `%LOCALAPPDATA%\eshop-bicykle-rag`
  (knižnica HNSW v ChromaDB nevie otvoriť index z takej cesty).
- Z viacjazyčných návodov (Kellys, Rock Machine) sa indexuje iba slovenská časť (`strany` v `zdroje.json`).
- Návod Marin má veľkú časť textu vo fontoch bez tabuľky `ToUnicode` – bežná extrakcia vráti čísla glyfov
  („ZKHQ“ namiesto „when“). Pri indexovaní sa preto dekóduje (`oprava_kodovania` v `zdroje.json`,
  funkcia `load_pages_fixed` v `rag/ingest.py`).
- Na pozdravy a bežnú konverzáciu asistent odpovedá bez vyhľadávania v dokumentoch.
