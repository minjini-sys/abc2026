package com.callsafe.app.nav

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.callsafe.app.data.CheckResult
import com.callsafe.app.data.OnboardingPrefs
import com.callsafe.app.ui.screens.CallWarningScreen
import com.callsafe.app.ui.screens.FamilyScreen
import com.callsafe.app.ui.screens.HistoryScreen
import com.callsafe.app.ui.screens.HomeScreen
import com.callsafe.app.ui.screens.OnboardingScreen
import com.callsafe.app.ui.screens.SettingsScreen
import com.callsafe.app.ui.screens.VerdictScreen
import com.callsafe.app.ui.theme.Sem

private val DEFAULT_VERDICT = CheckResult("010-2345-6789", "방금", Sem.Danger, "이 번호에 대해 확인할 수 있는 정보예요.")

/**
 * Optional incoming-call number handed off from [com.callsafe.app.detection.CallSafeCallScreeningService]
 * via [com.callsafe.app.MainActivity]'s intent extras — set once at app start, read by the call-warning route.
 */
var pendingIncomingNumber: String? = null

/**
 * Set by [com.callsafe.app.MainActivity] when launched from an SMS or screenshot notification —
 * unlike a call, the content was already auto-read under a granted permission, so there's no
 * consent step to pass through; the app opens straight to the verdict.
 */
var pendingExternalVerdict: CheckResult? = null

@Composable
fun CallSafeApp(startAtOnboarding: Boolean, onRequestCallScreeningRole: () -> Unit) {
    val context = LocalContext.current
    val navController = rememberNavController()
    var pendingVerdict by remember { mutableStateOf(pendingExternalVerdict) }
    val startDestination = when {
        startAtOnboarding -> CallSafeRoute.ONBOARDING
        pendingExternalVerdict != null -> CallSafeRoute.VERDICT
        else -> CallSafeRoute.HOME
    }
    pendingExternalVerdict = null

    fun openVerdict(result: CheckResult) {
        pendingVerdict = result
        navController.navigate(CallSafeRoute.VERDICT)
    }

    NavHost(
        navController = navController,
        startDestination = startDestination,
    ) {
        composable(CallSafeRoute.ONBOARDING) {
            OnboardingScreen(
                onDone = {
                    OnboardingPrefs.setOnboarded(context, true)
                    // Step 3 is the call-detection permission — ask the OS to make CallSafe the
                    // call-screening app right as onboarding finishes, while the "why" is fresh.
                    onRequestCallScreeningRole()
                    navController.navigate(CallSafeRoute.HOME) {
                        popUpTo(CallSafeRoute.ONBOARDING) { inclusive = true }
                    }
                },
            )
        }
        composable(CallSafeRoute.HOME) {
            HomeScreen(
                onNavigate = { navController.navigate(it) },
                onOpenVerdict = ::openVerdict,
                onDemoCall = { navController.navigate(CallSafeRoute.CALL_WARNING) },
            )
        }
        composable(CallSafeRoute.CALL_WARNING) {
            CallWarningScreen(
                number = pendingIncomingNumber ?: "010-2345-6789",
                onRecordAnalyzed = {
                    openVerdict(CheckResult(pendingIncomingNumber ?: "010-2345-6789", "방금", Sem.Danger, "국민건강보험공단 사칭 의심"))
                },
                onAnswerAnyway = { navController.popBackStack() },
            )
        }
        composable(CallSafeRoute.VERDICT) {
            VerdictScreen(
                result = pendingVerdict ?: DEFAULT_VERDICT,
                onClose = { navController.popBackStack(CallSafeRoute.HOME, inclusive = false) },
            )
        }
        composable(CallSafeRoute.FAMILY) {
            FamilyScreen(onNavigate = { navController.navigate(it) { launchSingleTop = true } })
        }
        composable(CallSafeRoute.HISTORY) {
            HistoryScreen(
                onNavigate = { navController.navigate(it) { launchSingleTop = true } },
                onOpenVerdict = ::openVerdict,
            )
        }
        composable(CallSafeRoute.SETTINGS) {
            SettingsScreen(
                onNavigate = { navController.navigate(it) { launchSingleTop = true } },
                onReplayOnboarding = { navController.navigate(CallSafeRoute.ONBOARDING) },
            )
        }
    }
}
