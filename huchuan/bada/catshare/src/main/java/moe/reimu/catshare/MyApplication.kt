package moe.reimu.catshare

import android.content.Context
import android.util.Log
import moe.reimu.catshare.utils.NotificationUtils
import moe.reimu.catshare.utils.TAG
import java.util.concurrent.atomic.AtomicBoolean

/**
 * Process-local busy flag shared by the CatShare protocol services.
 *
 * The CatShare protocol now lives inside the Bada host APK, so this is no
 * longer an [android.app.Application] subclass. [org.lineageos.huchuan.BadaApplication]
 * calls [init] once during process startup to create the notification channels.
 */
class MyApplication private constructor() {
    private val isBusy = AtomicBoolean()

    fun setBusy() = if (isBusy.compareAndSet(false, true)) {
        Log.i(TAG, "Setting busy flag")
        true
    } else {
        false
    }

    fun clearBusy() {
        Log.i(TAG, "Clearing busy flag")
        isBusy.set(false)
    }

    fun getBusy() = isBusy.get()

    companion object {
        @Volatile
        private var instance: MyApplication? = null

        fun init(context: Context) {
            getInstance()
            NotificationUtils.createChannels(context.applicationContext)
        }

        fun getInstance(): MyApplication =
            instance ?: synchronized(this) {
                instance ?: MyApplication().also { instance = it }
            }
    }
}
