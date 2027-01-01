# Przegląd prawny i regulaminów (stan na 2026-12-13)

> **To nie jest porada prawna.** Przygotował go model AI na podstawie publicznie dostępnych tekstów, z których część to kopie zapisane w pamięci podręcznej narzędzia. Każdy punkt oznaczony „do potwierdzenia” wymaga sprawdzenia w aktualnym źródle. Przed publikacją w Google Play, a zwłaszcza przed włączeniem reklam, warto zapłacić za godzinę konsultacji z prawnikiem od IP/IT. Robert sprawdza niezależnie; poniżej jest moja lista tego, co bym sprawdził i co już widzę.

Rejestr źródeł RSS z werdyktami: [rejestr-zrodel.md](rejestr-zrodel.md).

## 0. Decyzja po przeglądzie (2026-12-13)

Robert zdecydował, że wersja 1 publikuje wyłącznie **własne teksty AI napisane z co najmniej dwóch źródeł** ([ADR-0010](../adr/0010-wlasne-teksty-ai-z-min-2-zrodel.md)). To zmniejsza ryzyko praw autorskich i pokrewnych, ale przesuwa ciężar na odpowiedzialność za treść (R-21), regulaminy pobierania pełnych tekstów i TDM. Rejestr źródeł poniżej dotyczy źródeł, z których wolno nam pobierać i na których opieramy fakty. Wnioski z pkt 2 o „skrócie” czytać jako dotyczące toru „źródło ze zgodą”.

## 1. Najważniejsze wnioski

1. **Dziś większość źródeł z `sources.json` nie ma zgody na nasz model użycia.** Z 12 wpisów: 6 do wyłączenia od razu (4× Google News, BBC, Good News Network), 5 do wyłączenia do wyjaśnienia, 1 warunkowo OK (Nauka w Polsce). Szczegóły w rejestrze.
2. **Skrót robiony przez AI nie ratuje nas prawnie.** To, że tekst jest „własny”, nie wyłącza praw autorskich do tytułu/opisu ani prawa pokrewnego wydawców, ani regulaminów. Zmniejsza ryzyko (brak kopiowania zdjęć i pełnych tekstów), ale go nie zeruje.
3. **Największa luka to zgoda wydawców, nie Google Play.** Play wpuści aplikację z poprawnie wypełnionymi formularzami. Pismo od wydawcy może ją zdjąć albo ściągnąć repozytorium/Pages.
4. **Zbieranie zdarzeń (ADR-0009) zmienia politykę prywatności.** Obecna wersja w `site/privacy.html` mówi „brak analityki” i musi zostać zmieniona razem z kodem (nie wcześniej, nie później).
5. **Przed reklamami** trzeba osobnej rundy: zgody (UMP/TCF), polityka reklam Play, status działalności gospodarczej i warunki źródeł zakazujące reklam obok treści.

## 2. Prawo autorskie (PL/UE)

**Co jest chronione.** Ustawa o prawie autorskim i prawach pokrewnych nie chroni „prostych informacji prasowych” (art. 4 pkt 4), ale tytuły, opisy i dłuższe teksty mogą być utworami, jeśli są twórcze. Nie da się z góry założyć, że tytuł RSS jest „prostą informacją”. Reguły oceny są kazuistyczne.

**Dozwolony użytek, na którym moglibyśmy się opierać** (do potwierdzenia z prawnikiem, brzmienie sprawdzone w tekście jednolitym z 2025 r.):

* art. 25 ust. 1 pkt 2 i 5: „krótkie wyciągi” oraz „krótkie streszczenia rozpowszechnionych utworów” w określonych kategoriach, **z zastrzeżeniem, że twórca nie zastrzegł inaczej**, a dla części przypadków z prawem do wynagrodzenia (art. 25 ust. 2),
* art. 29: prawo cytatu w utworach stanowiących samoistną całość,
* art. 34: obowiązek podania autora i źródła (robimy: nazwa źródła i link na karcie).

Ryzyko: każdy z tych przepisów ma warunki (zakres, cel, brak zastrzeżenia). Regulamin „tylko użytek osobisty” jest właśnie takim zastrzeżeniem lub umową ograniczającą. Wniosek: dozwolony użytek jest naszym argumentem w razie sporu, ale **nie bazą biznesową**.

**Prawo pokrewne wydawców prasowych (art. 15 dyrektywy 2019/790, DSM).** W Polsce wdrożyła je nowelizacja z 26 lipca 2024 r. (opublikowana 19 sierpnia 2024 r.; zasadniczo weszła w życie po miesiącu; do potwierdzenia numer Dz.U. i dokładna data). Według omówień: wydawca ma wyłączne prawo do zwielokrotniania i udostępniania publikacji prasowej w internecie wobec usługodawców społeczeństwa informacyjnego, chroni 2 lata, **nie obejmuje** linków, użytku prywatnego niekomercyjnego ani „pojedynczych słów lub bardzo krótkich fragmentów”; autorzy dostają 50% wynagrodzenia; spory o wynagrodzenie z dużymi platformami mediuje Prezes UKE.

Ocena: nasza apka (usługa społeczeństwa informacyjnego, komercyjna) pokazuje tytuł i skrót, czyli więcej niż link. Czy skrót „bardzo krótki” i czy tytuł to „pojedyncze słowa”, to pytanie otwarte, bez orzecznictwa polskiego. Wydawcy dochodzą tego prawa głównie wobec dużych platform, ale mały agregator nie jest z definicji wyłączony.

**AI i prawo autorskie, orzecznictwo.** Trwa sprawa przed TSUE o tym, czy generowanie odpowiedzi przez chatbot z tekstów prasowych podlega prawu pokrewnemu wydawców (Like Company przeciwko Google, **do potwierdzenia sygnaturę i stan**). Wyrok może zaostrzyć wymagania dla agregatorów z AI. Obserwować.

**Eksploracja tekstów i danych (TDM, art. 3–4 DSM).** Wyjątek komercyjny działa tylko wtedy, gdy wydawca nie zastrzegł praw w sposób nadający się do odczytu maszynowego (np. `robots.txt`, TDMRep, warunki). Kurator wysyła treść do modelu, więc powinien **sprawdzać `robots.txt`/TDMRep przed pobraniem źródła** i respektować zastrzeżenia. Do potwierdzenia, jak dokładnie wdrożono ten wyjątek w polskiej ustawie.

**Baza danych (prawo sui generis).** Nasz `feed.json` agreguje cudze rekordy. Ryzyko jest niskie przy małym wycinku, ale regulaminy typu „nie wprowadzaj do baz danych” (ScienceDaily, GNN, Positive News) dotykają dokładnie tego.

**Zdjęcia i grafiki.** Nie pobieramy (ADR-0008). Zostaje tak. Logotypów wydawców nie używamy; nazwy w tekście jako atrybucja są OK.

**Rekomendacja.** Prowadzić apkę tylko na źródłach z licencją lub pisemną zgodą. Dozwolony użytek i „krótkie streszczenia” traktować jako obronę awaryjną. Dla każdej zgody prosić wprost o: tytuł, własny skrót AI (do 260 znaków), link, komercyjną aplikację mobilną, ewentualne reklamy, archiwum feedu na GitHub Pages.

## 3. AI Act (UE) i oznaczanie treści

Przepisy o przejrzystości dla wdrażających AI (art. 50 rozporządzenia 2024/1689), w tym oznaczanie tekstów generowanych przez AI i publikowanych w celu informowania o sprawach interesu publicznego, mają stosować się od 2 sierpnia 2026 r. **Do potwierdzenia**, czy pakiet upraszczający (digital omnibus) nie zmienił terminów i zakresu. Zapis jest w naszych interesie tak czy inaczej: apka już mówi na ekranie „Źródła”, że skróty tworzy AI. Rekomendacja: oznaczenie **na karcie każdego newsa** („Skrót: AI”), nie tylko w zakładce.

## 4. RODO, ePrivacy, Polska

* **Administrator danych.** Robert (osoba fizyczna), dopóki nie powstanie firma. Polityka prywatności musi mieć imię/nazwę i adres e-mail kontaktowy (dziś jest placeholder; wymóg Play i RODO).
* **Dane dziś (bez zdarzeń):** apka pobiera feed z GitHub Pages. GitHub widzi adres IP i standardowe nagłówki. To dane osobowe po stronie GitHub (jego polityka, transfer do USA w ramach EU-US DPF; do potwierdzenia aktualny status). Opisane w polityce, OK.
* **Po ADR-0009 (zdarzenia):** nawet „anonimowe” paczki zdarzeń trafiają na serwer razem z adresem IP i metadanymi połączenia. Adres IP jest daną osobową. Rekomendacje:
  1. dostawca endpointu jako **podmiot przetwarzający** (umowa DPA; np. Cloudflare ma standardowe), **bez logowania IP** w naszych danych, tylko agregaty,
  2. **żadnego trwałego identyfikatora** (ani instalacji, ani reklamowego), deduplikacja tylko lokalnie,
  3. przełącznik „Nie wysyłaj statystyk” (F-25), domyślnie włączony lub wyłączony do decyzji (opt-in jest najbezpieczniejszy dla RODO i art. 173 Prawa telekomunikacyjnego, opt-out wystarczy tylko przy braku identyfikatorów i dostępu do urządzenia, **do potwierdzenia z prawnikiem**),
  4. zaktualizować politykę i Data safety **w tym samym wydaniu**, co kod.
* **Prawo telekomunikacyjne (art. 173 pkt, wdrożenie ePrivacy 5(3)).** Zapisywanie/odczyt informacji na urządzeniu wymaga zgody, chyba że jest niezbędne do usługi. Lokalna baza Room z newsami jest niezbędna. Analityka na ogół nie jest (EDPB potwierdził zakres także dla aplikacji). Dlatego brak identyfikatorów w pkt 2 jest kluczowy.
* **Gotowa analityka (Firebase itp.)**: automatycznie przynosi identyfikatory i transfery do USA, wymaga zgody i wpisu w Data safety. Argument za własnym prostym endpointem (B-24).
* **Obowiązki usługodawcy elektronicznego.** Ustawa o świadczeniu usług drogą elektroniczną wymaga udostępnienia regulaminu usługi. Rekomendacja: krótki regulamin w `site/` (kim jesteśmy, zakres, wyłączenie odpowiedzialności za treść źródeł, zgłaszanie naruszeń, kontakt).
* **Działalność gospodarcza i podatki.** Reklamy lub inne przychody zmieniają status (osoba fizyczna a działalność). Play dla konta „trader” (UE, DSA) wymaga publicznego adresu i danych kontaktowych. Poza zakresem tego dokumentu: do konsultacji z księgowym.

## 5. Google Play

Zweryfikowane na stronach pomocy Play (2026-12-13):

* **Apki informacyjne:** każda apka w zakresie musi złożyć **deklarację apki informacyjnej w Play Console** (wymóg od 27 sierpnia 2025). Agregatory, także z AI, **są w zakresie**. Wymagane: kontakt przez URL, który jest też widoczny w apce (same social media nie wystarczą), **źródło każdego artykułu** (wydawca/autor), **data publikacji**, aktualizacje treści co najmniej co 30 dni (dla bieżących wydarzeń). Reklamy dozwolone; przychód z afiliacji/reklam nie może być głównym celem apki.
* **Treści generowane przez AI:** polityka dotyczy apek generujących treść z promptów użytkownika. Nasz kurator działa po stronie serwera, nie na prompcie użytkownika, więc nie jest to wprost nasz przypadek, ale **przycisk „Zgłoś błąd/treść” w apce** (F-12) jest wymagany przez tę politykę dla apek AI i tak wzmacnia pozycję przy kontroli. Rekomendacja: zrobić go przed premierą.
* **Data safety:** trzeba zadeklarować wszystko, co **opuszcza urządzenie**, także przez biblioteki. Analityka to deklarowany cel, nie wyjątek. W pełni zanonimizowane dane nie są „udostępnianiem”, ale nadal bywają „zbieraniem”. Rekomendacja: zadeklarować „aktywność w apce” konserwatywnie, spójnie z polityką prywatności. Polityka prywatności jest obowiązkowa nawet bez zbierania danych.
* **Nowe konta osobiste (po 13 listopada 2023):** zamknięty test z **min. 12 testerami przez 14 dni z rzędu**, potem wniosek o dostęp produkcyjny. Konto firmowe tego nie wymaga (do potwierdzenia warunków dla firmy). Zakładać konto wcześnie (R-06, B-22).
* **Weryfikacja deweloperów Android:** Google wprowadza dodatkową weryfikację tożsamości dewelopera (nawet poza sklepem). **Do potwierdzenia aktualny harmonogram i wymagania** przed założeniem konta.
* **Reklamy:** jeśli będą, polityka reklam Play, zgoda UE (UMP/TCF) i brak reklam w apce dla dzieci; apka nie powinna celować w dzieci.

## 6. Regulamin Anthropic (API)

Zweryfikowane na Commercial Terms of Service i Usage Policy (2026-12-13):

* Klient ma prawa do **Outputs** i nie jest to treść, na której Anthropic trenuje modele (usługi API).
* **Klient oświadcza, że ma prawa do przesyłanych Inputs** i zwalnia Anthropic z roszczeń związanych z nimi. Ochrona IP Anthropic **wyłącza Inputs dostarczone przez klienta**. W naszym modelu Inputs to cudze tytuły i opisy, więc **roszczenie wydawcy spada na nas, nie na Anthropic**. To kolejny powód, by mieć zgody.
* Klient ma poinformować użytkowników, że wyniki mogą być nieścisłe (D.3). Robimy: oznaczenie AI i link do oryginału.
* Polityka użycia zakazuje wprowadzających w błąd treści. Halucynacje w skrótach (R-04) to więc także ryzyko regulaminowe. Mitygacja: prompt „tylko z podanego tekstu”, próbki jakości.
* Klucz API musi pochodzić z konta komercyjnego (Console), nie z subskrypcji konsumenckiej. Klucz tylko w sekrecie repo.

## 7. GitHub Pages i repo

* Pages **nie jest przeznaczone** na darmowy hosting firmy, sklepu ani serwisu głównie komercyjnego. Limity: strona do 1 GB, miękki limit 100 GB ruchu miesięcznie, 10 buildów na godzinę (nie dotyczy własnego workflow). Mały feed JSON mieści się z dużym zapasem, ale apka z reklamami i rosnącym ruchem to ryzyko zmiany warunków. Plan B w R-10: własna domena i inny host (Cloudflare Pages, Netlify).
* Repo jest **publiczne bez licencji** (wszystkie prawa zastrzeżone). Publiczna jest też historia `feed.json`, czyli skróty cudzych artykułów. Wydawca może wysłać zgłoszenie DMCA do GitHub, co może zdjąć repo lub stronę. Mitygacja: kontakt w polityce, szybkie usunięcie źródła, przyjmowanie zgłoszeń. Rozważyć, czy archiwum zawartości ma być w gałęzi publicznej.
* Decyzja o licencji kodu (MIT/Apache itd.) jest osobna i niezwiązana z treścią źródeł. Licencja na kod nie dotyczy `feed.json`.

## 8. Lista działań

**Przed jakąkolwiek publikacją (bramka M2):**

1. Usunąć z `curator/sources.json`: 4× Google News, BBC Science, Good News Network.
2. Wyłączyć do wyjaśnienia: Positive News, Reasons to be Cheerful, Optimist Daily, Good Good Good, ScienceDaily.
3. Wysłać prośby o zgodę (B-07), zaczynając od Nauka w Polsce (PAP). Szablon listu: do uzgodnienia, powiem, jeśli mam go przygotować.
4. Dodać do kuratora sprawdzanie `robots.txt` i TDMRep oraz stałą listę źródeł z dowodem zgody (data, link, treść zgody) w rejestrze.
5. Ręcznie przeczytać regulaminy 4 źródeł, których nie udało się otworzyć.
6. Zdecydować o sposobie pozyskania nowych polskich źródeł o jasnej licencji.

**Przed zamkniętym testem (M5–M6):**

7. Uzupełnić politykę prywatności (administrator, kontakt), dodać regulamin usługi, oznaczenie „Skrót: AI” na karcie, przycisk zgłaszania błędów, kontakt URL w apce.
8. Wypełnić deklarację apki informacyjnej, Data safety, ankietę oceny treści i deklarację AI.
9. Rozstrzygnąć B-24 (endpoint zdarzeń) razem ze zmianą polityki prywatności i Data safety.

**Przed reklamami:**

10. Osobna runda: zgody UMP/TCF, warunki źródeł zakazujące reklam, status działalności, konsultacja prawnika.

## 9. Źródła (otwarte 2026-12-13)

* [Regulamin Good News Network](https://www.goodnewsnetwork.org/more/legal/)
* [Warunki ScienceDaily (RSS, treści)](https://www.sciencedaily.com/terms.htm)
* [Regulamin Positive News](https://www.positive.news/terms-and-conditions/)
* [Regulamin portalu PAP Science in Poland](https://scienceinpoland.pl/en/node/33)
* [Warunki Google News](https://www.google.com/intl/en_us/terms_google_news.html) (kopia z 2006 r.)
* [Play: wymagania dla apek informacyjnych](https://support.google.com/googleplay/android-developer/answer/9949730)
* [Play: treści generowane przez AI](https://support.google.com/googleplay/android-developer/answer/13985936)
* [Play: Data safety](https://support.google.com/googleplay/android-developer/answer/10787469)
* [Play: testy dla nowych kont osobistych](https://support.google.com/googleplay/android-developer/answer/14151465)
* [Anthropic Commercial Terms](https://www.anthropic.com/legal/commercial-terms), [Usage Policy](https://www.anthropic.com/legal/aup)
* [Limity GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
* [Ustawa o prawie autorskim (tekst jednolity, 2025)](https://eli.gov.pl/api/acts/DU/2025/24/text/U/D20250024Lj.pdf)
* [Omówienie nowelizacji z 2024 r. (prawo.pl)](https://www.prawo.pl/biznes/tantiemy-dla-wydawcow-i-dziennikarzy-prawo-autorskie-dsm,527597.html), [GazetaPrawna o uchwaleniu](https://www.gazetaprawna.pl/wiadomosci/kraj/artykuly/9535650,nowela-o-prawie-autorskim-przyjeta-przez-sejm-tworcy-otrzymaja-tantie.html)
