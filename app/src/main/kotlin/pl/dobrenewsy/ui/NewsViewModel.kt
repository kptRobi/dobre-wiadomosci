package pl.dobrenewsy.ui

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import pl.dobrenewsy.App
import pl.dobrenewsy.data.NewsDao
import pl.dobrenewsy.data.NewsEntity
import pl.dobrenewsy.data.SourceEntity
import pl.dobrenewsy.sync.FeedSync
import pl.dobrenewsy.sync.SyncResult
import pl.dobrenewsy.sync.SyncStatus

enum class NewsFilter(val key: String, val label: String) {
    ALL("all", "Wszystkie"),
    PL("pl", "Polska"),
    WORLD("world", "Świat"),
    FAV("fav", "Ulubione"),
}

@OptIn(ExperimentalCoroutinesApi::class)
class NewsViewModel(
    private val dao: NewsDao,
    private val feedSync: FeedSync,
    private val context: Context,
    private val clock: () -> Long = System::currentTimeMillis,
) : ViewModel() {

    val filter = MutableStateFlow(NewsFilter.ALL)
    val query = MutableStateFlow("")
    val refreshing = MutableStateFlow(false)
    val message = MutableStateFlow<String?>(null)
    val lastSync = MutableStateFlow(SyncStatus.lastSync(context))

    val items: StateFlow<List<NewsEntity>> = combine(filter, query) { f, q -> f.key to q.trim() }
        .flatMapLatest { (f, q) -> dao.observe(f, q) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    val sources: StateFlow<List<SourceEntity>> = dao.observeSources()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    init {
        // Pierwsze uruchomienie lub dawno bez synchronizacji: odśwież od razu (offline też działa, bo UI czyta z bazy).
        if (clock() - lastSync.value > STALE_MS) refresh()
    }

    fun refresh() {
        if (refreshing.value) return
        viewModelScope.launch {
            refreshing.value = true
            message.value = when (val r = feedSync.run()) {
                is SyncResult.Ok -> null
                is SyncResult.Offline -> "Brak połączenia. Pokazuję zapisane newsy."
                is SyncResult.BadFeed -> "Serwer zwrócił niepoprawne dane. Pokazuję zapisane newsy."
            }
            lastSync.update { SyncStatus.lastSync(context) }
            refreshing.value = false
        }
    }

    fun toggleFavorite(id: String) = viewModelScope.launch { dao.toggleFavorite(id) }
    fun messageShown() { message.value = null }

    companion object {
        const val STALE_MS = 60L * 60 * 1000
        val Factory: ViewModelProvider.Factory = viewModelFactory {
            initializer {
                val app = this[ViewModelProvider.AndroidViewModelFactory.APPLICATION_KEY] as App
                NewsViewModel(app.db.news(), app.feedSync, app)
            }
        }
    }
}
