# Analiza SWOT

Stan na 2026-12-12. Oceny to hipotezy do zweryfikowania w fazach M1 do M3, nie pomiary. Czynniki wewnętrzne (S, W) dotyczą projektu, zewnętrzne (O, T) rynku i otoczenia.

## Macierz

| | Pomaga | Przeszkadza |
|---|---|---|
| **Wewnętrzne** | **S: Mocne strony**<br/>S1. Wyraźna, prosta obietnica produktu (tylko dobre newsy po polsku).<br/>S2. Ocena przez LLM zamiast słów kluczowych: wyższa jakość i elastyczne kryteria.<br/>S3. Niski koszt stały (szac. 0,5 do 3 USD / mies., 0 zł hostingu).<br/>S4. Architektura odporna na awarie (offline, cache, fail-closed) i prywatna z założenia (brak kont, brak kluczy w apce).<br/>S5. Gotowy szkielet, CI, testy, dokumentacja decyzji.<br/>S6. Mały zespół = szybkie decyzje. | **W: Słabe strony**<br/>W1. Nic nie uruchomione na żywo: brak przebiegu z kluczem, apka niesprawdzona na urządzeniu.<br/>W2. Jedna osoba (bus factor, ograniczony czas).<br/>W3. Brak własnej treści: pełna zależność od cudzych feedów.<br/>W4. Brak zbioru etykietowanego, więc jakość nie jest zmierzona.<br/>W5. Brak marki, grafik i zasobów marketingowych.<br/>W6. Konfiguracja repo (domyślna gałąź, prywatne repo) blokuje harmonogram i Pages. |
| **Zewnętrzne** | **O: Szanse**<br/>O1. Znużenie negatywnymi wiadomościami („doomscrolling”), rosnące zainteresowanie digital wellbeing.<br/>O2. Mało polskojęzycznych aplikacji tego typu.<br/>O3. Tanie, dobre modele językowe: tłumaczenie i streszczenie niemal za darmo.<br/>O4. Możliwość współpracy z wydawcami i organizacjami pozytywnymi (ruch w zamian za widoczność).<br/>O5. Rozszerzenia: powiadomienie dnia, widget, wersje językowe, iOS.<br/>O6. Darmowa dystrybucja przez Play i udostępnianie między ludźmi. | **T: Zagrożenia**<br/>T1. Prawo autorskie i regulaminy feedów (komercyjne użycie, agregacja).<br/>T2. Polityki Google Play: treści generowane przez AI, wymagania dla nowych kont (zamknięty test).<br/>T3. Zmiany u dostawców: modele wycofywane, ceny API, limity GitHub (Pages, Actions).<br/>T4. Wydawcy mogą zablokować lub zmienić RSS.<br/>T5. Konkurencja: agregatory dobrych newsów i duże apki newsowe z trybami „pozytywnymi”.<br/>T6. Trudne pozyskanie użytkowników bez budżetu na promocję.<br/>T7. Halucynacje AI mogą podważyć zaufanie.<br/>T8. Ranking po popularności może promować clickbait; zbieranie zdarzeń podnosi wymagania prywatności. |

## Wnioski strategiczne (TOWS)

| Strategia | Działanie | Odnośnik |
|---|---|---|
| SO (użyj mocnych stron do szans) | Wykorzystaj niski koszt i jakość oceny, by dodać wyróżnik: polska redakcja dobrych newsów z wyraźnym „dlaczego to dobra wiadomość” i szybkim udostępnianiem. | features F-06, F-08 |
| WO (użyj szans do usunięcia słabości) | Współpraca z wydawcami (O4) zdejmuje ryzyko licencyjne (W3, T1) i daje pozycje polskich źródeł. Zbiór etykietowany buduj z pomocą społeczności testerów. | B-07, B-09 |
| ST (mocne strony kontra zagrożenia) | Fail-closed, atrybucja i tylko skrót + link ograniczają ryzyko prawne i halucynacji. Warstwa `llm.py` ułatwia zmianę dostawcy (T3). | ADR-0006, ADR-0008 |
| ST (dodatek) | Ranking popularności (Must) ograniczamy bramką jakości LLM i eksploracją, a zdarzenia zbieramy anonimowo i w formie zagregowanej. | ADR-0009, R-17 |
| WT (unikaj i minimalizuj) | Szybko zrób brakujące uruchomienia (W1) i usuń blokady repo (W6), zanim zainwestujesz w UI. Zaplanuj dystrybucję przez znajomych i społeczności, nie reklamę (T6). Dokumentuj procedury, by zmniejszyć bus factor (W2). | roadmapa M1, M4 |

## Co zmienia plan

* Największy wpływ mają **W1, W6 i T1**. Dlatego kolejność: M1 (feed żyje), M2 (źródła i prawo), dopiero potem polish.
* Jeśli odpowiedzi wydawców będą odmowne, pozycjonowanie przesuwamy na źródła z jasną licencją i polskie instytucje (np. nauka, samorządy), a nie na masowy przegląd mediów.
* Przegląd SWOT: przy każdym kamieniu milowym i co kwartał w eksploatacji.
