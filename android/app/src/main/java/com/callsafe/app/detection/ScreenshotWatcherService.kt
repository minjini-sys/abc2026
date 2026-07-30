package com.callsafe.app.detection

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.database.ContentObserver
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.provider.MediaStore
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import com.callsafe.app.MainActivity
import com.callsafe.app.ui.theme.Sem
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.korean.KoreanTextRecognizerOptions

private const val PROTECTION_CHANNEL_ID = "callsafe_protection_status"
private const val PROTECTION_NOTIFICATION_ID = 1000
private const val RESULT_CHANNEL_ID = "callsafe_screenshot_warning"
private const val RESULT_NOTIFICATION_ID = 1003

/**
 * Foreground service that watches for newly saved screenshots (via a MediaStore
 * ContentObserver — no polling) and runs on-device OCR on each one. Only images added
 * after the service starts are read; nothing is uploaded for OCR itself.
 *
 * TODO(backend): [classify] is a local keyword placeholder for POST /api/analyze-text.
 */
class ScreenshotWatcherService : Service() {

    private val recognizer by lazy { TextRecognition.getClient(KoreanTextRecognizerOptions.Builder().build()) }
    private val startedAtMillis = System.currentTimeMillis()

    private val observer = object : ContentObserver(Handler(Looper.getMainLooper())) {
        override fun onChange(selfChange: Boolean, uri: Uri?) {
            if (uri != null) handleNewImage(uri)
        }
    }

    override fun onCreate() {
        super.onCreate()
        startAsForeground()
        contentResolver.registerContentObserver(
            MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
            true,
            observer,
        )
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int = START_STICKY

    override fun onDestroy() {
        contentResolver.unregisterContentObserver(observer)
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun handleNewImage(uri: Uri) {
        val projection = arrayOf(
            MediaStore.Images.Media.DISPLAY_NAME,
            MediaStore.Images.Media.DATE_ADDED,
        )
        contentResolver.query(uri, projection, null, null, null)?.use { cursor ->
            if (!cursor.moveToFirst()) return
            val name = cursor.getString(cursor.getColumnIndexOrThrow(MediaStore.Images.Media.DISPLAY_NAME)) ?: ""
            val addedMillis = cursor.getLong(cursor.getColumnIndexOrThrow(MediaStore.Images.Media.DATE_ADDED)) * 1000

            val looksLikeScreenshot = name.contains("Screenshot", ignoreCase = true) || name.contains("스크린샷")
            val isNew = addedMillis >= startedAtMillis
            if (looksLikeScreenshot && isNew) runOcr(uri)
        }
    }

    private fun runOcr(uri: Uri) {
        val bitmap = contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it) } ?: return
        recognizer.process(InputImage.fromBitmap(bitmap, 0))
            .addOnSuccessListener { visionText ->
                val (sem, note) = classify(visionText.text)
                if (sem != null) notifyResult(sem, note)
            }
    }

    private fun classify(text: String): Pair<Sem?, String> {
        val riskWords = listOf("계좌", "인증번호", "택배", "미납", "체납", "링크", "http", "송금")
        val hits = riskWords.count { text.contains(it) }
        return when {
            hits >= 2 -> Sem.Caution to "캡처한 화면에 자주 쓰이는 사기 문구가 여러 개 포함되어 있어요."
            else -> null to ""
        }
    }

    private fun notifyResult(sem: Sem, note: String) {
        val contentIntent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra(EXTRA_VERDICT_NUMBER, "캡처한 화면")
            putExtra(EXTRA_VERDICT_NOTE, note)
            putExtra(EXTRA_VERDICT_SEM, sem.name)
        }
        val pendingIntent = PendingIntent.getActivity(
            this,
            2,
            contentIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )

        val manager = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && manager.getNotificationChannel(RESULT_CHANNEL_ID) == null) {
            manager.createNotificationChannel(NotificationChannel(RESULT_CHANNEL_ID, "캡처 위험 알림", NotificationManager.IMPORTANCE_HIGH))
        }

        val notification = NotificationCompat.Builder(this, RESULT_CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_alert)
            .setContentTitle("방금 찍은 화면, 확인이 필요할 수 있어요")
            .setContentText(note)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setContentIntent(pendingIntent)
            .setAutoCancel(true)
            .build()

        val hasPermission = Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU ||
            ActivityCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
        if (hasPermission) {
            NotificationManagerCompat.from(this).notify(RESULT_NOTIFICATION_ID, notification)
        }
    }

    private fun startAsForeground() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(NotificationManager::class.java)
            if (manager.getNotificationChannel(PROTECTION_CHANNEL_ID) == null) {
                manager.createNotificationChannel(
                    NotificationChannel(PROTECTION_CHANNEL_ID, "보호 상태", NotificationManager.IMPORTANCE_MIN),
                )
            }
        }

        val notification = NotificationCompat.Builder(this, PROTECTION_CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_lock_idle_lock)
            .setContentTitle("콜세이프가 보호하고 있어요")
            .setContentText("새 스크린샷을 자동으로 확인합니다")
            .setPriority(NotificationCompat.PRIORITY_MIN)
            .setOngoing(true)
            .build()

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(PROTECTION_NOTIFICATION_ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
        } else {
            startForeground(PROTECTION_NOTIFICATION_ID, notification)
        }
    }
}
