# ADR-0010: Wersja 1 publikuje wyłącznie własne teksty AI napisane z min. 2 źródeł

Status: Przyjęta (decyzja Roberta z 2026-12-13); szczegóły do strojenia w M3

## Kontekst
[Przegląd prawny](../legal/przeglad-prawny.md) pokazał, że większość źródeł RSS nie ma zgody na użycie komercyjne (R-01), a skrót cudzego tytułu i opisu (ADR-0008) nadal ociera się o prawo autorskie, prawo pokrewne wydawców i regulaminy. Prawo nie chroni samych faktów, więc najdalej od cudzego wyrażenia jest tekst napisany od nowa z faktów potwierdzonych w kilku źródłach.

## Decyzja
Pierwsza wersja publikuje **wyłącznie własne teksty napisane przez AI na podstawie co najmniej dwóch niezależnych źródeł**. Nie pokazujemy skrótu, tytułu ani opisu z jednego źródła.

1. **Odkrywanie**: kandydaci z kanałów i otwartych baz (np. GDELT, zgodnie z ich warunkami), zgrupowani w „wydarzenia” (ten sam fakt, ≥ 2 różne domeny, różni wydawcy, nie kopie tej samej depeszy).
2. **Pobieranie**: tylko tam, gdzie `robots.txt`, TDMRep i regulamin na to pozwalają (rejestr źródeł). Brak zgody = źródło nie liczy się do „min. 2”.
3. **Ekstrakcja faktów**: model wypisuje atomowe fakty z odniesieniem do źródła (bez cytatów).
4. **Pisanie**: tytuł i tekst 2–3 zdania napisane od nowa, bez cytatów, bez kopiowania struktury artykułu, bez nazwisk osób prywatnych, bez szczegółów mogących identyfikować osobę.
5. **Weryfikacja**: osobny przebieg sprawdza, że każde zdanie wynika z faktów potwierdzonych w ≥ 2 źródłach. Wątpliwość lub rozbieżność = odrzucenie (ADR-0006).
6. **Karta**: oznaczenie „Napisane przez AI”, „Na podstawie: A, B” z linkami (wymóg Play: źródło przy każdym newsie), data, przycisk „Zgłoś błąd”.
7. **Dobre newsy**: ocena „podnosi na duchu” i ranking (ADR-0009) działają na nowym tekście, `rank_score` bez zmian.

Źródła z pisemną zgodą wydawcy mogą w przyszłości wrócić jako tor „link + skrót” (nowy ADR).

## Konsekwencje
+ Mniejsze ryzyko praw autorskich i regulaminów; ADR-0008 zostaje w części „bez zdjęć i bez pełnych treści”.
+ Mocniejsza pozycja wobec Play (źródła, oznaczenie AI) i wobec wydawców (ruch przez linki).
− Odpowiedzialność za treść jest nasza: ryzyko halucynacji i roszczeń o dobra osobiste (nowe R-21), prawo do sprostowania, zgłoszenia błędów.
− Wyższy koszt i złożoność (kilka przebiegów, pełne teksty, grupowanie wydarzeń). Nadal rząd groszy przy małym modelu, do zmierzenia (R-03).
− Mniej newsów (wymóg 2 źródeł) i opóźnienie względem pierwszego doniesienia (R-14).
− Pobieranie pełnych tekstów nadal podlega regulaminom i zastrzeżeniom TDM (R-01).

## Alternatywy
Skrót jednego źródła (ADR-0008, odrzucone w wersji 1), same linki, treści od użytkowników (moderacja), płatne API newsowe.
