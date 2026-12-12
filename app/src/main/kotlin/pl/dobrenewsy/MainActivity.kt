package pl.dobrenewsy

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import pl.dobrenewsy.ui.DobreNewsyTheme
import pl.dobrenewsy.ui.NewsApp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { DobreNewsyTheme { NewsApp() } }
    }
}
