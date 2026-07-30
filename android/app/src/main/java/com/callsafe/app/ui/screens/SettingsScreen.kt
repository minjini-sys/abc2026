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
import androidx.compose.foundation.layout.weight
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Image
import androidx.compose.material.icons.filled.Message
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.callsafe.app.nav.CallSafeRoute
import com.callsafe.app.ui.components.BottomNavBar
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType
import com.callsafe.app.ui.theme.Sem

private data class PermissionRow(val icon: ImageVector, val label: String)

private val PERMISSIONS = listOf(
    PermissionRow(Icons.Filled.Message, "문자 메시지 확인"),
    PermissionRow(Icons.Filled.Image, "캡처 화면 자동 확인"),
    PermissionRow(Icons.Filled.Phone, "전화 수신 확인"),
)

@Composable
fun SettingsScreen(onNavigate: (String) -> Unit, onReplayOnboarding: () -> Unit) {
    Column(modifier = Modifier.fillMaxSize().background(Brand.warm)) {
        Column(modifier = Modifier.weight(1f)) {
            Text("설정", style = CallSafeType.screenTitle, color = Brand.near, modifier = Modifier.padding(start = 24.dp, end = 24.dp, top = 16.dp, bottom = 14.dp))

            Column(modifier = Modifier.padding(horizontal = 24.dp)) {
                Column(modifier = Modifier.fillMaxWidth().background(Brand.card, RoundedCornerShape(18.dp))) {
                    Text("허용된 권한", style = CallSafeType.emphasis, color = Brand.near, modifier = Modifier.padding(horizontal = 18.dp, vertical = 13.dp))
                    Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
                    PERMISSIONS.forEachIndexed { i, p ->
                        Row(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 14.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Box(
                                modifier = Modifier.size(36.dp).background(Brand.tealLight, RoundedCornerShape(10.dp)),
                                contentAlignment = Alignment.Center,
                            ) {
                                Icon(p.icon, contentDescription = null, tint = Brand.teal, modifier = Modifier.size(18.dp))
                            }
                            Spacer(Modifier.size(12.dp))
                            Text(p.label, style = CallSafeType.body, color = Brand.near, modifier = Modifier.weight(1f))
                            Text("허용됨", style = CallSafeType.caption, color = Sem.Safe.text, fontWeight = FontWeight.Bold)
                        }
                        if (i < PERMISSIONS.lastIndex) Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
                    }
                }

                Spacer(Modifier.size(12.dp))

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Brand.card, RoundedCornerShape(18.dp))
                        .clickable(onClick = onReplayOnboarding)
                        .padding(horizontal = 18.dp, vertical = 16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("권한 설명 다시 보기", style = CallSafeType.body, color = Brand.near, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                    Icon(Icons.Filled.ChevronRight, contentDescription = null, tint = Brand.lineDark)
                }
            }

            Spacer(Modifier.weight(1f))

            Column(modifier = Modifier.fillMaxWidth().padding(bottom = 24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Box(
                    modifier = Modifier.size(44.dp).background(Brand.tealLight, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(Icons.Filled.Shield, contentDescription = null, tint = Brand.teal, modifier = Modifier.size(20.dp))
                }
                Spacer(Modifier.size(8.dp))
                Text("콜세이프", style = CallSafeType.emphasis, color = Brand.near)
                Text("v0.1.0 · 한신대 ABC 해커톤 2026", style = CallSafeType.caption, color = Brand.muted)
            }
        }
        BottomNavBar(currentRoute = CallSafeRoute.SETTINGS, onNavigate = onNavigate)
    }
}
