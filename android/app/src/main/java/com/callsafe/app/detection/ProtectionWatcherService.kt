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
import com.callsafe.app.data.BackendApi
import com.callsafe.app.data.CheckResult
import com.callsafe.app.ui.theme.Sem
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.korean.KoreanTextRecognizerOptions
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import java.io.File
import java.io.FileOutputStream

private const val PROTECTION_CHANNEL_ID = "callsafe_protection_status"
private const val PROTECTION_NOTIFICATION_ID = 1000
private const val RESULT_CHANNEL_ID = "callsafe_result_warning"
private const val SCREENSHOT_NOTIFICATION_ID = 1003
private const val CALL_RECORDING_NOTIFICATION_ID = 1004

// Filenames vary a lot by OEM/call-recorder app — this is best-effort, not universal.
private val CALL_RECORDING_NAME_HINTS = listOf("call", "recording", "통화", "녹음")

/**
 * Single foreground service that watches MediaStore for two kinds of new files, via
 * ContentObserver (no polling):
 *
 * - New screenshots → on-device OCR (ML Kit) → text sent to POST /api/analyze-text
 * - New call recordings (OS/OEM call-recorder output, e.g. Samsung's built-in recorder) →
 *   uploaded to POST /api/analyze-call for STT + judgment
 *
 * Only files added after the service starts are read. For screenshots only the OCR'd *text*
 * leaves the device, never the image; call recordings are uploaded as audio for STT since that
 * has to happen somewhere and doing it on-device would need a much bigger model than fits here.
 */
class ProtectionWatcherService : Service() {

    private val recognizer by lazy { TextRecognition.getClient(KoreanTextRecognizerOptions.Builder().build()) }
    private val startedAtMillis = System.currentTimeMillis()
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    private val imageObserver = object : ContentObserver(Handler(Looper.getMainLooper())) {
        override fun onChange(selfChange: Boolean, uri: Uri?) {
            if (uri != null) handleNewImage(uri)
        }
    }

    private val audioObserver = object : ContentObserver(Handler(Looper.getMainLooper())) {
        override fun onChange(selfChange: Boolean, uri: Uri?) {
            if (uri != null) handleNewAudio(uri)
        }
    }

    override fun onCreate() {
        super.onCreate()
        startAsForeground()
        contentResolver.registerContentObserver(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, true, imageObserver)
        contentResolver.registerContentObserver(MediaStore.Audio.Media.EXTERNAL_CONTENT_URI, true, audioObserver)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int = START_STICKY

    override fun onDestroy() {
        contentResolver.unregisterContentObserver(imageObserver)
        contentResolver.unregisterContentObserver(audioObserver)
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    // ---- 스크린샷 ----

    private fun handleNewImage(uri: Uri) {
        val projection = arrayOf(MediaStore.Images.Media.DISPLAY_NAME, MediaStore.Images.Media.DATE_ADDED)
        contentResolver.query(uri, projection, null, null, null)?.use { cursor ->
            if (!cursor.moveToFirst()) return
            val name = cursor.getString(cursor.getColumnIndexOrThrow(MediaStore.Images.Media.DISPLAY_NAME)) ?: ""
            val addedMillis = cursor.getLong(cursor.getColumnIndexOrThrow(MediaStore.Images.Media.DATE_ADDED)) * 1000
            val looksLikeScreenshot = name.contains("Screenshot", ignoreCase = true) || name.contains("스크린샷")
            if (looksLikeScreenshot && addedMillis >= startedAtMillis) runOcr(uri)
        }
    }

    private fun runOcr(uri: Uri) {
        val bitmap = contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it) } ?: return
        recognizer.process(InputImage.fromBitmap(bitmap, 0))
            .addOnSuccessListener { visionText ->
                if (visionText.text.isBlank()) return@addOnSuccessListener
                scope.launch {
                    try {
                        val result = BackendApi.analyzeText(visionText.text)
                        if (result.type != Sem.Safe) {
                            notifyResult(SCREENSHOT_NOTIFICATION_ID, "방금 찍은 화면, 확인이 필요할 수 있어요", "캡처한 화면", result)
                        }
                    } catch (e: Exception) {
                        android.util.Log.w("ProtectionWatcher", "screenshot analyze-text 실패: ${e.message}")
                    }
                }
            }
    }

    // ---- 통화 녹음 ----

    private fun handleNewAudio(uri: Uri) {
        val projection = arrayOf(MediaStore.Audio.Media.DISPLAY_NAME, MediaStore.Audio.Media.DATE_ADDED)
        contentResolver.query(uri, projection, null, null, null)?.use { cursor ->
            if (!cursor.moveToFirst()) return
            val name = cursor.getString(cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.DISPLAY_NAME)) ?: ""
            val addedMillis = cursor.getLong(cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.DATE_ADDED)) * 1000
            val looksLikeCallRecording = CALL_RECORDING_NAME_HINTS.any { name.contains(it, ignoreCase = true) }
            if (looksLikeCallRecording && addedMillis >= startedAtMillis) transcribeAndAnalyze(uri, name)
        }
    }

    private fun transcribeAndAnalyze(uri: Uri, displayName: String) {
        scope.launch {
            var tempFile: File? = null
            try {
                tempFile = File(cacheDir, "call_${System.currentTimeMillis()}_$displayName")
                contentResolver.openInputStream(uri)?.use { input ->
                    FileOutputStream(tempFile).use { output -> input.copyTo(output) }
                } ?: return@launch

                val result = BackendApi.analyzeCall(tempFile)
                if (result.type != Sem.Safe) {
                    notifyResult(CALL_RECORDING_NOTIFICATION_ID, "방금 통화, 확인이 필요할 수 있어요", "방금 통화", result)
                }
            } catch (e: Exception) {
                android.util.Log.w("ProtectionWatcher", "call analyze-call 실패: ${e.message}")
            } finally {
                tempFile?.delete()
            }
        }
    }

    // ---- 공통 ----

    private fun notifyResult(notificationId: Int, title: String, subject: String, result: CheckResult) {
        val contentIntent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra(EXTRA_VERDICT_NUMBER, subject)
            putExtra(EXTRA_VERDICT_NOTE, result.note)
            putExtra(EXTRA_VERDICT_SEM, result.type.name)
        }
        val pendingIntent = PendingIntent.getActivity(
            this,
            notificationId,
            contentIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )

        val manager = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && manager.getNotificationChannel(RESULT_CHANNEL_ID) == null) {
            manager.createNotificationChannel(NotificationChannel(RESULT_CHANNEL_ID, "위험 알림", NotificationManager.IMPORTANCE_HIGH))
        }

        val notification = NotificationCompat.Builder(this, RESULT_CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_alert)
            .setContentTitle(title)
            .setContentText(result.note)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setContentIntent(pendingIntent)
            .setAutoCancel(true)
            .build()

        val hasPermission = Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU ||
            ActivityCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
        if (hasPermission) {
            NotificationManagerCompat.from(this).notify(notificationId, notification)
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
            .setContentText("새 스크린샷과 통화 녹음을 자동으로 확인합니다")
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
