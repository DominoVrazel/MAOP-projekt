# Vyhodnotenie RAG (gemma3:4b, bge-m3)

| Režim | Retrieval hit | Kľúčové slová | Priemerný čas |
|---|---|---|---|
| RAG + ontológia | 89% | 71% | 10.8 s |
| RAG bez ontológie | 89% | 39% | 7.4 s |

## 1. Aký elektrobicykel do terénu máte a koľko stojí?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: typy: Horský bicykel; elektrický pohon; zdroje: [1, 4, 6, 7]; hit: None; kľúčové slová: 1.0; 51.5 s

> Máme Kellys Tygon R50, ktorý je elektrobicykel s elektrickým pohonom. [1] Tento bicykel stojí 4999 €. [O] Je to horský bicykel s prémiovou triedou. [O] Má odpruženie a je vhodný pre náročné terény. [O] Maximálna nosnosť je 136 kg. [2]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 4, 6, 7]; hit: None; kľúčové slová: 0.0; 1.7 s

> Na túto otázku nemám v podkladoch odpoveď.


## 2. Hľadám horský bicykel do 1000 eur, čo mi odporúčate?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: typy: Horský bicykel; cena do 1000 €; zdroje: [1, 6]; hit: None; kľúčové slová: 1.0; 5.6 s

> Dobrý deň,
> 
> Na základe dostupných informácií vám odporúčam zvážiť Rock Machine Manhattan 70 alebo Trek Marlin 7. Rock Machine Manhattan 70 stojí 749 € a Trek Marlin 7 949 €. [1] Obidva bicykle patria do kategórie Horský bicykel → Stredná trieda. [O]  Trek Marlin 7 má vyššiu cenu, ale je to bicykel určený pre náročnejšie terény. [2]  Dôležité je pravidelné kontrolovanie bicykla, aby ste predišli problémom. [3]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 6]; hit: None; kľúčové slová: 0.0; 9.6 s

> Na túto otázku nemám v podkladoch odpoveď.


## 3. Z akej krajiny pochádza značka Kellys?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: značky: Kellys; zdroje: [4]; hit: None; kľúčové slová: 1.0; 2.5 s

> Značka Kellys pochádza zo Slovenska [O]. Kellys Tygon R50 je dostupný v e-shope za cenu 4999 € [O]. Na tento bicykel poskytuje predávajúci záruku 24 mesiacov [1].

**RAG bez ontológie** – entity: žiadne; zdroje: [4]; hit: None; kľúčové slová: 0.0; 1.4 s

> Na túto otázku nemám v podkladoch odpoveď.


## 4. Ktoré bicykle patria do prémiovej triedy?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: kategórie: Prémiová trieda; zdroje: [1, 2, 5]; hit: None; kľúčové slová: 1.0; 2.6 s

> Marin Rift Zone 2, Kellys Tygon R50 a Specialized Tarmac SL8 patria do prémiovej triedy [1], [2]. Tieto bicykle sú označené ako "Prémiová trieda" v fakturách z ontológie. [3] a [4] uvádzajú tieto modely ako výkonnostné bicykle.

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 2, 5]; hit: None; kľúčové slová: 0.0; 1.5 s

> Na túto otázku nemám v podkladoch odpoveď.


## 5. Koľko stojí Cannondale Topstone 3 a aký je to typ bicykla?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: bicykle: Cannondale Topstone 3; značky: Cannondale; zdroje: [1, 5]; hit: None; kľúčové slová: 1.0; 4.2 s

> Cannondale Topstone 3 stojí 1299 €. [O] Tento gravel bicykel pochádza od výrobcu Cannondale (USA). [O] Je to typ bicykla Gravel. [O] Tento model je v strednej triede. [O] Predajca vám môže pomôcť vybrať správny bicykel pre váš účel. [O] Pred použitím bicykla je dôležité dodržiavať kontrolný zoznam. [O] Na údržbu a opravy bicykla ste zodpovedný vy.

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 5]; hit: None; kľúčové slová: 0.0; 2.7 s

> Na túto otázku nemám v podkladoch odpoveď.


## 6. Akou najvyššou rýchlosťou môže motor elektrobicykla pomáhať pri šliapaní a aký môže mať výkon?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: elektrický pohon; zdroje: [4]; hit: False; kľúčové slová: 1.0; 4.8 s

> Elektrobicykel Kellys EPAC môže mať maximálny výkon 250 W. [4] Maximálna rýchlosť elektrobicykla EPAC s asistenciou motora je 25 km/h. [1, 2] Pomocný pohon sa prispôsobí vynaloženému výkonu a zvolenej úrovni pomocného pohonu. [4]

**RAG bez ontológie** – entity: žiadne; zdroje: [4]; hit: False; kľúčové slová: 1.0; 3.1 s

> Elektrobicykel KELLYS EPAC môže mať maximálny výkon 250 W. [2] Maximálna rýchlosť elektrobicykla EPAC s asistenciou motora je 25 km/h. [2] Pomocný pohon sa bude zvyšovať podľa intenzívneho šliapania. [4]


## 7. Do koľkých dní môžem odstúpiť od zmluvy, keď kúpim bicykel cez internet?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: žiadne; zdroje: [4, 7, 10]; hit: True; kľúčové slová: 1.0; 4.5 s

> Môžete odstúpiť od zmluvy v lehote 14 dní odo dňa prevzatia tovaru, 30 dní odo dňa uzavretia zmluvy, ktorá sa týka digitálneho obsahu, alebo 30 dní odo dňa uzavretia zmluvy pri nevyžiadanej návšteve. [3] Na uplatnenie práva na odstúpenie od zmluvy nás informujte jednoznačným vyhlásením na adresu uvedenú v dokumente. [3]

**RAG bez ontológie** – entity: žiadne; zdroje: [4, 7, 10]; hit: True; kľúčové slová: 1.0; 31.2 s

> Môžete odstúpiť od zmluvy do 14 dní odo dňa prevzatia tovaru alebo uzavretia zmluvy, ktorá sa týka poskytnutia služby. [3] V prípade zmluvy o dodaní digitálneho obsahu, môžete odstúpiť do 30 dní odo dňa uzavretia zmluvy. [3] Pri uplatnení práva na odstúpenie od zmluvy nás informujte o svojom rozhodnutí jednoznačným vyhlásením. [3] Záručný list musí byť kompletný a vyčistený. [2]


## 8. Pri akej teplote treba skladovať batériu elektrobicykla?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: elektrický pohon; zdroje: [4]; hit: True; kľúčové slová: 1.0; 23.0 s

> Skladovacia teplota (batéria) -20 - 60 °C [3]. Odporúčaná skladovacia teplota 10 - 20 °C [3]. Dbajte na okolité podmienky [1]. Rozsah prevádzkových teplôt počas vybíjania -10 - 50 °C [2]. Pri príliš vysokých teplotách môže dôjsť k vytečeniu kvapaliny z batérie [4].

**RAG bez ontológie** – entity: žiadne; zdroje: [4]; hit: True; kľúčové slová: 0.5; 2.7 s

> Skladovacia teplota (batéria) -20 - 60 °C [2]


## 9. Čím mám mazať reťaz na bicykli?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: žiadne; zdroje: [1, 4]; hit: True; kľúčové slová: 0.0; 31.7 s

> Použite reťazové mazivo špecifické pre bicykel [1]. Odporúča sa biologicky odbúrateľný odmasťovač [1]. Na mazanie použite zubnú kefku alebo nástroj na čistenie reťazí [1]. Uistite sa, že mazivo netečie na brzdové plochy [1]. Vhodný typ vazelíny si vyžiadajte u svojho predajcu [3]. [3]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 4]; hit: True; kľúčové slová: 0.0; 3.7 s

> Použite reťazové mazivo špecifické pre bicykel [2]. Odporúča sa používať biologicky odbúrateľný mazivá [1]. Na aplikáciu použite zubnú kefku alebo nástroj na čistenie reťazí [1]. Uistite sa, že mazivo netečie na brzdové plochy [1]. Pred použitím sa poraďte s predajcom [2].


## 10. Čo treba skontrolovať pred každou jazdou?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: žiadne; zdroje: [1, 3, 5]; hit: True; kľúčové slová: 0.0; 10.0 s

> Pred každou jazdou vykonajte bezpečnostnú kontrolu na rovnom povrchu a mimo premávku. [1] Skontrolujte riadidlá – uistite sa, že sú v uhle 90 stupňov ku kolesu a dostatočne dotiahnuté. [1] Skontrolujte gripy riadidiel – musia byť bezpečne upevnené a v dobrom stave. [1]  Dôležité je, aby žiadne káble neboli ťahané alebo zachytené. [1]  Pred jazdou skontrolujte, či sú kolesá správne uzamknuté. [3]  Nezabudnite skontrolovať tlak v pneumatikách. [3]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 3, 5]; hit: True; kľúčové slová: 0.0; 34.8 s

> Pred každou jazdou vykonajte bezpečnostnú kontrolu na rovnom povrchu a mimo premávku. [1] Skontrolujte riadidlá – uistite sa, že sú v uhle 90 stupňov ku kolesu a dostatočne dotiahnuté. [1] Skontrolujte gripy riadidiel – musia byť bezpečne upevnené a v dobrom stave. [1]  Dôležité je, aby žiadne káble neboli ťahané alebo zachytené. [1]  Pred jazdou skontrolujte, či sú kolesá bezpečne uzamknuté. [3]  Nezabudnite skontrolovať tlak v pneumatikách. [3]


## 11. Ako sa mám starať o batériu na Kellys Tygon R50?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: bicykle: Kellys Tygon R50; značky: Kellys; elektrický pohon; zdroje: [1, 4]; hit: True; kľúčové slová: 1.0; 4.4 s

> Na Kellys Tygon R50 dbajte na čistotu a suchosť batérie a kontaktov. Batériu nečistite rozpúšťadlami ani prúdmi vody [3]. Pred nabíjaním batériu úplne vybíjajte a póly zakryte lepiacou páskou [1]. Používajte iba nabíjačku dodanú s elektrobicyklom [4].

**RAG bez ontológie** – entity: žiadne; zdroje: [4, 5]; hit: True; kľúčové slová: 1.0; 4.5 s

> Pri skladovaní elektrobicykla Kellys Tygon R50 dbajte na to, aby batéria zostala na 70 % nabitá a aby sa úplne nevybila. [2] Nabíjajte batériu len originálnou nabíjačkou, a to buď priamo na bicykli alebo samostatne. [2] Pred nabíjaním položte nabíjačku batérie na rovný a stabilný povrch. [2] Pri zasúvaní adaptéra do nabíjacieho portu držte nabíjaciu zástrčku tak, aby smerovala nadol k adaptéru. [2] Nepoužívajte batériu v extrémnych teplotných podmienkach. [2] Batériu odovzdajte predajcovi alebo miestnemu zbernému miestu. [3]


## 12. Aký uťahovací moment sa používa pri montáži Specialized Tarmac SL8?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: bicykle: Specialized Tarmac SL8; značky: Specialized; zdroje: [2]; hit: True; kľúčové slová: 0.0; 1.8 s

> Na túto otázku nemám v podkladoch odpoveď.

**RAG bez ontológie** – entity: žiadne; zdroje: [2]; hit: True; kľúčové slová: 1.0; 2.7 s

> Pri montáži Specialized Tarmac SL8 sa používa uťahovací moment 6,2 Nm (54,8 in-lbf) pri utiahnutí klinu sedlovky [6]. Pre iné komponenty sú uvedené rôzne uťahovacie momenty, napríklad 3,1 Nm (27,4 in-lbf) pre zadnú skrutku sedlovky [8].


## 13. Čo znamená značka Minimum Insertion na sedlovke bicykla Giant?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: značky: Giant; zdroje: [2, 3, 5]; hit: True; kľúčové slová: 0.0; 1.2 s

> Na túto otázku nemám v podkladoch odpoveď.

**RAG bez ontológie** – entity: žiadne; zdroje: [2, 3, 5]; hit: True; kľúčové slová: 1.0; 2.3 s

> Značka "Minimum Insertion" na sedlovke bicykla Giant indikuje minimálnu hĺbku zasunutia sedlovky do rámu [2]. Je to pre ochranu rámu a sedlovky pred poškodením [2]. Uistite sa, že sedlovka je zasunutá do rámu aspoň na túto hĺbku [1].


## 14. Aký tlak mám nahustiť do pneumatík na Kross Trans 4.0?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: bicykle: Kross Trans 4.0; značky: Kross; zdroje: [1, 2, 6, 8]; hit: True; kľúčové slová: 1.0; 2.9 s

> Na Kross Trans 4.0 by ste mali nahustiť pneumatiky na tlak podľa odporúčaného rozsahu uvedeného na boku pneumatiky. [4] Použite pumpu s manometrom, aby ste sa uistili, že pneumatiky sú nahustené na správnu hodnotu. [1] Neprekračujte limit tlaku uvedený na boku plášťa alebo ráfiku. [2]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 2, 8]; hit: True; kľúčové slová: 0.0; 1.1 s

> Na túto otázku nemám v podkladoch odpoveď.
