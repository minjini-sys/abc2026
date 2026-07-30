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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Add
import androidx.compose.material3.Icon
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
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
import androidx.compose.ui.unit.sp
import com.callsafe.app.nav.CallSafeRoute
import com.callsafe.app.ui.components.BottomNavBar
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType
import com.callsafe.app.ui.theme.Sem

@Composable
fun FamilyScreen(onNavigate: (String) -> Unit) {
    var immediate by remember { mutableStateOf(true) }
    var weekly by remember { mutableStateOf(true) }

    Column(modifier = Modifier.fillMaxSize().background(Brand.warm)) {
        Column(modifier = Modifier.weight(1f)) {
            Column(modifier = Modifier.padding(horizontal = 24.dp, vertical = 16.dp)) {
                Text("가족 보호", style = CallSafeType.screenTitle, color = Brand.near)
                Text("가족과 함께 더 안전하게 지켜요", style = CallSafeType.body, color = Brand.muted)
            }

            Column(modifier = Modifier.padding(horizontal = 24.dp)) {
                // Connected guardian
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Brand.card, RoundedCornerShape(18.dp)),
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(Brand.tealLight, RoundedCornerShape(topStart = 18.dp, topEnd = 18.dp))
                            .padding(horizontal = 18.dp, vertical = 9.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(Icons.Filled.CheckCircle, contentDescription = null, tint = Brand.teal, modifier = Modifier.size(14.dp))
                        Spacer(Modifier.size(6.dp))
                        Text("연결된 보호자 · 1명", style = CallSafeType.caption, color = Brand.teal, fontWeight = FontWeight.Bold)
                    }
                    Row(modifier = Modifier.padding(18.dp), verticalAlignment = Alignment.CenterVertically) {
                        Box(
                            modifier = Modifier.size(52.dp).background(Color(0xFFFEF3C7), CircleShape),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text("👩", fontSize = 24.sp)
                        }
                        Spacer(Modifier.size(14.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Text("딸 · 김민지", style = CallSafeType.emphasis, color = Brand.near)
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.size(7.dp).background(Sem.Safe.dot, CircleShape))
                                Spacer(Modifier.size(6.dp))
                                Text("카카오톡으로 알림 받는 중", style = CallSafeType.caption, color = Brand.muted)
                            }
                        }
                        Text("설정", style = CallSafeType.subcopy, color = Brand.teal, fontWeight = FontWeight.SemiBold)
                    }
                }

                Spacer(Modifier.size(12.dp))

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(58.dp)
                        .background(Brand.tealLight, RoundedCornerShape(16.dp))
                        .clickable { },
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(Icons.Filled.Add, contentDescription = null, tint = Brand.teal, modifier = Modifier.size(20.dp))
                    Spacer(Modifier.size(8.dp))
                    Text("보호자 추가하기", style = CallSafeType.emphasis, color = Brand.teal)
                }

                Spacer(Modifier.size(12.dp))

                // Notification toggles
                Column(modifier = Modifier.fillMaxWidth().background(Brand.card, RoundedCornerShape(18.dp))) {
                    Text(
                        "알림 설정",
                        style = CallSafeType.emphasis,
                        color = Brand.near,
                        modifier = Modifier.padding(horizontal = 18.dp, vertical = 13.dp),
                    )
                    Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
                    ToggleRow("위험 번호 연결 시 즉시 알림", "전화를 받자마자 보호자에게 알려드려요", immediate) { immediate = it }
                    Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
                    ToggleRow("매주 확인 요약 보내기", "일주일에 한 번, 카카오톡으로 요약을 보내요", weekly) { weekly = it }
                }

                Spacer(Modifier.size(12.dp))

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Brand.tealLight, RoundedCornerShape(14.dp))
                        .padding(horizontal = 18.dp, vertical = 14.dp),
                ) {
                    Text("보호자가 알림을 받으면 같이 상황을 확인하고 도움을 줄 수 있어요.", style = CallSafeType.subcopy, color = Brand.teal)
                }
            }
        }
        BottomNavBar(currentRoute = CallSafeRoute.FAMILY, onNavigate = onNavigate)
    }
}

@Composable
private fun ToggleRow(label: String, sub: String, checked: Boolean, onCheckedChange: (Boolean) -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(label, style = CallSafeType.body, color = Brand.near, fontWeight = FontWeight.SemiBold)
            Text(sub, style = CallSafeType.caption, color = Brand.muted)
        }
        Switch(
            checked = checked,
            onCheckedChange = onCheckedChange,
            colors = SwitchDefaults.colors(checkedTrackColor = Brand.teal, uncheckedTrackColor = Brand.lineDark),
        )
    }
}
