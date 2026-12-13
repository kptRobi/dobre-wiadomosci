package pl.dobrenewsy.ui

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import kotlin.test.AfterTest
import kotlin.test.BeforeTest
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertNull
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import pl.dobrenewsy.data.AppDatabase
import pl.dobrenewsy.data.NewsEntity
import pl.dobrenewsy.sync.FeedSync
import pl.dobrenewsy.sync.SyncStatus

@OptIn(ExperimentalCoroutinesApi::class)
@RunWith(RobolectricTestRunner::class)
class NewsViewModelTest {
    private lateinit var server: MockWebServer
    private lateinit var db: AppDatabase
    private val context: Context get() = ApplicationProvider.getApplicationContext()
    private val dispatcher = StandardTestDispatcher()

    @BeforeTest
    fun setUp() {
        Dispatchers.setMain(dispatcher)
        server = MockWebServer().also { it.start() }
        db = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
    }

    @AfterTest
    fun tearDown() {
        Dispatchers.resetMain()
        server.shutdown()
        db.close()
    }

    private fun vm(clock: () -> Long = { 10L * 3600 * 1000 }) =
        NewsViewModel(db.news(), FeedSync(db.news(), server.url("/f.json").toString(), context), context, clock)

    private val feed = """{"version":1,"items":[{"id":"a","title":"A","url":"https://e.org/a","published":"2026-12-12T10:00:00Z"}]}"""

    /** FeedSync i Room działają na prawdziwych wątkach (IO), więc obok wirtualnego czasu czekamy też realnie. */
    private suspend fun TestScope.settle(cond: suspend () -> Boolean) {
        repeat(400) {
            advanceUntilIdle()
            if (cond()) return
            Thread.sleep(25)
        }
        throw AssertionError("warunek nie został spełniony w czasie")
    }

    @Test
    fun `swieza synchronizacja nie odswieza przy starcie`() = runTest(dispatcher) {
        SyncStatus.markSynced(context, 10L * 3600 * 1000)
        val vm = vm()
        advanceUntilIdle()
        assertEquals(0, server.requestCount)
        assertEquals(false, vm.refreshing.value)
    }

    @Test
    fun `nieaktualne dane odswiezaja sie przy starcie`() = runTest(dispatcher) {
        server.enqueue(MockResponse().setBody(feed))
        val vm = vm()
        settle { server.requestCount == 1 && !vm.refreshing.value }
        assertEquals(1, db.news().count())
        assertNull(vm.message.value)
    }

    @Test
    fun `brak sieci pokazuje komunikat a messageShown go czysci`() = runTest(dispatcher) {
        server.enqueue(MockResponse().setResponseCode(500))
        val vm = vm()
        settle { server.requestCount == 1 && !vm.refreshing.value }
        assertNotNull(vm.message.value)
        vm.messageShown()
        assertNull(vm.message.value)
    }

    @Test
    fun `niepoprawny feed pokazuje komunikat`() = runTest(dispatcher) {
        server.enqueue(MockResponse().setBody("śmieci"))
        val vm = vm()
        settle { server.requestCount == 1 && !vm.refreshing.value }
        assertNotNull(vm.message.value)
    }

    @Test
    fun `filtr ulubionych i szukanie`() = runTest(dispatcher) {
        SyncStatus.markSynced(context, 10L * 3600 * 1000)
        db.news().upsert(listOf(NewsEntity("a", "A", "", "https://e.org/a", "S", "pl", "pl", 1, false, 1)))
        db.news().toggleFavorite("a")
        val vm = vm()
        vm.filter.value = NewsFilter.FAV
        vm.query.value = " A "
        backgroundScope.launch { vm.items.collect {} }
        settle { vm.items.value.map { it.id } == listOf("a") }
    }

    @Test
    fun `toggleFavorite zapisuje w bazie`() = runTest(dispatcher) {
        SyncStatus.markSynced(context, 10L * 3600 * 1000)
        db.news().upsert(listOf(NewsEntity("a", "A", "", "https://e.org/a", "S", "pl", "pl", 1, false, 1)))
        val vm = vm()
        vm.toggleFavorite("a")
        settle { db.news().observe("fav", "").first().isNotEmpty() }
    }
}
