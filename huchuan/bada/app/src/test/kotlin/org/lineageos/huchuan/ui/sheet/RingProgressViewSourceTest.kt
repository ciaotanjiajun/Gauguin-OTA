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

/** Source guard that the device progress ring lives in the official item layout. */
class RingProgressViewSourceTest {
    private val layout by lazy {
        val file = File("src/main/res/layout/item_device_icon.xml")
        assertTrue("item_device_icon.xml should exist at ${file.absolutePath}", file.exists())
        file.readText()
    }

    @Test
    fun `the item layout uses official progress and disc controls`() {
        assertTrue(layout.contains("com.google.android.material.progressindicator.CircularProgressIndicator"))
        assertTrue(layout.contains("com.google.android.material.imageview.ShapeableImageView"))
        assertTrue(layout.contains("android.widget.ImageView") || layout.contains("<ImageView"))
        assertTrue(layout.contains("TextView"))
        assertFalse("Do not restore a self-drawn RingProgressView.", File("src/main/kotlin/org/lineageos/huchuan/ui/sheet/RingProgressView.kt").exists())
    }
}
