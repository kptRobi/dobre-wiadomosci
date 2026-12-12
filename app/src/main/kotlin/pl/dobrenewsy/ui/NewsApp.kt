package pl.dobrenewsy.ui

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.text.format.DateUtils
import androidx.activity.compose.BackHandler
import androidx.browser.customtabs.CustomTabsIntent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.horizontalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.outlined.Star
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import pl.dobrenewsy.data.NewsEntity

@Composable
fun NewsApp(vm: NewsViewModel = viewModel(factory = NewsViewModel.Factory)) {
    var showSources by rememberSaveable { mutableStateOf(false) }
    if (showSources) {
        BackHandler { showSources = false }
        SourcesScreen(vm) { showSources = false }
    } else {
        NewsScreen(vm) { showSources = true }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun NewsScreen(vm: NewsViewModel, onSources: () -> Unit) {
    val items by vm.items.collectAsStateWithLifecycle()
    val filter by vm.filter.collectAsState()
    val query by vm.query.collectAsState()
    val refreshing by vm.refreshing.collectAsState()
    val message by vm.message.collectAsState()
    val lastSync by vm.lastSync.collectAsState()
    val snackbar = remember { SnackbarHostState() }
    val context = LocalContext.current

    LaunchedEffect(message) {
        message?.let { snackbar.showSnackbar(it); vm.messageShown() }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Dobre Newsy") },
                actions = {
                    TextButton(onClick = onSources) { Text("Źródła") }
                    IconButton(onClick = vm::refresh, enabled = !refreshing) {
                        Icon(Icons.Filled.Refresh, contentDescription = "Odśwież")
                    }
                },
            )
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { padding ->
        Column(Modifier.padding(padding).fillMaxSize()) {
            if (refreshing) LinearProgressIndicator(Modifier.fillMaxWidth())
            OutlinedTextField(
                value = query,
                onValueChange = { vm.query.value = it },
                label = { Text("Szukaj") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
            )
            Row(
                Modifier.horizontalScroll(rememberScrollState()).padding(horizontal = 16.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                NewsFilter.entries.forEach { f ->
                    FilterChip(selected = f == filter, onClick = { vm.filter.value = f }, label = { Text(f.label) })
                }
            }
            if (lastSync > 0) {
                Text(
                    "Ostatnia aktualizacja: " + DateUtils.getRelativeTimeSpanString(lastSync, System.currentTimeMillis(), DateUtils.MINUTE_IN_MILLIS),
                    style = MaterialTheme.typography.labelSmall,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp),
                )
            }
            if (items.isEmpty()) {
                EmptyState(filter, query.isNotBlank(), refreshing)
            } else {
                LazyColumn(
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    items(items, key = { it.id }) { news ->
                        NewsCard(news, onOpen = { openLink(context, news.url) }, onFavorite = { vm.toggleFavorite(news.id) })
                    }
                }
            }
        }
    }
}

@Composable
private fun EmptyState(filter: NewsFilter, searching: Boolean, refreshing: Boolean) {
    val text = when {
        searching -> "Nic nie pasuje do wyszukiwania."
        filter == NewsFilter.FAV -> "Brak ulubionych. Oznacz gwiazdką newsy, które chcesz zachować."
        refreshing -> "Pobieram dobre wiadomości…"
        else -> "Brak newsów. Połącz się z internetem i odśwież, a potem wszystko będzie dostępne także offline."
    }
    Text(text, modifier = Modifier.padding(24.dp), style = MaterialTheme.typography.bodyLarge)
}

@Composable
private fun NewsCard(news: NewsEntity, onOpen: () -> Unit, onFavorite: () -> Unit) {
    Card(Modifier.fillMaxWidth().clickable(onClick = onOpen)) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(news.title, style = MaterialTheme.typography.titleMedium)
            if (news.summary.isNotBlank()) {
                Text(news.summary, style = MaterialTheme.typography.bodyMedium, maxLines = 4, overflow = TextOverflow.Ellipsis)
            }
            Row(Modifier.fillMaxWidth(), verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                Text(
                    "${news.source} · " + DateUtils.getRelativeTimeSpanString(news.published, System.currentTimeMillis(), DateUtils.MINUTE_IN_MILLIS),
                    style = MaterialTheme.typography.labelMedium,
                    modifier = Modifier.weight(1f),
                )
                IconButton(onClick = onFavorite) {
                    Icon(
                        if (news.favorite) Icons.Filled.Star else Icons.Outlined.Star,
                        contentDescription = if (news.favorite) "Usuń z ulubionych" else "Dodaj do ulubionych",
                    )
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SourcesScreen(vm: NewsViewModel, onBack: () -> Unit) {
    val sources by vm.sources.collectAsStateWithLifecycle()
    val context = LocalContext.current
    Scaffold(topBar = {
        TopAppBar(title = { Text("Źródła") }, navigationIcon = { TextButton(onClick = onBack) { Text("Wstecz") } })
    }) { padding ->
        LazyColumn(Modifier.padding(padding), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            item {
                Text(
                    "Aplikacja pokazuje tylko tytuł, krótki skrót i link. Treść należy do wydawców; po dotknięciu newsa otwiera się strona źródła. " +
                        "Newsy wybiera i streszcza model AI (Claude), dlatego możliwe są błędy. Zawsze sprawdzaj źródło.",
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
            items(sources, key = { it.name }) { s ->
                Text(
                    s.name,
                    style = MaterialTheme.typography.titleSmall,
                    modifier = Modifier.fillMaxWidth().clickable(enabled = s.url.startsWith("http")) { openLink(context, s.url) }.padding(vertical = 8.dp),
                )
            }
        }
    }
}

private fun openLink(context: Context, url: String) {
    val uri = Uri.parse(url)
    if (uri.scheme != "https" && uri.scheme != "http") return
    try {
        CustomTabsIntent.Builder().build().launchUrl(context, uri)
    } catch (_: ActivityNotFoundException) {
        try {
            context.startActivity(Intent(Intent.ACTION_VIEW, uri).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: ActivityNotFoundException) {
            // brak przeglądarki: nic nie robimy
        }
    }
}
