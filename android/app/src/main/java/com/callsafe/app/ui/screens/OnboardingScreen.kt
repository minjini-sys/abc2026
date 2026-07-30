package com.callsafe.app.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.weight
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Image
import androidx.compose.material.icons.filled.Message
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.callsafe.app.ui.components.CallSafeButton
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType

private data class OnboardingStep(
    val icon: ImageVector,
    val title: String,
    val why: String,
    val assurance: String,
)

private val STEPS = listOf(
    OnboardingStep(
        icon = Icons.Filled.Message,
        title = "문자 메시지를 읽을 수 있게 해주세요",
        why = "의심스러운 문자가 오면 즉시 확인해서 알려드려요. 문자 내용은 저장하거나 다른 곳으로 보내지 않아요.",
        assurance = "문자 내용은 암호화되어 안전하게 처리되고, 분석 후 즉시 삭제돼요.",
    ),
    OnboardingStep(
        icon = Icons.Filled.Image,
        title = "캡처한 화면을 확인할 수 있게 해주세요",
        why = "문자나 카카오톡 대화를 캡처해두면, 앱을 따로 열지 않아도 위험한 내용이 있는지 자동으로 확인해드려요.",
        assurance = "새로 캡처된 화면만 확인하고, 예전 사진첩은 들여다보지 않아요.",
    ),
    OnboardingStep(
        icon = Icons.Filled.Phone,
        title = "전화가 오면 바로 알려드릴게요",
        why = "모르는 번호로 전화가 오면, 받기 전에 위험한 번호인지 먼저 확인해서 알려드려요.",
        assurance = "통화 내용은 녹음에 동의하실 때만 확인하고, 그 외에는 듣지 않아요.",
    ),
)

@Composable
fun OnboardingScreen(onDone: () -> Unit) {
    var step by remember { mutableIntStateOf(0) }
    val isLast = step == STEPS.lastIndex
    val current = STEPS[step]

    fun next() {
        if (isLast) onDone() else step += 1
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Brand.warm),
    ) {
        // Step indicator
        Row(
            modifier = Modifier.padding(start = 24.dp, end = 24.dp, top = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                STEPS.forEachIndexed { i, _ ->
                    Box(
                        Modifier
                            .height(5.dp)
                            .width(if (i == step) 28.dp else 8.dp)
                            .background(if (i == step) Brand.teal else Brand.lineDark, RoundedCornerShape(3.dp)),
                    )
                }
            }
            Spacer(Modifier.size(8.dp))
            Text("${step + 1} / ${STEPS.size}단계", style = CallSafeType.caption, color = Brand.muted)
        }

        // Icon
        Box(
            modifier = Modifier.fillMaxWidth().padding(top = 28.dp, bottom = 24.dp),
            contentAlignment = Alignment.Center,
        ) {
            Box(
                modifier = Modifier.size(108.dp).background(Brand.tealLight, RoundedCornerShape(30.dp)),
                contentAlignment = Alignment.Center,
            ) {
                Icon(current.icon, contentDescription = null, tint = Brand.teal, modifier = Modifier.size(48.dp))
            }
        }

        Column(modifier = Modifier.weight(1f).padding(horizontal = 24.dp)) {
            Text(current.title, style = CallSafeType.screenTitle, color = Brand.near)
            Spacer(Modifier.size(18.dp))

            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Brand.card, RoundedCornerShape(18.dp))
                    .padding(horizontal = 20.dp, vertical = 18.dp),
            ) {
                Text("왜 필요해요?", style = CallSafeType.caption, color = Brand.teal, fontWeight = FontWeight.Bold)
                Spacer(Modifier.size(8.dp))
                Text(current.why, style = CallSafeType.body, color = Brand.near)
            }

            Spacer(Modifier.size(14.dp))

            Row(verticalAlignment = Alignment.Top) {
                Box(
                    modifier = Modifier.size(20.dp).background(Brand.teal, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(Icons.Filled.Check, contentDescription = null, tint = Color.White, modifier = Modifier.size(11.dp))
                }
                Spacer(Modifier.size(10.dp))
                Text(current.assurance, style = CallSafeType.subcopy, color = Brand.mid, modifier = Modifier.weight(1f))
            }
        }

        Column(modifier = Modifier.padding(horizontal = 24.dp, vertical = 16.dp)) {
            CallSafeButton(
                label = if (isLast) "시작하기" else "허용하고 다음으로",
                onClick = ::next,
            )
            Spacer(Modifier.size(10.dp))
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(48.dp)
                    .clickable(onClick = ::next),
                contentAlignment = Alignment.Center,
            ) {
                Text("나중에 할게요", style = CallSafeType.body, color = Brand.muted)
            }
        }
    }
}
