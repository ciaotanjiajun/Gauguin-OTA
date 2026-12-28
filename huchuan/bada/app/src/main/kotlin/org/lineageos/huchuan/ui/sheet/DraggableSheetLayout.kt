/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.ui.sheet

import android.animation.Animator
import android.animation.AnimatorListenerAdapter
import android.animation.ValueAnimator
import android.content.Context
import android.os.Build
import android.provider.Settings
import android.util.AttributeSet
import android.view.View
import android.view.ViewGroup
import android.view.WindowInsets
import android.view.animation.LinearInterpolator
import android.view.animation.OvershootInterpolator
import android.widget.LinearLayout
import androidx.core.view.doOnLayout
import org.lineageos.huchuan.discovery.diagnostics.DiagnosticLog
import org.lineageos.huchuan.ui.theme.AppThemes
import org.lineageos.huchuan.ui.theme.ExpressiveMotion

/**
 * Thin entrance-animation layer for the bottom-sheet card.
 *
 * The official Material [com.google.android.material.bottomsheet.BottomSheetBehavior]
 * attached to the surrounding CoordinatorLayout owns all touch dragging,
 * swipe-to-dismiss, state settling, insets and accessibility semantics. This
 * view deliberately contains no touch interception or drag handling.
 *
 * What remains here is only the brand entrance motion that the official
 * BottomSheetBehavior has no equivalent programming API for: an initial
 * view-level slide from below the edge followed by a brief top-edge elastic
 * stretch (scaleY overshoot), with the content counter-scaled so elements keep
 * their size and the bottom action row stays planted. The host still calls
 * [prepareOffscreen] before the window is shown and [playEntrance] from
 * `onEnterAnimationComplete()` to keep the entrance after the window open
 * transition. Dismissal is reported by the official behavior's
 * `STATE_HIDDEN` callback in the host activity.
 */
@Suppress("MagicNumber")
public class DraggableSheetLayout
    @JvmOverloads
    constructor(
        context: Context,
        attrs: AttributeSet? = null,
        defStyleAttr: Int = 0,
    ) : LinearLayout(context, attrs, defStyleAttr) {
        /**
         * Optional content wrapper (every visible element — the device-name pill + the
         * state frame) that is counter-scaled by the inverse of the sheet's
         * entrance-bounce stretch, about its OWN TOP, so the elements keep their exact
         * size (do NOT stretch) and ride UP with the stretching top edge.
         */
        private var bounceContent: View? = null

        /**
         * Optional bottom action-row views that stay planted during the entrance
         * bounce even though [bounceContent] rides up.
         */
        private var bounceBottomAnchors: List<View> = emptyList()

        init {
            orientation = VERTICAL
            isClickable = true
        }

        /** Provide the content wrapper to counter-scale during the entrance bounce. */
        public fun setBounceContent(view: View?) {
            this.bounceContent = view
        }

        /** Provide the bottom action-row views to keep planted during the entrance bounce. */
        public fun setBounceBottomAnchors(vararg views: View) {
            this.bounceBottomAnchors = views.toList()
        }

        /**
         * Pre-hide the sheet fully BELOW the screen before the first frame is drawn,
         * so it is invisible until [playEntrance] slides it up.
         */
        public fun prepareOffscreen() {
            translationY = resources.displayMetrics.heightPixels.toFloat()
            scaleY = 1f
        }

        /**
         * Entrance: a view-level slide-up from just below the bottom edge, then the
         * top-edge bounce. The host calls this after the activity window open
         * transition (`onEnterAnimationComplete`) so the slide is visible.
         *
         * If the sheet was not pre-hidden ([prepareOffscreen] not called — e.g. the
         * receive sheet), `translationY` is 0, the slide is skipped, and only the
         * bounce runs.
         */
        public fun playEntrance(onComplete: (() -> Unit)? = null) {
            doOnLayout {
                scaleY = 1f
                val marginBottom = (layoutParams as? ViewGroup.MarginLayoutParams)?.bottomMargin ?: 0
                val doSlide = translationY != 0f // pre-hidden by prepareOffscreen()
                DiagnosticLog.e(
                    DIAG_TAG,
                    "playEntrance RUN: doSlide=$doSlide height=$height curTransY=$translationY " +
                        "animDurScale=${currentAnimatorDurationScale()} animatorsEnabled=${animatorsEnabled()}",
                )
                if (doSlide) {
                    val startTransY = (height + paddingBottom + marginBottom + ENTRANCE_OFFSET_PX).toFloat()
                    val content = bounceContent
                    val anchors = bounceBottomAnchors
                    val h = height.toFloat()
                    val overshoot = OvershootInterpolator(ENTRANCE_OVERSHOOT_TENSION)
                    pivotX = width / 2f
                    pivotY = h
                    translationY = startTransY
                    scaleX = 1f
                    scaleY = ENTRANCE_START_SCALE
                    DiagnosticLog.e(DIAG_TAG, "entrance(overshoot) RUN: height=$height")

                    fun applyEntrance(o: Float) {
                        val sy = ENTRANCE_START_SCALE + (1f - ENTRANCE_START_SCALE) * o
                        scaleY = sy
                        val slideProg =
                            ((sy - ENTRANCE_START_SCALE) / (1f - ENTRANCE_START_SCALE)).coerceIn(0f, 1f)
                        translationY = startTransY * (1f - slideProg)
                        if (sy > 1f) {
                            content?.let {
                                it.pivotY = 0f
                                it.scaleY = 1f / sy
                            }
                            anchors.forEach { it.translationY = (sy - 1f) * h }
                        } else {
                            content?.scaleY = 1f
                            anchors.forEach { it.translationY = 0f }
                        }
                    }

                    fun finishEntrance() {
                        scaleX = 1f
                        scaleY = 1f
                        translationY = 0f
                        content?.scaleY = 1f
                        anchors.forEach { it.translationY = 0f }
                        onComplete?.invoke()
                    }

                    if (AppThemes.isExpressive(context)) {
                        ExpressiveMotion.animateProgress(
                            context,
                            ExpressiveMotion.DEFAULT_SPATIAL,
                            onUpdate = ::applyEntrance,
                            onEnd = ::finishEntrance,
                        )
                        return@doOnLayout
                    }
                    ValueAnimator.ofFloat(0f, 1f).apply {
                        duration = ENTRANCE_SLIDE_MS + STRETCH_DURATION_MS
                        interpolator = LinearInterpolator()
                        addUpdateListener { va -> applyEntrance(overshoot.getInterpolation(va.animatedFraction)) }
                        addListener(
                            object : AnimatorListenerAdapter() {
                                override fun onAnimationEnd(animation: Animator) = finishEntrance()
                            },
                        )
                        start()
                    }
                } else {
                    postDelayed({ playTopElasticStretch(onComplete) }, WINDOW_SETTLE_MS)
                }
            }
        }

        /** Device-global animator duration scale, used only for entrance diagnostics. */
        private fun currentAnimatorDurationScale(): Float =
            runCatching {
                Settings.Global.getFloat(
                    context.contentResolver,
                    Settings.Global.ANIMATOR_DURATION_SCALE,
                    1f,
                )
            }.getOrDefault(1f)

        private fun animatorsEnabled(): Boolean =
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                ValueAnimator.areAnimatorsEnabled()
            } else {
                currentAnimatorDurationScale() > 0f
            }

        /**
         * Bottom-anchored stretch of the card's rounded background: the top edge
         * extends up and elastically settles back, with content counter-scaled.
         */
        private fun playTopElasticStretch(onComplete: (() -> Unit)? = null) {
            val h = height
            DiagnosticLog.e(DIAG_TAG, "playTopElasticStretch RUN: height=$h")
            if (h <= 0) {
                onComplete?.invoke()
                return
            }
            pivotY = h.toFloat()
            val content = bounceContent
            val extendPx = ENTRANCE_TOP_EXTEND_DP * resources.displayMetrics.density
            ValueAnimator.ofFloat(0f, 1f).apply {
                duration = STRETCH_DURATION_MS
                interpolator = LinearInterpolator()
                addUpdateListener { a ->
                    val rise = extendPx * topStretchProfile(a.animatedFraction)
                    val k = 1f + rise / h
                    scaleY = k
                    content?.let {
                        it.pivotY = 0f
                        it.scaleY = 1f / k
                    }
                    bounceBottomAnchors.forEach { it.translationY = rise }
                }
                addListener(
                    object : AnimatorListenerAdapter() {
                        override fun onAnimationEnd(animation: Animator) {
                            scaleY = 1f
                            content?.scaleY = 1f
                            bounceBottomAnchors.forEach { it.translationY = 0f }
                            onComplete?.invoke()
                        }
                    },
                )
                start()
            }
        }

        /** Asymmetric single-hump stretch profile: quick extend, slower eased recoil. */
        private fun topStretchProfile(t: Float): Float {
            val peak = TOP_STRETCH_PEAK_FRACTION.toDouble()
            val d = t.toDouble().coerceIn(0.0, 1.0)
            return if (d <= peak) {
                (0.5 * (1.0 - Math.cos(Math.PI * (d / peak)))).toFloat()
            } else {
                (0.5 * (1.0 + Math.cos(Math.PI * ((d - peak) / (1.0 - peak))))).toFloat()
            }
        }

        public companion object {
            /** DiagnosticLog tag for the entrance observability lines. */
            private const val DIAG_TAG = "SendSheetEntrance"

            private const val ENTRANCE_OFFSET_PX = 80
            private const val ENTRANCE_SLIDE_MS = 210L
            private const val ENTRANCE_OVERSHOOT_TENSION = 1.0f
            private const val ENTRANCE_START_SCALE = 0.5f
            private const val WINDOW_SETTLE_MS = 260L
            private const val ENTRANCE_TOP_EXTEND_DP = 16f
            private const val STRETCH_DURATION_MS = 200L
            private const val TOP_STRETCH_PEAK_FRACTION = 0.30f

            /** Total wall-time of the entrance (slide + bounce). */
            public const val ENTRANCE_TOTAL_MS: Long = ENTRANCE_SLIDE_MS + STRETCH_DURATION_MS

            /**
             * Edge-to-edge: pad the sheet's bottom by the navigation-bar
             * inset so its content sits above the nav buttons, keeping
             * [baseBottomPx] as the design padding.
             */
            @JvmStatic
            public fun applyBottomInset(
                root: View,
                sheet: DraggableSheetLayout,
                baseBottomPx: Int,
            ) {
                root.setOnApplyWindowInsetsListener { _, insets ->
                    val navBottom =
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                            insets.getInsets(WindowInsets.Type.navigationBars()).bottom
                        } else {
                            @Suppress("DEPRECATION")
                            insets.systemWindowInsetBottom
                        }
                    sheet.setPadding(
                        sheet.paddingLeft,
                        sheet.paddingTop,
                        sheet.paddingRight,
                        baseBottomPx + navBottom,
                    )
                    insets
                }
                root.requestApplyInsets()
            }
        }
    }
