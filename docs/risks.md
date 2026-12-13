# Rejestr ryzyk

Skala: prawdopodobieństwo P (1 bardzo niskie … 5 bardzo wysokie) i wpływ I (1 znikomy … 5 krytyczny). Wynik = P × I. Poziom: ≥ 15 krytyczne, 8 do 14 istotne, ≤ 7 do obserwacji. Oceny to szacunki z 2026-12-12; zmieniamy je po każdej fazie. Wiersze posortowane malejąco wg wyniku.

| ID | Ryzyko | Kat. | P | I | Wynik | Mitygacja (zapobieganie) | Plan awaryjny | Wyzwalacz | Właściciel |
|---|---|---|---|---|---|---|---|---|---|
| R-01 | **Licencje i regulaminy feedów RSS**: część wydawców zabrania użycia komercyjnego lub agregacji; zarzut naruszenia praw autorskich | Prawne | 4 | 5 | **20** | Rejestr źródeł z werdyktem (B-06); pokazujemy tylko własny skrót + link (ADR-0008), atrybucja; prośby o zgodę (B-07); preferujemy źródła z jasną licencją; apka darmowa bez reklam w pierwszej wersji | Natychmiastowe usunięcie źródła z `sources.json` i feedu; procedura reakcji na zgłoszenie (kontakt w polityce prywatności) | Pismo od wydawcy; zapis w regulaminie | Robert |
| R-06 | **Polityki Google Play**: deklaracja treści AI, treści użytkowników/oceny treści, wymagania dla nowych kont (zamknięty test, weryfikacja tożsamości), odrzucenie lub zawieszenie apki | Platforma | 3 | 5 | **15** | Przeczytać aktualne polityki przed M6; deklarować użycie AI uczciwie; jasna atrybucja źródeł; brak treści wrażliwych (fail-closed); konto założyć wcześnie, test zacząć równolegle do M5 | Odwołanie z poprawkami; dystrybucja APK/F-Droid jako plan B | Odrzucenie, ostrzeżenie w Play Console | Robert |
| R-02 | **Jakość oceny LLM**: przepuszcza negatywne/neutralne lub odrzuca zbyt dużo | Produkt | 3 | 4 | **12** | Zbiór etykietowany i metryki (B-09), strojenie promptu (B-10), konserwatywny prompt, weto słownikowe | Zaostrzyć kryteria; ręczna „czarna lista” id; tymczasowo wstrzymać publikację | Próbka 50: > 5% nietrafionych | Robert |
| R-04 | **Halucynacje w skrótach i tłumaczeniach** (fałszywe fakty przypisane źródłu) | Produkt / prawne | 3 | 4 | **12** | Prompt „tylko z podanego tekstu”, krótki skrót, próbki jakości (cel ≤ 2%), oznaczenie „streszcza AI” na ekranie Źródła, link do oryginału na każdej karcie | Wycofanie newsa z feedu po zgłoszeniu; mechanizm „zgłoś błąd” (F-12) | Zgłoszenie użytkownika lub wynik próbki | Robert |
| R-11 | **Apka nigdy nie uruchomiona na urządzeniu**: błędy ukryte mimo zielonego CI | Techniczne | 4 | 3 | **12** | Lista kontrolna i test na ≥ 2 urządzeniach (B-13), test migracji Room (B-14), testy wewnętrzne w Play przed zamkniętym | Odłożenie funkcji Should; hotfix i staged rollout | Crash przy pierwszym teście | Robert |
| R-12 | **Bus factor / wypalenie**: jedna osoba, ograniczony czas, projekt zamiera | Organizacyjne | 3 | 4 | **12** | Małe kroki z kryteriami wyjścia, dokumentacja decyzji, automatyzacja (CI, harmonogram), stały rytm ≤ 1 h/tydz. w eksploatacji | Tryb „zamrożony”: kurator działa, apka bez nowych funkcji | Dwa tygodnie bez postępu | Robert |
| R-15 | **Harmonogram Actions przestaje działać**: tylko gałąź domyślna; w publicznych repo zaplanowane workflowy są wyłączane po okresie braku aktywności; zła domyślna gałąź | Operacyjne | 3 | 4 | **12** | B-01 (domyślna `main`), co kilka tygodni commit lub ręczny przebieg, alarm „feed starszy niż 24 h” (B-12), w apce informacja „ostatnia aktualizacja” | Ręczne uruchomienie workflow | Data `generated` w feedzie > 24 h | Robert |
| R-16 | **Niska adopcja**: brak użytkowników, brak testerów do zamkniętego testu | Rynkowe | 4 | 3 | **12** | Dystrybucja przez znajomych i społeczności, funkcja udostępniania (F-08), wyróżnik polskiej redakcji; rekrutacja testerów od M5 (B-22) | Ograniczenie ambicji: projekt jako portfolio/hobby, brak nacisku na wzrost | < 20 testerów w M7 | Robert |
| R-13 | **Wyciek klucza API** (logi, historia gita, publiczne repo) | Bezpieczeństwo | 2 | 5 | **10** | Klucz tylko w GitHub Secrets; skan historii przed upublicznieniem (B-03); osobny klucz z limitem; brak wypisywania nagłówków w logach | Natychmiastowa rotacja klucza w Console | Alert z Console lub skanera | Robert |
| R-09 | **Zależność od jednego dostawcy LLM**: wycofanie modelu, zmiana cen/limitów, przerwa w usłudze | Dostawca | 3 | 3 | **9** | Model w zmiennej `CURATOR_MODEL`, cienka warstwa `llm.py`, monitoring kosztu; testy z podstawionym „modelem” | Przełączenie na inny model/dostawcę; apka dalej pokazuje cache | E-mail o wycofaniu modelu; błędy 4xx | Robert |
| R-14 | **Za mało newsów, zwłaszcza polskich** (fail-closed + tylko 3 polskie źródła) | Produkt | 3 | 3 | **9** | Dodać polskie źródła (B-08), alarm „< N newsów / tydzień” (B-12), możliwość złagodzenia kryteriów po pomiarze | Informacja w apce o przerwie; więcej źródeł światowych tłumaczonych | < 5 newsów / tydz. | Robert |
| R-05 | **Źródła padają lub zmieniają format RSS** | Techniczne | 4 | 2 | **8** | Kurator toleruje awarie pojedynczych źródeł, raport przebiegu z liczbą błędów źródeł (B-12), przegląd co miesiąc | Podmiana lub usunięcie źródła | „BŁĄD źródła” 3 przebiegi z rzędu | Robert |
| R-07 | **Prywatność i zgodność (RODO, Data safety)**: niezgodność deklaracji z zachowaniem apki, brak kontaktu w polityce; od ADR-0009 także zbieranie anonimowych zdarzeń (ocena: wzrost prawdopodobieństwa) | Prawne | 3 | 4 | **12** | Apka bez kont, zdarzenia tylko anonimowe i zagregowane (ADR-0009), przełącznik „nie wysyłaj statystyk” (F-25); Data safety i polityka zgodne z kodem; polityka z kontaktem (B-18); przegląd bibliotek zależnych pod kątem zbierania danych | Poprawka deklaracji i wydanie | Zmiana biblioteki lub funkcji zbierającej dane | Robert |
| R-10 | **Adres feedu związany z GitHubem** (zmiana nazwy repo/konta, limity Pages, zmiana polityki) | Techniczne | 2 | 4 | **8** | Własna domena lub przekierowanie (B-23), adres feedu jako parametr buildu, nazwa repo zamrożona po publikacji | Wydanie apki z nowym adresem; stare wersje zostają na cache | Zmiana warunków GitHub | Robert |
| R-17 | **Pętla popularności**: ranking po CTR promuje clickbait i „słodkie” tytuły, spłaszcza treść, nowe newsy nie dostają szansy | Produkt | 3 | 3 | **9** | Popularność tylko układa kolejność już zaakceptowanych newsów (ADR-0006, ADR-0009); jakość i świeżość w iloczynie; miejsca na eksplorację; wygładzenie małych liczb; przegląd rankingu w próbce | Wyłączenie wagi popularności (flaga w kuratorze) | Top 10 zdominowany przez jedno źródło lub temat | Robert |
| R-18 | **Nadużycia endpointu zdarzeń**: sztuczne podbijanie liczników, spam, koszty serverless | Bezpieczeństwo | 3 | 2 | **6** | Limity zapytań, przycinanie odstających, mała waga pojedynczego urządzenia, brak danych osobowych w endpoincie, limity kosztów w usłudze | Reset liczników, blokada endpointu | Nienaturalny skok zliczeń | Robert |
| R-03 | **Przekroczenie kosztu API** (błąd pętli, wzrost liczby źródeł, droższy model) | Finansowe | 2 | 3 | **6** | Sufit `--max-candidates`, limit wydatków w Console, pamięć odrzuceń, miesięczny przegląd kosztu | Wstrzymanie workflow; obniżenie limitu | Koszt > 5 USD / mies. | Robert |
| R-08 | **Prompt injection z treści RSS** (zły wydawca lub atak manipuluje oceną) | Bezpieczeństwo | 2 | 3 | **6** | Treść jako dane, ścisły schemat odpowiedzi, brak narzędzi/akcji po stronie modelu (tylko klasyfikacja), testy (B-11), `trusted` tylko dla sprawdzonych źródeł | Usunięcie źródła, wycofanie newsa | Dziwna treść w próbce | Robert |

## Macierz (liczba ryzyk)

| P \ I | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| 5 | | | | |
| 4 | R-05 | R-11, R-16 | | R-01 |
| 3 | | R-09, R-14, R-17 | R-02, R-04, R-07, R-12, R-15 | R-06 |
| 2 | R-18 | R-03, R-08 | R-10 | R-13 |

## Proces

* Przegląd rejestru na zakończenie każdej fazy i kwartalnie w eksploatacji; nowe ryzyka dopisujemy z kolejnym numerem, zamknięte oznaczamy, nie usuwamy.
* Ryzyka krytyczne (R-01, R-06) mają zadania w backlogu P1 i są bramką wyjścia z M2 oraz M6.
* Zdarzenia (zgłoszenia, awarie) zapisujemy jako krótkie wpisy post-mortem w `docs/` (bez szukania winnych, z wnioskami).

> Uwaga: to nie jest porada prawna. Przed publikacją zasady R-01 i R-07 warto skonsultować z prawnikiem lub przynajmniej uważnie przeczytać regulaminy źródeł i aktualne polityki Play.
