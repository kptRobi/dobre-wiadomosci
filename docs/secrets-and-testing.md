# Sekrety i środowisko testowe

## 1. Sekrety (GitHub → Settings → Secrets and variables → Actions → New repository secret)

| Nazwa | Kiedy potrzebny | Skąd wziąć | Uwagi |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | **teraz** (kurator `curate.yml`) | console.anthropic.com → API keys → Create key (np. nazwa `dobre-wiadomosci-curator`). Ustaw tam limit wydatków (Billing → Limits). | Tylko jako sekret repo. Nie wklejaj do czatu, issue ani kodu. Kurator używa taniego modelu, koszt rzędu groszy na przebieg. |
| `SIGNING_KEYSTORE_BASE64` | przed Google Play (M7) | `keytool -genkeypair -v -keystore upload.jks -alias upload -keyalg RSA -keysize 4096 -validity 10000`, potem `base64 -w0 upload.jks` | Plik `.jks` trzymaj poza repo i zrób kopię zapasową (np. menedżer haseł). Włącz Play App Signing, wtedy zgubienie klucza uploadu da się odzyskać. |
| `SIGNING_STORE_PASSWORD`, `SIGNING_KEY_ALIAS`, `SIGNING_KEY_PASSWORD` | j.w. | hasła i alias podane przy `keytool` | Apka czyta je ze zmiennych środowiskowych (patrz `app/build.gradle.kts`). |
| `PLAY_SERVICE_ACCOUNT_JSON` | opcjonalnie, automatyczne wrzucanie do Play | Play Console → Ustawienia → Dostęp do API → konto usługi, klucz JSON | Dopiero po pierwszej ręcznej publikacji. |
| (backend rankingu, B-24) | po decyzji | zależy od wyboru | Na razie nic nie zakładaj. |

Nie-sekrety do włączenia raz: **Settings → Pages → Source: GitHub Actions**; **Settings → Environments → github-pages** (powstaje sam przy pierwszym deployu).
Pierwszy przebieg kuratora: Actions → "Kurator newsów" → Run workflow. Adres feedu: `https://kptrobi.github.io/dobre-wiadomosci/feed.json`.

## 2. Testy: czego potrzebujemy

- **Kurator (Python):** nic poza Pythonem. `pip install pytest pytest-cov && python -m pytest curator/tests --cov` (próg 90% w `.coveragerc`, obecnie ok. 96%).
- **Apka, testy jednostkowe (JVM, bez emulatora):** Robolectric uruchamia kod Androida (Room na prawdziwym SQLite, FeedSync z MockWebServer) na komputerze. `./gradlew :core:test :app:testDebugUnitTest`.
- **Pokrycie Androida:** Kover. `./gradlew :core:koverVerify :app:koverVerifyDebug` (progi: core 90%, app 70% z wyłączonym czystym UI Compose, które sprawdzają testy instrumentacyjne).
- **Testy instrumentacyjne na emulatorze:** uruchamia je **CI** (job `emulator`, API 34, x86_64, KVM na `ubuntu-latest`). Lokalnie nie musisz nic instalować. Jeśli chcesz odpalać u siebie: Android Studio → Device Manager → Pixel 6, API 34, potem `./gradlew :app:connectedDebugAndroidTest`.
- **Test na prawdziwym telefonie:** włącz Opcje programisty → Debugowanie USB i `./gradlew :app:installDebug`, albo pobierz `app-debug.apk` z artefaktów CI.
- Nie da się z tego środowiska zweryfikować adresów RSS (zablokowane hosty), dlatego robi to workflow `check-sources.yml` w Actions.
