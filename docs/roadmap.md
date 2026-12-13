# Roadmapa i backlog

Podejście: iteracje z jasnymi **kryteriami wyjścia** z każdej fazy (stage-gate), praca w małych PR-ach, backlog priorytetyzowany wg [features.md](features.md) i [risks.md](risks.md). Najpierw rozbrajamy największe ryzyka (R-01 licencje, R-11 apka niesprawdzona, R-02 jakość), dopiero potem polerujemy.

Szacunki w „dniach roboczych” (dr) dla jednej osoby, ~10 h tygodniowo, więc kalendarz jest rozciągnięty; terminy są orientacyjne i liczone od startu fazy, a nie od daty. Nie ma tu zobowiązań kalendarzowych: Robert ustala tempo.

## Definition of Done (dla każdego zadania)

* Zmiana w PR, CI zielone (testy Python, `:core:test`, build apki).
* Testy dla nowej logiki; brak sekretów w kodzie i logach.
* Zaktualizowana dokumentacja, jeśli zmieniła się decyzja (ADR) lub ryzyko.
* Dla zmian w apce: sprawdzone na prawdziwym urządzeniu lub emulatorze.

## Fazy i kamienie milowe

| Faza | Kamień milowy | Cel | Kryteria wyjścia | Szac. |
|---|---|---|---|---|
| 0 | M0 Fundament | Repo, CI, szkielet, dokumentacja | **Zrobione**: PR #1, ten pakiet dokumentów | 0 |
| 1 | M1 Feed żyje | Pierwszy realny przebieg kuratora | Gałąź domyślna `main`; repo publiczne (ADR-0007) lub inny plan Pages; sekret ustawiony, limit w Console; `feed.json` dostępny pod adresem Pages; log bez błędów krytycznych; zapisany koszt przebiegu | 2 dr |
| 2 | M2 Źródła i prawo | Zweryfikowana i legalna lista źródeł | Każde z 12 źródeł ma wpis w rejestrze (adres działa, regulamin/licencja sprawdzone, werdykt: tak/nie/pytać); źródła z „nie” usunięte; ≥ 3 polskie źródła działające; dopisane brakujące polskie | 4 dr |
| 3 | M3 Jakość treści | Zmierzona jakość oceny | Zbiór ≥ 100 oznaczonych przykładów (ręcznie przez Roberta); skrypt ewaluacji (precyzja, czułość, fałszywe weto); precyzja ≥ 95% na zbiorze; odsetek halucynacji w skrótach ≤ 2% w próbce 50; decyzja o modelu na podstawie liczb | 6 dr |
| 4 | M4 Apka działa | Pierwszy test na urządzeniu | APK uruchomiony na ≥ 2 telefonach (różne wersje Androida); sync, offline, odświeżanie w tle, otwieranie linków sprawdzone wg listy kontrolnej; brak crashy w 3 dniach użycia; naprawione błędy blokujące | 5 dr |
| 4b | M4b Ranking i zdarzenia | Zbieranie anonimowych zdarzeń i ranking popularności (Must, ADR-0009) | ADR-0009 przyjęty (po decyzji o prywatności); endpoint zdarzeń działa i ma limity; apka wysyła paczki zdarzeń, kurator wylicza `rank_score` i zapisuje go w feedzie; zimny start działa na ocenie LLM i świeżości; test odporności na nadużycia; polityka prywatności i Data safety zaktualizowane | 7 dr |
| 5 | M5 Produkt | UI, tożsamość, funkcje Should | Ikona i nazwa (sprawdzona dostępność w Play), ekran pusty/błędu, tryb ciemny, ulubione, szukanie, filtr regionu, udostępnianie; ocena dostępności (rozmiary czcionek, kontrast, TalkBack); `isMinifyEnabled` przetestowane | 8 dr |
| 6 | M6 Gotowość do Play | Komplet wymagań sklepu | Konto deweloperskie, polityka prywatności pod publicznym URL z kontaktem, Data safety, ankieta treści, deklaracja treści AI, grafiki i opisy PL, podpisany AAB (Play App Signing), plan zamkniętego testu | 5 dr |
| 7 | M7 Zamknięty test | Wymagany test z testerami | Wymagana liczba testerów przez wymagany czas (sprawdzić aktualne zasady dla nowych kont osobistych); zebrany feedback; poprawki | ~3 tyg. kalendarz |
| 8 | M8 Publikacja | Wydanie produkcyjne | Zatwierdzenie przez Play; staged rollout 10% → 100%; monitoring Android vitals i kosztu | 2 dr |
| 9 | M9 Eksploatacja | Stabilny rytm | Cotygodniowy przegląd (≤ 1 h): koszt, liczba newsów, błędy źródeł, próbka jakości; kwartalny przegląd ryzyk i SWOT | ciągle |

Ścieżka krytyczna: M1 → M2 → M3 → M4 → M4b → M6 → M7 → M8 (ranking jest Must, więc M4b jest przed publikacją; zdarzenia trzeba też zebrać w zamkniętym teście, by ranking miał dane na starcie). M5 może iść równolegle do M2/M3, bo apka potrzebuje tylko kontraktu feedu.

## Backlog (priorytet: P1 najwyższy)

| ID | Zadanie | Faza | Prio | Ryzyko | Kryterium akceptacji |
|---|---|---|---|---|---|
| B-01 | Ustaw `main` jako domyślną gałąź | M1 | P1 | R-15 | Harmonogram `curate.yml` uruchamia się sam |
| B-02 | Decyzja: repo publiczne czy inna droga Pages (ADR-0007) | M1 | P1 | R-10 | ADR zmieniony na „Przyjęta” |
| B-03 | Przegląd historii repo pod kątem sekretów przed upublicznieniem | M1 | P1 | R-13 | Skan (np. gitleaks) bez trafień |
| B-04 | Dodaj sekret API i limit wydatków | M1 | P1 | R-03, R-13 | Przebieg kończy się sukcesem |
| B-05 | Pierwszy przebieg, przegląd logu i feedu | M1 | P1 | R-05 | Feed opublikowany, koszt zanotowany |
| B-06 | Rejestr źródeł: adres, regulamin, licencja, werdykt | M2 | P1 | R-01 | Tabela w `docs/sources.md` uzupełniona dla wszystkich |
| B-07 | Kontakt z wydawcami o zgodę, gdy regulamin niejasny | M2 | P2 | R-01 | Odpowiedzi zapisane w rejestrze |
| B-08 | Dołożyć polskie źródła pozytywne | M2 | P2 | R-14 | ≥ 3 działające polskie źródła |
| B-09 | Zbiór etykietowany + skrypt ewaluacji | M3 | P1 | R-02 | Raport metryk w CI lub lokalnie |
| B-10 | Strojenie promptu i porównanie modeli | M3 | P2 | R-02, R-03 | Wybór modelu uzasadniony liczbami |
| B-11 | Test odporności na prompt injection (przykłady złośliwych opisów) | M3 | P2 | R-08 | Testy w `curator/tests` |
| B-12 | Raport przebiegu kuratora (liczby, koszt, awarie) w podsumowaniu Actions + alarm przy zbyt chudym feedzie | M3 | P2 | R-14, R-15 | Podsumowanie widoczne po każdym przebiegu |
| B-13 | Lista kontrolna testu na urządzeniu i test | M4 | P1 | R-11 | Lista przejęta, błędy w backlogu |
| B-14 | Test migracji Room i pierwszego uruchomienia offline | M4 | P2 | R-11 | Test automatyczny |
| B-15 | Ikona, nazwa, grafiki sklepu | M5 | P1 | R-06 | Zasoby w repo |
| B-16 | Filtr regionu, szukanie, ulubione, przeczytane, udostępnianie | M5 | P2 | – | Zgodnie z features.md |
| B-17 | Dostępność (TalkBack, kontrast, skalowanie tekstu) | M5 | P2 | R-06 | Lista kontrolna przejęta |
| B-18 | Polityka prywatności: kontakt, treść zgodna z Data safety | M6 | P1 | R-07 | URL publiczny, zgodny z apką |
| B-19 | Konto deweloperskie, weryfikacja tożsamości | M6 | P1 | R-06 | Konto aktywne |
| B-20 | Deklaracja treści AI i ankieta oceny treści | M6 | P1 | R-06 | Formularze wypełnione |
| B-21 | Podpisany AAB i test instalacji z Play (testy wewnętrzne) | M6 | P1 | R-11 | AAB zainstalowany ze sklepu |
| B-22 | Rekrutacja testerów do zamkniętego testu | M7 | P1 | R-16 | Wymagana liczba osób dołączyła |
| B-24 | Decyzja Roberta o ADR-0009: zakres zbieranych zdarzeń, zgoda/przełącznik, dostawca (własna funkcja serverless czy gotowa analityka) | M4b | P1 | R-07 | ADR przyjęty |
| B-25 | Endpoint zliczający zdarzenia (batch, limity zapytań, brak danych osobowych) | M4b | P1 | R-18 | Testy obciążeniowe i nadużyć |
| B-26 | Apka: wysyłanie paczek zdarzeń (wyświetlenie, klik, 👍/👎), przełącznik prywatności | M4b | P1 | R-07 | Test na urządzeniu, zgodność z Data safety |
| B-27 | Kurator: pobranie agregatów, `rank_score`, ocena liczbowa z LLM, eksploracja | M4b | P1 | R-17 | Testy z danymi syntetycznymi; podgląd Top 10 w raporcie |
| B-28 | Apka: sortowanie po `rank_score` z zachowaniem kolejności offline | M4b | P1 | R-11 | Test migracji Room i sortowania |
| B-29 | ADR-0010: grupowanie wydarzeń z ≥ 2 źródeł (odkrywanie, np. GDELT po sprawdzeniu warunków) i respektowanie robots.txt/TDMRep | M2 | P1 | R-01, R-19 | Test na próbce: każde wydarzenie ma ≥ 2 niezależnych wydawców |
| B-30 | Kurator: ekstrakcja faktów, pisanie własnego tekstu, przebieg weryfikujący (fail-closed) | M3 | P1 | R-04, R-21 | Zbiór testowy: ≤ 2% zdań bez pokrycia w źródłach |
| B-31 | Karta newsa: „Napisane przez AI”, lista źródeł z linkami, „Zgłoś błąd”; procedura sprostowań | M6 | P1 | R-06, R-21 | Zgodne z Play i AI Act art. 50 (do potwierdzenia) |
| B-23 | Własna domena dla feedu lub przekierowanie | po M8 | P3 | R-10 | Adres w apce niezależny od GitHuba |

## Ryzyka planu

Nowa niewiadoma to M4b: wymóg rankingu dodaje backend i zbieranie danych, więc wydłuża drogę do publikacji i wymaga aktualizacji polityki prywatności (R-07, R-17, R-18). Największa niewiadoma to M7 (wymagania zamkniętego testu dla nowych kont osobistych i rekrutacja testerów): zaczynamy ją wcześniej, równolegle z M5. Kolejna to M2 (odpowiedzi wydawców mogą zawęzić listę źródeł i zmienić zakres treści).
