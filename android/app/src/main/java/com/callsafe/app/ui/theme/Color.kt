package com.callsafe.app.ui.theme

import androidx.compose.ui.graphics.Color

// Brand palette — "확인 도장" (verification seal) concept, mirrors
// frontend/src/app/lib/tokens.ts (`C`). `ledger` carries everyday interactivity; `seal` is spent
// sparingly on the stamp motif itself so it stays distinct from the `Danger` semantic red.
object Brand {
    val paper = Color(0xFFEFEAE1)
    val paperDark = Color(0xFFE4DDCF)
    val ink = Color(0xFF2B2621)
    val inkMid = Color(0xFF5A5148)
    val inkMuted = Color(0xFF7A7266)
    val card = Color(0xFFFFFFFF)
    val line = Color(0xFFDDD4C4)
    val lineDark = Color(0xFFC7BBA3)

    val ledger = Color(0xFF1F4E42)
    val ledgerDark = Color(0xFF163A31)
    val ledgerLight = Color(0xFFE4EEE9)
    val ledgerMid = Color(0xFF3D7A69)

    val seal = Color(0xFFB7391F)
    val sealDark = Color(0xFF8C2A15)
    val sealLight = Color(0xFFF6E4DD)
}

// Semantic — its own family, deliberately not derived from the brand palette above.
enum class Sem(val label: String, val bg: Color, val text: Color, val chip: Color, val dot: Color, val bar: Color) {
    Danger("위험", Color(0xFFFBEDE8), Color(0xFF8C2A12), Color(0xFFF0C4B4), Color(0xFFC4401F), Color(0xFFD65F3C)),
    Caution("주의", Color(0xFFFBF1DE), Color(0xFF7A4A0A), Color(0xFFEBCE95), Color(0xFFC68A1E), Color(0xFFD9A438)),
    Safe("안전", Color(0xFFEAF2ED), Color(0xFF1F4E42), Color(0xFFB9D6C8), Color(0xFF2C6B57), Color(0xFF3D8A71));

    companion object {
        /** Maps the backend's lowercase wire format ("danger"/"caution"/"safe") to this enum. */
        fun fromWire(value: String): Sem = entries.firstOrNull { it.name.equals(value, ignoreCase = true) } ?: Caution
    }
}
