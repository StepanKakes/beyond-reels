# Architektura: plugin, který přemýšlí jako editor

Návrh 9.12.2026. Cíl: styl se plugin naučí tak dobře, že z cizího materiálu postaví video, které by tvůrce stylu mohl podepsat. Nestačí vypadat jako on, musí se rozhodovat jako on.

## 1. Co je dnes špatně

Dnešní postup (`novy-styl`, `novy-styl-kopie`, `reel`) umí dobře dvě věci a jednu špatně.

Dobře:
- **Vzhled a pohyb.** Kopie 1:1 měří pixely, křivky a krytí. Noske háček sedí na 0 až 6 px.
- **Kontrolu chyb.** `kontrola_renderu.py`, ebur128 a overovac chytí text přes obličej, useknutá slova a hlasitost.

Špatně:
- **Rozhodování.** Učíme se ho jako třídění po větách: „věta typu číslo dostala grafiku“. Test předpovědi pak měří jen „kde se něco děje“ a „jakou kategorii“. Editor ale nemyslí po větách a kategoriích. Myslí v **tazích** (háček je jeden tah ze tří vrstev v jedné větě), v **průběhu pozornosti** (kde divák odejde, kde potřebuje odměnu, kde klid) a ve **stavbě celku** (háček, slib, důkaz, obrat, pointa).
- **Výroba jedním průchodem.** `reel` vymyslí jeden plán, sám si ho zkritizuje a staví. Kritik je stejný model se stejným kontextem, takže najde jen to, co by sám neudělal. Alternativy nikdy nevzniknou vedle sebe, takže není z čeho vybírat.
- **Učení se nehromadí.** Opravy jdou do textu ve skillu. Nic je pak neověřuje, takže se pravidla časem bijí a staré chyby se vrací.

Proto jsme poslední dny ladili stín. Ladění detailu je to jediné, co systém umí měřit, a tak se do něj propadneme.

## 2. Principy, ze kterých návrh vychází

To, co u agentních workflow prokazatelně zvedá kvalitu, seřazené podle síly efektu:

1. **Příklady místo pravidel.** Model napodobí 5 konkrétních ukázek „věta, co editor udělal, proč“ mnohem věrněji než 30 pravidel. Pravidla vysvětlují, ukázky učí. Styl proto musí mít knihovnu rozhodnutí z originálů, ze které se ke každé situaci vytáhnou nejpodobnější případy.
2. **Oddělit tvorbu od hodnocení.** Kdo navrhl, ten nehodnotí. Soudce je jiný agent s jiným kontextem (zná styl a hodnoticí kritéria, nezná úvahy autora). Srovnání dvou variant vedle sebe je spolehlivější než známka jedné.
3. **Víc kandidátů, pak výběr.** 3 různá sestavení od 3 nezávislých agentů a výběr nejlepšího porazí jeden „pečlivý“ plán. Nezávislost je podmínka, jinak vzniknou 3 varianty téhož.
4. **Levný náhled před drahým renderem.** Rozhoduje se na storyboardu (klíčové snímky a časová osa), render až pro vybranou verzi.
5. **Každé tvrzení o stylu musí jít ověřit.** Co neprojde testem, není znalost, ale dohad. Platí pro vzhled (kopie 1:1), pro rozhodování (předpověď na neviděném videu) i pro tvorbu (slepé hodnocení).
6. **Paměť jako testy.** Oprava od uživatele se nezapíše jen jako věta, ale i jako případ, na kterém se každá další verze stylu zkouší. Tak se nevrátí.
7. **Hlavní kontext je pro rozhodování.** Měří Mac, dívá se Sonnet, vymýšlí a soudí Opus. Do hlavního vlákna jen závěry.

## 3. Znalost stylu: Bible o čtyřech vrstvách

Každý styl má jednu Bibli (`$BR_STYLY/<jmeno>-styl/bible/`). Skill `styl-<jmeno>` je jen rozcestník do ní.

| vrstva | co obsahuje | jak vzniká | jak se ověří |
|---|---|---|---|
| **1. Tokeny** | barvy, písma, velikosti, křivky, grade | měření (`rozbor`, `kopie`) | kopie 1:1 proti stropu kódování |
| **2. Tahy** | podpisové tahy jako celky: háček s poznámkou, velké slovo s odjezdem kamery, karta s čísly, švih. Každý má spouštěč (jaký obsah), funkci (co divák pocítí), načasování vůči slovu, varianty, odkaz na čas v originále a funkci v kitu | kopie 1:1 každého tahu s původními slovy | srovnávací video originál a kopie, rozdíl v px a snímcích |
| **3. Gramatika** | stavba celku (beaty a jejich pořadí), stavby háčků, křivka hustoty v čase (kde je hustě, kde klid), pravidla s četnostmi, principy proč, co nikdy | sloučení map ze všech videí | slepá předpověď na odloženém videu |
| **4. Případy** | každé rozhodnutí z originálů jako záznam: kontext (beat, předchozí a další věta), věta, co editor udělal, proč, čas v originále. U Noskeho asi 150 záznamů z 5 reelů | z map rozboru, přepsané do jednotné podoby | slouží jako příklady, nejsou cílem testu |

Tahy jsou to nové a nejdůležitější. Editor nesahá po „komponentě poznámka“ a „komponentě velké slovo“, ale po tahu „háček: kontext malým, pointa velkým, kamera odjíždí“. Komponenty v kitu zůstanou, tah je recept, jak je složit, kdy a proč.

## 4. Učení stylu: pět bran

Styl je naučený, až projde všemi branami. Každá brána má číslo a práh.

**Brána 1, měření.** Dnešní `rozbor` a kopie: tokeny a komponenty. Hotovo, jen se výstup přesune do Bible.

**Brána 2, tahy 1:1.** Z map všech videí se vytáhnou opakující se tahy (opakuje se aspoň ve 2 videích = styl). Každý tah se postaví s původními slovy a porovná s originálem, tak jako jsme to udělali s háčkem. Práh: tah se od originálu liší jen v tom, co je dané člověkem, místností a jazykem. Tah, který neprojde, do kitu nesmí.

**Brána 3, porozumění (slepá předpověď).** Agent zná Bibli, nezná odložené video. Dostane jeho přepis a předpoví:
- stavbu: kde končí háček, jaké beaty, kde je vrchol
- háček: jakým tahem se postaví
- po větách: kde je zásah a jakým tahem
Porovná se s rozborem skutečného videa. Práh: stavba a háček správně, „kde“ aspoň 75 %, „jakým tahem“ aspoň 60 %. Chyby se rozeberou a podle nich se doplní gramatika nebo případy. Další kolo už není slepé, proto se na každý styl drží aspoň 2 odložená videa (jedno na ladění, jedno na finální zkoušku).

**Brána 4, přestavba.** Agent dostane přepis odloženého videa a **postaví ho** (storyboard). Pak se jeho verze a originál dají vedle sebe soudci, který neví, která je která. Tohle je nejtvrdší test: když soudce nepozná rozdíl ve stavbě, styl je pochopený. Práh: soudce v aspoň polovině beatů neurčí originál.

**Brána 5, vkus (Štěpán).** Na našem záběru 3 sestavení háčku a jednoho celého reelu jako storyboard. Štěpán označí, co je styl a co ne, a proč. To je jediná ruční brána a dělá se jednou na styl.

Výsledek všech bran se zapíše do `bible/ZKOUSKY.md` a zůstane jako **zkušebna**: každá další změna stylu nebo kitu se na ní znovu zkusí (brány 2 až 4 automaticky). Když skóre klesne, změna se vrací.

## 5. Výroba videa: jeden průchod z dobře připraveného stylu

Rozhodnutí 9.12.2026: těžiště je v učení stylu, ne ve výrobě. Uživatel zadá třeba 5 reelů a nic nevybírá. Kvalitu nese Bible, ne varianty.

1. **Porozumění.** Přepis na beaty (háček, kontext, důkaz, obrat, pointa, výzva) a cílová hustota podle gramatiky stylu.
2. **Sestavení z tahů.** Ke každému beatu se vytáhnou nejbližší případy z Bible a použije se tah, který tvůrce v takové situaci dělá. Háček podle staveb háčků stylu.
3. **Varianty jen uvnitř a jen podle náročnosti stylu.** U jednoduchého stylu žádné. U náročného si agent sám udělá 2 až 3 háčky a soudce (jiný agent) vybere. Uživatel to nevidí.
4. **Stavba, kontroly, render.** Jen z tahů ověřených branou 2.
5. **Učení.** Oprava od uživatele se zařadí do Bible (token, tah, pravidlo, případ) a přidá do zkušebny.

## 6. Kde má uživatel vliv

Jen při učení stylu: výběr referencí (5 videí, stejné období, různá témata) a jednou brána vkusu. Při výrobě reelů jen opravy, které mají časem mizet.

## 7. Modely a náklady

| práce | model | proč |
|---|---|---|
| měření, snímky, ověřování | Sonnet (`rozbor`, `overovac`) | práce s obrazem a čísly, nepotřebuje vkus |
| porozumění, háčky, sestavení, soudce | Opus | tady se rozhoduje kvalita |
| hledání v souborech | Haiku (Explore) | levné |

Tři sestavení a soudce zdvojnásobí cenu plánování, ale plánování je zlomek ceny renderu a oprav. Render jde jen jeden.

## 8. Pořadí stavby

1. **Bible pro Noskeho** z existujících rozborů (`noske2`, `noske3`, `noske4`): tahy, gramatika se stavbami háčků, případy. Háček z `noske4-hacek` je první ověřený tah.
2. **Zkušebna**: brány 3 a 4 jako skript s agenty, na 2 odložených Noskeho videích. Změří, kde dnes jsme.
3. `reel` předělat na sestavení z tahů a případů Bible, ověřit na reelu 2.
4. Podle výsledku úprava `novy-styl` na pět bran a převod ostatních stylů (Mason, Matt Gray, Lumitris, Nathan, Caspar, SooWei) do Bible.
5. Ověřovací smyčky: projít, co dnes měří, a doplnit stylovou vrstvu.
