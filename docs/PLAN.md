# Dobre Newsy: plan pod Google Play

Cel: apka z newsami, które podnoszą na duchu (odkrycia, sukcesy, poprawy wskaźników, pomoc ludziom). Tytuł, krótki skrót, link do źródła. Polska i świat, po polsku, offline-first.

## Decyzje
| Obszar | Wybór | Dlaczego |
|---|---|---|
| Platforma | Natywny Android: Kotlin + Jetpack Compose | Najprostsza droga do Play, pełny offline, WorkManager. PWA/Capacitor odpada: przeglądarka nie pobierze RSS (CORS). |
| Dane w apce | Room (SQLite) jako jedyne źródło prawdy | UI czyta tylko z bazy, więc offline działa po pierwszej synchronizacji. |
| Kto decyduje, że news jest dobry | **Claude (LLM) w kuratorze poza telefonem** | Decyzja Roberta: ocenia myślący model, nie deterministyczny algorytm. Klucz API w GitHub Secret, nigdy w apce (wyciekłby z APK). |
| Kurator | Python, GitHub Actions co 6 h, publikacja `feed.json` na GitHub Pages | Zero własnego serwera; apka pobiera jeden statyczny plik. |
| Model | Tani (domyślnie `claude-haiku-5-5`, zmienna `CURATOR_MODEL`) | Klasyfikacja i krótkie streszczenie nie wymagają drogiego modelu; koszt rzędu 0,5 do 3 USD / mies. |
| Filtr słów kluczowych | Tylko jako wstępne weto przed LLM | Oszczędza tokeny na oczywistych negatywach. Nie decyduje o przyjęciu newsa. |
| Format feedu | `version: 1`, `items[]` (id, title, summary, url, source, region, lang, published), `sources[]` | Wersjonowany; apka odrzuca nowszą wersję i zostaje przy cache. |

## Kryterium LLM (konserwatywne)
Przechodzi tylko news wyraźnie podnoszący na duchu: konkretne odkrycie lub sukces, realna poprawa, pomoc, ratunek, odbudowa. Odpada wszystko negatywne, mieszane, neutralne, polityczne, reklamowe, poradnikowe i o ciężkich tematach. W razie wątpliwości: odrzuć. Model zwraca decyzję, krótkie uzasadnienie, polski tytuł i skrót (1-2 zdania, tylko z podanego tekstu). Brak odpowiedzi = brak publikacji.

## Ryzyka
- Jakość ocen: trzeba przejrzeć pierwsze przebiegi na prawdziwych feedach i ewentualnie poprawić prompt (`curator/llm.py`). Warto zebrać zbiór kilkudziesięciu etykietowanych newsów i mierzyć zgodność.
- Halucynacje w skrótach: ograniczone promptem (tylko z podanego tekstu) i krótkim skrótem; ekran „Źródła” informuje, że streszcza AI.
- Zmiany/blokady feedów: kurator toleruje padnięte źródła; lista w `curator/sources.json`.
- Koszt: sufit `--max-candidates` na przebieg, limit wydatków w Anthropic Console.
- Single point of failure: jeśli kurator przestanie działać, apka pokazuje ostatnie dane z cache.
- Polityki Google Play dla treści generowanych przez AI i prywatność: do sprawdzenia przed publikacją.

## Etapy
1. (zrobione) Prototyp filtra słów kluczowych (zastąpiony kuratorem LLM).
2. (zrobione w kodzie, do zweryfikowania) Kurator LLM + feed na Pages, szkielet apki, CI.
3. Pierwszy przebieg kuratora z kluczem, korekta źródeł i promptu.
4. Pierwszy build apki w CI, poprawki, test na urządzeniu.
5. UI: ulubione, szukanie, tryb ciemny (są w szkielecie), polish, ikona i grafiki.
6. Zamknięty test na Play, polityka prywatności, publikacja.

## Dokumentacja planistyczna
Szczegóły: [README dokumentacji](README.md): architektura C4, ADR-y, roadmapa, SWOT, rejestr ryzyk, lista funkcji (MoSCoW/RICE).
