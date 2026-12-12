# ADR-0005: Tani model, weto słownikowe, sufit kosztu

Status: Przyjęta

## Kontekst
Zadanie to klasyfikacja i krótkie streszczenie. Budżet rzędu kilku USD miesięcznie.

## Decyzja
Domyślny model `claude-haiku-5-5` (zmienna `CURATOR_MODEL`). Przed LLM działa weto słownikowe. Twardy sufit `--max-candidates` na przebieg, limit wydatków w Anthropic Console, pamięć odrzuceń by nie oceniać dwa razy.

## Konsekwencje
+ Szacunek 0,5 do 3 USD / mies. (do potwierdzenia pomiarem po tygodniu).
− Tańszy model może gorzej łapać niuanse; decyzję o zmianie modelu podejmujemy na podstawie metryk ze zbioru etykietowanego (zob. roadmapa, M3).
− Weto może odrzucić dobre newsy z „negatywnym” słowem; mierzymy odsetek fałszywych weto.

## Alternatywy
Droższy model (wyższy koszt bez dowodu potrzeby), brak weta (więcej tokenów).
