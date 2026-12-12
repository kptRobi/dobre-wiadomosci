package pl.dobrenewsy.data

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Transaction
import kotlinx.coroutines.flow.Flow

@Dao
abstract class NewsDao {
    /** filter: "all" | "pl" | "world" | "fav" */
    @Query(
        """
        SELECT * FROM news
        WHERE (:filter = 'all' OR (:filter = 'fav' AND favorite = 1) OR (:filter IN ('pl', 'world') AND region = :filter))
          AND (:query = '' OR title LIKE '%' || :query || '%' OR summary LIKE '%' || :query || '%')
        ORDER BY published DESC
        """,
    )
    abstract fun observe(filter: String, query: String): Flow<List<NewsEntity>>

    @Query("SELECT * FROM source ORDER BY name")
    abstract fun observeSources(): Flow<List<SourceEntity>>

    @Query("UPDATE news SET favorite = NOT favorite WHERE id = :id")
    abstract suspend fun toggleFavorite(id: String)

    @Query("SELECT COUNT(*) FROM news")
    abstract suspend fun count(): Int

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    protected abstract suspend fun insertIgnore(items: List<NewsEntity>): List<Long>

    @Query(
        "UPDATE news SET title = :title, summary = :summary, url = :url, source = :source, region = :region, " +
            "lang = :lang, published = :published, fetchedAt = :fetchedAt WHERE id = :id",
    )
    protected abstract suspend fun update(
        id: String, title: String, summary: String, url: String, source: String,
        region: String, lang: String, published: Long, fetchedAt: Long,
    )

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    protected abstract suspend fun insertSources(sources: List<SourceEntity>)

    @Query("DELETE FROM source")
    protected abstract suspend fun clearSources()

    /** Nie zdejmuje ulubionych flagi favorite: aktualizuje tylko treść. */
    @Transaction
    open suspend fun upsert(items: List<NewsEntity>) {
        val results = insertIgnore(items)
        items.forEachIndexed { i, n ->
            if (results[i] == -1L) update(n.id, n.title, n.summary, n.url, n.source, n.region, n.lang, n.published, n.fetchedAt)
        }
    }

    @Transaction
    open suspend fun replaceSources(sources: List<SourceEntity>) {
        clearSources()
        insertSources(sources)
    }

    /** Usuwa stare newsy z wyjątkiem ulubionych. */
    @Query("DELETE FROM news WHERE favorite = 0 AND published < :cutoff")
    abstract suspend fun pruneOlderThan(cutoff: Long)
}
