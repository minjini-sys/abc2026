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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.callsafe.app.data.CheckResult
import com.callsafe.app.data.DEMO_HISTORY
import com.callsafe.app.nav.CallSafeRoute
import com.callsafe.app.ui.components.BottomNavBar
import com.callsafe.app.ui.components.SemChip
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType
import com.callsafe.app.ui.theme.Sem

@Composable
fun HistoryScreen(onNavigate: (String) -> Unit, onOpenVerdict: (CheckResult) -> Unit) {
    var filter by remember { mutableStateOf<Sem?>(null) }
    val visible = if (filter == null) DEMO_HISTORY else DEMO_HISTORY.filter { it.type == filter }
    val filters = listOf(null to "전체", Sem.Danger to "위험", Sem.Caution to "주의", Sem.Safe to "안전")

    Column(modifier = Modifier.fillMaxSize().background(Brand.warm)) {
        Column(modifier = Modifier.weight(1f)) {
            Text("확인 기록", style = CallSafeType.screenTitle, color = Brand.near, modifier = Modifier.padding(start = 24.dp, end = 24.dp, top = 16.dp, bottom = 10.dp))

            Row(modifier = Modifier.padding(horizontal = 24.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                filters.forEach { (sem, label) ->
                    val on = filter == sem
                    Row(
                        modifier = Modifier
                            .background(if (on) Brand.teal else Brand.card, RoundedCornerShape(100.dp))
                            .clickable { filter = sem }
                            .padding(horizontal = 16.dp, vertical = 7.dp),
                    ) {
                        Text(label, style = CallSafeType.subcopy, color = if (on) Color.White else Brand.muted, fontWeight = FontWeight.Bold)
                    }
                }
            }

            Spacer(Modifier.size(12.dp))

            Column(modifier = Modifier.padding(horizontal = 24.dp).background(Brand.card, RoundedCornerShape(18.dp))) {
                visible.forEachIndexed { i, r ->
                    HistoryRow(r, onClick = { onOpenVerdict(r) })
                    if (i < visible.lastIndex) Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
                }
            }
        }
        BottomNavBar(currentRoute = CallSafeRoute.HISTORY, onNavigate = onNavigate)
    }
}

@Composable
private fun HistoryRow(r: CheckResult, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(Brand.card)
            .clickable(onClick = onClick)
            .padding(start = 16.dp, end = 18.dp, top = 14.dp, bottom = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(Modifier.width(4.dp).height(40.dp).background(r.type.bar, RoundedCornerShape(2.dp)))
        Spacer(Modifier.size(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(r.num, style = CallSafeType.body, color = Brand.near, fontWeight = FontWeight.Bold)
                Spacer(Modifier.size(8.dp))
                SemChip(r.type)
            }
            Text(r.note, style = CallSafeType.subcopy, color = Brand.mid)
            Text(r.time, style = CallSafeType.caption, color = Brand.muted)
        }
        Icon(Icons.Filled.ChevronRight, contentDescription = null, tint = Brand.lineDark)
    }
}
