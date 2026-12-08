# Fundamentals: přepis

Platí pro každé video, styl i klienta. Značky jako v `cutting.md`: **[revize]**, **[dohoda]**, **[test]** = čeká na měření.

1. **Text a časy jsou dvě různé úlohy.** Text dává nejlepší model na přepis daného jazyka, časy slov forced aligner a hrany se nakonec přichytí na waveform. [dohoda]
   - Proč: modely na přepis časují slova hůř než aligner a ani aligner se netrefí na snímek.
   - **Text: whisper large-v3-turbo** (`$BR_WHISPER`) pro češtinu i angličtinu. Plný large-v3 je 3x pomalejší a lepší jen v silném šumu, parakeet a canary mají v češtině o 4 až 8 bodů horší chybovost slov. [měřeno 8. 12. 2026, `~/Documents/beyond-reely/_asr-test/vysledky.md`]
   - **Časy: MMS aligner nad hotovým textem** (`zarovnej.py`). Začátky slov do 50 ms u 60 až 77 % slov, vlastní časy whisperu jen 44 až 68 %. Na kvalitě textu skoro nezáleží. [měřeno]
   - **Konce slov má aligner slabší** (24 až 48 % do 50 ms, bývají o 45 až 90 ms dřív), proto se hrany střihu vždy dorovnávají podle waveformu. [měřeno]
2. **Přepisuje se jen tam, kde je hlas** (Silero VAD před přepisem). [měřeno]
   - Proč: whisper v tichu a hudbě vymýšlí text, změřeno „Titulky vytvořil JohnyX“ a „Hraje hudba“ na 20 s bez řeči. Silero VAD před přepisem to srazil na nulu a na řeč neměl vliv. [měřeno]
   - Kontrola: žádné slovo v úseku, kde detekce řeči nic nenašla. Věta opakovaná dvakrát za sebou se ověří proti waveformu a přepisu druhým modelem.
3. **Titulky a texty se dělají z přepisu hotového hlasu po střihu**, ne ze surového záběru. [revize]
   - Proč: po přestřihu se ztrácely opakované věty a titulky se posouvaly (C3086).
4. **Jména, značky a slang ze slovníku klienta** se předají modelu jako nápověda a po přepisu se opraví (CMJKN, Mekáč). Slova s nízkou jistotou se označí a ověří. [revize]
5. **Hrany slov pro střih nikdy z přepisu**, vždy z waveformu (viz `cutting.md`). [revize]
