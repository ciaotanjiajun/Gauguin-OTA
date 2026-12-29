/*
 * Copyright 2026 互传 contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan

import android.app.Activity
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothManager
import android.content.ActivityNotFoundException
import android.content.Intent
import android.net.Uri
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import org.lineageos.huchuan.battery.BatteryOptimizationOemHelper
import org.lineageos.huchuan.onboarding.PermissionRequirements
import org.lineageos.huchuan.receiver.ReceiverVisibilityController
import org.lineageos.huchuan.send.SendActivityInApp
import org.lineageos.huchuan.service.receiver.ReceiverForegroundService
import org.lineageos.huchuan.service.receiver.ReceiverMasterSwitch

/**
 * Host activity for the Flutter workbench. 互传 has no launcher icon: the
 * activity is reachable from the Quick Settings tile long-press, the system
 * settings shortcut and receiver notifications.
 */
class MainActivity : FlutterActivity() {
    private var bridge: HuchuanBridge? = null
    private var channel: MethodChannel? = null
    private var pendingPermissionsResult: MethodChannel.Result? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.TRANSPARENT
        window.navigationBarColor = android.graphics.Color.TRANSPARENT
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.Q) {
            window.isNavigationBarContrastEnforced = false
        }
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        val nativeBridge = HuchuanBridge(this)
        bridge = nativeBridge
        channel =
            MethodChannel(flutterEngine.dartExecutor.binaryMessenger, CHANNEL_NAME).also {
                it.setMethodCallHandler(nativeBridge)
            }
    }

    override fun onStart() {
        super.onStart()
        if (ReceiverMasterSwitch.isEnabled(this) && ReceiverVisibilityController.isEffectivelyVisible(this)) {
            runCatching { ReceiverForegroundService.start(this) }
        }
    }

    override fun onDestroy() {
        channel?.setMethodCallHandler(null)
        bridge?.dispose()
        channel = null
        bridge = null
        super.onDestroy()
    }

    internal fun pickFiles(result: MethodChannel.Result) {
        val intent =
            Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                addCategory(Intent.CATEGORY_OPENABLE)
                type = "*/*"
                putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
        try {
            startActivityForResult(intent, REQ_PICK_FILES)
            result.success(true)
        } catch (e: ActivityNotFoundException) {
            result.error("NO_PICKER", "无法打开文件选择器", e.message)
        }
    }

    internal fun pickFolder(result: MethodChannel.Result) {
        val intent =
            Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).apply {
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
            }
        try {
            startActivityForResult(intent, REQ_PICK_FOLDER)
            result.success(true)
        } catch (e: ActivityNotFoundException) {
            result.error("NO_PICKER", "无法打开文件夹选择器", e.message)
        }
    }

    internal fun requestMissingPermissions(result: MethodChannel.Result) {
        val missing = PermissionRequirements.missingPermissions(this)
        if (missing.isEmpty()) {
            result.success(true)
            return
        }
        pendingPermissionsResult?.success(null)
        pendingPermissionsResult = result
        requestPermissions(missing.toTypedArray(), REQ_PERMISSIONS)
    }

    internal fun openWifiSettings() {
        val panel = Intent(Settings.Panel.ACTION_WIFI)
        try {
            startActivity(panel)
            return
        } catch (_: ActivityNotFoundException) {
            // Fall through to the full Wi-Fi settings screen.
        } catch (_: SecurityException) {
            // Fall through to the full Wi-Fi settings screen.
        }
        openWifiSettingsScreen()
    }

    private fun openWifiSettingsScreen() {
        try {
            startActivity(Intent(Settings.ACTION_WIFI_SETTINGS))
        } catch (_: ActivityNotFoundException) {
            openAppDetailsSettings()
        }
    }

    internal fun openBluetoothSettings() {
        val adapter =
            (getSystemService(BLUETOOTH_SERVICE) as? BluetoothManager)?.adapter
        if (adapter != null && !adapter.isEnabled) {
            try {
                startActivityForResult(
                    Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE),
                    REQ_ENABLE_BLUETOOTH,
                )
                return
            } catch (_: SecurityException) {
                // Missing BLUETOOTH_CONNECT or an OEM policy block; fall back to settings.
            } catch (_: ActivityNotFoundException) {
                // Fall back to settings below.
            }
        }
        try {
            startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS))
        } catch (_: ActivityNotFoundException) {
            openAppDetailsSettings()
        }
    }

    internal fun bluetoothEnabled(): Boolean? {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
            checkSelfPermission(android.Manifest.permission.BLUETOOTH_CONNECT) !=
                android.content.pm.PackageManager.PERMISSION_GRANTED
        ) {
            return null
        }
        val adapter =
            (getSystemService(BLUETOOTH_SERVICE) as? BluetoothManager)?.adapter
        return adapter?.isEnabled
    }

    internal fun wifiEnabled(): Boolean? {
        val wifi = applicationContext.getSystemService(WifiManager::class.java) ?: return null
        @Suppress("DEPRECATION")
        return wifi.isWifiEnabled
    }

    internal fun openBatterySettings() {
        val candidates = BatteryOptimizationOemHelper.intentsForCurrentDevice(this)
        for (intent in candidates) {
            try {
                startActivity(intent)
                return
            } catch (_: ActivityNotFoundException) {
                // Try the next OEM entry.
            } catch (_: SecurityException) {
                // OEM page protected; fall through.
            }
        }
        openAppDetailsSettings()
    }

    internal fun openAppDetailsSettings() {
        val intent =
            Intent(
                Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                Uri.fromParts("package", packageName, null),
            ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        runCatching { startActivity(intent) }
    }

    @Deprecated("Deprecated in Activity, still required for classic startActivityForResult flow")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        when (requestCode) {
            REQ_PICK_FILES -> {
                if (resultCode != Activity.RESULT_OK || data == null) return
                launchSendForPickedFiles(data)
            }
            REQ_ENABLE_BLUETOOTH -> {
                channel?.invokeMethod("stateChanged", null)
            }
            REQ_PICK_FOLDER -> {
                if (resultCode != Activity.RESULT_OK) return
                val treeUri = data?.data ?: return
                val intent =
                    Intent(this, SendActivityInApp::class.java).apply {
                        action = SendActivityInApp.ACTION_SEND_FOLDER
                        this.data = treeUri
                        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    }
                startActivity(intent)
            }
        }
    }

    private fun launchSendForPickedFiles(data: Intent) {
        val uris = mutableListOf<Uri>()
        val clip = data.clipData
        if (clip != null) {
            for (i in 0 until clip.itemCount) {
                clip.getItemAt(i)?.uri?.let(uris::add)
            }
        }
        data.data?.let { if (uris.isEmpty()) uris.add(it) }
        if (uris.isEmpty()) return
        val intent =
            Intent(this, SendActivityInApp::class.java).apply {
                if (uris.size == 1) {
                    action = Intent.ACTION_SEND
                    putExtra(Intent.EXTRA_STREAM, uris.first())
                } else {
                    action = Intent.ACTION_SEND_MULTIPLE
                    putParcelableArrayListExtra(Intent.EXTRA_STREAM, ArrayList(uris))
                }
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
        startActivity(intent)
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray,
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == REQ_PERMISSIONS) {
            val pending = pendingPermissionsResult
            pendingPermissionsResult = null
            pending?.success(true)
            channel?.invokeMethod("stateChanged", null)
        }
    }

    companion object {
        private const val CHANNEL_NAME = "dev.bluehouse.huchuan/native"
        private const val REQ_PICK_FILES = 4102
        private const val REQ_PICK_FOLDER = 4103
        private const val REQ_PERMISSIONS = 4104
        private const val REQ_ENABLE_BLUETOOTH = 4105
    }
}
