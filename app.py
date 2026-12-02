"""Webová aplikácia (Gradio) – RAG asistent e-shopu s bicyklami.

Spustenie lokálne:  python app.py      → http://localhost:7860
"""
from __future__ import annotations

import os
from collections import Counter

import gradio as gr

from rag import config
from rag.ingest import build_index, index_size, load_sources
from rag.pipeline import RagPipeline

if index_size() == 0:
    print("Vektorová databáza je prázdna – indexujem PDF dokumenty...")
    build_index()

rag = RagPipeline()
onto = rag.ontology

EXAMPLES = [
    "Aký elektrobicykel do terénu máte a koľko stojí?",
    "Hľadám horský bicykel do 1000 eur, čo odporúčate?",
    "Z akej krajiny je značka Kellys a čo od nej predávate?",
    "Ako často treba kontrolovať tlak v pneumatikách?",
    "Akou maximálnou rýchlosťou môže pomáhať motor elektrobicykla?",
    "Do koľkých dní môžem vrátiť bicykel kúpený cez internet?",
]


def fmt_links(p) -> str:
    return f"**Rozpoznané pojmy z ontológie:** {p.links.summary()}"


def fmt_facts(p) -> str:
    if not p.facts and not p.docs:
        return "_Bežná konverzácia – ontológia ani dokumenty sa nepoužili._"
    return "\n".join(f"- {f}" for f in p.facts) or "_K otázke sa v ontológii nenašli fakty – odpovedá sa z dokumentov._"


def fmt_sources(p) -> str:
    if not p.docs:
        return "_Žiadne úryvky._"
    lines = []
    for i, d in enumerate(p.docs, 1):
        m = d.metadata
        title = f"[{m['nazov']}]({m['url']})" if m.get("url") else m["nazov"]
        preview = d.page_content[:220].replace("\n", " ")
        lines.append(f"**[{i}]** {title}, s. {m['strana']}" + (f" · značka *{m['znacka']}*" if m["znacka"] else "")
                     + f"\n> {preview}…")
    return "\n\n".join(lines)


def respond(message: str, history: list):
    message = (message or "").strip()
    if not message:
        yield history, gr.update(), gr.update(), gr.update(), ""
        return
    history = history + [{"role": "user", "content": message}, {"role": "assistant", "content": ""}]
    try:
        p = rag.prepare(message)
    except Exception as e:  # napr. nebeží Ollama
        history[-1]["content"] = f"⚠️ Chyba pri vyhľadávaní: {e}"
        yield history, "", "", "", ""
        return
    yield history, fmt_links(p), fmt_facts(p), fmt_sources(p), ""
    try:
        for token in rag.stream(p):
            history[-1]["content"] += token
            yield history, gr.update(), gr.update(), gr.update(), ""
    except Exception as e:
        history[-1]["content"] += f"\n\n⚠️ Chyba LLM ({config.LLM_MODEL} @ {config.OLLAMA_BASE_URL}): {e}"
        yield history, gr.update(), gr.update(), gr.update(), ""


def sources_markdown() -> str:
    counts = Counter(m["subor"] for m in rag.store._collection.get(include=["metadatas"])["metadatas"])
    rows = ["| # | Dokument | Vydavateľ | Jazyk | Značka (ontológia) | Strany | Úseky |",
            "|---|---|---|---|---|---|---|"]
    for s in load_sources():
        strany = "–".join(map(str, s["strany"])) if s.get("strany") else "všetky"
        rows.append(f"| {s['id']} | [{s['nazov']}]({s['url']}) | {s.get('vydavatel', '')} | "
                    f"{s.get('jazyk', '').split(' ')[0]} | {s.get('znacka') or '–'} | {strany} | "
                    f"{counts.get(s['subor'], 0)} |")
    return "\n".join(rows)


with gr.Blocks(title="RAG – E-shop s bicyklami", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🚲 RAG asistent e-shopu s bicyklami\n"
                f"Odpovede kombinujú **ontológiu e-shopu** (OWL) a **{len(load_sources())} PDF dokumentov**. "
                f"Model: `{config.LLM_MODEL}`, embeddingy: `{config.EMBED_MODEL}` – všetko beží lokálne cez Ollama.")

    with gr.Tab("💬 Chat"):
        with gr.Row():
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(type="messages", height=520, label="Asistent")
                msg = gr.Textbox(placeholder="Napíš otázku o bicykloch, údržbe, e-bikoch alebo nákupe…",
                                 show_label=False, autofocus=True)
                with gr.Row():
                    send = gr.Button("Odoslať", variant="primary")
                    clear = gr.Button("Vymazať chat")
                gr.Examples(EXAMPLES, inputs=msg, label="Ukážkové otázky")
            with gr.Column(scale=2):
                links_md = gr.Markdown("**Rozpoznané pojmy z ontológie:** –")
                with gr.Accordion("🧩 Fakty z ontológie (vložené do promptu)", open=True):
                    facts_md = gr.Markdown("–")
                with gr.Accordion("📄 Úryvky z dokumentov", open=True):
                    sources_md = gr.Markdown("–")
        outputs = [chatbot, links_md, facts_md, sources_md, msg]
        msg.submit(respond, [msg, chatbot], outputs)
        send.click(respond, [msg, chatbot], outputs)
        clear.click(lambda: ([], "**Rozpoznané pojmy z ontológie:** –", "–", "–"),
                    None, [chatbot, links_md, facts_md, sources_md])

    with gr.Tab("🧩 Ontológia"):
        stats = onto.stats()
        gr.Markdown(f"Súbor `{config.ONTOLOGY_PATH.name}` · " + " · ".join(f"{k}: **{v}**" for k, v in stats.items())
                    + "\n\nÚdaje sú načítané z ontológie SPARQL dotazmi (rdflib).")
        gr.Dataframe(onto.catalog_rows(), headers=["Bicykel", "Značka", "Krajina", "Typ", "Kategória",
                                                   "Cena (€)", "Elektrický"], label="Bicykle v ponuke", max_height=600)
        with gr.Row():
            gr.Dataframe([[z, k or ""] for z, k in onto.brands.items()], headers=["Značka", "Krajina pôvodu"],
                         label="Výrobcovia", max_height=1000)
            gr.Dataframe([[t, r] for t, r in onto.type_parent.items()], headers=["Typ", "Nadtrieda"],
                         label="Hierarchia typov", max_height=1000)
            gr.Dataframe([list(p) for p in onto.disjoint], headers=["Trieda", "Disjunktná s"],
                         label="Disjunktné triedy", max_height=1000)

    with gr.Tab("📚 Dokumenty"):
        gr.Markdown(f"Index: **{index_size()} úsekov** (chunk {config.CHUNK_SIZE} znakov, presah "
                    f"{config.CHUNK_OVERLAP}), vektorová databáza ChromaDB.")
        gr.Markdown(sources_markdown())

if __name__ == "__main__":
    demo.launch(server_name=os.getenv("GRADIO_SERVER_NAME", "127.0.0.1"), server_port=7860)
