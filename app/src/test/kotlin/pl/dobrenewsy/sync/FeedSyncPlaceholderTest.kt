package pl.dobrenewsy.sync

import kotlin.test.Test
import kotlin.test.assertTrue

class FeedSyncPlaceholderTest {
    @Test
    fun `limit rozmiaru feedu jest rozsadny`() {
        assertTrue(FeedSync.MAX_BYTES in 1_000_000..10_000_000)
        assertTrue(FeedSync.RETENTION_MS > 14L * 24 * 3600 * 1000)
    }
}
