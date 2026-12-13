# ADR-0004: Statyczny feed JSON na GitHub Pages

Status: Przyjęta

## Kontekst
Brak budżetu i woli utrzymywania serwera. Dane są identyczne dla wszystkich użytkowników.

## Decyzja
Kurator publikuje `feed.json` (`version: 1`) jako statyczny plik na Pages; apka pobiera go zwykłym GET. Kontrakt jest wersjonowany, apka odrzuca nowszą wersję i zostaje przy cache.

## Konsekwencje
+ 0 zł, zero serwera, prosty rollback (poprzedni deploy).
+ Kontrakt testowany wspólnym plikiem przykładowym po obu stronach.
− Brak push, personalizacji i statystyk po stronie serwera (statystyki i ranking popularności: zob. ADR-0009, który to częściowo zmienia).
− Zmiana adresu feedu = wydanie apki; warto rozważyć własną domenę lub przekierowanie (zob. R-10).

## Alternatywy
Firebase/Supabase (koszt i złożoność, dane użytkowników), własny VPS (utrzymanie).
