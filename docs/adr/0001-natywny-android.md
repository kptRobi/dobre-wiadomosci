# ADR-0001: Natywny Android (Kotlin + Compose)

Status: Przyjęta

## Kontekst
Cel to Google Play, pełny offline i odświeżanie w tle. Przeglądarkowa PWA nie pobierze RSS (CORS), a cross-platform (Capacitor, Flutter) dodaje warstwę bez korzyści przy jednej platformie.

## Decyzja
Natywna apka Kotlin + Jetpack Compose, WorkManager do synchronizacji, moduł `core/` w czystym Kotlin/JVM na logikę testowalną bez Androida.

## Konsekwencje
+ Najprostsza droga do Play, pełna kontrola nad offline i wydajnością.
+ Szybkie testy jednostkowe parsera (JVM).
− Brak iOS; ewentualny port to osobny projekt (feed JSON jest niezależny od platformy).
− Wymaga SDK Androida i testów na urządzeniu, czego dotąd nie robiono.

## Alternatywy
PWA (odrzucona: CORS, słabszy offline), Flutter/Capacitor (niepotrzebny koszt przy jednej platformie).
