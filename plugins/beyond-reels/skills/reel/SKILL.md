---
name: reel
description: Výroba reelu od surového videa po hotové video jedním průchodem, bez schvalování. Použij, když někdo chce udělat reel, edit, případovku, rozbor podnikatele, klientský příběh nebo motion grafiku do reelu, napíše /reel, "udělej reel", "střihni to", "jako mason / noske / matt gray / lumitris / nathan / caspar / soowei", chce YouTube edit nebo intro videa, nebo pošle video a chce z něj reel nebo YouTube video. Zjistí jen styl a zdroj, zbytek odvodí z videa, sám vymyslí a vybere grafiku, postaví kompozici v HyperFrames, zkontroluje ji a odevzdá hotové video s revizní stránkou jen pro případné opravy.
---

# /reel: video dovnitř, hotové video ven

Cíl je hotové video, které uživatel nemusí schvalovat ani opravovat. Uživatele se neptej na nic, co jde odvodit z videa, briefu nebo stylu, a nic mu nedávej k výběru. Rozhodnutí dělej sám podle `vkus/fundamentals/creativity.md`.

Každý příkaz v Bash začni `source ~/.config/beyond-reels/env.sh &&`. Když soubor chybí nebo v něm není funkce `revize` (starší instalace), spusť
`zsh <složka pluginu>/scripts/setup.sh` (složka pluginu = dvě úrovně nad tímto SKILL.md) a pokračuj.
Proměnné: `$BR_PROSTOR` (styly a nástroje pluginu), `$BR_MOJE` (složka uživatele: značka, vkus, vlastní styly), `$PY` (Python), `hf` (funkce, HyperFrames v pevné verzi),
`revize` (funkce, lokální revizní stránka), `$BR_WHISPER` (model přepisů), `$BR_PLUGIN` (plugin).

Než začneš, přečti `$BR_PLUGIN/vkus/pravidla.md` a všechny soubory v `$BR_PLUGIN/vkus/fundamentals/`, `$BR_MOJE/vkus.md` a verdikty (`revize list verdikty`). Platí bez připomínání, přednost má `vkus.md` a verdikty.
Ve zvoleném stylu pak jeho skill (`styl-mason`, `styl-noske`, `styl-matt-gray`, `styl-lumitris`, `styl-nathan`, `styl-caspar`, `styl-soowei`), u vlastního stylu skill `styl-<jmeno>` z `~/.claude/skills`.
Barvy a písma dosadí do projektu `novy_reel.sh` podle `$BR_MOJE/znacka.json`. Když žádná značka není a uživatel ještě neprošel `/beyond-reels:zacatek`, nabídni mu ho jednou větou.

Jak pracovat a dělit práci mezi agenty a modely: `$BR_PLUGIN/vkus/prace.md` (přečti na začátku). Krátce: Mac měří první
(`souhrn_videa.py`, `kontrola_renderu.py`, whisper, ebur128), oči deleguj agentovi `beyond-reels:overovac` (Sonnet) a rozbory
referencí agentovi `beyond-reels:rozbor` (Sonnet), hledání vestavěnému Explore (Haiku). Kód kompozice, texty a návrhy piš sám.
Zvuk nikdy nepřehrávej nahlas.

## 1. Zadání (jen co nejde odvodit)

Potřebuješ jen **zdrojové video** a **styl**. Když styl v zadání chybí a uživatel nemá výchozí styl v `$BR_MOJE/vkus.md`, zeptej se jednou otázkou
(AskUserQuestion): Mason, Noske, Matt Gray, Lumitris, Nathan, Caspar, SooWei nebo vlastní styl ze `$BR_STYLY/<jmeno>-styl`. Nic dalšího se neptej.

Zbytek odvoď sám a zapiš do `brief.json` (`{styl, format, typ, delka, cta, zdroje, tema, osoba, odkazy, hook, poznamky}`):
- **formát** ze stylu (SooWei 16:9 1920x1080, ostatní 4:3 1920x1440), **typ** a **téma** z přepisu
- **délka** podle obsahu: nejlepší pokusy celých myšlenek, nic nenatahovat
- **CTA** jen když ho mluvčí sám řekne, jinak bez CTA
- **hook** z nejsilnější věty materiálu, **osoba a odkazy** z toho, co zaznělo v zadání; o cizí osobě dohledej veřejné zdroje sám
Co opravdu nejde zjistit (třeba chybí záběry, které styl nutně potřebuje), vyřeš tím, co máš, a napiš to do poznámky k hotovému videu.

## 2. Projekt

`zsh $BR_PLUGIN/scripts/novy_reel.sh <styl> <nazev>` vytvoří `$BR_REELY/<nazev>` (u Masona se šablonou `src/reel.html`
a sdíleným jádrem kitů, `tools/jadro.sh --stav` ukáže verze). Brief ulož do projektu. Pracovní soubory zdroje do `zdroj/`.

## 3. Text a střih

1. Přepis jen z úseků s řečí (`vkus/fundamentals/transcription.md`): `whisper-cli -m $BR_WHISPER -l <jazyk videa, výchozí cs> -ml 1 -ojf -f zdroj/zvuk.wav` (zvuk z videa jako 16 kHz mono). Whisper komolí jména, ověř je z briefu.
2. Scénář: vyber nejlepší pokusy, ticho a přemýšlení pryč. Délku řeš výběrem, nikdy vystřižením vět ze středu myšlenky. Citace celé.
3. Hlas celé nahrávky zpracuj HNED, před střihem (`vkus/fundamentals/audio.md`): čistá stopa celého zdroje `zdroj/zdroj_hlas48.wav`
   (PCM přímo ze zdroje, 48 kHz mono, bez filtrů), pak `$PY $BR_PROSTOR/tools/studio-hlas/studio_hlas.py zdroj/zdroj_hlas48.wav zdroj/zdroj_studio.wav`
   s přepínačem `--podcast` (ozvěna místnosti, výchozí volba pro talking head).
4. Střih: `zdroj/kusy.json` = `[{"text": "...", "kusy": [[od, do], ...]}]` v sekundách zdroje (formát, který čte `kontrola_strihu.py`). Hrany na celé snímky zdroje do nejtiššího místa,
   pak `$PY $BR_PROSTOR/tools/kontrola_strihu.py zdroj/zdroj_studio.wav zdroj/kusy.json` (na zpracovaném hlasu, ne syrovém), opakuj, dokud nehlásí 0 podezřelých hran.
   Pohled do kamery změř, neodhaduj (`kontrola_pohledu.py`, viz `vkus/fundamentals/cutting.md` bod 10): úseky mimo kameru se pokryjí B-rollem nebo grafikou.
5. Z kusů vyřízni obraz `assets/media/aroll.mp4` (reel 1920x1440, YouTube 1920x1080 nebo 4:3 zdroj ořezaný v kompozici `object-fit: cover`; fps 30 až po spojení)
   a hlas `zdroj/hlas_studio.wav` ze `zdroj_studio.wav` (stejné hrany, žádné další zpracování).
6. Časy slov: oprav text (čísla jako číslice) a `$PY $BR_PROSTOR/tools/zarovnej.py zdroj/hlas_studio.wav zdroj/text.txt zdroj/slova.json`,
   pak `assets/media/slova_REEL.json` = `{"slova": [{"w","t","e"}], "delka": D}`. Po přestavbě ověř whisperem, že žádné slovo není useknuté.

## 4. Plán (rozhoduješ sám)

Postup v `vkus/fundamentals/creativity.md`. Napiš `PLAN.md` pro dohledatelnost, nikomu ho nedávej ke schválení. Pro každou větu: čas, věta,
**role** (nese pointu, vysvětluje, přechází, uzavírá), nosič. Ke klíčovým větám si vymysli víc směrů a vyber nejlepší:
- obměna komponenty z knihovny (`$BR_PROSTOR/knihovna/*.json`, popisy ve skillu stylu)
- nová varianta v jazyce stylu
- B-roll nebo záběr z `$BR_BROLLS/KATALOG.md`, vlastní videa osoby, logo značky

Ke každé vybrané věci napiš jednou větou, proč stojí právě na téhle větě (test vazby). Pak plán projdi očima kritika
(sedí k větě a ke stylu, neopakuje se pořád stejný nosič, žádná metafora nenese celou pasáž místo obsahu) a slabá místa přepracuj.

## 5. Stavba (Mason a obecně kity na jádře)

- `src/reel.html` ze šablony: scény jako `.sc` přepínané `sc("id", T(i), T(j))`, časy **jen přes slova** `T(i)` a `E(i)`, nikdy sekundy natvrdo.
- Komponenty z jádra (`js/mason-kit.js` MK, `js/beyond-nove.js` BN, `js/elaine-kit.js` EK), popis API ve skillu `styl-mason`.
- Pohyb přes změřené křivky: `MK.prijezd` (nástup posunem nebo z 1,25x), `MK.odjezd` (zrychluje do střihu), `MK.svih` (švih mezi scénami
  bez záblesku), `MK.kameraSkok`, v libovolném `MK.tw` stačí `{ ease: "softLand" }` a délka se doplní. Žádný pop z nuly.
- Titulky se tvoří samy (BN.titulkyZeSlov v šabloně). Do `BEZ` jen slova, která jsou ve stejnou chvíli velká v obraze.
- SFX zapisuj v kompozici u každé změny v obraze do pole a vypiš je (nebo veď paralelně `zdroj/sfx.json`), ať zvuk sedí na obraz.
- Zvuk: `zdroj/mix.json` podle hlavičky `$BR_PROSTOR/tools/mix.py` (hlas, citace, hudba z `$BR_HUDBA/katalog.json`, SFX; když je katalog prázdný, mix bez hudby a napiš to do poznámky k hotovému videu) a
  `$PY $BR_PROSTOR/tools/mix.py zdroj/mix.json` > `assets/media/mix.wav`.
- `node build.mjs reel && hf check . --no-contrast` musí projít (font HN přes `var(--mk-sans)`, žádné záporné z-index).

## 6. Kontrola klíčových snímků (před renderem, interně)

Vyfoť klíčové časy (`hf snapshot . --at t1,t2,...`). Agent `beyond-reels:overovac` je porovná s PLAN.md a skillem stylu
a vrátí jen text: co nesedí, s časem. Oprav a opakuj jen u změněných míst. Uživatel nic neschvaluje, render jde hned, jak snímky projdou.

## 7. Kontrola a render

1. Nejdřív měří Mac: `$PY $BR_PROSTOR/tools/kontrola_renderu.py renders/<nazev>-v<N>-final.mp4 --texty zdroj/titulky.txt`
   (text přes obličej, u okraje, přes text, nečitelný, chybějící titulky). Co hlásí, oprav. Teprve potom oči:
   rychlé náhledy jen změněných úseků (`hf snapshot`, kontaktní arch) prohlédne agent `beyond-reels:overovac` s tímto seznamem:
   titulky čitelné, ne přes obličej, ne tmavé přes tmavou plochu; nic přes obličej; text nepřekrývá text; značky logem;
   mluvčí jen při pohledu do kamery; nic, co styl nepoužívá; každá scéna má nosič.
2. Titulky: každé slovo mimo `BEZ` je v titulku a žádný titulek není kratší než 13 sn. (konzole hlásí kratší).
3. Render: `hf render . --output renders/<nazev>-v<N>.mp4 --workers 3`, jen plná kvalita. Skupiny, které zoomují nebo posouvají text, mají `will-change: transform` (vkus/fundamentals/motion.md). Při renderu úseku nastav délku kompozice
   a `HF_VIDEO_COVERAGE_THRESHOLD=0`.
4. Zvuk do videa: render ztratí asi 0,7 dB, proto nakonec vlož přesný mix
   `ffmpeg -i renders/<nazev>-v<N>.mp4 -i assets/media/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart renders/<nazev>-v<N>-final.mp4`
   a ověř `-14 LUFS` (`ffmpeg -i ... -af ebur128=peak=true -f null -`). Ven jde jen `-final`.

## 8. Odevzdání a učení

Uživatel dostane hotové `-final` video a krátkou poznámku (co jsi odvodil, co chybělo). Video nahraj i na revizní stránku (skill `revize`)
jen jako místo pro případné opravy, nežádej o schválení. Každá oprava od uživatele je selhání: oprav ji, a co se z ní dá zobecnit,
zapiš ke stylu (skill `styl-*`, sekce zvyklostí) nebo do `$BR_MOJE/vkus.md`, aby se neopakovala. Povedené nové komponenty navrhni
do knihovny (skill `revize`, část Knihovna).
