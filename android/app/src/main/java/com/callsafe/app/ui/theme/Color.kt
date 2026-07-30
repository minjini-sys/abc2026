package com.callsafe.app.ui.theme

import androidx.compose.ui.graphics.Color

// Brand palette — mirrors frontend/src/app/lib/tokens.ts (`C`)
object Brand {
    val teal = Color(0xFF1B6E8C)
    val tealDark = Color(0xFF124E65)
    val tealLight = Color(0xFFE8F4F9)
    val tealMid = Color(0xFF4A9EB5)
    val warm = Color(0xFFF5F3EF)
    val card = Color(0xFFFFFFFF)
    val near = Color(0xFF1A1A1C)
    val mid = Color(0xFF4A4A52)
    val muted = Color(0xFF6B7280)
    val line = Color(0xFFE2DED8)
    val lineDark = Color(0xFFC8C4BE)
}

// Semantic — intentionally NOT derived from the brand palette. Mirrors `SEM` in tokens.ts.
enum class Sem(val label: String, val bg: Color, val text: Color, val chip: Color, val dot: Color, val bar: Color) {
    Danger("위험", Color(0xFFFEF2F2), Color(0xFF991B1B), Color(0xFFFECACA), Color(0xFFEF4444), Color(0xFFF87171)),
    Caution("주의", Color(0xFFFFFBEB), Color(0xFF92400E), Color(0xFFFDE68A), Color(0xFFF59E0B), Color(0xFFFCD34D)),
    Safe("안전", Color(0xFFECFDF5), Color(0xFF065F46), Color(0xFFA7F3D0), Color(0xFF10B981), Color(0xFF34D399));

    companion object {
        /** Maps the backend's lowercase wire format ("danger"/"caution"/"safe") to this enum. */
        fun fromWire(value: String): Sem = entries.firstOrNull { it.name.equals(value, ignoreCase = true) } ?: Caution
    }
}
