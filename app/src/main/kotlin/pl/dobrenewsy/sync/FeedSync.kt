package pl.dobrenewsy.sync

import android.content.Context
import java.io.IOException
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import pl.dobrenewsy.core.Feed
import pl.dobrenewsy.core.FeedFormatException
import pl.dobrenewsy.core.FeedParser
import pl.dobrenewsy.data.NewsDao
import pl.dobrenewsy.data.NewsEntity
import pl.dobrenewsy.data.SourceEntity

sealed interface SyncResult {
    data class Ok(val count: Int) : SyncResult
    /** Brak sieci lub błąd serwera: apka zostaje przy danych z cache. */
    data class Offline(val reason: String) : SyncResult
    data class BadFeed(val reason: String) : SyncResult
}

/** Pobiera gotowy feed (kurator publikuje go na GitHub Pages) i zapisuje do Room. UI czyta wyłącznie z bazy. */
class FeedSync(
    private val dao: NewsDao,
    private val feedUrl: String,
    private val prefs: Context? = null,
    private val client: OkHttpClient = defaultClient,
    private val now: () -> Long = System::currentTimeMillis,
) {
    suspend fun run(): SyncResult = withContext(Dispatchers.IO) {
        val body = try {
            download()
        } catch (e: IOException) {
            return@withContext SyncResult.Offline(e.message ?: "błąd sieci")
        }
        val feed: Feed = try {
            FeedParser.parse(body)
        } catch (e: FeedFormatException) {
            return@withContext SyncResult.BadFeed(e.message ?: "niepoprawny feed")
        }
        val fetchedAt = now()
        dao.upsert(feed.items.map { it.toEntity(fetchedAt) })
        dao.replaceSources(feed.sources.map { SourceEntity(it.name, it.url) })
        dao.pruneOlderThan(fetchedAt - RETENTION_MS)
        prefs?.let { SyncStatus.markSynced(it, fetchedAt) }
        SyncResult.Ok(feed.items.size)
    }

    private fun download(): String {
        val request = Request.Builder().url(feedUrl).header("Accept", "application/json").build()
        client.newCall(request).execute().use { resp ->
            if (!resp.isSuccessful) throw IOException("HTTP ${resp.code}")
            val source = resp.body?.source() ?: throw IOException("pusta odpowiedź")
            source.request(MAX_BYTES + 1)
            if (source.buffer.size > MAX_BYTES) throw IOException("feed zbyt duży")
            return source.buffer.readUtf8()
        }
    }

    companion object {
        const val MAX_BYTES = 2L * 1024 * 1024
        const val RETENTION_MS = 30L * 24 * 3600 * 1000
        val defaultClient: OkHttpClient = OkHttpClient.Builder()
            .connectTimeout(15, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .callTimeout(40, TimeUnit.SECONDS)
            .build()
    }
}

private fun pl.dobrenewsy.core.FeedItem.toEntity(fetchedAt: Long) = NewsEntity(
    id = id, title = title, summary = summary, url = url, source = source, region = region, lang = lang,
    published = publishedAt()!!.toEpochMilli(), fetchedAt = fetchedAt,
)

object SyncStatus {
    private const val FILE = "sync"
    private const val KEY = "last_sync"
    fun markSynced(context: Context, at: Long) =
        context.getSharedPreferences(FILE, Context.MODE_PRIVATE).edit().putLong(KEY, at).apply()
    fun lastSync(context: Context): Long =
        context.getSharedPreferences(FILE, Context.MODE_PRIVATE).getLong(KEY, 0L)
}
