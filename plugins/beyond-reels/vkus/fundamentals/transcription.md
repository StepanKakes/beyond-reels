# Fundamentals: přepis

Platí pro každé video, styl i klienta. Značky jako v `cutting.md`: **[revize]**, **[dohoda]**, **[test]** = čeká na měření.

1. **Text a časy jsou dvě různé úlohy.** Text dává nejlepší model na přepis daného jazyka, časy slov forced aligner a hrany se nakonec přichytí na waveform. [dohoda]
   - Proč: modely na přepis časují slova hůř než aligner a ani aligner se netrefí na snímek.
   - Který model a který aligner je nejlepší pro češtinu a angličtinu, rozhodne test na našich záběrech. [test]
2. **Přepisuje se jen tam, kde je hlas** (detekce řeči před přepisem). [dohoda]
   - Proč: whisper v tichu a hudbě vymýšlí text, typicky „Titulky vytvořil…“ nebo opakuje poslední větu.
   - Kontrola: žádné slovo v úseku, kde detekce řeči nic nenašla. Věta opakovaná dvakrát za sebou se ověří proti waveformu a přepisu druhým modelem.
3. **Titulky a texty se dělají z přepisu hotového hlasu po střihu**, ne ze surového záběru. [revize]
   - Proč: po přestřihu se ztrácely opakované věty a titulky se posouvaly (C3086).
4. **Jména, značky a slang ze slovníku klienta** se předají modelu jako nápověda a po přepisu se opraví (CMJKN, Mekáč). Slova s nízkou jistotou se označí a ověří. [revize]
5. **Hrany slov pro střih nikdy z přepisu**, vždy z waveformu (viz `cutting.md`). [revize]
