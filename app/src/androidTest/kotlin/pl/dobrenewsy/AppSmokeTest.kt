package pl.dobrenewsy

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.assertIsDisplayed
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import pl.dobrenewsy.data.AppDatabase
import pl.dobrenewsy.data.NewsEntity

/** Testy na prawdziwym emulatorze: start apki i baza Room na realnym SQLite. */
@RunWith(AndroidJUnit4::class)
class AppSmokeTest {
    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    @Test
    fun appStartsAndShowsRefreshButton() {
        compose.onNodeWithContentDescription("Odśwież").assertIsDisplayed()
    }

    @Test
    fun roomRoundTripOnDevice() = runBlocking<Unit> {
        val ctx = ApplicationProvider.getApplicationContext<android.content.Context>()
        val db = Room.inMemoryDatabaseBuilder(ctx, AppDatabase::class.java).build()
        try {
            db.news().upsert(listOf(NewsEntity("a", "T", "S", "https://example.org/a", "Demo", "pl", "pl", 1, false, 1)))
            assertEquals("T", db.news().observe("all", "").first().single().title)
        } finally {
            db.close()
        }
    }
}
