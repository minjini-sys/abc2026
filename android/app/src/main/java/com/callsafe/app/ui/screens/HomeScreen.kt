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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.PhoneForwarded
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import com.callsafe.app.data.CheckResult
import com.callsafe.app.data.DEMO_RECENT
import com.callsafe.app.nav.CallSafeRoute
import com.callsafe.app.ui.components.BottomNavBar
import com.callsafe.app.ui.components.SemChip
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

@Composable
fun HomeScreen(
    onNavigate: (String) -> Unit,
    onOpenVerdict: (CheckResult) -> Unit,
    onDemoCall: () -> Unit,
) {
    val today = remember {
        LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy년 M월 d일 EEEE", Locale.KOREAN))
    }

    Column(modifier = Modifier.fillMaxSize().background(Brand.paper)) {
        Column(modifier = Modifier.weight(1f).verticalScroll(rememberScrollState())) {
            // Header
            Row(
                modifier = Modifier.fillMaxWidth().padding(start = 24.dp, end = 24.dp, top = 16.dp, bottom = 14.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.Top,
            ) {
                Column {
                    Text(today, style = CallSafeType.caption, color = Brand.inkMuted)
                    Spacer(Modifier.size(2.dp))
                    Text("안녕하세요, 박영수 님", style = CallSafeType.sectionHead, color = Brand.ink)
                }
                Box(
                    modifier = Modifier.size(44.dp).background(Brand.ledgerLight, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(Icons.Filled.Shield, contentDescription = null, tint = Brand.ledger, modifier = Modifier.size(20.dp))
                }
            }

            // Protection hero
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 24.dp)
                    .clip(RoundedCornerShape(20.dp))
                    .background(Brush.linearGradient(listOf(Brand.ledger, Brand.ledgerDark)))
                    .padding(horizontal = 22.dp, vertical = 20.dp),
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier.size(20.dp).background(Color(0xFFDDECD1), CircleShape),
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(Icons.Filled.Check, contentDescription = null, tint = Brand.ledgerDark, modifier = Modifier.size(11.dp))
                    }
                    Spacer(Modifier.size(8.dp))
                    Text("보호 중", style = CallSafeType.caption, color = Color.White.copy(alpha = 0.7f), fontWeight = FontWeight.SemiBold)
                }
                Spacer(Modifier.size(8.dp))
                Text("지금 안전하게 지키고 있어요", style = CallSafeType.sectionHead, color = Color.White)
                Spacer(Modifier.size(5.dp))
                Text("전화와 문자를 실시간으로 확인하고 있어요", style = CallSafeType.subcopy, color = Color.White.copy(alpha = 0.6f))
            }

            Spacer(Modifier.size(14.dp))

            // Stats
            Row(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 24.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                listOf("47건" to "이달 안전 확인", "3건" to "이달 위험 차단", "23일" to "총 보호 기간").forEach { (value, sub) ->
                    Column(
                        modifier = Modifier
                            .weight(1f)
                            .background(Brand.card, RoundedCornerShape(14.dp))
                            .padding(vertical = 12.dp, horizontal = 8.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Text(value, style = CallSafeType.sectionHead, color = Brand.ledger)
                        Spacer(Modifier.size(4.dp))
                        Text(sub, style = CallSafeType.caption, color = Brand.inkMuted)
                    }
                }
            }

            Spacer(Modifier.size(14.dp))

            // Recent checks
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 24.dp)
                    .background(Brand.card, RoundedCornerShape(18.dp)),
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(start = 18.dp, end = 18.dp, top = 14.dp, bottom = 12.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("최근 확인 내역", style = CallSafeType.emphasis, color = Brand.ink)
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.clickable { onNavigate(CallSafeRoute.HISTORY) },
                    ) {
                        Text("전체 보기", style = CallSafeType.caption, color = Brand.ledger, fontWeight = FontWeight.SemiBold)
                        Icon(Icons.Filled.ChevronRight, contentDescription = null, tint = Brand.ledger, modifier = Modifier.size(14.dp))
                    }
                }
                DEMO_RECENT.forEachIndexed { i, r ->
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { onOpenVerdict(r) }
                            .padding(horizontal = 18.dp, vertical = 13.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(r.num, style = CallSafeType.body, color = Brand.ink, fontWeight = FontWeight.Bold)
                            Text("${r.time} · ${r.note}", style = CallSafeType.caption, color = Brand.inkMuted)
                        }
                        SemChip(r.type)
                    }
                    if (i < DEMO_RECENT.lastIndex) Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
                }
            }

            Spacer(Modifier.size(14.dp))

            // Demo trigger — stands in for a real incoming call until CallScreeningService fires
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 24.dp)
                    .clip(RoundedCornerShape(14.dp))
                    .clickable(onClick = onDemoCall)
                    .padding(vertical = 12.dp),
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Icon(Icons.AutoMirrored.Filled.PhoneForwarded, contentDescription = null, tint = Brand.inkMuted, modifier = Modifier.size(16.dp))
                Spacer(Modifier.size(8.dp))
                Text("데모: 의심 전화 받아보기", style = CallSafeType.subcopy, color = Brand.inkMuted, fontWeight = FontWeight.SemiBold)
            }
            Spacer(Modifier.size(8.dp))
        }

        BottomNavBar(currentRoute = CallSafeRoute.HOME, onNavigate = onNavigate)
    }
}
