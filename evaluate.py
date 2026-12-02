"""Vyhodnotenie RAG na sade testovacích otázok (data/testovacie_otazky.json).

Každá otázka sa položí dvakrát:
  * RAG + ontológia (náš systém),
  * RAG len nad PDF (bez ontológie) – na porovnanie, čo ontológia prináša.

Merané:
  * retrieval hit  – či je medzi nájdenými úryvkami očakávaný dokument,
  * kľúčové slová  – podiel očakávaných výrazov, ktoré sa objavili v odpovedi
                     (alternatívy oddelené "|", napr. "olej|maziv"),
  * čas odpovede.
Výsledky:  vysledky/vyhodnotenie.json a vysledky/vyhodnotenie.md

Spustenie:  python evaluate.py
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from rag import config
from rag.ontology import normalize
from rag.pipeline import RagPipeline

OUT = config.ROOT / "vysledky"


def keyword_score(answer: str, keywords: list[str]) -> float | None:
    if not keywords:
        return None
    a = normalize(answer)
    # "olej|maziv" = stačí jedna z alternatív
    return sum(any(normalize(alt) in a for alt in k.split("|")) for k in keywords) / len(keywords)


def run() -> None:
    questions = json.loads((config.ROOT / "data" / "testovacie_otazky.json").read_text(encoding="utf-8"))
    rag = RagPipeline()
    results = []
    for i, q in enumerate(questions, 1):
        row = {"id": i, **q}
        for mode, use_onto in [("s_ontologiou", True), ("bez_ontologie", False)]:
            start = time.time()
            for attempt in range(3):  # pri dočasnom páde modelu v Ollame otázku zopakuj
                try:
                    answer, p = rag.answer(q["otazka"], use_ontology=use_onto)
                    break
                except Exception as e:
                    print(f"      chyba ({e.__class__.__name__}), opakujem...")
                    time.sleep(10)
            else:
                raise RuntimeError(f"Otázka {i} zlyhala aj po opakovaní")
            found = sorted({d.metadata["zdroj_id"] for d in p.docs})
            expected = q.get("ocakavany_zdroj", [])
            row[mode] = {
                "odpoved": answer.strip(),
                "cas_s": round(time.time() - start, 1),
                "entity": p.links.summary(),
                "fakty_z_ontologie": len(p.facts),
                "najdene_zdroje": found,
                "retrieval_hit": (any(e in found for e in expected) if expected else None),
                "klucove_slova": keyword_score(answer, q.get("klucove_slova", [])),
            }
            print(f"[{i:>2}/{len(questions)}] {mode:<14} {row[mode]['cas_s']:>5}s  "
                  f"hit={row[mode]['retrieval_hit']}  kw={row[mode]['klucove_slova']}  {q['otazka'][:50]}")
        results.append(row)

    OUT.mkdir(exist_ok=True)
    (OUT / "vyhodnotenie.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(results)
    print(f"\nVýsledky uložené do {OUT}")


def avg(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def write_markdown(results: list[dict]) -> None:
    lines = [f"# Vyhodnotenie RAG ({config.LLM_MODEL}, {config.EMBED_MODEL})", "",
             "| Režim | Retrieval hit | Kľúčové slová | Priemerný čas |", "|---|---|---|---|"]
    for mode, name in [("s_ontologiou", "RAG + ontológia"), ("bez_ontologie", "RAG bez ontológie")]:
        hit = avg([1.0 if r[mode]["retrieval_hit"] else 0.0 for r in results if r[mode]["retrieval_hit"] is not None])
        kw = avg([r[mode]["klucove_slova"] for r in results])
        t = avg([r[mode]["cas_s"] for r in results])
        lines.append(f"| {name} | {hit:.0%} | {kw:.0%} | {t:.1f} s |" if hit is not None and kw is not None
                     else f"| {name} | – | – | {t:.1f} s |")
    for r in results:
        lines += ["", f"## {r['id']}. {r['otazka']}", f"_Typ otázky: {r.get('typ', '')}_", ""]
        for mode, name in [("s_ontologiou", "RAG + ontológia"), ("bez_ontologie", "RAG bez ontológie")]:
            m = r[mode]
            lines += [f"**{name}** – entity: {m['entity']}; zdroje: {m['najdene_zdroje']}; "
                      f"hit: {m['retrieval_hit']}; kľúčové slová: {m['klucove_slova']}; {m['cas_s']} s", "",
                      "> " + m["odpoved"].replace("\n", "\n> "), ""]
    (OUT / "vyhodnotenie.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    run()
