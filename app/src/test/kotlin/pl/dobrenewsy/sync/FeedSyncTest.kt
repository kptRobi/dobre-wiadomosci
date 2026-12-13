package pl.dobrenewsy.sync

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import kotlin.test.AfterTest
import kotlin.test.BeforeTest
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertIs
import kotlin.test.assertTrue
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import okhttp3.mockwebserver.SocketPolicy
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import pl.dobrenewsy.data.AppDatabase
import pl.dobrenewsy.data.NewsDao

@RunWith(RobolectricTestRunner::class)
class FeedSyncTest {
    private lateinit var server: MockWebServer
    private lateinit var db: AppDatabase
    private lateinit var dao: NewsDao
    private val context: Context get() = ApplicationProvider.getApplicationContext()
    private val now = 1_797_120_000_000L // 2026-12-13

    @BeforeTest
    fun setUp() {
        server = MockWebServer().also { it.start() }
        db = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
        dao = db.news()
    }

    @AfterTest
    fun tearDown() {
        server.shutdown()
        db.close()
    }

    private fun sync() = FeedSync(dao, server.url("/feed.json").toString(), context, now = { now })

    private fun feed(vararg ids: String, published: String = "2026-12-12T19:57:58Z") =
        """{"version":1,"sources":[{"name":"Demo","url":"https://example.org/"}],"items":[""" +
            ids.joinToString(",") { """{"id":"$it","title":"Tytuł $it","summary":"Skrót","url":"https://example.org/$it","source":"Demo","region":"pl","lang":"pl","published":"$published"}""" } +
            "]}"

    @Test
    fun `zapisuje newsy i zrodla oraz znacznik synchronizacji`() = runBlocking<Unit> {
        server.enqueue(MockResponse().setBody(feed("a", "b")))
        assertEquals(SyncResult.Ok(2), sync().run())
        assertEquals(2, dao.count())
        assertEquals("Demo", dao.observeSources().first().single().name)
        assertEquals(now, SyncStatus.lastSync(context))
    }

    @Test
    fun `kolejna synchronizacja nie zdejmuje ulubionych`() = runBlocking<Unit> {
        server.enqueue(MockResponse().setBody(feed("a")))
        sync().run()
        dao.toggleFavorite("a")
        server.enqueue(MockResponse().setBody(feed("a")))
        sync().run()
        assertTrue(dao.observe("fav", "").first().single().favorite)
    }

    @Test
    fun `blad HTTP to Offline a baza zostaje`() = runBlocking<Unit> {
        server.enqueue(MockResponse().setBody(feed("a")))
        sync().run()
        server.enqueue(MockResponse().setResponseCode(503))
        assertIs<SyncResult.Offline>(sync().run())
        assertEquals(1, dao.count())
    }

    @Test
    fun `zerwane polaczenie to Offline`() = runBlocking<Unit> {
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AT_START))
        assertIs<SyncResult.Offline>(sync().run())
    }

    @Test
    fun `niepoprawny feed to BadFeed`() = runBlocking<Unit> {
        server.enqueue(MockResponse().setBody("to nie json"))
        assertIs<SyncResult.BadFeed>(sync().run())
        assertEquals(0, dao.count())
    }

    @Test
    fun `zbyt duzy feed jest odrzucany`() = runBlocking<Unit> {
        server.enqueue(MockResponse().setBody("x".repeat((FeedSync.MAX_BYTES + 10).toInt())))
        assertIs<SyncResult.Offline>(sync().run())
    }

    @Test
    fun `stare newsy sa usuwane poza ulubionymi`() = runBlocking<Unit> {
        server.enqueue(MockResponse().setBody(feed("old", "fav")))
        sync().run()
        dao.toggleFavorite("fav")
        val later = now + 40L * 24 * 3600 * 1000
        server.enqueue(MockResponse().setBody(feed("new", published = "2027-01-20T00:00:00Z")))
        FeedSync(dao, server.url("/feed.json").toString(), context, now = { later }).run()
        assertEquals(setOf("fav", "new"), dao.observe("all", "").first().map { it.id }.toSet())
    }
}
