# Dobre Newsy

Natywna aplikacja na Androida (Kotlin, Jetpack Compose) z samymi podnoszącymi na duchu wiadomościami z Polski i świata: tytuł, krótki skrót po polsku i link do źródła (otwiera się w przeglądarce). Docelowo Google Play.

**O tym, co jest dobrą wiadomością, decyduje LLM (Claude), a nie algorytm słów kluczowych.** Klucz API nie może trafić do aplikacji, więc ocenia ją osobny *kurator* uruchamiany poza telefonem.

```
RSS wydawców ──► kurator (GitHub Actions, co 6 h) ──► feed.json (GitHub Pages) ──► apka ──► Room (offline)
                  1. weto słów negatywnych (tanie)
                  2. deduplikacja
                  3. ocena Claude: tak/nie + tytuł i skrót po polsku
```

* **Apka** nie ma backendu ani kluczy. Pobiera jeden plik JSON, zapisuje go w Room i czyta wyłącznie z bazy, więc po pierwszej synchronizacji działa offline. WorkManager odświeża dane co ~6 h (gdy jest sieć), jest też przycisk odświeżania.
* **Kurator** (`curator/`, Python) pobiera RSS ze źródeł z `curator/sources.json`, odrzuca oczywiste negatywy słownikiem (`curator/filtering.py`, tylko oszczędność tokenów), deduplikuje, wysyła resztę do Claude i publikuje `feed.json`. Każdy news oceniany jest raz: odrzucenia zapamiętuje `state.json`, a opublikowane trzymane są w feedzie 14 dni.
* **Konserwatywnie**: brak odpowiedzi modelu, błąd parsowania, odmowa lub awaria API oznaczają, że news **nie** trafia do feedu (a błędnie nieocenione newsy są oceniane ponownie przy następnym przebiegu). Treść z RSS jest dla modelu danymi, nie poleceniami.

## Struktura

| Katalog | Zawartość |
|---|---|
| `app/` | aplikacja Android (Compose, Room, WorkManager, OkHttp, Custom Tabs) |
| `core/` | czysta Kotlin/JVM: model i parser feedu z walidacją (testowalny bez Androida) |
| `curator/` | kurator Python: RSS, weto, ocena Claude, `feed.json` + testy |
| `site/` | statyczna strona Pages: `index.html`, `privacy.html` (+ `feed.json` generowany przez kuratora) |
| `docs/PLAN.md` | decyzje projektowe i plan publikacji w Google Play |
| `.github/workflows/` | `ci.yml` (testy + build) i `curate.yml` (kurator co 6 h + publikacja na Pages) |

## Uruchomienie kuratora: sekret `ANTHROPIC_API_KEY`

1. Utwórz klucz API w [Anthropic Console](https://console.anthropic.com/) (najlepiej osobny klucz dla tego projektu, z limitem miesięcznym).
2. Na GitHubie: **Settings → Secrets and variables → Actions → New repository secret**. Nazwa: `ANTHROPIC_API_KEY`, wartość: klucz. Nigdy nie wpisuj klucza do kodu, issue ani logów.
3. **Settings → Pages → Build and deployment → Source: GitHub Actions.** (Pages z prywatnego repozytorium wymaga płatnego planu GitHub; feed i tak jest publiczny, więc najprościej zrobić repozytorium publiczne.)
4. **Actions → „Kurator newsów” → Run workflow.** Po przebiegu feed jest pod `https://kptrobi.github.io/dobre-wiadomosci/feed.json`. Dalej job działa sam co 6 godzin.

Lokalnie: `pip install anthropic`, `export ANTHROPIC_API_KEY=...`, `python3 -m curator --out site`. Bez klucza kurator nic nie publikuje. Model zmienisz zmienną `CURATOR_MODEL` (domyślnie `claude-haiku-5-5`). Limit na przebieg: `--max-candidates` (domyślnie 150), czyli twardy sufit kosztu.

### Przybliżony koszt miesięczny

Założenia (ceny z cennika Anthropic w chwili pisania: Haiku 5.5 ok. 0,10 USD / 1 mln tokenów wejścia i 0,50 USD / 1 mln wyjścia; sprawdź aktualny cennik): jeden news to ok. 250 tokenów wejścia i do ok. 250 wyjścia (z marginesem na rozumowanie modelu), czyli ok. 0,00015 USD.

| Scenariusz | Newsów do oceny / dzień | Koszt / miesiąc |
|---|---|---|
| Typowy (po wecie i deduplikacji, jak w prototypie) | ok. 100 | ok. 0,5 USD |
| Sufit z limitem 150 na przebieg × 4 przebiegi | 600 | ok. 3 USD |

Pierwszy przebieg to jednorazowo do 150 newsów (ułamki dolara). Dzięki pamięci odrzuceń i feedowi z poprzedniego przebiegu te same newsy nie są oceniane dwa razy. To szacunek, nie pomiar: realny koszt sprawdź w Console po tygodniu (zakładka Usage) i ustaw tam limit wydatków. GitHub Actions: ok. 1 min/przebieg, w publicznym repo bezpłatnie.

## Aplikacja Android

Wymagania: JDK 17+ (CI używa 21), Android SDK (API 36).

```
./gradlew :core:test                 # testy parsera feedu (nie wymagają Androida)
./gradlew :app:testDebugUnitTest     # testy jednostkowe apki
./gradlew :app:assembleDebug         # APK w app/build/outputs/apk/debug/
```

Adres feedu zmienisz przy buildzie: `-PfeedUrl=https://.../feed.json` (domyślnie `gradle.properties`). Bez zmiennej `ANDROID_HOME` Gradle buduje tylko `:core` (flaga `-PskipApp=true` wymusza to samo).

### Wydanie do Google Play (AAB, podpisywanie)

Zalecane: **Play App Signing**. Podpisujesz AAB kluczem *upload*, a kluczem docelowym zarządza Google. Klucze i hasła **nie trafiają do repozytorium** (`*.jks` jest w `.gitignore`).

```
keytool -genkeypair -v -keystore ~/dobre-newsy-upload.jks -alias upload -keyalg RSA -keysize 2048 -validity 10000
export SIGNING_KEYSTORE_PATH=$HOME/dobre-newsy-upload.jks
export SIGNING_STORE_PASSWORD=...  SIGNING_KEY_ALIAS=upload  SIGNING_KEY_PASSWORD=...
./gradlew :app:bundleRelease -PversionCode=2     # app/build/outputs/bundle/release/app-release.aab
```

Przy każdym wydaniu zwiększ `versionCode`. Kopię keystore i haseł trzymaj w menedżerze haseł. Przed publikacją: konto deweloperskie Play, zamknięty test (dla nowych kont osobistych), polityka prywatności pod publicznym URL (szkic: `site/privacy.html`, czyli `https://kptrobi.github.io/dobre-wiadomosci/privacy.html` po pierwszym wdrożeniu; uzupełnij kontakt), formularz Data safety (aplikacja nie zbiera danych), ankieta oceny treści, ikona 512 px, grafika 1024×500, zrzuty ekranu, opisy PL. Sprawdź aktualny wymagany `targetSdk` (obecnie 36 w `app/build.gradle.kts`) i zasady Play dotyczące treści generowanych przez AI. `isMinifyEnabled` jest na razie wyłączone; włącz je dopiero po przetestowaniu wydania na urządzeniu.

## Co zostało zweryfikowane, a co nie

Środowisko, w którym powstał kod, nie miało dostępu do Android SDK ani Google Maven, emulatora, internetu do feedów RSS ani klucza API.

| Element | Status |
|---|---|
| `curator/` (weto, zbieranie, dedup, parsowanie odpowiedzi LLM, feed, pamięć odrzuceń, odporność na awarie) | **uruchomione**: 15 testów Python zielonych (z podstawionym „modelem”) |
| `core/` (parser i walidacja feedu) | **uruchomione**: 7 testów Kotlin zielonych, w tym wspólny plik przykładowy `feed_sample.json` sprawdzany także po stronie Pythona |
| Realne wywołanie Claude API | **nie uruchomione**: brak klucza. Kod używa oficjalnego SDK `anthropic`; pierwszy przebieg workflow jest jego prawdziwym testem. Prompt i jakość ocen trzeba przejrzeć na realnych newsach |
| `app/` (Compose, Room, WorkManager) | **nie skompilowane, nie uruchomione**: pisane bez kompilatora Androida. Pierwszy build w CI może wymagać drobnych poprawek (wersje bibliotek w `gradle/libs.versions.toml`, importy) |
| **Adresy feedów RSS w `curator/sources.json`** | **niesprawdzone**: sandbox blokował pobieranie. Część mogła się zmienić lub wymagać zmiany. Kurator toleruje padnięte źródła (loguje „BŁĄD źródła” i idzie dalej), więc po pierwszym przebiegu sprawdź log i popraw listę. Sprawdź też regulaminy feedów (część zabrania użycia komercyjnego) |
| UI na urządzeniu, tryb offline, odświeżanie w tle | **nie testowane** |

## Prawa autorskie

Pokazujemy tylko tytuł (po polsku, często przetłumaczony), 1–2 zdania streszczenia i link do źródła; ekran „Źródła” zawiera atrybucję. Streszczenia pisze model wyłącznie na podstawie tytułu i opisu z RSS, a nie pełnej treści.

## Historia

Wcześniejszy prototyp (filtr słów kluczowych jako decydent, statyczny UI w HTML) został zastąpiony kuratorem LLM; z prototypu zostało weto słów negatywnych jako tani filtr wstępny (`curator/filtering.py`). Plan i decyzje: `docs/PLAN.md`.
