/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.ui.sheet

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Source guard that the receive progress bar is the official LinearProgressIndicator. */
class RoundedProgressBarSourceTest {
    private val layout by lazy { File("src/main/res/layout/activity_consent_trampoline.xml").readText() }
    private val activity by lazy {
        File("src/main/kotlin/org/lineageos/huchuan/consent/ConsentTrampolineActivity.kt").readText()
    }

    @Test
    fun `the receive bar is a determinate official LinearProgressIndicator`() {
        assertTrue(layout.contains("com.google.android.material.progressindicator.LinearProgressIndicator"))
        assertTrue(layout.contains("app:indicatorColor=\"?attr/badaProgressFillColor\""))
        assertTrue(layout.contains("app:trackColor=\"?attr/badaProgressTrackColor\""))
        assertTrue(layout.contains("app:trackThickness=\"8dp\""))
        assertTrue(layout.contains("app:trackCornerRadius=\"4dp\""))
        assertTrue(activity.contains("setProgressCompat(pct, true)"))
        assertFalse(File("src/main/kotlin/org/lineageos/huchuan/ui/sheet/RoundedProgressBar.kt").exists())
        assertFalse("Do not restore Canvas drawing.", activity.contains("RoundedProgressBar"))
    }
}
