package com.callsafe.app.data

import com.callsafe.app.BuildConfig
import com.callsafe.app.ui.theme.Sem
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.File
import java.util.concurrent.TimeUnit

private val JSON = "application/json; charset=utf-8".toMediaType()

/**
 * Talks to the CallSafe backend (see ../../../../backend). [BuildConfig.BACKEND_BASE_URL]
 * defaults to the emulator's localhost alias — point it at a real deployed URL for a device.
 */
object BackendApi {
    private val client = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS) // STT/RAG can take a few seconds on first request (model warm-up)
        .build()

    suspend fun checkNumber(number: String): CheckResult = withContext(Dispatchers.IO) {
        val body = JSONObject().put("number", number).toString().toRequestBody(JSON)
        val request = Request.Builder().url("${BuildConfig.BACKEND_BASE_URL}/api/check-number").post(body).build()
        execute(request, subjectFallback = number)
    }

    suspend fun analyzeText(text: String): CheckResult = withContext(Dispatchers.IO) {
        val body = JSONObject().put("text", text).toString().toRequestBody(JSON)
        val request = Request.Builder().url("${BuildConfig.BACKEND_BASE_URL}/api/analyze-text").post(body).build()
        execute(request, subjectFallback = "이 문자")
    }

    suspend fun analyzeCall(audioFile: File): CheckResult = withContext(Dispatchers.IO) {
        val body = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart("audio", audioFile.name, audioFile.asRequestBody("audio/*".toMediaType()))
            .build()
        val request = Request.Builder().url("${BuildConfig.BACKEND_BASE_URL}/api/analyze-call").post(body).build()
        execute(request, subjectFallback = "이 통화")
    }

    private fun execute(request: Request, subjectFallback: String): CheckResult {
        client.newCall(request).execute().use { response ->
            val bodyString = response.body?.string().orEmpty()
            if (!response.isSuccessful) {
                throw BackendException("서버 응답 오류 (${response.code}): $bodyString")
            }
            val json = JSONObject(bodyString)
            val evidenceJson = json.optJSONArray("evidence")
            val evidence = buildList {
                if (evidenceJson != null) {
                    for (i in 0 until evidenceJson.length()) {
                        val pair = evidenceJson.getJSONArray(i)
                        add(pair.getString(0) to pair.getString(1))
                    }
                }
            }
            return CheckResult(
                num = json.optString("subject", subjectFallback),
                time = "방금",
                type = Sem.fromWire(json.optString("type", "caution")),
                note = json.optString("note", ""),
                evidence = evidence,
            )
        }
    }
}

class BackendException(message: String) : Exception(message)
