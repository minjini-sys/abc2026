package com.callsafe.app.data

import android.content.Context

// Mirrors the web frontend's `localStorage["callsafe-onboarded"]` flag.
object OnboardingPrefs {
    private const val PREFS_NAME = "callsafe_prefs"
    private const val KEY_ONBOARDED = "onboarded"

    fun isOnboarded(context: Context): Boolean =
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE).getBoolean(KEY_ONBOARDED, false)

    fun setOnboarded(context: Context, value: Boolean) {
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE).edit().putBoolean(KEY_ONBOARDED, value).apply()
    }
}
