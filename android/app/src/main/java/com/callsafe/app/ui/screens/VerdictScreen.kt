package com.callsafe.app.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Error
import androidx.compose.material.icons.filled.People
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.callsafe.app.data.CheckResult
import com.callsafe.app.ui.components.ButtonVariant
import com.callsafe.app.ui.components.CallSafeButton
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType
import com.callsafe.app.ui.theme.Sem

private data class VerdictPreset(val icon: ImageVector, val iconBg: Color, val headline: String, val evidence: List<Pair<String, String>>)

private fun presetFor(sem: Sem): VerdictPreset = when (sem) {
    Sem.Danger -> VerdictPreset(
        icon = Icons.Filled.Error,
        iconBg = Color(0xFFFEE2E2),
        headline = "위험한 번호예요",
        evidence = listOf("최근 30일 신고 건수" to "48건", "신고 유형" to "기관 사칭"),
    )
    Sem.Caution -> VerdictPreset(
        icon = Icons.Filled.Warning,
        iconBg = Color(0xFFFEF3C7),
        headline = "아직 확인 중이에요",
        evidence = listOf("신고 이력" to "없음", "공식기관 목록 일치" to "일치하는 곳 없음"),
    )
    Sem.Safe -> VerdictPreset(
        icon = Icons.Filled.CheckCircle,
        iconBg = Color(0xFFD1FAE5),
        headline = "안전한 번호예요",
        evidence = listOf("공식기관 목록" to "일치함", "신고 이력" to "없음"),
    )
}

@Composable
fun VerdictScreen(
    result: CheckResult,
    onClose: () -> Unit,
    onReport: () -> Unit = {},
    onNotifyFamily: () -> Unit = {},
) {
    val preset = presetFor(result.type)
    val evidence = result.evidence.ifEmpty { preset.evidence }

    Column(modifier = Modifier.fillMaxSize().background(Brand.warm)) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(start = 20.dp, end = 20.dp, top = 16.dp, bottom = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                modifier = Modifier
                    .size(38.dp)
                    .background(Brand.line, CircleShape)
                    .clickable(onClick = onClose),
                contentAlignment = Alignment.Center,
            ) {
                Icon(Icons.Filled.Close, contentDescription = "닫기", tint = Brand.mid, modifier = Modifier.size(18.dp))
            }
            Spacer(Modifier.size(10.dp))
            Text("확인 결과", style = CallSafeType.emphasis, color = Brand.near)
        }

        Column(modifier = Modifier.weight(1f).padding(horizontal = 24.dp)) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(result.type.bg, RoundedCornerShape(20.dp))
                    .padding(vertical = 26.dp, horizontal = 20.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Box(
                    modifier = Modifier.size(80.dp).background(preset.iconBg, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(preset.icon, contentDescription = null, tint = result.type.text, modifier = Modifier.size(44.dp))
                }
                Spacer(Modifier.size(12.dp))
                Text(preset.headline, style = CallSafeType.screenTitle, color = result.type.text)
                Spacer(Modifier.size(6.dp))
                Text(result.num, style = CallSafeType.subcopy, color = result.type.text, fontWeight = FontWeight.SemiBold)
            }

            Spacer(Modifier.size(14.dp))

            com.callsafe.app.ui.components.Card {
                Text("콜세이프가 확인한 내용", style = CallSafeType.caption, color = Brand.teal, fontWeight = FontWeight.Bold)
                Spacer(Modifier.size(10.dp))
                Text(result.note, style = CallSafeType.body, color = Brand.near)
                Spacer(Modifier.size(12.dp))
                Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
                Spacer(Modifier.size(12.dp))
                evidence.forEach { (k, v) ->
                    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(bottom = 8.dp)) {
                        Box(Modifier.size(8.dp).background(result.type.dot, CircleShape))
                        Spacer(Modifier.size(8.dp))
                        Text("$k: ", style = CallSafeType.subcopy, color = Brand.near)
                        Text(v, style = CallSafeType.subcopy, color = Brand.near, fontWeight = FontWeight.Bold)
                    }
                }
            }

            Spacer(Modifier.weight(1f))

            Column(modifier = Modifier.padding(bottom = 24.dp)) {
                if (result.type == Sem.Danger) {
                    CallSafeButton(label = "신고하기", variant = ButtonVariant.Danger, onClick = onReport)
                    Spacer(Modifier.size(10.dp))
                }
                CallSafeButton(
                    label = "가족에게 알리기",
                    icon = { Icon(Icons.Filled.People, contentDescription = null, tint = Color.White, modifier = Modifier.size(17.dp)) },
                    onClick = onNotifyFamily,
                )
                Spacer(Modifier.size(10.dp))
                CallSafeButton(
                    label = if (result.type == Sem.Safe) "확인했어요" else "괜찮아요, 무시할게요",
                    variant = ButtonVariant.Secondary,
                    onClick = onClose,
                )
            }
        }
    }
}
