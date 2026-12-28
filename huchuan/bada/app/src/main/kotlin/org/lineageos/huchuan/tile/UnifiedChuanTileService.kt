/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.tile

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService
import android.util.Log
import androidx.core.content.ContextCompat
import org.lineageos.huchuan.receiver.ReceiverVisibilityController
import moe.reimu.catshare.utils.ServiceState

/**
 * The single 互传 Quick Settings tile. Toggling it starts/stops BOTH the
 * Quick Share receiver and the 互传联盟 (CatShare) GATT advertiser in one
 * action, so the user sees one receive switch regardless of protocol.
 */
class UnifiedChuanTileService : TileService() {
    private var stateReceiver: BroadcastReceiver? = null

    private val updateReceiver =
        object : BroadcastReceiver() {
            override fun onReceive(context: Context, intent: Intent) {
                if (intent.action == ServiceState.ACTION_UPDATE_RECEIVER_STATE) {
                    setTileState(intent.getBooleanExtra("isRunning", false))
                }
            }
        }

    override fun onClick() {
        val enable = qsTile?.state != Tile.STATE_ACTIVE
        setTileState(enable)
        UnifiedReceiverController.setEnabled(this, enable)
    }

    override fun onStartListening() {
        super.onStartListening()
        setTileState(ReceiverVisibilityController.isEffectivelyVisible(this))
        if (stateReceiver == null) {
            val receiver = updateReceiver
            ContextCompat.registerReceiver(
                this,
                receiver,
                IntentFilter(ServiceState.ACTION_UPDATE_RECEIVER_STATE),
                ContextCompat.RECEIVER_NOT_EXPORTED,
            )
            stateReceiver = receiver
            sendBroadcast(ServiceState.getQueryIntent())
        }
    }

    override fun onStopListening() {
        super.onStopListening()
        stateReceiver?.let { runCatching { unregisterReceiver(it) } }
        stateReceiver = null
    }

    private fun setTileState(enabled: Boolean) {
        val tile = qsTile ?: return
        tile.state = if (enabled) Tile.STATE_ACTIVE else Tile.STATE_INACTIVE
        tile.updateTile()
    }
}

/** Starts or stops the unified 互传 receive stack (互传联盟 + 谷歌互传). */
internal object UnifiedReceiverController {
    fun setEnabled(context: Context, enable: Boolean) {
        ReceiverVisibilityController.setEnabled(context, enable)
    }
}
