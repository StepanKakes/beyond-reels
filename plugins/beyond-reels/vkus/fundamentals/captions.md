# Fundamentals: titulky

Jen to, co platí v každém stylu. Barva, písmo, velikost, počet slov, pozice, animace slov, efekty a vzhled citací určuje styl nebo klient, stejně jako jednotnost titulků v rámci videa.

1. **Titulek nastoupí 1 snímek před začátkem slova ve waveformu**, ne před časem z přepisu. [dohoda]
   - Proč: oko čte o chlup dřív, než ucho slyší. Čas z přepisu bývá o desítky ms vedle.
2. **Titulek je vidět aspoň 13 snímků**, pokud styl nemá změřené jinak (styl naučený z tvůrce má přednost, Noske drží jedno slovo 6 snímků). Kratší kus se spojí se sousedem ve větě, nikdy se nezahodí. [revize]
   - Kontrola: žádný viditelný titulek kratší než 13 snímků v datech titulků.
3. **Titulky jsou celé.** Slovo vypadne jen tehdy, když je ve stejnou chvíli velké v obraze (počítadlo, obří slovo, štítek). Logo ani malý popisek se nepočítá. [revize]
   - Kontrola: každé slovo přepisu mimo takové úseky je v nějakém titulku.
4. **Titulek nikdy přes obličej.** [revize]
   - Kontrola: `kontrola_renderu.py` po snímcích (Apple Vision).
5. **Titulek musí být čitelný proti ploše pod sebou.** Stejný tón jako plocha jen tehdy, když ho odděluje efekt (stín, obrys, záře, podklad). [dohoda]
   - Kontrola: kontrast textu proti okolí v renderu, `kontrola_renderu.py` hlásí nečitelný text.
