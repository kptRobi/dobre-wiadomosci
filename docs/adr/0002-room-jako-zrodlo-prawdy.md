# ADR-0002: Room jako jedyne źródło prawdy

Status: Przyjęta

## Kontekst
Apka ma działać offline i nie migotać przy zmianie sieci.

## Decyzja
UI czyta wyłącznie z Room (SQLite). Sieć tylko zasila bazę przez warstwę synchronizacji (WorkManager). Błąd sieci nie czyści bazy; nieprawidłowy lub nowszy feed jest odrzucany i zostaje cache.

## Konsekwencje
+ Offline po pierwszej synchronizacji, prosty model mentalny (Flow z bazy do UI).
+ Ulubione i szukanie lokalnie, bez serwera.
− Trzeba pilnować migracji schematu Room przy każdym wydaniu (test migracji w DoD).
− Pierwsze uruchomienie bez sieci pokazuje pusty stan (wymaga dobrego ekranu pustego).

## Alternatywy
Bezpośrednie pobieranie do UI (brak offline), DataStore/plik JSON (słabe zapytania i szukanie).
