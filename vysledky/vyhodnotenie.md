# Vyhodnotenie RAG (gemma3:4b, bge-m3)

| Režim | Retrieval hit | Kľúčové slová | Priemerný čas |
|---|---|---|---|
| RAG + ontológia | 100% | 90% | 8.1 s |
| RAG bez ontológie | 100% | 60% | 6.0 s |

## 1. Aký elektrobicykel do terénu máte a koľko stojí?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: typy: Horský bicykel; elektrický pohon; zdroje: [1, 4, 7]; hit: None; kľúčové slová: 1.0; 10.0 s

> Dobrý deň,
> 
> Mám pre vás odporúčanie – Kellys Tygon R50, ktorý je prémiový celoodpružený horský elektrobicykel s elektrickým pohonom. Jeho cena je 4999 €. Tento bicykel je vhodný pre náročné terény a má maximálnu nosnosť 136 kg. [1]
> Pre jazdu v náročnom teréne, ako uvádza [1], by mal mať bicykel pláše pneumatiky s priemerom 26“ až 29“.
> Elektrobicykel KELLYS je EPAC (Electrically Power Assisted Cycle) s maximálnym výkonom 250 W a maximálnou rýchlosťou 25 km/h, ako uvádza [3]. [3]
> Pri používaní elektrobicykla dodržiavajte pokyny z návodu [3] a neprenásobte ho, ako uvádza [4].
> Dôležité je, aby ste bicykel nepreťažili, maximálna nosnosť je 136 kg [1]. [5]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 4, 7]; hit: None; kľúčové slová: 0.0; 5.7 s

> Dobrý deň,
> 
> z dostupných informácií vám odporúčam horské elektrobicykle od značky Trek s nosnosťou až 136 kg. Tieto bicykle sú vhodné pre náročné terény s strmými svahmi a skokmi, ak dodržujete podmienku 4. Cena týchto bicyklov sa môže líšiť, presné čísla v podkladoch nie sú. Rock Machine ponúka elektrobicykle pre rôzne kategórie, vrátane elektrobicyklov s nosnosťou 145 kg. [1, 2, 3, 4]


## 2. Hľadám horský bicykel do 1000 eur, čo mi odporúčate?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: typy: Horský bicykel; cena do 1000 €; zdroje: [1, 7]; hit: None; kľúčové slová: 0.5; 2.1 s

> Dobrý deň,
> 
> z dostupných bicyklov v ponuke e-shopu odporúčam Rock Machine Manhattan 70, ktorý stojí 749 €. Tento bicykel je vhodný pre jazdu v teréne a má hmotnosť do 136 kg. [1]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 6, 7]; hit: None; kľúčové slová: 0.0; 2.8 s

> Dobrý deň,
> 
> z dostupných informácií vám odporúčam zvážiť horské bicykle od značky Trek. Podľa [1] sú vhodné pre Podmienku 3, čo zahŕňa jazdu v náročnom teréne s malými prekážkami. Ceny týchto bicyklov sa pohybujú od 800 do 1360 eur, v závislosti od modelu a vybavenia.


## 3. Z akej krajiny pochádza značka Kellys?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: značky: Kellys; zdroje: [4]; hit: None; kľúčové slová: 1.0; 1.2 s

> Značka Kellys pochádza zo Slovenska. [O]

**RAG bez ontológie** – entity: žiadne; zdroje: [4]; hit: None; kľúčové slová: 0.0; 1.5 s

> V podkladoch nemám informácie o tom, z akej krajiny pochádza značka Kellys.


## 4. Ktoré bicykle patria do prémiovej triedy?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: kategórie: Prémiová trieda; zdroje: [1, 2, 5]; hit: None; kľúčové slová: 1.0; 2.8 s

> [O] Marin Rift Zone 2, Kellys Tygon R50 a Specialized Tarmac SL8 patria do prémiovej triedy. Marin Rift Zone 2 stojí 2499 €, Kellys Tygon R50 4999 € a Specialized Tarmac SL8 6499 €.

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 2, 5]; hit: None; kľúčové slová: 0.0; 1.5 s

> V podkladoch nemám informácie o prémiovej triede bicyklov. [O]


## 5. Koľko stojí Cannondale Topstone 3 a aký je to typ bicykla?
_Typ otázky: ontológia_

**RAG + ontológia** – entity: bicykle: Cannondale Topstone 3; značky: Cannondale; zdroje: [1, 5]; hit: None; kľúčové slová: 1.0; 3.3 s

> Cannondale Topstone 3 stojí 1299 €. [O] Je to Gravel bicykel. [O]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 5, 6]; hit: None; kľúčové slová: 0.0; 6.0 s

> V podkladoch nemám informácie o cene Cannondale Topstone 3. Cannondale Topstone je typ bicykla určený pre podmienku 3, ktorý je vhodný pre cross-country jazdu a pre náročné traily. [3, 4] Skoky by nemali byť väčšie ako 61 cm (24"). [4]


## 6. Akou najvyššou rýchlosťou môže motor elektrobicykla pomáhať pri šliapaní a aký môže mať výkon?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: elektrický pohon; zdroje: [4]; hit: True; kľúčové slová: 1.0; 5.1 s

> Dobrý deň,
> 
> Elektrobicykel Kellys EPAC môže mať maximálny výkon 250 W. Jeho maximálna rýchlosť s asistovaním motora je 25 km/h [1, 2]. Výkon motora sa prispôsobí vašej intenzite šliapania a zvolenému režimu – HIGH/VYSOKÁ, STANDARD/ŠTANDARDNÁ, ECO/EKONOMICKÁ alebo AUTO/AUTOMATICKÁ [4].

**RAG bez ontológie** – entity: žiadne; zdroje: [4]; hit: True; kľúčové slová: 1.0; 2.4 s

> Elektrobicykel KELLYS EPAC môže mať maximálny výkon 250 W. [3] Maximálna rýchlosť elektrobicykla EPAC s asistenciou motora je 25 km/h. [1, 2] Pomocný pohon sa bude úmerne zvyšovať podľa toho ako intenzívne budete šliapať do pedálov. [4]


## 7. Do koľkých dní môžem odstúpiť od zmluvy, keď kúpim bicykel cez internet?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: žiadne; zdroje: [4, 7, 10]; hit: True; kľúčové slová: 1.0; 3.7 s

> Dobrý deň,
> 
> môžete odstúpiť od zmluvy do 14 dní odo dňa prevzatia tovaru, alebo do 30 dní odo dňa uzavretia zmluvy, ak nebolo tovar prevzatý na mieste predaja. Presné lehoty na odstúpenie od zmluvy sú uvedené v zákone č. 108/2024 Z. z. o ochrane spotrebiteľa [3]. Uplatnite právo na odstúpenie písomnou formou na adresu uvedenú v dokumente [3].

**RAG bez ontológie** – entity: žiadne; zdroje: [4, 7, 10]; hit: True; kľúčové slová: 1.0; 2.1 s

> Môžete odstúpiť od zmluvy do 14 dní odo dňa prevzatia tovaru, alebo do 30 dní odo dňa uzavretia zmluvy, ak nebol tovar prevzatý. [3]


## 8. Do koľkých dní môžem vrátiť bicykel kúpený cez internet?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: žiadne; zdroje: [10]; hit: True; kľúčové slová: 1.0; 5.5 s

> Podľa [1] a [2] máte 14 dní odo dňa prevzatia tovaru alebo uzavretia zmluvy na odstúpenie od zmluvy uzavretej na diaľku alebo mimo prevádzkových priestorov obchodníka. [2] ďalej uvádza, že lehota sa považuje za zachovanú, ak odošlete tovar najneskôr v posledný deň lehoty. [4] stanovuje, že po uplatnení práva na odstúpenie Vám potvrdíme prijatie na trvanlivom médiu.

**RAG bez ontológie** – entity: žiadne; zdroje: [10]; hit: True; kľúčové slová: 1.0; 6.1 s

> Podľa [1] a [2] máte 14 dní odo dňa prevzatia tovaru alebo uzavretia zmluvy na odstúpenie od zmluvy uzavretej na diaľku alebo mimo prevádzkových priestorov obchodníka. [2] ďalej uvádza, že v prípade odstúpenia od zmluvy je spotrebiteľ povinný vrátiť tovar do 14 dní odo dňa odstúpenia. [4] stanovuje, že potvrdenie o odstúpení od zmluvy dostanete bezodkladne na trvanlivom médiu.


## 9. Pri akej teplote treba skladovať batériu elektrobicykla?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: elektrický pohon; zdroje: [4]; hit: True; kľúčové slová: 1.0; 23.3 s

> V podkladoch nemám presné čísla. Skladovacia teplota batérie je podľa Kellys [2] medzi -20 a 60 °C.  Dôležité je, aby ste batériu skladovali mimo dosahu teplôt nad 80 °C, priamych slnečných lúčov a ohňov [3].  Podľa [1] je odporúčaná skladovacia teplota medzi 10 a 20 °C.

**RAG bez ontológie** – entity: žiadne; zdroje: [4]; hit: True; kľúčové slová: 1.0; 6.7 s

> Batériu skladujte v rozsahu 10 - 20 °C [3]. Pri extrémnych teplotách, nad 80 °C, alebo pri priamom slnečnom žiarení, môže dôjsť k vytečeniu kvapaliny a poškodeniu batérie [2]. Ukladajte ju na suchom mieste mimo dosahu otvoreného ohňa a potravín [1].


## 10. Čím mám mazať reťaz na bicykli?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: žiadne; zdroje: [1, 4]; hit: True; kľúčové slová: 1.0; 9.4 s

> Používajte reťazové mazivo špecifické pre bicykel [1]. Odporúča sa, aby ste pred mazaním reťaz vyčistili (odmastili) [1]. Na mazanie reťaze odporúčame používať mazivo podľa poveternostných podmienok a prostredia v ktorom jazdíte [2]. Vhodný typ vazelíny si môžete vyžiadať u svojho predajcu [3]. Nikdy nepoužívajte mazivo na boky ráfika alebo na kotúče bŕzd [1].

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 4]; hit: True; kľúčové slová: 1.0; 12.9 s

> Používajte reťazové mazivo špecifické pre bicykel [1]. Odporúča sa, aby ste pred mazaním reťaz vyčistili (odmastili) [1]. Na mazanie reťaze odporúčame používať mazivo podľa poveternostných podmienok a prostredia v ktorom jazdíte [2]. Vhodný typ vazelíny si môžete vyžiadať u svojho predajcu [3]. Nikdy nepoužívajte mazivo na boky ráfika alebo na kotúče bŕzd [1].


## 11. Čo treba skontrolovať pred každou jazdou?
_Typ otázky: dokumenty_

**RAG + ontológia** – entity: žiadne; zdroje: [1, 3, 5]; hit: True; kľúčové slová: 0.0; 8.9 s

> Pred každou jazdou vykonajte bezpečnostnú kontrolu na rovnom povrchu a mimo premávku. [1] Skontrolujte riadidlá – uistite sa, že sú v uhle 90 stupňov ku kolesu, dostatočne dotiahnuté a žiadne káble nie sú ťahané alebo zachytené. [1] Skontrolujte gripy riadidiel – musia byť bezpečne upevnené a v dobrom stave. [1]  Je dôležité, aby ste sa uistili, že sú riadenia a sedadlá správne dotiahnuté. [3] Pred jazdou si prečítajte návod na použitie bicykla. [2]

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 3, 5]; hit: True; kľúčové slová: 0.0; 7.8 s

> Pred každou jazdou vykonajte bezpečnostnú kontrolu na rovnom povrchu a mimo premávku. [1] Skontrolujte riadidlá – uistite sa, že sú v uhle 90 stupňov ku kolesu, dostatočne dotiahnuté a žiadne káble nie sú ťahané alebo zachytené. [1] Skontrolujte gripy riadidiel – uistite sa, že sú bezpečne upevnené a v dobrom stave. [1] Pred jazdou si prečítajte návod na použitie bicykla. [2, 3] Ak máte pochybnosti, včasné prečítanie návodu je dôležité. [3] Pri dlhšej jazde, alebo po vystavení vode a piesku, čistite a ľahko mazajte reťaz. [4]


## 12. Ako sa mám starať o batériu na Kellys Tygon R50?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: bicykle: Kellys Tygon R50; značky: Kellys; elektrický pohon; zdroje: [1, 4]; hit: True; kľúčové slová: 1.0; 22.5 s

> Dobrý deň, s týmito informáciami vám môžem pomôcť. Na batériu Kellys Tygon R50 sa správajte tak, že ju budete udržiavať čistú a suchú. Batériu nečistite rozpúšťadlami ani prúdmi vody. Batériu neponárajte do vody a nevystavujte silným nárazom. Pri nabíjaní používajte iba originálnu nabíjačku Kellys a dodržiavajte podmienky nabíjania. Pred nabíjaním položte nabíjačku na rovný povrch a adaptér zapojte tak, aby smeroval nadol.  Dôležité je, aby ste batériu nenechali v blízkosti zdrojov tepla a aby ste ju pravidelne nabíjali, aby ste predišli úplnému vybitiu. [5]

**RAG bez ontológie** – entity: žiadne; zdroje: [4, 5]; hit: True; kľúčové slová: 1.0; 7.6 s

> Na Kellys Tygon R50 sa správne starajte tak, že ju budete nabíjať len originálnou nabíjačkou. Batériu môžete nabiť priamo na bicykli alebo samostatne. Pred nabíjaním položte nabíjačku batérie na rovný a stabilný povrch. Pri zasúvaní adaptéra do nabíjacieho portu držte nabíjaciu zástrčku tak, aby smerovala nadol k adaptéru. Dbajte na to, aby batéria zostala na 70 % nabitá, ak budete na bicykli dlhodobo jazdiť.


## 13. Aký uťahovací moment sa používa pri montáži Specialized Tarmac SL8?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: bicykle: Specialized Tarmac SL8; značky: Specialized; zdroje: [2]; hit: True; kľúčové slová: 1.0; 3.5 s

> [6] Pri montáži Specialized Tarmac SL8 sa používa uťahovací moment 6,2 Nm (54,8 in-lbf) pri uťahovaní klinu sedlovky. [6] Pri montáži držiaka prešmykača uťahovacím momentom 2 Nm (17,7 in-lbf). [2]

**RAG bez ontológie** – entity: žiadne; zdroje: [2]; hit: True; kľúčové slová: 1.0; 8.0 s

> Pri montáži Specialized Tarmac SL8 sa používa uťahovací moment 6,2 Nm (54,8 in-lbf) pri utiahnutí skrutky klinu sedlovky. [6] Pre iné komponenty sú uvedené rôzne uťahovacie momenty v tabuľke [4].


## 14. Čo znamená značka Minimum Insertion na sedlovke bicykla Giant?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: značky: Giant; zdroje: [2, 3, 5]; hit: True; kľúčové slová: 1.0; 13.2 s

> V podkladoch nemám informácie o tom, čo znamená značka Minimum Insertion na sedlovke bicykla Giant. [5]

**RAG bez ontológie** – entity: žiadne; zdroje: [2, 3, 5]; hit: True; kľúčové slová: 1.0; 7.9 s

> Značka Minimum Insertion na sedlovke bicykla Giant znamená minimálnu hĺbku zasunutia sedlovky do rámu, ako uvádza výrobca. [1] Je dôležité dodržiavať túto specifikáciu, aby ste zabránili poškodeniu rámu a sedlovky. [2] Pre istotu by ste mali využiť aj priezračný otvor v sedlovke, ak takový bicykel má. [3]


## 15. Aký tlak mám nahustiť do pneumatík na Kross Trans 4.0?
_Typ otázky: kombinovaná_

**RAG + ontológia** – entity: bicykle: Kross Trans 4.0; značky: Kross; zdroje: [1, 2, 3, 8]; hit: True; kľúčové slová: 1.0; 7.5 s

> Dobrý deň,
> 
> podľa [1] a [2] by ste mali nahustiť pneumatiky na tlak odporúčaný výrobcom, ktorý je uvedený na boku pneumatiky.  [1] a [2] odporúčajú používať pumpu s manometrom a dodržiavať odporúčané rozsahy tlaku. [4] odporúča konzultovať tlak s predajcom a pravidelne kontrolovať tlak pred jazdou. [5] uvádza, že pri nastavovaní tlumiča sa otáčanie proti smeru hodinových ručičiek môže dosiahnuť opačný efekt.

**RAG bez ontológie** – entity: žiadne; zdroje: [1, 2, 8]; hit: True; kľúčové slová: 1.0; 11.7 s

> V kontexte nemám presné údaje o odporúčanom tlaku pre pneumatiky na Kross Trans 4.0. [1] a [2] uvádzajú, že tlak v pneumatikách by mal byť podľa odporúčaného rozsahu, ktorý nájdete na boku plášťa alebo na ráfiku, a nikdy by nemal byť prekračovaný. [3] tiež upozorňuje na dôležitosť dodržiavania tlakov predpísaných výrobcmi a uvedených na boku pneumatiky. [4] upozorňuje na to, aby ste sa uistili, že pumpa je vhodná pre váš ventil.
