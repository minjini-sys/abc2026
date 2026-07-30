package com.callsafe.app.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Mic
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.callsafe.app.ui.components.ButtonVariant
import com.callsafe.app.ui.components.CallSafeButton
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType
import com.callsafe.app.ui.theme.Sem
import kotlinx.coroutines.delay

@Composable
fun CallWarningScreen(
    number: String = "010-2345-6789",
    onRecordAnalyzed: () -> Unit,
    onAnswerAnyway: () -> Unit,
) {
    var analyzing by remember { mutableStateOf(false) }

    if (analyzing) {
        // 데모용 지연입니다. 실제로는 앱이 그 자리에서 녹음을 시작하지 못합니다(안드로이드가
        // 앱의 VOICE_CALL 오디오 접근을 막아둠) — 대신 사용자가 폰 자체의 통화 녹음 기능을 켜고,
        // 통화가 끝난 뒤 저장된 녹음 파일을 ProtectionWatcherService가 감지해서
        // POST /api/analyze-call로 자동 분석합니다. 이 화면은 그 결과가 나온 뒤의 모습을 보여줍니다.
        LaunchedEffect(Unit) {
            delay(1400)
            onRecordAnalyzed()
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Brush.linearGradient(listOf(Color(0xFF17130F), Color(0xFF2B2115)))),
    ) {
        Column(
            modifier = Modifier.weight(1f).fillMaxWidth().padding(top = 36.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Box(
                modifier = Modifier.size(84.dp).background(Color.White.copy(alpha = 0.09f), CircleShape),
                contentAlignment = Alignment.Center,
            ) {
                Icon(Icons.Filled.Phone, contentDescription = null, tint = Color.White.copy(alpha = 0.75f), modifier = Modifier.size(36.dp))
            }
            Spacer(Modifier.size(16.dp))
            Text("전화가 오고 있어요", style = CallSafeType.subcopy, color = Color.White.copy(alpha = 0.5f))
            Spacer(Modifier.size(6.dp))
            Text(number, style = CallSafeType.screenTitle, color = Color.White)
            Spacer(Modifier.size(6.dp))
            Text("저장되지 않은 번호", style = CallSafeType.subcopy, color = Color.White.copy(alpha = 0.38f))
        }

        Column(
            modifier = Modifier
                .background(Brand.card, RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp))
                .padding(start = 24.dp, end = 24.dp, bottom = 28.dp),
        ) {
            Box(
                modifier = Modifier
                    .padding(top = 14.dp, bottom = 18.dp)
                    .size(width = 36.dp, height = 4.dp)
                    .background(Brand.line, RoundedCornerShape(2.dp)),
            )

            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Sem.Caution.bg, RoundedCornerShape(16.dp))
                    .padding(horizontal = 18.dp, vertical = 16.dp),
            ) {
                Icon(Icons.Filled.Warning, contentDescription = null, tint = Sem.Caution.text, modifier = Modifier.size(24.dp))
                Spacer(Modifier.size(12.dp))
                Column {
                    Text("이 번호, 확인이 필요할 수 있어요", style = CallSafeType.emphasis, color = Sem.Caution.text)
                    Spacer(Modifier.size(6.dp))
                    Text(
                        "보이스피싱으로 신고된 번호예요. 통화 중 녹음 기능을 켜두시면, 통화가 끝난 뒤 자동으로 확인해드릴게요.",
                        style = CallSafeType.subcopy,
                        color = Color(0xFF78350F),
                    )
                }
            }

            Spacer(Modifier.size(18.dp))

            if (analyzing) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(60.dp)
                        .background(Brand.ledgerLight, RoundedCornerShape(16.dp)),
                    contentAlignment = Alignment.Center,
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        CircularProgressIndicator(color = Brand.ledger, strokeWidth = 2.dp, modifier = Modifier.size(20.dp))
                        Spacer(Modifier.size(10.dp))
                        Text("통화가 끝나면 자동으로 확인해드릴게요…", style = CallSafeType.emphasis, color = Brand.ledger, fontWeight = FontWeight.Bold)
                    }
                }
            } else {
                CallSafeButton(
                    label = "통화 녹음 켜고 계속하기",
                    icon = { Icon(Icons.Filled.Mic, contentDescription = null, tint = Color.White, modifier = Modifier.size(18.dp)) },
                    onClick = { analyzing = true },
                )
            }
            Spacer(Modifier.size(10.dp))
            CallSafeButton(label = "그냥 받기", variant = ButtonVariant.Secondary, onClick = onAnswerAnyway)

            Spacer(Modifier.size(12.dp))
            Text(
                "녹음은 폰 자체 통화 녹음 기능을 사용해요. 녹음 파일은 분석 후 앱에 남기지 않아요.",
                style = CallSafeType.caption,
                color = Brand.inkMuted,
                modifier = Modifier.fillMaxWidth(),
                textAlign = androidx.compose.ui.text.style.TextAlign.Center,
            )
        }
    }
}
