# Rejestr źródeł: regulaminy i werdykty (B-06)

Stan na 2026-12-13. **To nie jest porada prawna.** Werdykty to moja ocena na podstawie regulaminów dostępnych w sieci, nie opinia prawnika. Tam, gdzie nie udało się odczytać regulaminu, jest to napisane wprost, a werdykt to „wyłączyć do wyjaśnienia”.

Kontekst: apka pokazuje własny skrót i polski tytuł (generowane przez Claude z tytułu i opisu RSS) oraz link do oryginału (ADR-0008), docelowo w Google Play i możliwe, że z reklamami (ADR-0009 zakłada też liczniki kliknięć). Regulaminy „tylko do użytku osobistego/niekomercyjnego” oznaczają więc brak zgody domyślnej.

Legenda werdyktu: 🔴 wyłączyć, 🟠 wyłączyć do czasu pisemnej zgody lub wyjaśnienia, 🟡 można zostawić pod warunkami, 🟢 OK.

| Źródło | Co mówi regulamin (stan na dziś) | Werdykt | Co zrobić |
|---|---|---|---|
| Good News Network | [Regulamin](https://www.goodnewsnetwork.org/more/legal/): zakaz kopiowania, rozpowszechniania, wprowadzania do bazy danych i wyświetlania; pobieranie tylko do użytku osobistego; zgoda na kopiowanie lub dystrybucję tylko „express permission”. Strona nie wspomina o RSS. Zakaz sprzedaży. | 🔴 | Wyłączyć. Napisać z prośbą o zgodę (B-07); bez odpowiedzi „tak” nie wracamy. |
| Positive News | [Regulamin](https://www.positive.news/terms-and-conditions/): treści tylko do użytku prywatnego i niekomercyjnego; zakaz tworzenia utworów zależnych i republikacji bez zgody; zakaz systematycznego pobierania do baz danych i scrapingu. RSS nie jest wspomniany. | 🟠 | Wyłączyć. Poprosić o zgodę na użycie tytułu, własnego skrótu i linku. |
| Reasons to be Cheerful | Nie udało się odczytać regulaminu (strona niedostępna dla mojego narzędzia). | 🟠 | Wyłączyć do czasu przeczytania regulaminu przez Roberta lub zgody. |
| The Optimist Daily | Nie udało się odczytać regulaminu. | 🟠 | Jak wyżej. |
| Good Good Good | Nie udało się odczytać regulaminu serwisu (znaleziono tylko warunki subskrypcji gazety). | 🟠 | Jak wyżej. |
| ScienceDaily | [Warunki RSS](https://www.sciencedaily.com/terms.htm): kanał darmowy także komercyjnie, ale m.in. bez edycji treści kanału, z podaniem źródła i linkiem do pełnego tekstu, bez trzymania w bazie danych więcej niż ok. 40 nagłówków i opisów, **bez reklam wokół treści kanału**. Serwis może w każdej chwili cofnąć zgodę. | 🟠 | Nasz model (przepisanie tytułu/skrótu, archiwum feedu, ewentualne reklamy) wychodzi poza te warunki. Wyłączyć albo uzyskać pisemną zgodę od redaktora. |
| BBC Science & Environment | Nie udało się odczytać warunków BBC (strona zablokowana dla narzędzia). Z pamięci: kanały RSS BBC są udostępniane do użytku niekomercyjnego i osobistego, bez reklam. **Niezweryfikowane.** | 🔴 | Wyłączyć (apka komercyjna/z reklamami, BBC jest instytucją, która tego pilnuje). Odblokować tylko po lekturze aktualnych warunków. |
| Nauka w Polsce (PAP) | [Regulamin siostrzanego portalu PAP](https://scienceinpoland.pl/en/node/33) (regulamin naukawpolsce.pl może się różnić, sprawdzić): przedruk bezpłatny pod warunkiem comiesięcznego zgłoszenia e-mailem na naukawpolsce@pap.pl i podania źródła; **bez kategorii „Świat”, zdjęć i wideo**; w mediach społecznościowych tylko tytuł i lead z linkiem. | 🟡 | Najlepszy kandydat do zgody. Wysłać e-mail z opisem apki (tytuł, własny skrót, link, bez zdjęć), poprosić o potwierdzenie, że zakres obejmuje agregator mobilny i skrót tworzony przez AI. Dodać licznik i comiesięczny raport. Tylko polskie kategorie, bez „Świat”. |
| Google News (4 zapytania RSS) | [Stare warunki Google News](https://www.google.com/intl/en_us/terms_google_news.html) (kopia z 2006): zakaz robotów i pająków, użytku komercyjnego, ponownego wyświetlania wyników. RSS z wyszukiwania nie jest licencjonowanym API. Dodatkowo każdy wynik to cudzy artykuł z nieznanego wydawcy o nieznanym regulaminie. | 🔴 | Usunąć wszystkie cztery wpisy. To największe ryzyko w liście, a przy tym najsłabsze źródło prawnie. |

## Wniosek dla polskiej zawartości

Po tym przeglądzie zostaje jedno polskie źródło (Nauka w Polsce) i to warunkowo. Plan „PL + świat” wymaga więc **nowych źródeł o jasnej licencji**, najlepiej:

* serwisy publiczne i instytucjonalne z jawną licencją (np. Creative Commons lub „otwarte dane”): do sprawdzenia kolejno, nie zakładamy z góry,
* komunikaty prasowe instytucji (uczelnie, PAN, NCN, PAP Nauka), które z natury są do rozpowszechniania,
* inicjatywy, które same zaproszą do współpracy (list z prośbą o zgodę, B-07),
* wersja „kuratorska”: sami wybieramy linki i piszemy własny opis (pozostaje kwestia prawa cytatu i dozwolonego użytku, zob. przegląd prawny).

Kryterium nowego źródła: (1) regulamin lub licencja pozwala na użycie komercyjne i agregację, albo mamy pisemną zgodę, (2) zapisany link do regulaminu i data sprawdzenia w tej tabeli, (3) sprawdzone `robots.txt` i nagłówki/znaczniki zastrzeżenia TDM, (4) osobny wpis w `sources.json`.

## Czego nie zdołałem sprawdzić

Z mojego środowiska nie dało się otworzyć `robots.txt` i `/.well-known/tdmrep.json` źródeł (hosty zablokowane przez sieć sesji) ani regulaminów Reasons to be Cheerful, Optimist Daily, Good Good Good i BBC. Te kroki trzeba zrobić ręcznie lub w środowisku z dostępem do sieci.
