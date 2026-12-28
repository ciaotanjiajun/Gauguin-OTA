/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.send

import android.annotation.SuppressLint
import android.bluetooth.BluetoothManager
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanFilter
import android.bluetooth.le.ScanResult
import android.bluetooth.le.ScanSettings
import android.content.Context
import android.os.Handler
import android.os.Looper
import android.os.ParcelUuid
import android.util.Log
import moe.reimu.catshare.models.DiscoveredDevice
import moe.reimu.catshare.utils.BleUtils
import moe.reimu.catshare.utils.DeviceUtils
import moe.reimu.catshare.utils.checkBluetoothPermissions
import java.nio.ByteBuffer

/**
 * Scans for nearby devices advertising the 互传联盟 (CatShare) BLE service.
 *
 * Results are folded into the same picker as Quick Share peers so the user
 * sees one unified nearby-device list and never picks a transfer protocol.
 */
internal class CatSharePeerScanner(
    private val context: Context,
    private val onDevicesChanged: (List<DiscoveredDevice>) -> Unit,
) {
    private val mainHandler = Handler(Looper.getMainLooper())
    private val devices = LinkedHashMap<String, DiscoveredDevice>()
    private var scannerStarted = false

    private val callback =
        object : ScanCallback() {
            override fun onScanResult(
                callbackType: Int,
                result: ScanResult,
            ) {
                handleResult(result)
            }

            override fun onBatchScanResults(results: MutableList<ScanResult>) {
                results.forEach(::handleResult)
            }

            override fun onScanFailed(errorCode: Int) {
                Log.w(TAG, "CatShare BLE scan failed: $errorCode")
            }
        }

    @SuppressLint("MissingPermission")
    fun start() {
        if (scannerStarted) return
        if (!context.checkBluetoothPermissions()) return
        val manager = context.getSystemService(BluetoothManager::class.java) ?: return
        val adapter = manager.adapter ?: return
        if (!adapter.isEnabled) return
        val scanner = adapter.bluetoothLeScanner ?: return
        val filters =
            listOf(
                ScanFilter.Builder()
                    .setServiceUuid(ParcelUuid(BleUtils.ADV_SERVICE_UUID))
                    .build(),
            )
        val settings =
            ScanSettings.Builder()
                .setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY)
                .build()
        try {
            scanner.startScan(filters, settings, callback)
            scannerStarted = true
        } catch (e: SecurityException) {
            Log.e(TAG, "Failed to start CatShare BLE scan", e)
        }
    }

    @SuppressLint("MissingPermission")
    fun stop() {
        if (!scannerStarted) return
        scannerStarted = false
        try {
            context.getSystemService(BluetoothManager::class.java)?.adapter?.bluetoothLeScanner
                ?.stopScan(callback)
        } catch (e: Exception) {
            Log.e(TAG, "Failed to stop CatShare BLE scan", e)
        }
    }

    private fun handleResult(result: ScanResult) {
        val record = result.scanRecord ?: return
        var supports5Ghz = false
        var deviceName: String? = null
        var brandId: Byte? = null
        var senderId: String? = null

        for ((uuid, data) in record.serviceData.entries) {
            when (data.size) {
                6 -> {
                    val buf = ByteBuffer.allocate(16)
                    buf.putLong(uuid.uuid.mostSignificantBits)
                    buf.putLong(uuid.uuid.leastSignificantBits)
                    val arr = buf.array()
                    supports5Ghz = arr[2].toInt() == 1
                    brandId = arr[3]
                }

                27 -> {
                    val nameBuf = mutableListOf<Byte>()
                    for (i in 10..25) {
                        if (data[i].toInt() != 0) {
                            nameBuf.add(data[i])
                        } else {
                            break
                        }
                    }
                    val senderIdRaw = data[8].toInt().shl(8).or(data[9].toInt())
                    senderId = String.format("%04x", senderIdRaw)
                    var name = nameBuf.toByteArray().decodeToString()
                    if (name.isNotEmpty() && name.last() == '\t') {
                        name = name.removeSuffix("\t") + "..."
                    }
                    if (name.isNotEmpty()) {
                        deviceName = name
                    }
                }
            }
        }

        val name = deviceName ?: return
        val id = senderId ?: return
        val brand = brandId?.let { DeviceUtils.deviceNameById(it) }
        val newDevice =
            DiscoveredDevice(
                device = result.device,
                id = id,
                name = name,
                brand = brand,
                supports5Ghz = supports5Ghz,
            )
        synchronized(devices) { devices[id] = newDevice }
        publishSnapshot()
    }

    private fun publishSnapshot() {
        val snapshot = synchronized(devices) { devices.values.sortedBy { it.name.lowercase() } }
        mainHandler.post { onDevicesChanged(snapshot) }
    }

    private companion object {
        const val TAG = "BadaCatShareScan"
    }
}
