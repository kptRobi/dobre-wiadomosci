package pl.dobrenewsy.core

import java.time.Instant
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** Wersja formatu feedu, którą rozumie ta wersja apki. Kurator (curator/pipeline.py) publikuje FEED_VERSION. */
const val SUPPORTED_FEED_VERSION = 1

@Serializable
data class FeedSource(val name: String, val url: String = "")

@Serializable
data class FeedItem(
    val id: String,
    val title: String,
    val summary: String = "",
    val url: String,
    val source: String = "",
    val region: String = REGION_WORLD,
    val lang: String = "pl",
    /** ISO-8601 w UTC, np. 2026-12-12T19:57:58Z */
    val published: String,
) {
    fun publishedAt(): Instant? = runCatching { Instant.parse(published) }.getOrNull()
}

@Serializable
data class Feed(
    val version: Int = SUPPORTED_FEED_VERSION,
    val generated: String = "",
    val sources: List<FeedSource> = emptyList(),
    val items: List<FeedItem> = emptyList(),
)

const val REGION_PL = "pl"
const val REGION_WORLD = "world"

class FeedFormatException(message: String, cause: Throwable? = null) : Exception(message, cause)

object FeedParser {
    private val json = Json { ignoreUnknownKeys = true }

    /**
     * Parsuje i waliduje feed z serwera. Feed to dane zewnętrzne: odrzucamy wpisy bez poprawnego
     * adresu http(s), bez tytułu lub z nieczytelną datą, a nieznany region sprowadzamy do "world".
     * Zbyt nowa wersja formatu = wyjątek (apka zostaje przy danych z cache).
     */
    fun parse(text: String): Feed {
        val feed = try {
            json.decodeFromString(Feed.serializer(), text)
        } catch (e: Exception) {
            throw FeedFormatException("Niepoprawny feed: ${e.message}", e)
        }
        if (feed.version > SUPPORTED_FEED_VERSION) {
            throw FeedFormatException("Nieobsługiwana wersja feedu: ${feed.version}")
        }
        val valid = feed.items
            .asSequence()
            .filter { it.id.isNotBlank() && it.title.isNotBlank() }
            .filter { it.url.startsWith("https://") || it.url.startsWith("http://") }
            .filter { it.publishedAt() != null }
            .map { if (it.region == REGION_PL || it.region == REGION_WORLD) it else it.copy(region = REGION_WORLD) }
            .distinctBy { it.id }
            .toList()
        return feed.copy(items = valid)
    }
}
