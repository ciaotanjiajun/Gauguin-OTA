/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.bugreport

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class BugReportSensitiveScreensTest {
    @Test
    fun shouldRedact_matchesSensitiveActivities() {
        assertTrue(BugReportSensitiveScreens.shouldRedact("org.lineageos.huchuan.send.SendActivity"))
        assertTrue(BugReportSensitiveScreens.shouldRedact("org.lineageos.huchuan.send.ShowQrActivity"))
        assertTrue(
            BugReportSensitiveScreens.shouldRedact(
                "org.lineageos.huchuan.consent.ConsentTrampolineActivity",
            ),
        )
    }

    @Test
    fun shouldRedact_allowsNonSensitiveActivities() {
        assertFalse(BugReportSensitiveScreens.shouldRedact("org.lineageos.huchuan.MainActivity"))
        assertFalse(
            BugReportSensitiveScreens.shouldRedact(
                "org.lineageos.huchuan.onboarding.PermissionsOnboardingActivity",
            ),
        )
    }
}
