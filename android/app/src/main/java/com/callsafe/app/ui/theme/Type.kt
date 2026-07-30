package com.callsafe.app.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

// Uses the system font (Android devices ship with a CJK-capable default, e.g. Noto Sans CJK).
// Swap FontFamily.Default for a bundled Noto Sans KR FontFamily later if exact web-parity matters.
private val base = FontFamily.Default

// Type scale — mirrors the "TYPOGRAPHY" panel in the Figma Make design-system gallery.
object CallSafeType {
    val screenTitle = TextStyle(fontFamily = base, fontSize = 26.sp, fontWeight = FontWeight.ExtraBold, lineHeight = 34.sp)
    val sectionHead = TextStyle(fontFamily = base, fontSize = 21.sp, fontWeight = FontWeight.ExtraBold, lineHeight = 28.sp)
    val emphasis = TextStyle(fontFamily = base, fontSize = 18.sp, fontWeight = FontWeight.Bold, lineHeight = 24.sp)
    val body = TextStyle(fontFamily = base, fontSize = 17.sp, fontWeight = FontWeight.Normal, lineHeight = 27.sp)
    val subcopy = TextStyle(fontFamily = base, fontSize = 15.sp, fontWeight = FontWeight.Normal, lineHeight = 24.sp)
    val caption = TextStyle(fontFamily = base, fontSize = 13.sp, fontWeight = FontWeight.Normal, lineHeight = 19.sp)
}

val CallSafeTypography = Typography(
    headlineLarge = CallSafeType.screenTitle,
    headlineMedium = CallSafeType.sectionHead,
    titleMedium = CallSafeType.emphasis,
    bodyLarge = CallSafeType.body,
    bodyMedium = CallSafeType.subcopy,
    labelSmall = CallSafeType.caption,
)
