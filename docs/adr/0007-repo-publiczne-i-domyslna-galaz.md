# ADR-0007: Repo publiczne i domyślna gałąź `main`

Status: Proponowana (czeka na decyzję Roberta)

## Kontekst
Darmowe GitHub Pages wymagają publicznego repo. Harmonogram `curate.yml` działa tylko na gałęzi domyślnej, a ta jest dziś ustawiona na `claude/project-thread-lwq2u2` zamiast `main`. Feed i tak jest publiczny.

## Decyzja (propozycja)
1. Ustawić gałąź domyślną na `main`.
2. Upublicznić repo po przeglądzie, że w historii nie ma sekretów ani danych osobowych (kontakt w `privacy.html` jest celowo publiczny).
3. Dodać licencję (np. MIT dla kodu) i osobną informację o treściach źródeł.

## Konsekwencje
+ Pages za darmo, darmowe minuty Actions, przejrzystość dla recenzentów Play.
− Kod i prompt są jawne (kopiowalne); sekrety pozostają w GitHub Secrets.
− Wymaga uprzedniego przeglądu historii commitów.

## Alternatywy
Płatny plan GitHub dla prywatnego repo z Pages; osobne publiczne repo tylko na feed (komplikuje wdrożenie).
