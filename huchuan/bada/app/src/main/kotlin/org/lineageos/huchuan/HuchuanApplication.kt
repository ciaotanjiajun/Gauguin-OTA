/*
 * Copyright 2026 互传 contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan

import android.app.Application
import org.lineageos.huchuan.consent.ConsentTrampolineActivity
import org.lineageos.huchuan.discovery.diagnostics.DiagnosticLog
import org.lineageos.huchuan.receiver.ReceiverVisibilityController
import org.lineageos.huchuan.service.receiver.ReceiverForegroundService

/**
 * Application bootstrap for the system 互传 component.
 *
 * Wires the `:app`-side activities into the `:service-android` library and
 * keeps the unified receive stack (互传联盟 + 谷歌互传) in sync with the
 * persisted visibility mode. There is intentionally no self-update machinery:
 * 互传 ships as a platform-signed priv-app and is updated together with the
 * system OTA.
 */
class HuchuanApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        ReceiverForegroundService.openAppTarget = MainActivity::class.java
        ReceiverForegroundService.consentTrampolineTarget = ConsentTrampolineActivity::class.java
        moe.reimu.catshare.MyApplication.init(this)
        ReceiverForegroundService.onReceiverRunningChanged = { running ->
            val appContext = applicationContext
            runCatching {
                if (running) {
                    moe.reimu.catshare.services.GattServerService.start(appContext)
                } else {
                    moe.reimu.catshare.services.GattServerService.stop(appContext)
                }
            }
        }
        getExternalFilesDir(null)?.let { DiagnosticLog.configureFileSink(it) }
        // 旧版本曾允许应用内自定义设备名称和保存位置；现在设备名只跟随系统、
        // 保存位置锁死 Download，这里清掉遗留偏好并释放旧 SAF 授权。
        runCatching { getSharedPreferences("huchuan.advertised_device_name", MODE_PRIVATE).edit().clear().apply() }
        runCatching { org.lineageos.huchuan.service.downloads.SaveLocationPreferences.from(this).clear() }
        ReceiverVisibilityController.applyOnProcessStart(this)
    }
}
