package pl.dobrenewsy.data

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey

@Entity(tableName = "news", indices = [Index("published"), Index("region")])
data class NewsEntity(
    @PrimaryKey val id: String,
    val title: String,
    val summary: String,
    val url: String,
    val source: String,
    val region: String,
    val lang: String,
    /** epoch ms */
    val published: Long,
    val favorite: Boolean = false,
    val fetchedAt: Long,
)

@Entity(tableName = "source")
data class SourceEntity(
    @PrimaryKey val name: String,
    val url: String,
)
