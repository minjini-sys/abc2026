plugins {
    id("com.android.application") version "8.6.0" apply false
    id("org.jetbrains.kotlin.android") version "2.0.20" apply false
    // Kotlin 2.0+ ships the Compose compiler as its own plugin instead of the old
    // composeOptions.kotlinCompilerExtensionVersion mechanism.
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.20" apply false
}
