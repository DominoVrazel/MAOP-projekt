"""Načítanie ontológie e-shopu (OWL, RDF/XML) a jej využitie v RAG.

Ontológia sa číta knižnicou rdflib a údaje sa z nej vyťahujú SPARQL dotazmi.
Entity (bicykle, značky, typy, cenové kategórie) majú vo WebProtégé nečitateľné
IRI, preto sa v dotazoch odkazujeme na ich popisky (rdfs:label).

Modul poskytuje:
  * katalóg bicyklov, značiek, typov a kategórií (pre UI a pre kontext LLM),
  * entity linking – rozpoznanie pojmov z ontológie v otázke používateľa,
  * prevod nájdených entít na fakty v prirodzenom jazyku, ktoré sa vložia do promptu.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import rdflib

PREFIXES = """
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

# Bicykle sú jednotlivci triedy "Bicykel v ponuke". Výrobca, typ a kategória sú
# zapísané ako reštrikcie (napr. "má výrobcu some Trek"), cena a pohon ako dátové tvrdenia.
Q_BIKES = PREFIXES + """
SELECT ?bike ?nazov ?znacka ?typ ?kategoria ?cena ?elektricky WHERE {
  ?trieda rdfs:label "Bicykel v ponuke"@sk .
  ?bike a ?trieda ; rdfs:label ?nazov .
  ?pVyr rdfs:label "má výrobcu"@sk .
  ?pTyp rdfs:label "je typu"@sk .
  ?pKat rdfs:label "patrí do cenovej kategórie"@sk .
  ?bike a [ owl:onProperty ?pVyr ; owl:someValuesFrom ?z ] .
  ?bike a [ owl:onProperty ?pTyp ; owl:someValuesFrom ?t ] .
  ?bike a [ owl:onProperty ?pKat ; owl:someValuesFrom ?k ] .
  ?z rdfs:label ?znacka . ?t rdfs:label ?typ . ?k rdfs:label ?kategoria .
  OPTIONAL { ?pCena rdfs:label "cena"@sk . ?bike ?pCena ?cena . }
  OPTIONAL { ?pEl rdfs:label "elektrický"@sk . ?bike ?pEl ?elektricky . }
}
ORDER BY ?cena
"""

Q_BRANDS = PREFIXES + """
SELECT ?znacka ?krajina WHERE {
  ?vyrobca rdfs:label "Výrobca"@sk .
  ?z rdfs:subClassOf ?vyrobca ; rdfs:label ?znacka .
  OPTIONAL {
    ?pKr rdfs:label "krajina pôvodu"@sk .
    ?z rdfs:subClassOf [ owl:onProperty ?pKr ; owl:hasValue ?krajina ] .
  }
}
ORDER BY ?znacka
"""

# Hierarchia typov: každý podtyp triedy "Typ bicykla" aj s priamym rodičom.
Q_TYPES = PREFIXES + """
SELECT ?typ ?rodic WHERE {
  ?koren rdfs:label "Typ bicykla"@sk .
  ?t rdfs:subClassOf+ ?koren ; rdfs:label ?typ ; rdfs:subClassOf ?r .
  ?r rdfs:label ?rodic .
}
"""

Q_CATEGORIES = PREFIXES + """
SELECT ?kategoria WHERE {
  ?koren rdfs:label "Cenová kategória"@sk .
  ?k rdfs:subClassOf ?koren ; rdfs:label ?kategoria .
}
"""

Q_DISJOINT = PREFIXES + """
SELECT ?a ?b WHERE {
  ?x owl:disjointWith ?y . ?x rdfs:label ?a . ?y rdfs:label ?b .
}
"""


def normalize(text: str) -> str:
    """Malé písmená bez diakritiky – aby sa "horsky" zhodovalo s "Horský"."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


# Synonymá a hovorové výrazy, ktoré používatelia píšu namiesto názvov tried v ontológii.
TYPE_SYNONYMS = {
    "Horský bicykel": ["horsky", "horske", "horak", "mtb", "do terenu", "teren"],
    "Hardtail": ["hardtail", "pevna zadna stavba"],
    "Celoodpružený": ["celoodpruz", "celopruz", "full", "fully", "enduro", "trail"],
    "Cestný bicykel": ["cestny", "cestne", "cestak", "road", "silnic"],
    "Gravel bicykel": ["gravel", "sotolin"],
    "Mestský bicykel": ["mestsk", "mesto", "mesta", "meste", "city", "trekking", "trekov", "do prace"],
    "Detský bicykel": ["detsky", "detske", "pre dieta", "pre deti", "kids"],
}
CATEGORY_SYNONYMS = {
    "Základná trieda": ["zakladn", "lacn", "najlacnejs", "lacny", "budget"],
    "Stredná trieda": ["stredn"],
    "Prémiová trieda": ["premiov", "drah", "najdrahs", "top model", "high-end"],
}
ELECTRIC_WORDS = ["elektro", "e-bike", "ebike", "e bike", "motor", "bateri", "akumulator", "elektricky", "elektricke"]
# Slová, podľa ktorých otázka smeruje na ponuku e-shopu (vtedy sa pridá prehľad katalógu).
CATALOG_WORDS = ["ponuk", "ponuka", "mate", "predavate", "odporuc", "kupit", "kupi", "vybrat", "katalog",
                 "znack", "model", "cen", "kolko stoj", "aky bicykel", "ake bicykle", "ktory bicykel"]


@dataclass
class Bike:
    nazov: str
    znacka: str
    typ: str
    kategoria: str
    cena: int | None
    elektricky: bool


@dataclass
class Links:
    """Výsledok entity linkingu – čo z ontológie sa v otázke našlo."""
    bikes: list[str] = field(default_factory=list)
    brands: list[str] = field(default_factory=list)
    types: list[str] = field(default_factory=list)
    categories: list[str] = field(default_factory=list)
    electric: bool = False
    max_price: int | None = None
    min_price: int | None = None
    catalog_intent: bool = False

    @property
    def empty(self) -> bool:
        return not (self.bikes or self.brands or self.types or self.categories
                    or self.electric or self.max_price or self.min_price)

    def summary(self) -> str:
        parts = []
        for name, vals in [("bicykle", self.bikes), ("značky", self.brands),
                           ("typy", self.types), ("kategórie", self.categories)]:
            if vals:
                parts.append(f"{name}: {', '.join(vals)}")
        if self.electric:
            parts.append("elektrický pohon")
        if self.max_price:
            parts.append(f"cena do {self.max_price} €")
        if self.min_price:
            parts.append(f"cena od {self.min_price} €")
        return "; ".join(parts) or "žiadne"


class Ontology:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.graph = rdflib.Graph()
        self.graph.parse(self.path, format="xml")
        self._load()

    # ------------------------------------------------------------ načítanie
    def _load(self) -> None:
        g = self.graph
        self.bikes = [
            Bike(str(r.nazov), str(r.znacka), str(r.typ), str(r.kategoria),
                 int(r.cena) if r.cena is not None else None,
                 bool(r.elektricky.toPython()) if r.elektricky is not None else False)
            for r in g.query(Q_BIKES)
        ]
        self.brands = {str(r.znacka): (str(r.krajina) if r.krajina else None) for r in g.query(Q_BRANDS)}
        self.type_parent = {str(r.typ): str(r.rodic) for r in g.query(Q_TYPES)}
        self.categories = sorted(str(r.kategoria) for r in g.query(Q_CATEGORIES))
        self.disjoint = sorted({tuple(sorted((str(r.a), str(r.b)))) for r in g.query(Q_DISJOINT)})

    def type_path(self, typ: str) -> list[str]:
        """Typ a všetci jeho predkovia, napr. Hardtail → Horský bicykel → Typ bicykla."""
        path = [typ]
        while path[-1] in self.type_parent:
            path.append(self.type_parent[path[-1]])
        return path

    # ------------------------------------------------------------ entity linking
    def link(self, question: str) -> Links:
        q = normalize(question)
        links = Links()

        for bike in self.bikes:
            # model sa rozpozná podľa slov z názvu okrem značky (napr. "Tygon", "Marlin")
            words = [w for w in re.findall(r"[a-z]{4,}", normalize(bike.nazov))
                     if w not in normalize(bike.znacka).split()]
            if normalize(bike.nazov) in q or any(re.search(rf"\b{w}", q) for w in words):
                links.bikes.append(bike.nazov)

        for brand in self.brands:
            if re.search(rf"\b{re.escape(normalize(brand))}", q):
                links.brands.append(brand)

        for typ in self.type_parent:
            words = TYPE_SYNONYMS.get(typ, []) + [normalize(typ)]
            if any(w in q for w in words):
                links.types.append(typ)

        for kat in self.categories:
            if any(w in q for w in CATEGORY_SYNONYMS.get(kat, []) + [normalize(kat)]):
                links.categories.append(kat)

        links.electric = any(w in q for w in ELECTRIC_WORDS)
        links.catalog_intent = any(w in q for w in CATALOG_WORDS)

        # cenové obmedzenia: "do 1000 €", "pod 800 eur", "nad 2000", "od 1500"
        for word, num in re.findall(r"\b(do|pod|max|maximalne|nad|od|min|aspon)\s*(\d[\d\s]{1,6})", q):
            value = int(num.replace(" ", ""))
            if word in ("do", "pod", "max", "maximalne"):
                links.max_price = value
            else:
                links.min_price = value
        return links

    # ------------------------------------------------------------ fakty pre LLM
    def bike_fact(self, b: Bike) -> str:
        krajina = self.brands.get(b.znacka)
        typ = " → ".join(self.type_path(b.typ)[:-1])  # bez koreňa "Typ bicykla"
        cena = f"{b.cena} €" if b.cena is not None else "neuvedená"
        pohon = "elektrický (e-bike)" if b.elektricky else "bez elektrického pohonu"
        return (f"{b.nazov}: výrobca {b.znacka}" + (f" ({krajina})" if krajina else "")
                + f", typ {typ}, {b.kategoria}, cena {cena}, {pohon}.")

    def matching_bikes(self, links: Links) -> list[Bike]:
        """Bicykle, ktoré spĺňajú všetky rozpoznané obmedzenia z otázky."""
        result = []
        for b in self.bikes:
            path = self.type_path(b.typ)
            if links.bikes and b.nazov not in links.bikes:
                continue
            if links.brands and not links.bikes and b.znacka not in links.brands:
                continue
            if links.types and not any(t in path for t in links.types):
                continue
            if links.categories and b.kategoria not in links.categories:
                continue
            if links.electric and not b.elektricky:
                continue
            if links.max_price and (b.cena is None or b.cena > links.max_price):
                continue
            if links.min_price and (b.cena is None or b.cena < links.min_price):
                continue
            result.append(b)
        return result

    def facts(self, links: Links) -> list[str]:
        """Fakty z ontológie relevantné k otázke (v slovenčine, jedna veta na riadok)."""
        facts: list[str] = []
        if links.empty:
            if not links.catalog_intent:
                return facts  # všeobecná otázka (údržba, pravidlá...) – odpovedá sa z dokumentov
            # otázka na ponuku bez konkrétnej entity → stručný prehľad celej ponuky
            facts.append(f"E-shop ponúka {len(self.bikes)} bicyklov od značiek: "
                         + ", ".join(f"{z} ({k})" for z, k in self.brands.items()) + ".")
            facts += [self.bike_fact(b) for b in self.bikes]
            return facts

        for brand in links.brands:
            models = [b.nazov for b in self.bikes if b.znacka == brand]
            krajina = self.brands.get(brand)
            facts.append(f"Značka {brand}" + (f" pochádza z krajiny {krajina}" if krajina else "")
                         + (f" a v e-shope ponúka: {', '.join(models)}." if models
                            else " a momentálne nemá v e-shope žiadny bicykel."))

        bikes = self.matching_bikes(links)
        if bikes:
            facts += [self.bike_fact(b) for b in bikes]
        else:
            facts.append("V ponuke e-shopu nie je bicykel, ktorý by spĺňal všetky požiadavky "
                         f"z otázky ({links.summary()}).")
            if links.types:
                for typ in links.types:
                    podtypy = [t for t, r in self.type_parent.items() if r == typ]
                    if podtypy:
                        facts.append(f"{typ} sa v ontológii delí na: {', '.join(podtypy)}.")
        return facts

    # ------------------------------------------------------------ pre UI
    def catalog_rows(self) -> list[list]:
        return [[b.nazov, b.znacka, self.brands.get(b.znacka) or "", " → ".join(self.type_path(b.typ)[:-1]),
                 b.kategoria, b.cena, "áno" if b.elektricky else "nie"] for b in self.bikes]

    def stats(self) -> dict:
        return {"trojice": len(self.graph), "bicykle": len(self.bikes), "značky": len(self.brands),
                "typy": len(self.type_parent), "kategórie": len(self.categories),
                "disjunktné dvojice": len(self.disjoint)}
