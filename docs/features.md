# Potencjalne funkcje i priorytetyzacja

Dwie metody uzupełniające się: **MoSCoW** (co jest konieczne do publikacji) i **RICE** (kolejność w obrębie Should/Could). Wartości RICE to szacunki robocze, nie dane.

RICE = (Reach × Impact × Confidence) / Effort, gdzie:
* Reach 1 do 10: jaka część użytkowników skorzysta (10 = prawie wszyscy),
* Impact: 0,25 minimalny, 0,5 mały, 1 średni, 2 duży, 3 ogromny,
* Confidence: pewność oszacowań,
* Effort: osobotygodnie (przy ~10 h/tydz. to wielokrotność kalendarzowa).

## Must (bez tego nie publikujemy)

| ID | Funkcja | Uzasadnienie | Status |
|---|---|---|---|
| F-01 | Lista newsów (tytuł, skrót, źródło, data), odświeżanie ręczne | Rdzeń produktu | Szkielet |
| F-02 | Offline-first (Room) i odświeżanie w tle (WorkManager) | Obietnica produktu | Szkielet |
| F-03 | Otwieranie źródła w Custom Tabs | Atrybucja, prawo (ADR-0008) | Szkielet |
| F-04 | Ekran „Źródła” z atrybucją i informacją „streszcza AI” | R-01, R-04, polityka Play | Szkielet |
| F-05 | Polityka prywatności, ikona, opisy sklepu | Wymóg Play | Szkic |
| F-13 | Zbiór etykietowany i ewaluacja jakości | R-02 | Brak |
| F-14 | Raport przebiegu kuratora i alarm „feed nieaktualny” | R-14, R-15 | Brak |
| F-23 | **Ranking popularności**: kolejność newsów: 50% ocena wartości przez LLM („specjalista”), 50% sygnał od użytkowników („lud”: CTR, 👍/👎), do tego świeżość (decyzja Roberta: Must) | Cel produktu „najlepsze na wierzch”, ADR-0009 | Brak |
| F-19 | **Anonimowe zliczanie zdarzeń** (wyświetlenie, klik, 👍/👎) przez mały endpoint; warunek F-23 | ADR-0009, R-07, R-18 | Brak |
| F-24 | Liczbowa ocena „jak bardzo podnosi na duchu” z kuratora (wartość startowa rankingu i zimny start) | Ranking bez danych | Brak |
| F-15 | Ekran pusty i błędu (pierwsze uruchomienie bez sieci) | Jakość na starcie | Do sprawdzenia |

## Should (zaplanowane na M5)

| ID | Funkcja | R | I | C | E | RICE |
|---|---|---|---|---|---|---|
| F-06 | Filtr regionu: Polska / Świat / Wszystko | 7 | 1 | 0,9 | 0,5 | 12,6 |
| F-08 | Udostępnianie newsa (link do źródła) | 6 | 1 | 0,9 | 0,5 | 10,8 |
| F-07 | Tryb ciemny / dynamiczne kolory (jest w szkielecie) | 7 | 0,5 | 1,0 | 0,5 | 7,0 |
| F-09 | Oznaczanie jako przeczytane | 6 | 0,5 | 0,9 | 0,5 | 5,4 |
| F-10 | Ulubione (jest w szkielecie) | 6 | 1 | 0,8 | 1 | 4,8 |
| F-11 | Szukanie (jest w szkielecie) | 5 | 1 | 0,8 | 1 | 4,0 |

## Could (po publikacji, wg RICE)

| ID | Funkcja | R | I | C | E | RICE | Uwaga |
|---|---|---|---|---|---|---|---|
| F-16 | Codzienne powiadomienie „dobra wiadomość dnia” (opcjonalne) | 6 | 2 | 0,6 | 2 | 3,6 | Wymaga zgody na powiadomienia; lokalne, bez serwera |
| F-17 | Kategorie / tematy (nauka, zdrowie, przyroda, ludzie) | 6 | 1 | 0,7 | 2 | 2,1 | Kurator dodaje pole `topic` (zmiana wersji feedu) |
| F-25 | Przełącznik „nie wysyłaj statystyk” w ustawieniach | 3 | 1 | 0,8 | 0,5 | 4,8 | Do rozważenia razem z polityką prywatności (RODO) |
| F-12 | „Zgłoś błąd w newsie” (mailto, bez backendu) | 3 | 2 | 0,7 | 0,5 | 8,4 | Tanie wsparcie R-04; **warto przesunąć do Should** |
| F-18 | Widżet ekranu głównego | 4 | 1 | 0,5 | 2 | 1,0 | |
| F-20 | Czytanie na głos (TTS) | 2 | 1 | 0,6 | 1,5 | 0,8 | Dostępność, systemowe TTS |
| F-21 | Angielski interfejs i wersja EN feedu | 3 | 1 | 0,5 | 2 | 0,75 | Zwiększa zasięg, podwaja koszt API |
| F-22 | Własne ilustracje (nie wydawców) | 5 | 1 | 0,3 | 4 | 0,4 | Koszt i jakość niepewne |

## Won't (na razie, świadomie)

| Funkcja | Powód |
|---|---|
| iOS | Nakład ~12 osobotygodni, RICE 0,4; feed jest niezależny od platformy, więc można wrócić później |
| Konta użytkowników i synchronizacja między urządzeniami | Zaprzecza ADR-0001/0004 i prywatności, wymaga backendu |
| Własne źródła dodawane przez użytkownika | Ryzyko prawne i jakościowe (R-01, R-08), RICE 0,17 |
| Komentarze, społeczność | Moderacja, polityki UGC w Play |
| Reklamy i płatności | Najpierw prawo do treści (R-01); decyzja po M9 |

> F-19 i F-23 były wcześniej w Could/„ostrożnie”; po decyzji Roberta z 2026-12-13 są Must i zależą od ADR-0009.

## Zasady priorytetyzacji

1. Najpierw to, co zdejmuje ryzyka krytyczne (R-01, R-06) i buduje zaufanie (R-02, R-04).
2. W obrębie Should/Could decyduje RICE, ale funkcje zbierające dane (F-19, F-25) mają osobny ADR (ADR-0009) i aktualizacji polityki prywatności.
3. Każda funkcja ma kryterium akceptacji w backlogu i test; nic nie wchodzi bez DoD z [roadmapy](roadmap.md).
4. Po publikacji priorytety korygujemy danymi: Android vitals, oceny w Play, opinie testerów.
