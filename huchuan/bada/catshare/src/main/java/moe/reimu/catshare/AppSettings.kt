package moe.reimu.catshare

import android.bluetooth.BluetoothManager
import android.content.Context
import android.content.SharedPreferences
import android.os.Build
import android.provider.Settings
import androidx.core.content.edit

class AppSettings(private val context: Context) {
    private val prefs: SharedPreferences = context.getSharedPreferences("app", Context.MODE_PRIVATE)

    val deviceName: String
        get() = getSystemDeviceName(context)

    var manualMacAddress: String
        get() = prefs.getString("manualMacAddress", "")?.takeIf { it.isNotBlank() } ?: ""
        set(value) {
            val normalized = normalizeMacAddress(value)
            prefs.edit { putString("manualMacAddress", normalized ?: "") }
        }

    var verbose: Boolean
        get() = prefs.getBoolean("verbose", false)
        set(value) {
            prefs.edit { putBoolean("verbose", value) }
        }

    var autoAccept: Boolean
        get() = prefs.getBoolean("autoAccept", false)
        set(value) {
            prefs.edit { putBoolean("autoAccept", value) }
        }

    companion object {
        fun getSystemDeviceName(context: Context): String {
            val resolver = context.contentResolver
            val candidates = sequenceOf(
                runCatching { Settings.Global.getString(resolver, "device_name") }.getOrNull(),
                runCatching { Settings.Secure.getString(resolver, "bluetooth_name") }.getOrNull(),
                runCatching {
                    context.getSystemService(BluetoothManager::class.java)?.adapter?.name
                }.getOrNull(),
                Build.MODEL,
            )
            return candidates.firstOrNull { !it.isNullOrBlank() } ?: "Android"
        }

        fun normalizeMacAddress(value: String?): String? {
            if (value == null) {
                return null
            }

            val cleaned = value.trim().replace(Regex("[\\s:.-]"), "")
            if (cleaned.length != 12) {
                return null
            }

            if (!cleaned.all { it in '0'..'9' || it.lowercaseChar() in 'a'..'f' }) {
                return null
            }

            return cleaned.chunked(2).joinToString(":") { it.lowercase() }
        }
    }
}