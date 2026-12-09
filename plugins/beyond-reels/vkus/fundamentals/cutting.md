# Fundamentals: střih

Platí pro každé video, každý styl a každého klienta. Říká co, kdy a proč. Jak přesně to vypadá (jump cut schovaný, nebo vidět, rytmus, zoomy) určuje styl.

Každé pravidlo má důvod a kontrolu. Značka **[revize]** = ověřeno v revizích, **[dohoda]** = schváleno Štěpánem bez revize.

## Hrany střihu

1. **Hrana střihu jde vždy do ticha podle průběhu hlasitosti, nikdy podle časů z whisperu ani zarovnání.** Platí pro začátek a konec kusu i pro zkracování pauz uvnitř věty. [revize]
   - Proč: whisper i forced aligner se trefí o desítky ms vedle a useknutá slova jsou slyšet.
   - Kontrola: `$PY $BR_PROSTOR/tools/kontrola_strihu.py ZPRACOVANY_HLAS kusy.json` po každém střihu, opakovat, dokud nehlásí 0. Navrhne nejtišší místo.
   - Kontroluje se na **zpracovaném hlasu celé nahrávky** (studio_hlas na celém zdroji před střihem), ne na syrové stopě. Hrana musí ležet skoro na šumovém dně: doznění 20 dB pod řečí je po zpracování pořád slyšet. [revize, greg-auto 9. 12.]
2. **Konec věty = konec posledního slova + 0,18 s.** [revize]
   - Proč: doznění poslední slabiky je tišší než řeč a whisper ho do slova nepočítá.
3. **Slova, která splývají bez mezery, se nedělí.** Když je potřeba zkrátit, vypadne jiná věta. [revize]
   - Proč: řez mezi splývajícími slovy je slyšet vždy, ať je kdekoli.
4. **Citace z cizích klipů končí hned po poslední větě.** Konec hledat po slovech (`whisper -ml 1`) a ověřit poklesem hlasitosti, protože pod citací často hraje hudba. [revize]

## Snímky a synchronizace

5. **Řeže se na celé snímky zdroje.** U 25 fps na násobky 0,04 s, převod fps až po spojení kusů. [revize]
   - Proč: řez mimo mřížku snímků posune obraz proti zvuku a chyba se sčítá kus po kusu.
6. **Render jde ve fps kamery** (23,976 záběr = `--fps 24000/1001`, ne 24). Části videa se spojují na přesnou délku (`trim=end_frame`), ne `concat -c copy`. [revize]
   - Proč: 24 fps nad 23,976 dalo obraz o 1 až 2 snímky za hlasem, snímek navíc v každé části se na konci sečetl na 0,25 s.
   - Kontrola: posun střihů v obraze proti zvuku musí být 0 snímků. Nástroj v pluginu zatím chybí (vzor `strihy_lag.py` v projektu C3086).

## Pauzy a přeřeky

7. **Mezi větami zůstává 0,15 až 0,3 s ticha.** Uvnitř věty se zkracují jen dlouhá ticha, nádech zůstává. [dohoda]
   - Proč: bez pauz zní řeč roboticky, s dlouhými pauzami video ztrácí tempo.
8. **Z více pokusů téže věty se bere ten nejlepší, ne automaticky poslední.** Ostatní pokusy vypadnou celé, nikdy napůl. [dohoda]
   - Nejlepší = celá věta bez zakoktání a oprav, přirozená intonace a energie, mluvčí kouká do kamery, čistý zvuk. Poslední pokus bývá nejlepší často, ale ne vždy.
   - Pokus se pozná tak, že se začátek věty v přepisu opakuje. Při pochybnosti nabídni obě varianty k výběru.

## Obsah

9. **Obsah se nezkracuje vystřiháním vět, délka se řeší už při psaní scénáře.** Citace vždy celé. [revize]
   - Proč: vystřižené věty rozbily smysl (Heaton v12, vrácení všeho zpátky).
10. **Mluvčí je vidět jen tam, kde kouká do kamery.** Čtení z telefonu nebo uhnutí pohledem zakrýt B-rollem nebo grafikou, ani na pár snímků ho nenechat. [revize]
    - Měřit, ne odhadovat z pár snímků: `$PY $BR_PROSTOR/tools/kontrola_pohledu.py assets/media/aroll.mp4 zdroj/pohled` najde odvrácenou hlavu
      a vyrobí mřížky výřezů očí po 0,5 s. Ty posoudí agent `overovac` (uhnutí jen očima natočení hlavy nepozná).
      Kolem každé hrany, kde se mluvčí vrací do obrazu, pusť nástroj znovu s krokem 0,1 s (třetí argument): overovac otočení hlavy občas splete s mrknutím. [revize, greg-auto 9. 12.]

## Rytmus

11. **Žádný záběr kratší než 6 snímků**, kromě úmyslné montáže. [revize]
    - Proč: výřez z cizího klipu často začíná přes střih ve zdroji a na hraně probleskne cizí záběr, video prvek nastoupí o snímek později a ukáže černou.
    - Kontrola: po renderu rozdíly sousedních snímků (průměrný absolutní rozdíl v šedi na 128x96 > 35 = střih), vypsat záběry kratší než 6 snímků. Stejně zkontrolovat samotný klip na použité délce. Nástroj v pluginu zatím chybí.
12. **Záběr drží aspoň 1,7 s, scéna s lidmi aspoň 2 s.** [revize]
    - Proč: kratší záběr divák nestihne přečíst a video působí neklidně.
13. **Vložka jde na střih: B-roll, karta, grafika přes celý obraz i punch-in začínají a končí přesně na střihu A-rollu, nikdy pár snímků vedle.** [revize, noske4 9. 12.]
    - Proč: střih A-rollu a 2 až 3 snímky po něm nástup vložky vypadají jako dva rychlé střihy za sebou, nepřirozeně. Editor vložku plácne společně se střihem.
    - Jak: hranice vložky se plánuje podle slov, pak se přichytí na nejbližší střih A-rollu do 0,4 s. Když střih poblíž není, vložka sama střih zakrývá a A-roll se střihne pod ní, ne vedle ní. Titulky dál podle slov.
    - Kontrola: střihy A-rollu ze scene score (`ffmpeg -vf "select='gte(scene,0)',metadata=print:key=lavfi.scene_score"`, nad 0,03 = střih), vypsat každou hranici vložky, která je od střihu 1 až 12 snímků. Musí být 0.

## Patří do stylu, ne sem

Jump cut uvnitř záběru mluvčího (schovat punch-inem, B-rollem, nebo nechat vidět), rytmus a hustota střihů, zoomy na střihu, přechody mezi scénami a jejich zvuk.
