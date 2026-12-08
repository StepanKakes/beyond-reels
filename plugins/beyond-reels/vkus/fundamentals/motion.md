# Fundamentals: pohyb a animace

Platí pro každý styl. Délku nástupů, křivky, sílu zoomů a jejich četnost určuje styl. Značky: **[revize]**, **[dohoda]**, **[měřeno]** = změřeno testem v `prostor/testy/zoom` (8. 12. 2026).

## Kdy se hýbat

1. **Náhlý pohyb má spouštěč v řeči nebo v obsahu**: punch-in, skok kamery, nástup prvku, zvuk. Náhodný zoom nebo zvuk uprostřed věty ne. [revize]
   - Plynulý zoom přes celý záběr spouštěč nepotřebuje, je to klidová vrstva. [dohoda]
2. **Po nástupu prvek stojí nebo se jen jemně hýbe.** Žádné dlouhé kmitání. [revize]

## Žádný snímek navíc

3. **Žádný snímek nesmí ukázat, co v obraze být nemá**: černou místo videa, pozadí mezi dvěma částmi rozložení, prázdnou scénu před prvním prvkem. [revize]
   - Video ve scéně je načtené a připravené dřív, než je vidět.
   - Části jednoho rozložení (split, ořez a karta vedle) nastupují ve stejném snímku.
   - Kontrola: rozdíly sousedních snímků kolem každého střihu a nástupu, žádný snímek s černou nebo pozadím navíc.

## Zoom bez poskakování [měřeno]

Test: stejná scéna (obří slovo, titulek, čára 2 px, fotka), zoom 1 až 1,15 za 3 s, každá varianta změřená proti přesné dráze, kterou má prvek mít. Poskakování = odchylka od dráhy a největší cuknutí mezi dvěma snímky.

| Varianta | Text: odchylka / cuknutí (px) | Ostrost na konci |
|---|---|---|
| obyčejný `transform: scale` | 0,30 / 0,92 | 100 % |
| `will-change: transform` | 0,08 / 0,30 | 87 % při zoomu dovnitř, 96 % ven |
| render ve 2x hustotě (`--resolution` 4k, pak zmenšit) | 0,07 / 0,13 (titulek 0,17 / 0,46) | 99 % |
| zoom přes velikost písma a rozměry (layout) | 0,58 / 1,56, čára bliká o 16 % | 100 % |
| GSAP `force3D` true nebo false | stejné jako obyčejný | 100 % |
| trik `rotate(0.01deg)` | stejné jako obyčejný, fotka horší | 100 % |
| obsah ve 2x velikosti zmenšený na polovinu | horší než obyčejný | 100 % |

4. **Zoom a pohyb vždy přes `transform`, nikdy přes velikost písma, rozměry nebo pozici.** Přes rozložení text cuká o 1,5 px a tenké čáry blikají. [měřeno]
5. **Text při zoomu poskakuje proto, že ho prohlížeč v každém snímku vykreslí znovu a přichytí na pixely.** Cuknutí bez opatření je skoro 1 px, to je vidět. [měřeno]
6. **Finální render jde vždy ve 2x hustotě přes `$BR_PROSTOR/tools/render2x.sh <projekt> <výstup.mp4>`.** [dohoda, měřeno]
   - Nástroj vyrenderuje hlavní kompozici ve dvojnásobném rozměru (`transform: scale(2)`, funguje pro každý formát včetně 4:3, které `hf render --resolution` neumí) a zmenší ji zpátky.
   - Na hotovém mp4 změřeno: obří slovo cuká 0,27 px místo 0,98 px, titulek 0,50 místo 0,98, ostrost plná. Render trval v testu asi 1,7x déle.
   - Náhledy k revizi můžou jít obyčejně, 2x až finál.
   - Pozor: plátna (canvas, WebGL shadery) kreslí ve svém rozměru a ve 2x se jen zvětší. Kde na nich záleží, musí kreslit ve 2x samy.
7. **Rychlá náhrada je `will-change: transform` na zoomovaném obalu**: poskakování 4x menší, ale prohlížeč vykreslí vrstvu jednou a pak ji jen zvětšuje, takže na konci zoomu dovnitř je text o 13 % měkčí. Při zoomu ven skoro beze ztráty (4 %). Na pomalé zoomy ven ideální, u finálu ho nahradí 2x render. [měřeno]
8. **Nepomáhá**: GSAP `force3D`, trik s nepatrnou rotací, obsah ve dvojnásobné velikosti zmenšený zpátky. Nepoužívat. [měřeno]

## Určitost

9. **Všechno je funkce času na časové ose.** Žádné CSS přechody, časovače ani náhoda bez pevného semínka. Jinak se náhled a render liší. [dohoda]
10. **Jedna vlastnost prvku = jedna animace ve stejnou chvíli.** Dvě animace na stejné vlastnosti se přepisují (past `MK.drift` a `scaleY` u obřích slov). [revize]
11. **Písma jsou načtená před prvním snímkem.** [dohoda]

Neměřeno, čeká na test: pomalý posun (drift) textu bez zoomu, otáčení, rozmazání pohybem.
