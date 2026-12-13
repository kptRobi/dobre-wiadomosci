# ADR-0009: Ranking popularności i anonimowe zliczanie zdarzeń

Status: Proponowana (wymóg Roberta: ranking jako Must; szczegóły do potwierdzenia)

## Kontekst
Robert chce, by po uruchomieniu apka pokazywała jako pierwsze te newsy, które najlepiej się „klikają”, i by ta widoczność rosła z popularnością. Wymaga to sygnału od użytkowników (wyświetlenia, kliknięcia, ewentualnie 👍/👎) zbieranego po stronie serwera, co zmienia założenie ADR-0004 (statyczny feed, brak statystyk).

## Decyzja (propozycja)
1. **Zdarzenia**: apka wysyła anonimowe zdarzenia `{id newsa, typ: wyświetlenie | klik | ocena}` w paczkach (batch), bez identyfikatora użytkownika, urządzenia ani reklamowego. Brak kont.
2. **Zbieranie**: mała funkcja serverless (np. Cloudflare Workers + KV/D1 lub Supabase) zwiększająca liczniki per news. Przechowujemy tylko agregaty. Dopuszczalna alternatywa: gotowa analityka (Firebase i podobne), jeśli prywatność i Data safety na to pozwolą.
3. **Ranking liczy kurator**, nie apka: przy każdym przebiegu pobiera agregaty, wylicza `rank_score` i zapisuje go w `feed.json` (opcjonalne pole, wersja kontraktu może zostać `1`, apka ignoruje brak pola). Apka tylko sortuje po `rank_score`, więc wszyscy widzą tę samą kolejność i logika jest w jednym miejscu.
4. **Wzór (do strojenia w M3/M5)**: `rank_score = jakość_LLM × świeżość × popularność`, gdzie popularność to wygładzony CTR (klik / wyświetlenia, z poprawką dla małych liczb, np. dolna granica przedziału Wilsona), a świeżość maleje z wiekiem newsa. Nowy news bez danych dostaje wartość startową z oceny kuratora.
5. **Zimny start**: do czasu zebrania danych ranking opiera się na ocenie jakości z LLM (kurator zwraca także liczbową ocenę „jak bardzo podnosi na duchu”) i świeżości. Część miejsc u góry rezerwujemy na eksplorację (nowe newsy), żeby dane mogły się w ogóle zebrać.
6. **Bramka jakości bez zmian**: ranking tylko układa kolejność newsów już zaakceptowanych przez kuratora (ADR-0006). Popularność nigdy nie wpuszcza do feedu niczego, czego LLM odrzucił.

## Konsekwencje
+ Realizuje cel „najlepsze na wierzch”; dane pomagają też stroić prompt i listę źródeł.
+ Logika w kuratorze, apka pozostaje prosta i działa offline na ostatnim feedzie.
− Wymaga małego backendu (utrzymanie, monitoring, koszt w darmowych limitach) i zmienia ADR-0004 (zob. R-10, R-17, R-18).
− Prywatność: nawet anonimowe zdarzenia trzeba uczciwie opisać w polityce prywatności i Data safety (do sprawdzenia, jak Play klasyfikuje takie dane); zgoda lub przełącznik „nie wysyłaj statystyk” do rozważenia (RODO).
− Ryzyko pętli popularności: clickbaitowe lub „słodkie” tytuły wygrywają kosztem wartościowych (R-17); stąd kryterium jakości w iloczynie, eksploracja i dodatkowa metryka (np. czas po kliknięciu, jeśli będzie dostępna).
− Ryzyko nadużyć: ktoś może sztucznie podbić liczniki (R-18); stąd limity zapytań, przycinanie wartości odstających i niewielka waga pojedynczego urządzenia.
− Opóźnienie: ranking odświeża się tak często jak feed (co ~6 h).

## Alternatywy
Ranking tylko lokalny (z historii użytkownika; nic nie widzimy), ranking wyłącznie z oceny LLM i świeżości (brak sygnału od ludzi), gotowa analityka zewnętrzna (mniej pracy, więcej zależności i pytań o prywatność).
