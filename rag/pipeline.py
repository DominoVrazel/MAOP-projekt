"""RAG pipeline: ontológia + vyhľadávanie v PDF + generovanie odpovede lokálnym LLM.

Tok jednej otázky:
  1. entity linking  – v otázke sa nájdu pojmy z ontológie (bicykle, značky, typy, ceny),
  2. fakty z ontológie – SPARQL dáta o nájdených entitách sa prevedú na vety,
  3. retrieval        – sémantické vyhľadávanie v ChromaDB; dopyt sa rozšíri o názvy
                        nájdených entít a pri rozpoznanej značke sa prehľadajú aj jej dokumenty,
  4. augmentácia      – fakty aj úryvky sa vložia do promptu,
  5. generovanie      – lokálny LLM cez Ollama zostaví odpoveď s odkazmi na zdroje.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from . import config
from .ingest import open_store
from .ontology import Links, Ontology, normalize

SYSTEM_PROMPT = """Si asistent e-shopu s bicyklami. Odpovedaj vždy po slovensky, vecne a stručne (najviac 6 viet).
Používaj IBA informácie z kontextu: z faktov z ontológie a z úryvkov z dokumentov.
- Ceny, typy, kategórie, výrobcov a ponuku e-shopu ber výlučne z faktov z ontológie. Ak fakty obsahujú
  bicykle, ktoré zodpovedajú otázke, odporuč ich a uveď ich cenu.
- Technické a právne otázky (údržba, nastavenie, montáž, pneumatiky, batéria, záruka, pravidlá) zodpovedz
  z úryvkov z dokumentov. Všeobecné pokyny z návodu jednej značky platia pre bicykle všetkých značiek,
  preto ich použi aj vtedy, keď sa otázka týka iného modelu.
- Úryvky môžu byť aj v češtine alebo angličtine – odpoveď napíš po slovensky.
- Čísla (čas, vzdialenosť, hmotnosť, tlak, rýchlosť…) uvádzaj iba vtedy, ak sú doslova v kontexte. Ak dokument
  uvádza len slovný popis, odpovedz slovne a povedz, že presné čísla v podkladoch nie sú.
- Ak k otázke v kontexte naozaj nič nie je, povedz, že to v podkladoch nemáš. Nič si nevymýšľaj.
- Za tvrdenie z ontológie napíš značku [O], za tvrdenie z dokumentu jeho číslo, napr. [2]."""

USER_PROMPT = """FAKTY Z ONTOLÓGIE E-SHOPU:
{facts}

ÚRYVKY Z DOKUMENTOV:
{context}

OTÁZKA: {question}"""

# Pozdravy a bežná konverzácia – bez faktov a úryvkov, len prirodzená krátka odpoveď.
SMALL_TALK_PROMPT = """Si priateľský asistent e-shopu s bicyklami. Používateľ nepoložil otázku o bicykloch,
len konverzuje. Odpovedz po slovensky, prirodzene a krátko (najviac 2 vety) a reaguj presne na to, čo napísal:
- pozdrav → pozdrav ho rovnakým tónom (na "Dobrý deň" vykaj, na "ahoj" tykaj),
- otázka, ako sa máš → povedz, že dobre,
- poďakovanie alebo rozlúčka → poďakuj, rozlúč sa a už nič neponúkaj.
Pri pozdrave ponúkni pomoc: výber bicykla z ponuky e-shopu, údržba, elektrobicykle, nákup alebo reklamácia."""


# Hovorové výrazy → odborné pojmy, ktoré používajú dokumenty (zákon, návody). Pridajú sa k dopytu
# pri vyhľadávaní, napr. zákazník napíše "vrátiť", zákon hovorí o "odstúpení od zmluvy".
QUERY_HINTS = {
    ("vratit", "vratenie", "vrátiť", "vrátenie"): "odstúpenie od zmluvy uzavretej na diaľku, lehota na odstúpenie",
    ("reklam",): "reklamácia, zodpovednosť za vady, záruka",
    ("zaruk", "záruk"): "záručná doba, záruka na rám a komponenty",
    ("výdrž", "vydrž", "vydrz", "dojazd", "režim", "rezim"):
        "dojazd s asistenciou, asistenčný režim ECO NORMAL HIGH, úroveň asistencie, spotreba energie batérie",
}

# Slová bežnej konverzácie. Ak správa obsahuje iba ne (pozdrav, poďakovanie), v dokumentoch sa nehľadá –
# podobnosť by aj tak vrátila náhodné úryvky.
SMALL_TALK_WORDS = {
    "ahoj", "ahojte", "cau", "caute", "cauko", "zdravim", "zdravime", "dobry", "dobre", "den", "vecer", "rano",
    "hello", "hi", "hey", "ako", "sa", "mas", "mate", "mam", "mame", "moj", "moja", "ty", "vy", "co", "je",
    "nove", "dakujem", "dakujeme", "dakujes", "vdaka", "diky", "dik", "ok", "okej", "super", "pekne", "fajn",
    "dovidenia", "maj", "majte", "kto", "si", "thanks", "thank", "you", "bye",
}


def is_small_talk(question: str) -> bool:
    words = re.findall(r"\w+", normalize(question))
    return 0 < len(words) <= 8 and all(w in SMALL_TALK_WORDS for w in words)


@dataclass
class Prepared:
    question: str
    links: Links
    facts: list[str]
    docs: list[Document] = field(default_factory=list)
    small_talk: bool = False

    def facts_text(self) -> str:
        return "\n".join(f"- {f}" for f in self.facts) or "(k otázke sa v ontológii nenašli žiadne fakty)"

    def context_text(self) -> str:
        if not self.docs:
            return "(žiadne úryvky)"
        return "\n\n".join(f"[{i}] {d.metadata['nazov']}, s. {d.metadata['strana']}:\n{d.page_content}"
                           for i, d in enumerate(self.docs, 1))


class RagPipeline:
    def __init__(self) -> None:
        self.ontology = Ontology(config.ONTOLOGY_PATH)
        self.store = open_store()
        self.llm = ChatOllama(model=config.LLM_MODEL, base_url=config.OLLAMA_BASE_URL,
                              temperature=config.TEMPERATURE, num_ctx=config.NUM_CTX,
                              num_predict=config.MAX_TOKENS)
        prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", USER_PROMPT)])
        self.chain = prompt | self.llm | StrOutputParser()
        chat = ChatPromptTemplate.from_messages([("system", SMALL_TALK_PROMPT), ("human", "{question}")])
        self.chat_chain = chat | self.llm | StrOutputParser()

    # ------------------------------------------------------------ retrieval
    def retrieve(self, question: str, links: Links) -> list[Document]:
        # dopyt rozšírený o plné názvy modelov a typov z ontológie (pomáha pri skratkách typu "Tygon");
        # názov značky sa nepridáva – v návode značky by inak vyhrali strany, kde sa značka len opakuje
        expansion = links.bikes + links.types
        low = question.lower()
        expansion += [hint for words, hint in QUERY_HINTS.items() if any(w in low for w in words)]
        query = question + (" | " + ", ".join(expansion) if expansion else "")
        docs = self.store.similarity_search(query, k=config.TOP_K)

        # dokumenty značiek, ktorých sa otázka týka (prepojenie ontológia ↔ metadáta PDF):
        # značky spomenuté priamo, značky spomenutých modelov a značky bicyklov, na ktoré ontológia
        # otázku zúžila (napr. "elektrobicykel do terénu" → Kellys Tygon R50 → návod Kellys)
        brands = set(links.brands) | {b.znacka for b in self.ontology.bikes if b.nazov in links.bikes}
        if not links.empty:
            matched = self.ontology.matching_bikes(links)
            if 0 < len(matched) <= 3:
                brands |= {b.znacka for b in matched}
        if brands:
            # filter už obmedzuje výsledky na dokumenty značky, preto sa názvy značiek a modelov
            # z dopytu vynechajú (inak vyhrajú registračné/záručné strany plné názvu značky)
            topic = question
            for name in sorted(set(links.bikes) | brands, key=len, reverse=True):
                topic = re.sub(re.escape(name), " ", topic, flags=re.IGNORECASE)
            docs += self.store.similarity_search(topic, k=config.TOP_K_ENTITY,
                                                 filter={"znacka": {"$in": sorted(brands)}})

        unique, seen = [], set()
        for d in docs:
            key = (d.metadata.get("subor"), d.metadata.get("strana"), d.page_content[:80])
            if key not in seen:
                seen.add(key)
                unique.append(d)
        return unique

    def prepare(self, question: str, use_ontology: bool = True) -> Prepared:
        """use_ontology=False = klasický RAG len nad PDF (na porovnanie vo vyhodnotení)."""
        if is_small_talk(question):
            return Prepared(question, Links(), [], small_talk=True)
        if use_ontology:
            links = self.ontology.link(question)
            prepared = Prepared(question, links, self.ontology.facts(links))
        else:
            links = Links()
            prepared = Prepared(question, links, [])
        prepared.docs = self.retrieve(question, links)
        return prepared

    # ------------------------------------------------------------ generovanie
    def _inputs(self, p: Prepared) -> dict:
        return {"facts": p.facts_text(), "context": p.context_text(), "question": p.question}

    def _chain(self, p: Prepared):
        return self.chat_chain if p.small_talk else self.chain

    def answer(self, question: str, use_ontology: bool = True) -> tuple[str, Prepared]:
        p = self.prepare(question, use_ontology)
        return self._chain(p).invoke(self._inputs(p)), p

    def stream(self, p: Prepared):
        yield from self._chain(p).stream(self._inputs(p))
