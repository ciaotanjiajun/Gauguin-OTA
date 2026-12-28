/*
 * Copyright 2026 互传 contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.receiver

import android.content.Context
import android.content.SharedPreferences
import android.os.Handler
import android.os.Looper
import org.lineageos.huchuan.service.receiver.MdnsVisibilityOverrideHolder
import org.lineageos.huchuan.service.receiver.ReceiverForegroundService
import org.lineageos.huchuan.service.receiver.ReceiverMasterSwitch
import moe.reimu.catshare.services.GattServerService

/**
 * Persistent receive-visibility state shared by the Flutter workbench, the
 * Quick Settings tile and the background receiver.
 *
 * Two vendor-style modes are supported:
 *  - [MODE_ALWAYS]: discoverable for as long as receive is enabled.
 *  - [MODE_TIMED]: discoverable for a 10-minute window, then receive turns
 *    itself off automatically (same idea as stock Nearby Share / Quick Share
 *    temporary visibility).
 *
 * The previous implementation kept the always-visible override only in memory,
 * so a process restart silently lost the user's choice. This controller
 * persists both the mode and the timed expiry and re-applies them whenever the
 * app process starts.
 */
public object ReceiverVisibilityController {
    public const val MODE_ALWAYS: String = "always"
    public const val MODE_TIMED: String = "timed"
    public const val TIMED_SESSION_MS: Long = 10 * 60 * 1000L

    private const val PREFS_NAME = "huchuan.receiver_visibility"
    private const val KEY_MODE = "mode"
    private const val KEY_EXPIRES_AT = "expires_at_ms"

    private val mainHandler = Handler(Looper.getMainLooper())
    private var pendingExpiry: Runnable? = null

    @JvmStatic
    public fun getMode(context: Context): String {
        val stored = prefs(context).getString(KEY_MODE, MODE_ALWAYS)
        return if (stored == MODE_TIMED) MODE_TIMED else MODE_ALWAYS
    }

    @JvmStatic
    public fun getRemainingSeconds(context: Context): Int {
        if (getMode(context) != MODE_TIMED) return -1
        val expiresAt = prefs(context).getLong(KEY_EXPIRES_AT, 0L)
        if (expiresAt <= 0L) return 0
        val remainingMs = (expiresAt - System.currentTimeMillis()).coerceAtLeast(0L)
        return ((remainingMs + 999L) / 1000L).toInt()
    }

    @JvmStatic
    public fun isEffectivelyVisible(context: Context): Boolean {
        if (!ReceiverMasterSwitch.isEnabled(context)) return false
        return getMode(context) == MODE_ALWAYS || getRemainingSeconds(context) > 0
    }

    /** Master receive switch used by the workbench UI and Quick Settings tile. */
    @JvmStatic
    public fun setEnabled(context: Context, enabled: Boolean) {
        val app = context.applicationContext
        val master = ReceiverMasterSwitch.from(app)
        if (enabled) {
            val wasEnabled = master.isEnabled()
            master.setEnabled(true)
            if (getMode(app) == MODE_TIMED && (!wasEnabled || getRemainingSeconds(app) <= 0)) {
                // Fresh 10-minute window whenever the user explicitly turns
                // receive on from off (or after the previous window ran out).
                setExpiresAt(app, System.currentTimeMillis() + TIMED_SESSION_MS)
            }
            MdnsVisibilityOverrideHolder.setAlwaysVisible(true)
            ReceiverForegroundService.start(app)
            scheduleExpiry(app)
        } else {
            master.setEnabled(false)
            MdnsVisibilityOverrideHolder.setAlwaysVisible(false)
            cancelTimer()
            runCatching { ReceiverForegroundService.stop(app) }
            runCatching { GattServerService.stop(app) }
        }
    }

    /**
     * Changes the discoverability mode. Choosing a mode while receive is
     * already on applies it immediately; while receive is off it only stores
     * the preference for the next enable.
     */
    @JvmStatic
    public fun setMode(context: Context, mode: String) {
        val app = context.applicationContext
        val normalized = if (mode == MODE_TIMED) MODE_TIMED else MODE_ALWAYS
        if (normalized == MODE_TIMED) {
            prefs(app).edit()
                .putString(KEY_MODE, MODE_TIMED)
                .putLong(KEY_EXPIRES_AT, System.currentTimeMillis() + TIMED_SESSION_MS)
                .commit()
        } else {
            prefs(app).edit()
                .putString(KEY_MODE, MODE_ALWAYS)
                .putLong(KEY_EXPIRES_AT, 0L)
                .commit()
        }
        if (ReceiverMasterSwitch.isEnabled(app)) {
            MdnsVisibilityOverrideHolder.setAlwaysVisible(true)
            ReceiverForegroundService.start(app)
            scheduleExpiry(app)
        } else {
            MdnsVisibilityOverrideHolder.setAlwaysVisible(false)
            cancelTimer()
        }
    }

    /** Restores persisted visibility when the app process is (re)created. */
    @JvmStatic
    public fun applyOnProcessStart(context: Context) {
        val app = context.applicationContext
        if (!ReceiverMasterSwitch.isEnabled(app)) {
            MdnsVisibilityOverrideHolder.setAlwaysVisible(false)
            cancelTimer()
            return
        }
        if (getMode(app) == MODE_TIMED && getRemainingSeconds(app) <= 0) {
            setEnabled(app, false)
            return
        }
        MdnsVisibilityOverrideHolder.setAlwaysVisible(true)
        scheduleExpiry(app)
    }

    private fun scheduleExpiry(context: Context) {
        cancelTimer()
        if (getMode(context) != MODE_TIMED) return
        val remainingMs = (prefs(context).getLong(KEY_EXPIRES_AT, 0L) - System.currentTimeMillis())
        if (remainingMs <= 0L) {
            setEnabled(context, false)
            return
        }
        val app = context.applicationContext
        val runnable = Runnable { setEnabled(app, false) }
        pendingExpiry = runnable
        mainHandler.postDelayed(runnable, remainingMs.coerceAtMost(Int.MAX_VALUE.toLong()))
    }

    private fun cancelTimer() {
        pendingExpiry?.let { mainHandler.removeCallbacks(it) }
        pendingExpiry = null
    }

    private fun setExpiresAt(context: Context, expiresAt: Long) {
        prefs(context).edit().putLong(KEY_EXPIRES_AT, expiresAt).commit()
    }

    private fun prefs(context: Context): SharedPreferences =
        context.applicationContext.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
}
