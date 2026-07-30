package com.callsafe.app.detection

import android.app.Activity
import android.app.role.RoleManager
import android.content.Intent
import android.os.Build

/**
 * CallScreeningService only receives onScreenCall() callbacks once the app holds
 * ROLE_CALL_SCREENING — a role the user must explicitly grant via this system flow.
 * Only available on API 29+ (Android 10); below that, incoming-call checks are simply
 * unavailable and CallSafe falls back to SMS + screenshot detection alone.
 */
object CallScreeningRole {
    fun isSupported(): Boolean = Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q

    fun isGranted(activity: Activity): Boolean {
        if (!isSupported()) return false
        val roleManager = activity.getSystemService(RoleManager::class.java) ?: return false
        return roleManager.isRoleHeld(RoleManager.ROLE_CALL_SCREENING)
    }

    fun requestIntent(activity: Activity): Intent? {
        if (!isSupported() || isGranted(activity)) return null
        val roleManager = activity.getSystemService(RoleManager::class.java) ?: return null
        if (!roleManager.isRoleAvailable(RoleManager.ROLE_CALL_SCREENING)) return null
        return roleManager.createRequestRoleIntent(RoleManager.ROLE_CALL_SCREENING)
    }
}
