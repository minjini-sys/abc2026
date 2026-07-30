package com.callsafe.app.detection

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.telecom.Call
import android.telecom.CallScreeningService
import android.telecom.CallScreeningService.CallResponse
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import com.callsafe.app.MainActivity

private const val CHANNEL_ID = "callsafe_call_warning"
private const val CHANNEL_NAME = "전화 위험 알림"
private const val NOTIFICATION_ID = 1001

/**
 * Registered via ROLE_CALL_SCREENING (see [CallScreeningRole]); the OS invokes [onScreenCall]
 * the instant a call rings, before the user answers, with only the caller ID — never audio.
 *
 * TODO(backend): [isFlagged] is a local placeholder until POST /api/check-number exists
 * (더치트 blacklist + RAG-built official-number whitelist). Swap it out once the backend lands.
 */
class CallSafeCallScreeningService : CallScreeningService() {

    override fun onScreenCall(callDetails: Call.Details) {
        val number = callDetails.handle?.schemeSpecificPart.orEmpty()

        // CallSafe informs, it never decides for the user — the call always rings through.
        respondToCall(callDetails, CallResponse.Builder().build())

        if (number.isNotBlank() && isFlagged(number)) {
            notifyIncomingRisk(number)
        }
    }

    private fun isFlagged(number: String): Boolean =
        number.filter { it.isDigit() } in setOf("0212345678", "01023456789")

    private fun notifyIncomingRisk(number: String) {
        ensureChannel()

        val contentIntent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra(EXTRA_INCOMING_NUMBER, number)
        }
        val pendingIntent = PendingIntent.getActivity(
            this,
            0,
            contentIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )

        val notification = NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_alert)
            .setContentTitle("이 번호, 확인이 필요할 수 있어요")
            .setContentText(number)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setCategory(NotificationCompat.CATEGORY_CALL)
            .setFullScreenIntent(pendingIntent, true)
            .setContentIntent(pendingIntent)
            .setAutoCancel(true)
            .build()

        val hasPermission = Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU ||
            ActivityCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
        if (hasPermission) {
            NotificationManagerCompat.from(this).notify(NOTIFICATION_ID, notification)
        }
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(NotificationManager::class.java)
            if (manager.getNotificationChannel(CHANNEL_ID) == null) {
                manager.createNotificationChannel(
                    NotificationChannel(CHANNEL_ID, CHANNEL_NAME, NotificationManager.IMPORTANCE_HIGH),
                )
            }
        }
    }
}
