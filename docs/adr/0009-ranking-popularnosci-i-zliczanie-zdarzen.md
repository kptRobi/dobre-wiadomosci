# ADR-0009: Ranking popularności i anonimowe zliczanie zdarzeń

Status: Proponowana (wymóg Roberta: ranking jako Must; szczegóły do potwierdzenia)

## Kontekst
Robert chce, by po uruchomieniu apka pokazywała jako pierwsze te newsy, które najlepiej się „klikają”, i by ta widoczność rosła z popularnością. Wymaga to sygnału od użytkowników (wyświetlenia, kliknięcia, ewentualnie 👍/👎) zbieranego po stronie serwera, co zmienia założenie ADR-0004 (statyczny feed, brak statystyk).

## Decyzja (propozycja)
1. **Zdarzenia**: apka wysyła anonimowe zdarzenia `{id newsa, typ: wyświetlenie | klik | ocena}` w paczkach (batch), bez identyfikatora użytkownika, urządzenia ani reklamowego. Brak kont.
2. **Zbieranie**: mała funkcja serverless (np. Cloudflare Workers + KV/D1 lub Supabase) zwiększająca liczniki per news. Przechowujemy tylko agregaty. Dopuszczalna alternatywa: gotowa analityka (Firebase i podobne), jeśli prywatność i Data safety na to pozwolą.
3. **Ranking liczy kurator**, nie apka: przy każdym przebiegu pobiera agregaty, wylicza `rank_score` i zapisuje go w `feed.json` (opcjonalne pole, wersja kontraktu może zostać `1`, apka ignoruje brak pola). Apka tylko sortuje po `rank_score`, więc wszyscy widzą tę samą kolejność i logika jest w jednym miejscu.
4. **Wzór (decyzja Roberta: 50/50 „specjalista” i „lud”; wagi do strojenia w M3/M5)**: `rank_score = (0,5 × W + 0,5 × L) × świeżość`, wszystko w skali 0 do 1.
   * **W (wartość, głos „specjalisty”)**: liczbowa ocena LLM „jak bardzo ta wiadomość podnosi na duchu i jest wartościowa”.
   * **L (głos „ludu”)**: wygładzony wynik z zachowań, np. dolna granica przedziału Wilsona dla CTR (klik / wyświetlenia), ewentualnie połączony z 👍/👎. Małe próbki ściągamy do wartości neutralnej (0,5), więc news bez danych jest oceniany głównie przez W.
   * **świeżość**: maleje z wiekiem newsa.
   * Wagi 0,5/0,5 to parametry kuratora (zmienne konfiguracji), nie kod apki. Przed uruchomieniem sprawdzamy na danych próbnych, czy suma dwóch głosów daje sensowny Top 10 (bez dominacji jednego źródła), i ewentualnie ograniczamy wpływ L tak, by news o bardzo niskim W nie mógł wypłynąć sam popularnością (dolny próg W).
5. **Zimny start**: do czasu zebrania danych L jest neutralne, więc ranking opiera się praktycznie na W (kurator zwraca liczbową ocenę „jak bardzo podnosi na duchu”) i świeżości. Część miejsc u góry rezerwujemy na eksplorację (nowe newsy), żeby dane mogły się w ogóle zebrać.
6. **Bramka jakości bez zmian**: ranking tylko układa kolejność newsów już zaakceptowanych przez kuratora (ADR-0006). Popularność nigdy nie wpuszcza do feedu niczego, czego LLM odrzucił.

## Konsekwencje
+ Realizuje cel „najlepsze na wierzch”; dane pomagają też stroić prompt i listę źródeł.
+ Logika w kuratorze, apka pozostaje prosta i działa offline na ostatnim feedzie.
− Wymaga małego backendu (utrzymanie, monitoring, koszt w darmowych limitach) i zmienia ADR-0004 (zob. R-10, R-17, R-18).
− Prywatność: nawet anonimowe zdarzenia trzeba uczciwie opisać w polityce prywatności i Data safety (do sprawdzenia, jak Play klasyfikuje takie dane); zgoda lub przełącznik „nie wysyłaj statystyk” do rozważenia (RODO).
− Ryzyko pętli popularności: clickbaitowe lub „słodkie” tytuły wygrywają kosztem wartościowych (R-17); stąd połowa wagi dla oceny LLM (50/50), dolny próg W, eksploracja i dodatkowa metryka (np. czas po kliknięciu, jeśli będzie dostępna).
− Ryzyko nadużyć: ktoś może sztucznie podbić liczniki (R-18); stąd limity zapytań, przycinanie wartości odstających i niewielka waga pojedynczego urządzenia.
− Opóźnienie: ranking odświeża się tak często jak feed (co ~6 h).

## Alternatywy
Ranking tylko lokalny (z historii użytkownika; nic nie widzimy), ranking wyłącznie z oceny LLM i świeżości (brak sygnału od ludzi), gotowa analityka zewnętrzna (mniej pracy, więcej zależności i pytań o prywatność).
