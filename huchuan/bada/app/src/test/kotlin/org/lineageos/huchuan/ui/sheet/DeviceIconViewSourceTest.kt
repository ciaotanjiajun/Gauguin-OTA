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

/**
 * Source regression guard for the theme-adaptive `peerNameLabel` in
 * [DeviceIconView]. The app unit-test task invokes it; it reads only the owning
 * Kotlin source and rejects an explicit text-color override or restoration of
 * the former fixed-color constant. It performs no Android rendering, lifecycle
 * work, I/O beyond that source read, or device-data access. The equivalent
 * direct source assertion has passed; Gradle execution and rendered day/night
 * UI behavior remain unverified under the current no-compilation gate.
 */
class DeviceIconViewSourceTest {
    private val source: String by lazy {
        val file = File("src/main/kotlin/org/lineageos/huchuan/ui/sheet/DeviceIconView.kt")
        assertTrue("DeviceIconView.kt should exist at ${file.absolutePath}", file.exists())
        file.readText()
    }

    @Test
    fun `device name inherits the day-night theme text color`() {
        assertFalse(
            "The peer name must inherit TextView's theme color instead of overriding it.",
            source.contains("peerNameLabel.setTextColor"),
        )
        assertFalse("Do not restore the old fixed peer-name color.", source.contains("NAME_COLOR"))
        assertTrue("The name must come from the official item layout.", source.contains("R.id.device_icon_name"))
    }

    @Test
    fun `the progress ring uses official Material and AndroidX views`() {
        assertTrue(source.contains("CircularProgressIndicator"))
        assertTrue(source.contains("ShapeableImageView"))
        assertTrue(source.contains("setProgressCompat"))
        assertFalse("Do not restore manual arc drawing.", source.contains("drawArc"))
        assertFalse("Do not restore manual path drawing.", source.contains("drawPath"))
        assertFalse("Do not restore Canvas drawing.", source.contains("Canvas"))
    }

    @Test
    fun `the device-type mapping wires the three drawable resources`() {
        // The app unit-test classpath does not carry the module's own R
        // class, so the exact resId wiring is guarded here at the source
        // level (#277); resource compilation in :app:assembleGithubDebug turns
        // a bad resource reference into a build failure.
        val mapping =
            source.substringAfter("iconResIdFor(deviceType: DeviceType): Int =").substringBefore("}")
        assertTrue(
            "Laptop must map to the laptop drawable.",
            mapping.contains("DeviceType.LAPTOP -> R.drawable.ic_device_laptop_24"),
        )
        assertTrue(
            "Tablet must map to the tablet drawable.",
            mapping.contains("DeviceType.TABLET -> R.drawable.ic_device_tablet_24"),
        )
        assertTrue(
            "The fallback must map to the smartphone drawable.",
            mapping.contains("else -> R.drawable.ic_device_smartphone_24"),
        )
    }
}
