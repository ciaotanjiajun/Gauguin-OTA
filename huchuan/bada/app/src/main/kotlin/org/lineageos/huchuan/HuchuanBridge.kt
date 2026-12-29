/*
 * Copyright 2026 互传 contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan

import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import androidx.core.content.ContextCompat
import java.util.concurrent.Executors
import io.flutter.plugin.common.MethodCall
import io.flutter.plugin.common.MethodChannel
import org.lineageos.huchuan.battery.BatteryOptimizationOemHelper
import org.lineageos.huchuan.consent.FullScreenIntentPermission
import org.lineageos.huchuan.onboarding.PermissionRequirements
import org.lineageos.huchuan.receiver.ReceiverVisibilityController
import org.lineageos.huchuan.service.receiver.AdvertisedDeviceNames
import org.lineageos.huchuan.service.receiver.ReceiverMasterSwitch
import org.lineageos.huchuan.transfer.KeepScreenOnPreferences
import org.lineageos.huchuan.transfer.TransferExpertViewPreferences

/**
 * Native surface behind the Flutter workbench.
 *
 * All settings remain owned by the existing Android services/preferences, so
 * the QS tile, system share sheet and the Flutter UI observe one state.
 */
internal class HuchuanBridge(private val activity: MainActivity) : MethodChannel.MethodCallHandler {
    private val mainHandler = Handler(Looper.getMainLooper())
    private val background = Executors.newSingleThreadExecutor()

    internal fun dispose() {
        background.shutdown()
    }

    override fun onMethodCall(call: MethodCall, result: MethodChannel.Result) {
        when (call.method) {
            "getState" -> result.success(currentState())
            "getDynamicColors" -> result.success(currentDynamicPalettes())
            "setReceiverEnabled" -> {
                val enabled = call.arguments as? Boolean ?: false
                // 服务停止 / 共享偏好写入放到后台线程，避免主线程被短暂阻塞、
                // 关掉接收时开关与收起动画起手一顿；状态读回后再回到主线程回复。
                background.execute {
                    ReceiverVisibilityController.setEnabled(activity, enabled)
                    val state = currentState()
                    mainHandler.post { result.success(state) }
                }
            }
            "setVisibilityMode" -> {
                val mode = call.arguments as? String ?: ReceiverVisibilityController.MODE_ALWAYS
                ReceiverVisibilityController.setMode(activity, mode)
                result.success(currentState())
            }
            "setKeepScreenOn" -> {
                val enabled = call.arguments as? Boolean ?: true
                KeepScreenOnPreferences.from(activity).setKeepScreenOnDuringTransfersEnabled(enabled)
                result.success(currentState())
            }
            "setTransferDetails" -> {
                val enabled = call.arguments as? Boolean ?: false
                TransferExpertViewPreferences.from(activity).setExpertViewEnabled(enabled)
                result.success(currentState())
            }
            "pickFiles" -> activity.pickFiles(result)
            "pickFolder" -> activity.pickFolder(result)
            "requestPermissions" -> activity.requestMissingPermissions(result)
            "openWifiSettings" -> {
                activity.openWifiSettings()
                result.success(true)
            }
            "openBluetoothSettings" -> {
                activity.openBluetoothSettings()
                result.success(true)
            }
            "openBatterySettings" -> {
                activity.openBatterySettings()
                result.success(true)
            }
            "openFullScreenIntentSettings" -> {
                FullScreenIntentPermission.openSettings(activity)
                result.success(true)
            }
            "openAppSettings" -> {
                activity.openAppDetailsSettings()
                result.success(true)
            }
            else -> result.notImplemented()
        }
    }

    private fun currentDynamicPalettes(): Map<String, Any>? {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) return null
        val res = activity.resources
        val tones = listOf(0, 10, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000)
        fun palette(prefix: String): Map<String, Int> {
            val out = linkedMapOf<String, Int>()
            for (tone in tones) {
                val id = res.getIdentifier("system_${prefix}_$tone", "color", "android")
                if (id != 0) {
                    out[tone.toString()] = res.getColor(id, activity.theme)
                }
            }
            return out
        }
        val palettes =
            mapOf(
                "accent1" to palette("accent1"),
                "accent2" to palette("accent2"),
                "accent3" to palette("accent3"),
                "neutral1" to palette("neutral1"),
                "neutral2" to palette("neutral2"),
            )
        return if (palettes.values.any { it.isNotEmpty() }) palettes else null
    }

    private fun currentState(): Map<String, Any?> {
        val context: Context = activity.applicationContext
        val missing = PermissionRequirements.missingPermissions(activity)
        val mandatoryMissing =
            PermissionRequirements.requirementsFor().any { requirement ->
                !requirement.optional && requirement.permission in missing
            }
        val nearbyPermissionsMissing =
            missing.any { it != android.Manifest.permission.POST_NOTIFICATIONS }
        val mode = ReceiverVisibilityController.getMode(activity)
        return mapOf(
            "deviceName" to AdvertisedDeviceNames.resolve(activity),
            "receiverEnabled" to ReceiverMasterSwitch.isEnabled(activity),
            "visibilityMode" to mode,
            "visibilityRemainingSeconds" to if (mode == ReceiverVisibilityController.MODE_TIMED) {
                ReceiverVisibilityController.getRemainingSeconds(activity)
            } else {
                -1
            },
            "keepScreenOn" to KeepScreenOnPreferences.from(activity).isKeepScreenOnDuringTransfersEnabled(),
            "transferDetails" to TransferExpertViewPreferences.from(activity).isExpertViewEnabled(),
            "missingPermissions" to missing.size,
            "nearbyPermissionsMissing" to nearbyPermissionsMissing,
            "mandatoryPermissionsMissing" to mandatoryMissing,
            "bluetoothEnabled" to activity.bluetoothEnabled(),
            "wifiEnabled" to activity.wifiEnabled(),
            "notificationsGranted" to (
                ContextCompat.checkSelfPermission(
                    activity,
                    android.Manifest.permission.POST_NOTIFICATIONS,
                ) == PackageManager.PERMISSION_GRANTED || Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU
            ),
            "batteryOptimizationExempt" to BatteryOptimizationOemHelper.isAlreadyExempt(activity),
            "fullScreenIntentApplicable" to FullScreenIntentPermission.isApplicable(),
            "fullScreenIntentGranted" to FullScreenIntentPermission.isGranted(activity),
            "versionName" to BuildConfig.VERSION_NAME,
            "packageName" to context.packageName,
        )
    }
}
