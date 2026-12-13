# Dokumentacja planistyczna

Dokumenty powstały na bazie [PLAN.md](PLAN.md) (skrót decyzji) i stanu repozytorium po PR #1. Wszystkie są żywe: aktualizujemy je przy zmianie decyzji, a nie dopisujemy historii.

| Dokument | Po co |
|---|---|
| [architecture/c4.md](architecture/c4.md) | Architektura w modelu C4 (kontekst, kontenery, komponenty), przepływ danych, wymagania jakościowe |
| [adr/](adr/) | Rejestr decyzji architektonicznych (ADR, format Michaela Nygarda) |
| [roadmap.md](roadmap.md) | Fazy i kamienie milowe, backlog, Definition of Done, kryteria ukończenia faz |
| [swot.md](swot.md) | Analiza SWOT z wnioskami strategicznymi (TOWS) |
| [risks.md](risks.md) | Rejestr ryzyk: prawdopodobieństwo, wpływ, mitygacja, właściciel, wyzwalacz |
| [legal/](legal/przeglad-prawny.md) | Przegląd prawny i regulaminów (autorskie, RODO, Play, Anthropic, GitHub), [rejestr źródeł](legal/rejestr-zrodel.md) z werdyktami |
| [features.md](features.md) | Lista potencjalnych funkcji, priorytetyzacja MoSCoW i RICE |

**Zasady ogólne.** Praca iteracyjna, małe PR-y, jedno repo (monorepo). Każda istotna decyzja trafia do ADR. Ryzyka przeglądamy na końcu każdej fazy. Priorytet ma ścieżka krytyczna do pierwszej publikacji: *działający feed → apka na realnym telefonie → wymagania Play*.

**Stan na 2026-12-12.** Kod istnieje i CI jest zielone, ale nic nie było uruchomione na żywo: brak przebiegu kuratora z kluczem, brak sprawdzonych adresów RSS i regulaminów, brak testu na urządzeniu.
