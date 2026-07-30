package com.callsafe.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.People
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.callsafe.app.nav.CallSafeRoute
import com.callsafe.app.ui.theme.Brand
import com.callsafe.app.ui.theme.CallSafeType
import com.callsafe.app.ui.theme.Sem

enum class ButtonVariant { Primary, Seal, Secondary, Danger }

@Composable
fun CallSafeButton(
    label: String,
    modifier: Modifier = Modifier,
    variant: ButtonVariant = ButtonVariant.Primary,
    icon: (@Composable () -> Unit)? = null,
    onClick: () -> Unit = {},
) {
    val (bg, fg, borderColor) = when (variant) {
        ButtonVariant.Primary -> Triple(Brand.ledger, Color.White, null)
        ButtonVariant.Seal -> Triple(Brand.seal, Color.White, null)
        ButtonVariant.Secondary -> Triple(Brand.card, Brand.ink, Brand.line)
        ButtonVariant.Danger -> Triple(Sem.Danger.text, Color.White, null)
    }
    Box(
        modifier = modifier
            .fillMaxWidth()
            .height(60.dp)
            .clip(bg, borderColor)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.Center) {
            if (icon != null) {
                icon()
                androidx.compose.foundation.layout.Spacer(Modifier.size(8.dp))
            }
            Text(label, style = CallSafeType.emphasis, color = fg)
        }
    }
}

private fun Modifier.clip(bg: Color, borderColor: Color?): Modifier {
    var m = this.background(bg, RoundedCornerShape(16.dp))
    if (borderColor != null) {
        m = m.border(1.5.dp, borderColor, RoundedCornerShape(16.dp))
    }
    return m
}

@Composable
fun SemChip(sem: Sem) {
    Row(
        modifier = Modifier
            .background(sem.chip, RoundedCornerShape(100.dp))
            .padding(horizontal = 10.dp, vertical = 3.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(Modifier.size(6.dp).background(sem.dot, CircleShape))
        androidx.compose.foundation.layout.Spacer(Modifier.size(4.dp))
        Text(sem.label, style = CallSafeType.caption, color = sem.text, fontWeight = FontWeight.Bold)
    }
}

private data class NavTab(val route: String, val label: String, val icon: ImageVector)

private val NAV_TABS = listOf(
    NavTab(CallSafeRoute.HOME, "홈", Icons.Filled.Shield),
    NavTab(CallSafeRoute.HISTORY, "기록", Icons.Filled.Schedule),
    NavTab(CallSafeRoute.FAMILY, "가족", Icons.Filled.People),
    NavTab(CallSafeRoute.SETTINGS, "설정", Icons.Filled.Notifications),
)

@Composable
fun BottomNavBar(currentRoute: String, onNavigate: (String) -> Unit) {
    Column {
        Box(Modifier.fillMaxWidth().height(1.dp).background(Brand.line))
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .background(Brand.card)
                .padding(top = 10.dp, bottom = 10.dp),
        ) {
            NAV_TABS.forEach { tab ->
                val active = currentRoute == tab.route
                val color = if (active) Brand.ledger else Brand.inkMuted
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .clickable { onNavigate(tab.route) },
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Icon(tab.icon, contentDescription = tab.label, tint = color, modifier = Modifier.size(22.dp))
                    androidx.compose.foundation.layout.Spacer(Modifier.size(3.dp))
                    Text(
                        tab.label,
                        style = CallSafeType.caption,
                        color = color,
                        fontWeight = if (active) FontWeight.Bold else FontWeight.Normal,
                    )
                }
            }
        }
    }
}

@Composable
fun Card(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(Brand.card, RoundedCornerShape(18.dp))
            .border(1.dp, Brand.line, RoundedCornerShape(18.dp))
            .padding(PaddingValues(18.dp)),
        content = content,
    )
}
