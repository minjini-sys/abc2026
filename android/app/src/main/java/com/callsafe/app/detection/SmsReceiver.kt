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
import com.callsafe.app.ui.theme.Sem

private const val CHANNEL_ID = "callsafe_sms_warning"
private const val CHANNEL_NAME = "문자 위험 알림"
private const val NOTIFICATION_ID = 1002

/**
 * Fires for every incoming SMS once the user has granted RECEIVE_SMS/READ_SMS during
 * onboarding — no per-message action needed from them.
 *
 * TODO(backend): [classify] is a local keyword placeholder for POST /api/analyze-text
 * (entity extraction → 더치트/화이트리스트 대조 → RAG+LLM 판정). Swap it out once the backend lands.
 */
class SmsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Telephony.Sms.Intents.SMS_RECEIVED_ACTION) return

        val messages = Telephony.Sms.Intents.getMessagesFromIntent(intent)
        val sender = messages.firstOrNull()?.originatingAddress ?: return
        val body = messages.joinToString(separator = "") { it.messageBody ?: "" }

        val (sem, note) = classify(body)
        if (sem == null) return // nothing worth interrupting the user for

        notifyResult(context, sender, sem, note)
    }

    private fun classify(body: String): Pair<Sem?, String> {
        val riskWords = listOf("계좌", "인증번호", "택배", "미납", "체납", "링크", "http")
        val hits = riskWords.count { body.contains(it) }
        return when {
            hits >= 2 -> Sem.Caution to "자주 쓰이는 사기 문구가 여러 개 포함되어 있어요."
            else -> null to ""
        }
    }

    private fun notifyResult(context: Context, sender: String, sem: Sem, note: String) {
        ensureChannel(context)

        val contentIntent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra(EXTRA_VERDICT_NUMBER, sender)
            putExtra(EXTRA_VERDICT_NOTE, note)
            putExtra(EXTRA_VERDICT_SEM, sem.name)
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
            .setContentText("$sender · $note")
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
