package com.callsafe.app.detection

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.provider.Telephony
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import com.callsafe.app.MainActivity
import com.callsafe.app.data.BackendApi
import com.callsafe.app.data.CheckResult
import com.callsafe.app.ui.theme.Sem
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

private const val CHANNEL_ID = "callsafe_sms_warning"
private const val CHANNEL_NAME = "문자 위험 알림"
private const val NOTIFICATION_ID = 1002

/**
 * Fires for every incoming SMS once the user has granted RECEIVE_SMS/READ_SMS during
 * onboarding — no per-message action needed from them. Calls the backend's
 * POST /api/analyze-text (RAG + 더치트/화이트리스트 판정) for each message.
 */
class SmsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Telephony.Sms.Intents.SMS_RECEIVED_ACTION) return

        val messages = Telephony.Sms.Intents.getMessagesFromIntent(intent)
        val sender = messages.firstOrNull()?.originatingAddress ?: return
        val body = messages.joinToString(separator = "") { it.messageBody ?: "" }
        if (body.isBlank()) return

        // BroadcastReceivers can be torn down the moment onReceive() returns — goAsync() keeps
        // this one alive until we explicitly call finish() after the network call completes.
        val pendingResult = goAsync()
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val result = BackendApi.analyzeText(body)
                if (result.type != Sem.Safe) notifyResult(context, sender, result)
            } catch (e: Exception) {
                android.util.Log.w("SmsReceiver", "analyze-text 호출 실패: ${e.message}")
            } finally {
                pendingResult.finish()
            }
        }
    }

    private fun notifyResult(context: Context, sender: String, result: CheckResult) {
        ensureChannel(context)

        val contentIntent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra(EXTRA_VERDICT_NUMBER, sender)
            putExtra(EXTRA_VERDICT_NOTE, result.note)
            putExtra(EXTRA_VERDICT_SEM, result.type.name)
        }
        val pendingIntent = PendingIntent.getActivity(
            context,
            1,
            contentIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )

        val notification = NotificationCompat.Builder(context, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_alert)
            .setContentTitle("이 문자, 확인이 필요할 수 있어요")
            .setContentText("$sender · ${result.note}")
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setContentIntent(pendingIntent)
            .setAutoCancel(true)
            .build()

        val hasPermission = Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU ||
            ActivityCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
        if (hasPermission) {
            NotificationManagerCompat.from(context).notify(NOTIFICATION_ID, notification)
        }
    }

    private fun ensureChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = context.getSystemService(NotificationManager::class.java)
            if (manager.getNotificationChannel(CHANNEL_ID) == null) {
                manager.createNotificationChannel(
                    NotificationChannel(CHANNEL_ID, CHANNEL_NAME, NotificationManager.IMPORTANCE_HIGH),
                )
            }
        }
    }
}
