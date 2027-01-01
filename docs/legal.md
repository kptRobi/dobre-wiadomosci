# Regulaminy i prawo: przegląd wstępny (nie jest poradą prawną)

Stan na 2026-12-13, z przeglądu publicznych stron. Przed publikacją w Google Play warto zlecić krótką konsultację prawnikowi od praw autorskich i RODO.

## Co robi apka, a co prawo
Kurator pobiera **tytuł i krótki opis z RSS**, a Claude **pisze własny polski tytuł i 1-2 zdaniowy skrót** (nie kopiuje treści), apka pokazuje to z **nazwą źródła i linkiem do oryginału**. Pełnych artykułów, zdjęć ani treści płatnych nie pobieramy. To najbezpieczniejszy wariant, ale nie jest wolny od ryzyka.

## 1. Prawo autorskie / prawo wydawców prasowych (UE, Polska)
- Polska wdrożyła art. 15 dyrektywy DSM (art. 99⁷-99¹⁷ pr. aut., ustawa 2024). Wyłączone spod prawa wydawców: **hiperłącza** oraz **pojedyncze wyrazy lub bardzo krótkie fragmenty**; progu długości ustawa nie podaje. Roszczenia o wynagrodzenie dotyczą usługodawców społeczeństwa informacyjnego, więc agregator jest potencjalnie objęty ([omówienie](https://legalblogs.wolterskluwer.com/copyright-blog/the-long-and-bumpy-road-to-copyright-for-the-digital-market-implementation-of-the-cdsm-in-poland-iii-press-publishers-rights/)).
- **Wniosek:** trzymać skróty bardzo krótkie i własnymi słowami, zawsze linkować do źródła, nie pokazywać obrazków. Skrót w feedzie ma limit długości (`MAX_SUMMARY` w `curator/llm.py`); warto go utrzymać nisko.
- Dla źródeł spoza UE (USA) obowiązuje ich prawo i regulamin serwisu, patrz niżej.

## 2. Regulaminy źródeł
- **Good News Network** ([regulamin](https://www.goodnewsnetwork.org/more/legal/)): zakazuje kopiowania, publikowania, "wprowadzania do bazy danych" i komercyjnego wykorzystania, bez wzmianki o RSS, wskazuje kontakt w sprawie zgody. Ryzyko: nasz feed JSON jest w istocie bazą. **Zalecenie: napisać do GNN o zgodę/licencję przed publikacją w Play, albo wyłączyć to źródło.**
- Pozostałe źródła (Positive News, Reasons to be Cheerful, Optimist Daily, Good Good Good, ScienceDaily, BBC, Nauka w Polsce): **regulaminy nie zostały jeszcze sprawdzone**, bo moje środowisko nie ma do nich dostępu. BBC zwykle zastrzega RSS do użytku niekomercyjnego i osobistego, co może wykluczać apkę w Play. **Do zrobienia przed Play:** przejrzeć każdy regulamin i zapisać wynik w tabeli (źródło, RSS dozwolony, użycie komercyjne, kontakt), a źródła bez zgody wyłączyć (`"enabled": false`).
- **Google News RSS** (4 źródła w `sources.json`): to wyszukiwarka, linki prowadzą przez przekierowania Google, a warunki Google nie przewidują automatycznego pobierania do własnej apki. **Zalecenie: wyłączyć przed publikacją w Play** i zastąpić bezpośrednimi RSS polskich redakcji, które na to pozwalają.
- Najbezpieczniejsza ścieżka dla polskich źródeł: pisemna zgoda lub licencja redakcji; polskie portale rzadko ją dają za darmo, więc to wąskie gardło dla zawartości PL.

## 3. Google Play ([wymogi dla apek newsowych](https://support.google.com/googleplay/android-developer/answer/9949730))
- Agregatory newsów (także z AI) podlegają **deklaracji newsowej w Play Console**.
- Wymagane: łatwo znaleziony **kontakt (URL)** w apce zgodny z deklaracją, **treści nie starsze niż 30 dni**, **data publikacji przy każdym artykule**, **podanie źródła** przy każdym newsie, reklamy/afiliacja nie mogą być głównym celem apki.
- Zgodność już z założeń: retencja 14-30 dni, źródło i data w feedzie. **Do dodania w apce:** widoczny link kontaktowy, data na karcie, jawne oznaczenie "skróty przygotowane przez AI".
- Dodatkowo: polityka prywatności (jest `site/privacy.html`, do aktualizacji po decyzji B-24), formularz Data safety, zgodność z polityką treści generowanych przez AI (mechanizm zgłaszania treści).

## 4. RODO i prywatność
- Obecnie apka nie zbiera danych osobowych (offline-first, brak kont). Polityka prywatności to deklaruje.
- **ADR-0009 (ranking po klikach)** zmienia to: liczniki klików to dane o zachowaniu, więc potrzebne: minimalizacja (agregaty bez identyfikatora), przełącznik zgody w apce, aktualizacja polityki i Data safety. Decyzja B-24 nadal czeka na Roberta.
- ePrivacy/TTDSG: zapisy w urządzeniu poza niezbędnymi wymagają zgody; Room z newsami jest niezbędny, analityka nie.

## 5. Anthropic API
- Do Claude wysyłamy tylko publiczne tytuły i opisy z RSS, nie dane użytkowników. Klucz jest w sekrecie repo. Obowiązują Usage Policy i warunki Anthropic (komercyjne użycie dozwolone w ramach kluczy API).

## 6. Inne
- Nazwa "Dobre Newsy": sprawdzić w UPRP/EUIPO i Google Play, czy nie koliduje ze znakami.
- Repo publiczne: licencja nie została wybrana. Bez pliku LICENSE kod domyślnie jest "wszystkie prawa zastrzeżone". Do decyzji Roberta (MIT/Apache-2.0 albo zostawić).
- Zakres: dystrybucja w Polsce i UE; dla innych krajów dochodzą lokalne przepisy.
