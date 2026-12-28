/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.ui.sheet

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.ColorDrawable
import android.view.Gravity
import android.view.LayoutInflater
import android.view.animation.OvershootInterpolator
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.annotation.ColorInt
import androidx.core.content.res.use
import com.google.android.material.imageview.ShapeableImageView
import com.google.android.material.progressindicator.CircularProgressIndicator
import org.lineageos.huchuan.R
import org.lineageos.huchuan.protocol.endpoint.DeviceType
import org.lineageos.huchuan.ui.theme.AppThemes

/**
 * One discovered device in the send sheet: an official
 * [CircularProgressIndicator] ring stacked around a [ShapeableImageView]
 * disc, an [ImageView] device glyph, the device name below it and a status
 * line ("Connecting", "Sending"). Tapping plays a bounce so the user sees
 * the tap registered.
 *
 * [peerId] carries the discovered peer's stable identity so the host can
 * route this chip's click back through the unchanged selection path.
 * [peerNameLabel] is the centered 14sp peer-name label shown directly below
 * the 64dp circular device icon in both the external share sheet and the
 * in-app send screen. It inherits the activity theme's primary text color,
 * keeping it dark in day mode and light in night mode. [SendPeerPickerController]
 * binds the view whenever discovery renders a connectable peer; the disc icon
 * reflects [deviceType] via [iconResIdFor] (#277). [DeviceIconViewSourceTest]
 * guards the no-hardcoded-color contract; rendered day/night behavior still
 * requires an on-device UI check.
 *
 * Programmatic custom view: dp sizes, text sizes, and ARGB colour components are
 * inherently numeric layout constants, so MagicNumber is suppressed.
 */
@Suppress("MagicNumber")
public class DeviceIconView(
    context: Context,
    public val peerId: String,
    name: String,
    /** Advertised device type; drives the disc icon via [iconResIdFor]. Defaults to UNKNOWN. */
    deviceType: DeviceType = DeviceType.UNKNOWN,
) : LinearLayout(context) {
    private val ringHost: FrameLayout
    private val progressView: CircularProgressIndicator
    private val discView: ShapeableImageView
    private val glyphView: ImageView
    private val completeView: ImageView
    private val peerNameLabel: TextView
    private val statusView: TextView

    @ColorInt private val discColor: Int = themeColor(R.attr.badaColorPeerDisc, ACCENT)

    @ColorInt private val onDiscColor: Int = themeColor(R.attr.badaColorOnPeerDisc, Color.WHITE)

    @ColorInt private val ringColor: Int = themeColor(R.attr.badaColorPeerRing, RING)

    @ColorInt private val trackColor: Int = themeColor(R.attr.badaColorPeerRingTrack, TRACK)

    private var completed: Boolean = false
    private var iconResId: Int = R.drawable.ic_device_smartphone_24

    init {
        val d = context.resources.displayMetrics.density
        orientation = VERTICAL
        gravity = Gravity.CENTER_HORIZONTAL
        val pad = (8 * d).toInt()
        setPadding(pad, pad, pad, pad)

        // Inflate the official item layout into this LinearLayout; children
        // remain [ringHost, peerNameLabel, statusView], preserving child order.
        LayoutInflater.from(context).inflate(R.layout.item_device_icon, this, true)
        ringHost = findViewById(R.id.device_icon_ring)
        progressView = findViewById(R.id.device_icon_progress)
        discView = findViewById(R.id.device_icon_disc)
        glyphView = findViewById(R.id.device_icon_glyph)
        completeView = findViewById(R.id.device_icon_complete)
        peerNameLabel = findViewById(R.id.device_icon_name)
        statusView = findViewById(R.id.device_icon_status)

        progressView.setIndicatorColor(ringColor)
        progressView.setTrackColor(trackColor)
        glyphView.setColorFilter(onDiscColor)
        completeView.setColorFilter(Color.WHITE)
        completeView.setImageResource(com.google.android.material.R.drawable.m3_ic_check_24px)

        peerNameLabel.text = name
        statusView.setTextColor(
            if (AppThemes.isExpressive(context)) {
                AppThemes.color(context, androidx.appcompat.R.attr.colorPrimary)
            } else {
                STATUS_COLOR
            },
        )
        setName(name)
        applyDiscIcon()
    }

    /** Reset recycled state and bind the peer identity, name and device glyph. */
    public fun bind(
        name: String,
        deviceType: DeviceType,
    ) {
        completed = false
        progressView.visibility = android.view.View.INVISIBLE
        progressView.progress = 0
        completeView.visibility = android.view.View.GONE
        glyphView.visibility = android.view.View.VISIBLE
        alpha = 1f
        scaleX = 1f
        scaleY = 1f
        setName(name)
        iconResId = iconResIdFor(deviceType)
        glyphView.setImageResource(iconResId)
        applyDiscIcon()
        setStatus(null)
    }

    /** Bounce the icon to acknowledge a tap. */
    public fun bounce() {
        ringHost
            .animate()
            .scaleX(BOUNCE_DOWN_SCALE)
            .scaleY(BOUNCE_DOWN_SCALE)
            .setDuration(BOUNCE_DOWN_MS)
            .withEndAction {
                ringHost
                    .animate()
                    .scaleX(1f)
                    .scaleY(1f)
                    .setInterpolator(OvershootInterpolator(BOUNCE_TENSION))
                    .setDuration(BOUNCE_UP_MS)
                    .start()
            }.start()
    }

    /** Transfer complete: icon morphs to a green disc with the official check glyph. */
    public fun complete() {
        setComplete()
        bounce()
    }

    public fun setComplete() {
        completed = true
        progressView.visibility = android.view.View.INVISIBLE
        discView.setImageDrawable(ColorDrawable(GREEN))
        glyphView.visibility = android.view.View.GONE
        completeView.visibility = android.view.View.VISIBLE
    }

    public fun setStatus(status: String?) {
        statusView.text = status ?: ""
    }

    public fun setProgress(percent: Int) {
        if (completed) return
        val clamped = percent.coerceIn(0, 100)
        progressView.visibility = android.view.View.VISIBLE
        progressView.setProgressCompat(clamped, true)
    }

    public fun setName(name: String) {
        peerNameLabel.text = name
    }

    private fun applyDiscIcon() {
        discView.setImageDrawable(ColorDrawable(if (completed) GREEN else discColor))
        glyphView.setImageResource(iconResId)
    }

    // The fallback (the Bada color) covers a context without the app theme.
    @ColorInt
    private fun themeColor(
        attr: Int,
        @ColorInt fallback: Int,
    ): Int = context.obtainStyledAttributes(intArrayOf(attr)).use { it.getColor(0, fallback) }

    public companion object {
        private const val STATUS_COLOR = 0xFF0A84FF.toInt()
        private const val ACCENT = 0xFF2F8BFF.toInt()
        private const val TRACK = 0x33FFFFFF
        private const val RING = 0xFFFFFFFF.toInt()
        private const val GREEN = 0xFF00BD13.toInt()
        private const val BOUNCE_DOWN_SCALE = 0.82f
        private const val BOUNCE_DOWN_MS = 90L
        private const val BOUNCE_UP_MS = 320L
        private const val BOUNCE_TENSION = 3.5f

        /**
         * Maps the peer's advertised device type to the icon resource
         * drawn inside the ring (#277). The wire field only lets us
         * distinguish computer vs phone/tablet; CAR / FOLDABLE / XR
         * would need their own drawables and fall back to the
         * smartphone glyph together with UNKNOWN for now.
         */
        internal fun iconResIdFor(deviceType: DeviceType): Int =
            when (deviceType) {
                DeviceType.LAPTOP -> R.drawable.ic_device_laptop_24
                DeviceType.TABLET -> R.drawable.ic_device_tablet_24
                else -> R.drawable.ic_device_smartphone_24
            }
    }
}
