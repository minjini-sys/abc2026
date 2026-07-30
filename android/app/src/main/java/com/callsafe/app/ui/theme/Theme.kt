package com.callsafe.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

// Light-only, deliberately: the design is tuned for high contrast + calm
// warmth for older readers, and a naive dark inversion would undercut both.
private val CallSafeColorScheme = lightColorScheme(
    primary = Brand.teal,
    onPrimary = Brand.card,
    secondary = Brand.tealLight,
    onSecondary = Brand.teal,
    background = Brand.warm,
    onBackground = Brand.near,
    surface = Brand.card,
    onSurface = Brand.near,
    error = Sem.Danger.text,
    outline = Brand.line,
)

@Composable
fun CallSafeTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = CallSafeColorScheme,
        typography = CallSafeTypography,
        content = content,
    )
}
