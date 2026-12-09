---
name: novy-styl-kopie
description: Návrh. Naučí styl reelů kopií 1:1 místo odhadu ze snímků. Z originálu vymaže text, každou komponentu (titulek po slovech, limetka, velké slovo, ruční poznámka, karta s čísly, okno s B-rollem, kamera, punch-in) postaví v HyperFrames ve formátu a fps originálu a iteruje, dokud se kopie s originálem neliší jen v měření (SSIM, IoU masek, rozdíl po slovech). Z kopií sepíše KOMPONENTY.md s čísly, z četností ve všech videích STYL.md s pravidly použití, postaví kit a ukázku na našem záběru. Použij, když někdo chce styl „úplně stejně", „frame by frame", „1:1", nebo když rozbor podle /novy-styl nesedí na pohyb a hodnoty.
---

# /novy-styl-kopie: styl z kopie 1:1 (návrh)

Doplněk k `/novy-styl`. Ten se styl učí rozborem a předpovědí, tenhle ho **změří tím, že ho postaví znovu** a porovná s originálem
pixel po pixelu. Co nejde zkopírovat, to jsme nepochopili. Vznikl na stylu Toma Noskeho (`noske4`), čísla z něj jsou v příkladech

Výstupy:

- srovnávací videa originál | kopie | rozdíl x4 pro každý úsek a kolo
- `KOMPONENTY.md`: každá komponenta s hodnotami (velikost, poloha, písmo, barva, krytí po snímcích, křivky s tau a rms) a tabulka kol
- `STYL.md`: četnosti ze všech videí a pravidla, kdy co použít, a seznam toho, co 1:1 nejde
- kit `<styl>-kit.js` a `.css` jen z ověřených komponent
- ukázka na našem záběru

## Zásady

- **Hypotéza z oka se nepočítá.** Starý rozbor je jen nápověda. Každé tvrzení (tvrdá výměna, blik, zoom) se ověří na čísle po snímcích
- **Měř v rozlišení a fps originálu.** Kopie má stejný formát, stejnou fps a stejný začátek snímku, jinak srovnání nic neříká
- **Podklad bez textu je základ.** Naše vrstvy se renderují přes originál bez textu, takže rozdíl je jen v tom, co stavíme
- **Vždy změř strop.** Dokonalá kopie (pixely originálu na masce textu) přes stejný řetězec ukáže, kolik vezme samotné kódování. Kopie se hodnotí proti stropu, ne proti 1,0
- **Kolo = jedna změna + měření.** Když změna metriku zhorší, vrať ji a zapiš to (příklad: zmenšení písma při obrysu snížilo IoU 0,847 na 0,823)
- **Čísla po snímcích, ne dojem.** Křivky se fitují (exponenciála s tau, rms v px), vzory krytí se píšou jako seznam po snímcích
- Ověřování obrazem deleguj na agenta `overovac`, do hlavního kontextu jen text

## Postup

### 1 Úseky a statistika

- stáhni videa (`ig-video` skill), zjisti fps a rozměr (`ffprobe`)
- `nastroje/statistika.py video.mp4 out.json` na každé video (střih, typ záběru, řádek titulku, limetka po snímcích), pak `nastroje/cetnosti.py statistika/*.json` dá střihy za minutu, podíl A-rollu, karet a B-rollu, výměny titulků za sekundu, třídy velikostí a polohu řádku
- vyber aspoň 2 úseky po 10 až 15 s, které dohromady pokryjí všechny komponenty (háček, celek, punch-in, B-roll, karta). Vyřízni je bez přepočtu fps: `ffmpeg -ss T -i video -t D -c:v libx264 -crf 10 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an orig.mp4`

### 2 Podklad bez textu

- `nastroje/plate.py orig.mp4 t0 t1 y0 y1 plate.mp4 [maska.mp4]`: inpaint TELEA přes masku z top-hat 45 x 45 a nízké sytosti nebo limetky v pásu y0 až y1 (podíl výšky)
- kontrola: `porovnej.py orig plate plate prefix` nesmí mít text v rozdílu; když inpaint smaže potisk trička nebo detail, zúž pás (A-roll noske4 potřeboval pro B-roll pás 0,47 až 0,56)
- strop: `nastroje/strop_textu.py orig plate dokonala.mp4`, pak `porovnej.py orig dokonala plate srovnani/X_dokonala y0 y1`

### 3 Události a fit slov

- z přepisu (whisper po slovech, `-ml 1 -sow -oj`) a změn řádku v `titulky_mereni.py` sestav `udalosti.json`: `{"t": text, "f0": od, "f1": do, "font": soubor, "barva": "w"|"l", ...}`
- `nastroje/fit_slova.py orig plate udalosti.json fit.json slozka_pisem [i/n]` najde po snímcích velikost, x (střed), y (účaří), krytí a rozostření; pouštěj v 6 dávkách paralelně (`i/6`), zapisuje průběžně
- písmo neznámé: nech fitter vybrat z kandidátů (template skóre); u ručního písma stáhni desítky kandidátů a porovnej IoU glyfů. Když nic nemá skóre nad 0,8, zapiš to jako nepřesné
- pohyby se fitují z řady hodnot po snímcích (`scipy.optimize.least_squares`): odjezd kamery 1 + a e^(-f/tau), zdvih řádku, usazení poznámky, válec čísla. Zapiš tau ve snímcích a rms v px

### 4 Kopie a kola

- kompozice HyperFrames ve formátu a fps originálu: podklad jako video, naše vrstvy z kitu nad ním, `data-composition-id="main"`, časy v sekundách přes `f / fps`
- ruce před textem: `nastroje/osoba_sekvence.py video slozka f0 f1` (Apple Vision `maska_osoby.swift` krát maska pleti), sekvence RGBA nad titulky. Celá osoba nestačí: potisk trička je v originálu pod textem
- okno nebo obrazovka s B-rollem: `nastroje/n4_okno.py fit` z obrysu okna (maximum jasu přes klip), `rozbal` obsah, `render` s geometrií, měkkým okrajem, ostrostí podle hloubky a pushem
- render: `hf render . -o renders/kolo.mp4 --quiet --video-frame-format png`
- měření: `nastroje/porovnej.py orig kopie plate srovnani/X_koloN y0 y1` (SSIM pásu, SSIM textu, IoU masek, srovnávací video) a `nastroje/zaber_metriky.py '{"zaber":[f0,f1]}' X_dokonala X_koloN` po záběrech
- opravy po slovech: fit kopie stejným `fit_slova.py` a `nastroje/rozdil_fit.py 'fit_orig*' 'fit_kopie*'` dá měřítko, dx, dy, skóre a krytí kopie proti originálu; posuny a měřítka vrať do generátoru jako korekce
- konec iterace: kopie je u stropu nebo rozdíl, který zbývá, má pojmenovanou příčinu (písmo, maska, obsah z originálu)

### Na co si dát pozor (z noske4)

- titulky originálu jsou měkké (gauss 0,7 px na A-rollu, 1,5 až 2,5 px na kartě); ostrá kopie ztrácí SSIM i IoU
- blik patří vrstvě, ne slovu: slovo, které se objeví během bliku, bliká s ní
- velká slova mají těžší tah než písmo; obrys přidej, písmo nezmenšuj
- render HyperFrames ztmaví plochy o 2 až 3 úrovně a vložené video o další 3, 4:2:0 dá 2,4 až 3 na pixel. Plochy v kopii kompenzuj, v kitu nech návrhovou hodnotu a zapiš obojí
- při výměně čísel vznikne rozmazání pohybem, které CSS samo neudělá
- fit okna může narazit na meze; pak použij geometrii sousedního klipu a změř, kolik to stojí
- SSIM a IoU textu neodhalí efekty, které text jen ztmaví. Po každém kole porovnej jas uvnitř tahů písmen originálu a kopie po osminách výšky a rozdíl originálu a podkladu bez textu v pásech kolem textu. Takhle se v noske4 až v reelu našel stín pod poznámkou (horní hrana velkého slova 252 -> 151), který kopie A neměla

### 5 Dokumentace a kit

- `KOMPONENTY.md`: pro každou komponentu tabulka hodnot, křivky, vzory krytí, kde se změřily, a tabulka kol se stropem
- `STYL.md`: tabulka četností po videích, pravidla (rytmus, titulky, zdůraznění, háček, punch-in, kdy jakou vložku a jak dlouho), co nejde 1:1 a proč
- kit: jen komponenty, které prošly kopií; jednotky v px při výšce originálu a měřítko `k = výška / výška originálu`; časová základna měření (fps originálu) oddělená od fps renderu
- písma bez češtiny vyměň za nejbližší s plnou češtinou se stejnou výškou verzálek

### 6 Ukázka na našem záběru

- reel se skládá z komponent kopie, ne z nového odhadu: každé volání v reelu je volání z kopie se stejnými parametry, přepočtenými poměrem k velikosti hlavního prvku (poznámka nad velkým slovem: výška, odsazení, velikost, naklonění, stín). Žádné hodnoty od oka
- před renderem reelu dej vedle sebe snímek originálu, kopie a reelu ve stejné fázi každé komponenty (háček, karta, punch-in) a porovnej poměry; co se liší, je chyba reelu, ne volba
- ověřovací agent dostává originál vedle reelu a vrací rozdíly v číslech; nesoudí vkus. Když řekne, že efekt z originálu „vypadá jako šmouha“, efekt nesahej, rozhoduje originál a Štěpán (noske4: celkový stín přesunutý do písmen = dvě kola navíc)
- stín a měkkost přenášej tak, jak jsou v originálu (celková skvrna, ne text-shadow ani obrys na písmenech); revize noske4 v `inspirace-reels/noske4/REVIZE.md`
- měkkost hrany textu z reference nekopíruj 1:1: je to z velké části komprese IG a zvětšení; v ostrém renderu dej jen lehké změkčení (noske4 v9 vypadala rozmazaně)

- formát podle zadání (4:3 1920 x 1440 30 fps, ořez A-rollu)
- časy slov jen z nuceného zarovnání: přepis whisperem, pak `python $BR_PROSTOR/tools/zarovnej.py hlas.wav text.txt slova.json` (přesnost 20 až 40 ms); časy z whisperu ujíždějí až o 0,7 s a titulky pak nesedí na řeč (noske4 v1)
- titulky generuj ze slov skriptem, nikdy ručně opsané časy: každé slovo od svého začátku do dalšího, spojuj jen jednopísmenná slova s dalším (a, s, z, v, i, u, k, o) jako originál spojuje of an a up to; slučování dvou až tří slov do jednoho titulku zpomalí výměny pod tempo tvůrce a působí líně
- hranice části plánuj podle začátku prvního slova ze zarovnání, pak vložku (kartu, B-roll, punch-in) přichyť na nejbližší střih A-rollu do 0,4 s (fundamentals cutting 13); vložka 2 až 3 snímky po střihu vypadá jako dvojitý střih
- vložka, která v originálu nese konkrétní materiál (okno se starými videi tvůrce), patří do ukázky jen se skutečným materiálem stejného významu; bez něj A-roll, nikdy náš obličej v cizí roli
- použij pravidla ze STYL.md: háček, první vložka po 8 až 13 s, 2 až 4 vložky, punch-in na jedné větě, limetka na klíčové slovo
- na šířku jsou titulky větší než na výšku (noske4: řádek 2,2x vyšší na 16:9)
- ověření přes agenta `overovac`: titulky čitelné, nic přes obličej, časování slov k hlasu, plochy bez skoků barvy

## Nástroje

Ve složce `nastroje/` tohoto skillu: `statistika.py`, `cetnosti.py`, `plate.py`, `strop_textu.py`, `titulky_mereni.py`, `fit_slova.py`,
`rozdil_fit.py`, `porovnej.py`, `zaber_metriky.py`, `n4_okno.py`, `osoba_sekvence.py`, `maska_osoby.swift`.
Spouštěj přes `$PY` z `~/.config/beyond-reels/env.sh`. Generátory kompozic jsou vždy na míru úseku (příklad: `inspirace-reels/noske4/nastroje/html_A.py`, `html_B.py`, `html_C.py`)

## Příklad: noske4

- práce a měření: `~/Documents/inspirace-reels/noske4/` (KOMPONENTY.md, STYL.md, srovnani/)
- kit: `~/Documents/beyond-reely/_moje/styly/noske4-styl/`
- ukázka: `~/Documents/beyond-reely/noske4-ukazka/`
