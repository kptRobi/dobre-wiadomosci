package pl.dobrenewsy.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertNotNull
import kotlin.test.assertTrue

class FeedParserTest {
    private fun item(
        id: String = "a1",
        title: String = "Tytuł",
        url: String = "https://example.org/a",
        region: String = "pl",
        published: String = "2026-12-12T19:57:58Z",
    ) = """{"id":"$id","title":"$title","summary":"Skrót.","url":"$url","source":"Demo","region":"$region","lang":"pl","published":"$published"}"""

    private fun feed(vararg items: String, version: Int = 1) =
        """{"version":$version,"generated":"2026-12-12T23:00:00Z","sources":[{"name":"Demo","url":"https://example.org/"}],"count":${items.size},"items":[${items.joinToString(",")}],"nieznane":1}"""

    @Test
    fun `parsuje przykladowy feed z kuratora`() {
        val text = javaClass.getResource("/feed_sample.json")!!.readText()
        val feed = FeedParser.parse(text)
        assertEquals(1, feed.version)
        assertEquals(2, feed.items.size)
        assertEquals("Demo", feed.sources.single().name)
        assertNotNull(feed.items.first().publishedAt())
    }

    @Test
    fun `ignoruje nieznane pola`() {
        assertEquals(1, FeedParser.parse(feed(item())).items.size)
    }

    @Test
    fun `odrzuca wpisy z niebezpiecznym lub brakujacym adresem`() {
        val f = FeedParser.parse(
            feed(
                item(id = "1", url = "javascript:alert(1)"),
                item(id = "2", url = "file:///etc/passwd"),
                item(id = "3", url = ""),
                item(id = "4", url = "http://example.org/ok"),
                item(id = "5", url = "https://example.org/ok"),
            ),
        )
        assertEquals(listOf("4", "5"), f.items.map { it.id })
    }

    @Test
    fun `odrzuca wpisy bez tytulu i z zla data`() {
        val f = FeedParser.parse(feed(item(id = "1", title = " "), item(id = "2", published = "wczoraj"), item(id = "3")))
        assertEquals(listOf("3"), f.items.map { it.id })
    }

    @Test
    fun `nieznany region sprowadza do world a duplikaty id usuwa`() {
        val f = FeedParser.parse(feed(item(id = "1", region = "mars"), item(id = "1"), item(id = "2", region = "pl")))
        assertEquals(listOf("1", "2"), f.items.map { it.id })
        assertEquals(listOf("world", "pl"), f.items.map { it.region })
    }

    @Test
    fun `pusty feed jest poprawny`() {
        assertTrue(FeedParser.parse(feed()).items.isEmpty())
    }

    @Test
    fun `zbyt nowa wersja i bledny json to wyjatek`() {
        assertFailsWith<FeedFormatException> { FeedParser.parse(feed(item(), version = 2)) }
        assertFailsWith<FeedFormatException> { FeedParser.parse("<html>nie json</html>") }
        assertFailsWith<FeedFormatException> { FeedParser.parse("""{"items":"x"}""") }
    }
}
