package pl.dobrenewsy.data

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import kotlin.test.AfterTest
import kotlin.test.BeforeTest
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@RunWith(RobolectricTestRunner::class)
class NewsDaoTest {
    private lateinit var db: AppDatabase
    private lateinit var dao: NewsDao

    @BeforeTest
    fun setUp() {
        val context: Context = ApplicationProvider.getApplicationContext()
        db = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
        dao = db.news()
    }

    @AfterTest
    fun tearDown() = db.close()

    private fun n(id: String, title: String = "Tytuł $id", region: String = "pl", published: Long = 1000, summary: String = "") =
        NewsEntity(id, title, summary, "https://example.org/$id", "Demo", region, "pl", published, false, 1)

    @Test
    fun `sortuje od najnowszych i filtruje po regionie`() = runBlocking<Unit> {
        dao.upsert(listOf(n("a", published = 1), n("b", region = "world", published = 3), n("c", published = 2)))
        assertEquals(listOf("b", "c", "a"), dao.observe("all", "").first().map { it.id })
        assertEquals(listOf("c", "a"), dao.observe("pl", "").first().map { it.id })
        assertEquals(listOf("b"), dao.observe("world", "").first().map { it.id })
    }

    @Test
    fun `wyszukiwanie w tytule i skrocie`() = runBlocking<Unit> {
        dao.upsert(listOf(n("a", title = "Szczepionka działa"), n("b", summary = "o szczepionce"), n("c")))
        assertEquals(setOf("a", "b"), dao.observe("all", "szczepion").first().map { it.id }.toSet())
    }

    @Test
    fun `upsert aktualizuje tresc i zachowuje ulubione`() = runBlocking<Unit> {
        dao.upsert(listOf(n("a", title = "stary")))
        dao.toggleFavorite("a")
        dao.upsert(listOf(n("a", title = "nowy")))
        val item = dao.observe("fav", "").first().single()
        assertEquals("nowy", item.title)
    }

    @Test
    fun `toggleFavorite przelacza w obie strony`() = runBlocking<Unit> {
        dao.upsert(listOf(n("a")))
        dao.toggleFavorite("a")
        assertEquals(1, dao.observe("fav", "").first().size)
        dao.toggleFavorite("a")
        assertEquals(0, dao.observe("fav", "").first().size)
    }

    @Test
    fun `replaceSources zastepuje liste`() = runBlocking<Unit> {
        dao.replaceSources(listOf(SourceEntity("B", "u"), SourceEntity("A", "u")))
        dao.replaceSources(listOf(SourceEntity("C", "u")))
        assertEquals(listOf("C"), dao.observeSources().first().map { it.name })
    }
}
