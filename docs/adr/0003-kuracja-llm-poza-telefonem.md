# ADR-0003: Kuracja przez LLM poza telefonem

Status: Przyjęta (decyzja Roberta)

## Kontekst
Prototyp ze słowami kluczowymi dawał słabą jakość: „dobra wiadomość” zależy od kontekstu. Klucz API w APK można wyciągnąć.

## Decyzja
Ocenia Claude w osobnym kuratorze (GitHub Actions). Apka dostaje gotowy feed i nie zna żadnego klucza ani modelu. Słownik słów zostaje tylko jako wstępne weto.

## Konsekwencje
+ Jakość oceny dużo wyższa niż słownik; łatwa zmiana kryteriów (prompt) bez wydania apki.
+ Brak sekretów po stronie klienta.
− Koszt API i zależność od dostawcy; potrzebny zbiór etykietowanych przykładów, by mierzyć jakość.
− Streszczenia AI niosą ryzyko halucynacji i wymogi polityki Play dla treści generowanych (zob. R-04, R-06).

## Alternatywy
Model na urządzeniu (za duży/słaby dla PL), własny klasyfikator ML (brak danych), ręczna redakcja (nie skaluje się dla jednej osoby), klucz w apce (nieakceptowalne).
