# ADR-0008: Pokazujemy tylko tytuł, skrót i link

Status: Przyjęta. **Wersja 1 nie publikuje skrótów pojedynczych źródeł, zob. [ADR-0010](0010-wlasne-teksty-ai-z-min-2-zrodel.md); ten ADR dotyczy toru „źródło ze zgodą”.**

## Kontekst
Treść wydawców podlega prawu autorskiemu i regulaminom feedów (część zabrania użycia komercyjnego).

## Decyzja
Apka pokazuje własny, krótki (1-2 zdania) skrót wygenerowany z tytułu i opisu RSS, polski tytuł oraz link do źródła w Custom Tabs, z atrybucją na ekranie „Źródła”. Brak kopiowania pełnej treści i zdjęć wydawców.

## Konsekwencje
+ Mniejsze ryzyko prawne, ruch wraca do wydawców (argument w razie kontaktu).
− Mniej atrakcyjne wizualnie bez zdjęć (zob. features.md: ilustracje własne).
− Dla każdego źródła trzeba sprawdzić regulamin i zapisać werdykt w rejestrze źródeł (R-01).

## Alternatywy
Pełne treści i obrazki (ryzyko prawne wysokie), tylko link bez skrótu (słaba wartość).
