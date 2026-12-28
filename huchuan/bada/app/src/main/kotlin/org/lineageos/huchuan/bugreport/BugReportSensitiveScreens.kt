/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.bugreport

import androidx.appcompat.app.AppCompatActivity

/**
 * Sensitive-screen matcher for screenshot redaction.
 *
 * The policy is intentionally conservative: every screen that can expose the
 * 4-digit consent PIN or QR handshake material is treated as sensitive and
 * therefore receives a placeholder bitmap in bug reports.
 */
internal object BugReportSensitiveScreens {
    private val sensitiveClassNames: Set<String> =
        setOf(
            "org.lineageos.huchuan.consent.ConsentTrampolineActivity",
            "org.lineageos.huchuan.send.ShowQrActivity",
            "org.lineageos.huchuan.send.SendActivity",
        )

    fun shouldRedact(activity: AppCompatActivity): Boolean = shouldRedact(activity.javaClass.name)

    fun shouldRedact(className: String): Boolean = className in sensitiveClassNames
}
