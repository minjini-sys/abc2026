package com.callsafe.app

import android.Manifest
import android.content.Intent
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.ContextCompat
import com.callsafe.app.data.CheckResult
import com.callsafe.app.data.OnboardingPrefs
import com.callsafe.app.detection.CallScreeningRole
import com.callsafe.app.detection.EXTRA_INCOMING_NUMBER
import com.callsafe.app.detection.EXTRA_VERDICT_NOTE
import com.callsafe.app.detection.EXTRA_VERDICT_NUMBER
import com.callsafe.app.detection.EXTRA_VERDICT_SEM
import com.callsafe.app.detection.ProtectionWatcherService
import com.callsafe.app.nav.CallSafeApp
import com.callsafe.app.nav.pendingExternalVerdict
import com.callsafe.app.nav.pendingIncomingNumber
import com.callsafe.app.ui.theme.CallSafeTheme
import com.callsafe.app.ui.theme.Sem

private val RUNTIME_PERMISSIONS: Array<String> = buildList {
    add(Manifest.permission.RECEIVE_SMS)
    add(Manifest.permission.READ_SMS)
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
        add(Manifest.permission.READ_MEDIA_IMAGES)
        add(Manifest.permission.READ_MEDIA_AUDIO)
        add(Manifest.permission.POST_NOTIFICATIONS)
    } else {
        add(Manifest.permission.READ_EXTERNAL_STORAGE)
    }
}.toTypedArray()

class MainActivity : ComponentActivity() {

    // The OS shows its own confirmation UI for the call-screening role grant.
    private val roleRequestLauncher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) {}

    private val permissionLauncher = registerForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) {
        startProtectionWatcherIfPermitted()
    }

    private fun finishOnboarding() {
        permissionLauncher.launch(RUNTIME_PERMISSIONS)
        CallScreeningRole.requestIntent(this)?.let { roleRequestLauncher.launch(it) }
    }

    private fun startProtectionWatcherIfPermitted() {
        val mediaPermission = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            Manifest.permission.READ_MEDIA_IMAGES
        } else {
            Manifest.permission.READ_EXTERNAL_STORAGE
        }
        if (ContextCompat.checkSelfPermission(this, mediaPermission) == android.content.pm.PackageManager.PERMISSION_GRANTED) {
            ContextCompat.startForegroundService(this, Intent(this, ProtectionWatcherService::class.java))
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        // Set by CallSafeCallScreeningService when it launches this activity for a flagged call.
        intent?.getStringExtra(EXTRA_INCOMING_NUMBER)?.let { pendingIncomingNumber = it }

        // Set by SmsReceiver / ProtectionWatcherService — content was already auto-read, so we
        // skip straight to the verdict instead of the call-warning consent step.
        intent?.getStringExtra(EXTRA_VERDICT_NUMBER)?.let { number ->
            val sem = intent?.getStringExtra(EXTRA_VERDICT_SEM)?.let { runCatching { Sem.valueOf(it) }.getOrNull() } ?: Sem.Caution
            val note = intent?.getStringExtra(EXTRA_VERDICT_NOTE).orEmpty()
            pendingExternalVerdict = CheckResult(number, "방금", sem, note)
        }

        val startAtOnboarding = !OnboardingPrefs.isOnboarded(this)
        if (!startAtOnboarding) startProtectionWatcherIfPermitted()

        setContent {
            CallSafeTheme {
                CallSafeApp(
                    startAtOnboarding = startAtOnboarding,
                    onRequestCallScreeningRole = ::finishOnboarding,
                )
            }
        }
    }
}
