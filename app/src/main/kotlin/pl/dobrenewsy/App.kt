package pl.dobrenewsy

import android.app.Application
import pl.dobrenewsy.data.AppDatabase
import pl.dobrenewsy.sync.FeedSync
import pl.dobrenewsy.sync.SyncWorker

class App : Application() {
    val db: AppDatabase by lazy { AppDatabase.create(this) }
    val feedSync: FeedSync by lazy { FeedSync(db.news(), BuildConfig.FEED_URL, this) }

    override fun onCreate() {
        super.onCreate()
        SyncWorker.schedule(this)
    }
}
