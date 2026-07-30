package com.callsafe.app.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import com.callsafe.app.R

// Uses the system font (Android devices ship with a CJK-capable default, e.g. Noto Sans CJK).
private val base = FontFamily.Default

// Headlines only — bundled Noto Serif KR, the "official document" reference for the 확인 도장
// concept. Body copy stays on the system sans for legibility; this is spent with restraint.
private val display = FontFamily(Font(R.font.noto_serif_kr_bold, FontWeight.Bold))

// Type scale — mirrors the "TYPOGRAPHY" panel in the /gallery design-system reference.
object CallSafeType {
    val screenTitle = TextStyle(fontFamily = display, fontSize = 26.sp, fontWeight = FontWeight.Bold, lineHeight = 34.sp)
    val sectionHead = TextStyle(fontFamily = display, fontSize = 21.sp, fontWeight = FontWeight.Bold, lineHeight = 28.sp)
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
