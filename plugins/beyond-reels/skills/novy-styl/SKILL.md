---
name: novy-styl
description: Naučí tě vlastní styl reelů z 2 až 5 videí tvůrce (Instagram, YouTube, TikTok). Nejen co tvůrce dělá, ale proč a kdy: změří vzhled a pohyb, sestaví mapu rozhodování (jaká věta dostane jakou grafiku, střih, zoom), oddělí styl od obsahu a ověří pochopení testem předpovědi na videu, které neviděl. Postaví kit komponent na sdíleném jádře, ukázku na tvém záběru a nový skill styl-<jmeno>, který přežije aktualizaci pluginu. Použij, když někdo napíše /novy-styl, "nauč se styl", "chci reely jako <tvůrce>", "přidej styl", nebo pošle několik odkazů na reely jednoho tvůrce.
---

# /novy-styl: naučit se styl, ne opsat video

Cíl: pochopit styl tak, aby šel použít na úplně jiný obsah. Ne opsat konkrétní video (Hamlet slovo od slova), ale umět předpovědět,
co by tvůrce udělal s textem, který nikdy neviděl (psát jako Shakespeare). Styl má tři vrstvy: **vzhled** (barvy, písma, kompozice),
**pohyb** (křivky, tempo, přechody, rytmus) a **rozhodování** (kdy a proč co použije). OpusClip a podobné nástroje mají jen první dvě,
proto vypadají jako šablona.

Každý příkaz v Bash začni `source ~/.config/beyond-reels/env.sh &&` (chybí-li nebo v něm není `BR_STYLY`, `zsh <plugin>/scripts/setup.sh`).
Přečti `$BR_PLUGIN/vkus/fundamentals/` (technická správnost platí i pro nový styl). Z cizího stylu se nikdy nebere obsah, záběry ani logo.
Vlastní styl patří do `$BR_STYLY/<jmeno>-styl` a `~/.claude/skills/styl-<jmeno>`, nikdy do složky pluginu: ta se při aktualizaci přepíše.
Vzory hotových stylů: `$BR_PROSTOR/lumitris-styl/v2`, `caspar-styl` a `soowei-styl` (kit na jádře, 16:9), `noske-styl`, `matt-gray-styl`, `nathan-styl`, rozbory v `$BR_INSPIRACE/<jmeno>/_rozbor`.

## 1. Zadání

Zeptej se (AskUserQuestion a volný text): jméno tvůrce a krátký název stylu (bez diakritiky, např. `nathan`), **2 až 5 odkazů**
(ideálně na různá témata, ať jde oddělit styl od obsahu), co se na nich líbí, formát (výchozí 4:3 1920x1440 30 fps, YouTube 16:9 1920x1080).
Jde naučit i jen úsek videa (třeba intro): `yt-dlp --download-sections "*0-30"` do `_raw/<id>/video.mp4` a pak `stahni.sh`.

## 2. Stáhnout a přepsat

`IG_VIDEA=$BR_INSPIRACE/<jmeno>/_raw bash $BR_PLUGIN/scripts/stahni.sh "<odkaz>"` pro každý odkaz (video, info.json, přepis se
časy, mřížka snímků). Delší video s timeoutem 600000 ms. Přepisy shrň do `$BR_INSPIRACE/<jmeno>/PREPISY.md`.
Při 3 a více videích jedno odlož stranou na test v kroku 5 a do kroků 3 a 4 ho nepouštěj. Při 2 videích se test dělá křížem.

## 3. Rozbor po videích (agenti `beyond-reels:rozbor`, souběžně na pozadí)

Každý agent pro jedno video zapíše do `$BR_INSPIRACE/<jmeno>/_rozbor/<id>/`:
- `SHOTLOG.md`: každý záběr s časem od do (snímky), co je v obraze, kompozice, typografie (písmo, velikost v % výšky, barva),
  nástup a odchod (snímky, křivka, směr), přechod, zvuk (SFX, hudba, ticho).
- `ROZBOR.md`: rytmus (délky záběrů, medián, rozptyl), podíl A-rollu, B-rollu a grafiky, opakující se zařízení s ID, barvy (vzorkované hex), zvuk.
  **Četnost každého zařízení**: kolikrát za minutu (B-roll, zoom a punch-in, grafika, animovaný text, SFX, přechod), průměrná mezera mezi nimi,
  jak dlouho trvá a jak velké je (zoom o kolik, B-roll přes celou plochu nebo v okně).
- `ANIMACE.md`: každá animace textu a prvků **snímek po snímku**: co se hýbe (písmeno, slovo, řádek, celý blok), po kterých snímcích
  jdou jednotlivé kusy za sebou (stagger), hodnoty v každém snímku (průhlednost, posun v px, měřítko, rozmazání, barva) a z nich křivka.
- `MAPA.md` **(rozhodování)**: tabulka po větách přepisu: čas, věta, **typ věty** (číslo, jméno nebo značka, tvrzení, výčet, příklad,
  emoce, otázka, obrat, přechod, výzva), **co editor udělal** (nic, titulek, zoom, punch-in, grafika a jaká, B-roll a jaký, střih, SFX)
  a **proč asi** (jednou větou: co tím divák má pochopit nebo cítit).
- `TITULKY.md` **(samostatný agent, titulky jsou to první, co divák pozná)**: všechny snímky v nativním fps z 3 úseků po 2 až 3 s
  na každé video, pás titulků. Pro každou výměnu změřit na pixelech alfu, šířku inku, polohu a ostrost hran po snímcích: kolik slov
  je naráz, jestli je nástup (fade, posun, měřítko, flicker) a u kterých slov, délku držení (medián), velikost vůči výšce snímku i hlavě
  mluvčího, baseline, tracking, stín (jas okolí písma proti pozadí). „Tvrdá výměna bez animace“ smí do rozboru jen doložená alfou 1 v prvním snímku.
- **Grade A-rollu změřit** (průměr RGB, medián a p99 jasu na 5 snímcích), ne popsat slovy.
Snímky vybírat ffmpegem, měřit čísla skriptem, ne odhadovat od oka. Do hlavního kontextu jen souhrn.

## 4. Gramatika stylu (`$BR_INSPIRACE/<jmeno>/_rozbor/STYL.md`)

Sloučí rozbory všech videí kromě odloženého:
1. **Styl vs obsah**: co se opakuje napříč videi, je styl. Co je jen v jednom videu, je obsah toho videa a nepřebírá se
   (nebo je označené jako nejisté).
2. **Vzhled** (změřené tokeny): barvy, písma (rozpoznané, nebo nejbližší dostupné), velikosti, kompozice a mřížka, titulky.
3. **Pohyb**: křivky a délky nástupů a odchodů (z `ANIMACE.md` snímek po snímku), přechody, zoomy, rytmus střihu, zvuk a jeho vazba na obraz, **četnosti** (kolikrát za minutu, mezery, velikost) jako rozpětí napříč videi.
4. **Rozhodování**: pravidla z map s četností, třeba „číslo dostane velké počítadlo (7 z 9)“, „jméno osoby fotka se štítkem (5 z 5)“,
   „po 2 až 3 grafikách nechá mluvčího čistého aspoň 3 s“, „tvrzení bez čísla nedostane nic“. K tomu hustota (grafika za kolik sekund)
   a **principy**: proč to tak dělá, co chce, aby divák cítil. Principy musí vysvětlit pravidla, ne je opakovat.
5. **Co tvůrce nikdy nedělá** (jen to, co jde doložit ze všech videí).

Když se styl tvůrce bije s `vkus/fundamentals/`, **vzhled a tempo tvůrce mají přednost** (titulek po jednom slově i na 6 snímků,
jeho velikosti, bez stínu). Fundamentals platí dál pro chyby: useknutá slova, text přes obličej nebo okraj, prázdné snímky, nečitelnost.
Slévání slov kvůli minimu 13 snímků udělalo z Noskeho titulků „divně celé“ bloky (9.12.2026), proto se nedělá. Rozpor zapiš do `STYL.md`. Originál ve 9:16 nebo 16:9 se do formátu reelu převádí
poměrem k výšce snímku (velikosti textu v % výšky, pozice podle bezpečné zóny). Styl se učí věrně. Barvy a písma klienta se přes něj kladou zvlášť (`$BR_MOJE/znacka.json`, `novy_reel.sh`), do gramatiky se nemíchají.

## 5. Test pochopení (předpověď)

Odložené video rozeber stejně jako ostatní (krok 3), ale až PO předpovědi a nikomu ho před testem neukazuj. Agent, který zná jen `STYL.md` (ne rozbory), dostane přepis odloženého videa a předpoví po větách, co by tvůrce udělal
(stejné sloupce jako `MAPA.md`). Pak se předpověď porovná s rozborem skutečného videa (při 2 videích: naučit z jednoho, předpovědět
druhé, a obráceně). Zapiš do `STYL.md`:
- **shoda** v procentech zvlášť pro „kde se něco děje“ (věta dostane grafiku, zoom nebo střih, ano a ne) a pro „co to je“ (typ zásahu),
- kde se předpověď spletla a proč.
Shoda „co to je“ = shoda hlavní kategorie zásahu (titulek, zoom nebo punch-in, grafika, B-roll, střih, SFX) u vět, kde se zásah opravdu stal.
Pod 70 % u „kde se něco děje“ doplň pravidla nebo principy podle chyb a test zopakuj (nejvýš dvakrát). Opakovaný test na stejném videu už není slepý:
do `STYL.md` zapiš výsledek prvního kola jako hlavní číslo a další kola jen pro informaci. Výsledek ukaž uživateli jedním odstavcem.

## 6. Kit na sdíleném jádře

Projekt `$BR_STYLY/<jmeno>-styl/` (struktura jako `$BR_PROSTOR/nathan-styl`: `js/<jmeno>-kit.js`, `<jmeno>-kit.css`, `src/`, `build.mjs`, `vendor/`):
- jádro přes `zsh $BR_PROSTOR/tools/jadro.sh $BR_STYLY/<jmeno>-styl` a kit nad ním (`window.<ZKRATKA>`), pohyb přes `MK.tw` a `MK.KRIVKY`,
  výchozí hodnoty komponent = změřený originál, téma přes CSS proměnné (ať jde položit značka klienta)
- každá komponenta s komentářem: co dělá, kdy ji styl použije (odkaz na pravidlo z `STYL.md`), parametry, pasti
- showcase `src/komponenty.html` se všemi komponentami za sebou (pro knihovnu)

## 7. Ukázka a iterace do shody

1. **Záběr ve stejném žánru jako tvůrce.** Talking head do kamery = náš talking head do kamery s podobným světlem a výřezem, ne
   záběr z jiného reelu (Greg s mikrofonem a pohledem dolů se na Noskeho nehodil). Zeptej se na video, nebo vyber z
   `~/Documents/beyond-reely/*/assets/media/aroll*.mp4` a ukaž snímek. Obsah má být jiný než u tvůrce, tím se ověří přenos.
   Zapečené zoomy a střihy z jiného stylu nejdřív srovnej na jeden výřez. Grade A-rollu dorovnej na změřené hodnoty originálu.
2. Ukázka 30 až 45 s jedním průchodem podle skillu `reel`, pak **srovnávací video** originál vlevo, naše vpravo:
   `zsh $BR_PROSTOR/tools/vedle.sh <originál.mp4> renders/<nazev>-vN-final.mp4 renders/vedle-vN.mp4 0 0 <délka>`.
3. Agent `beyond-reels:overovac` porovná obojí po snímcích na pixelech (titulky, nástupy, karty, okna, grade, chyby) a vrátí rozdíly
   podle vlivu s hodnotami a odhad shody. Oprav **v kitu a CSS**, ne jen v ukázce, a opakuj. Konec, až je odhad aspoň 90 % a zbylé
   rozdíly jsou jen dané člověkem, místností, formátem nebo jazykem. Noske: 65, 82, 88 % za tři kola.
4. Teprve pak na revizní stránku (skill `revize`) ukázku, srovnávací video i showcase. Komponenty vyříznout do knihovny
   (`tools/knihovna/klipy.py`, kolekce `komponenty` se stylem `<jmeno>`). Opravy podle komentářů zapiš do gramatiky i kitu.

## 8. Nový skill

Vytvoř `~/.claude/skills/styl-<jmeno>/SKILL.md` podle vzoru `$BR_PLUGIN/skills/styl-nathan`: kdy ho použít, projekt a kit,
**rozhodovací pravidla a principy** (jádro skillu), vzhled a pohyb v kostce, komponenty a API, co styl nedělá, výsledek testu
pochopení. Podrobnosti do `reference/` (celé `STYL.md`). Ve skillu odkazuj na kit přes `$BR_STYLY/<jmeno>-styl`.
`novy_reel.sh` vezme jakýkoli `$BR_STYLY/<jmeno>-styl` sám a `/beyond-reels:reel` ho nabídne. Po restartu Claude Code je skill k dispozici.
