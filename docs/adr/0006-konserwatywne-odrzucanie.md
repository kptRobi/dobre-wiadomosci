# ADR-0006: Fail-closed, w razie wątpliwości odrzuć

Status: Przyjęta

## Kontekst
Pojedynczy zły news (przygnębiający lub niestosowny) niszczy obietnicę produktu bardziej niż brak jednego dobrego.

## Decyzja
Przechodzi tylko news wyraźnie podnoszący na duchu. Brak odpowiedzi, błąd parsowania, odmowa lub awaria API oznaczają brak publikacji. Treść RSS traktowana jako dane, nie polecenia.

## Konsekwencje
+ Wysoka precyzja, bezpieczeństwo treści.
− Niższa kompletność (mniej newsów dziennie); wymaga monitorowania, czy feed nie staje się za chudy (alarm: < N newsów / tydzień).

## Alternatywy
Fail-open z moderacją po fakcie (ryzyko publikacji szkodliwej treści).
