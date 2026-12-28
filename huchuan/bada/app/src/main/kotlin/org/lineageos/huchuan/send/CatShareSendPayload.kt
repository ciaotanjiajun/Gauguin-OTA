/*
 * Copyright 2026 Bada contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.lineageos.huchuan.send

import android.content.ContentResolver
import android.content.Intent
import android.net.Uri
import android.provider.MediaStore
import moe.reimu.catshare.models.FileInfo

/**
 * Rebuilds the share intent's payload in the shape the embedded CatShare
 * transceiver expects, without asking the user to choose a protocol.
 */
internal fun buildCatShareFileInfos(
    intent: Intent,
    contentResolver: ContentResolver,
): List<FileInfo> {
    return try {
        when (intent.action) {
            Intent.ACTION_SEND -> {
                @Suppress("DEPRECATION")
                val uri = intent.getParcelableExtra<Uri>(Intent.EXTRA_STREAM)
                if (uri != null) {
                    listOfNotNull(extractCatShareFileInfo(uri, contentResolver))
                } else {
                    val text =
                        intent.getStringExtra(Intent.EXTRA_TEXT)
                            ?: intent.getCharSequenceExtra(Intent.EXTRA_TEXT)?.toString()
                    if (text.isNullOrEmpty()) {
                        emptyList()
                    } else {
                        listOf(FileInfo(Uri.EMPTY, "", "", 0, text))
                    }
                }
            }

            Intent.ACTION_SEND_MULTIPLE -> {
                @Suppress("DEPRECATION")
                val uris = intent.getParcelableArrayListExtra<Uri>(Intent.EXTRA_STREAM)
                val resolved =
                    uris ?: run {
                        val clip = intent.clipData ?: return emptyList()
                        (0 until clip.itemCount).mapNotNull { clip.getItemAt(it).uri }
                    }
                resolved.mapNotNull { extractCatShareFileInfo(it, contentResolver) }
            }

            else -> emptyList()
        }
    } catch (_: Throwable) {
        emptyList()
    }
}

private fun extractCatShareFileInfo(
    uri: Uri,
    contentResolver: ContentResolver,
): FileInfo? {
    val projection =
        arrayOf(
            MediaStore.MediaColumns.DISPLAY_NAME,
            MediaStore.MediaColumns.MIME_TYPE,
            MediaStore.MediaColumns.SIZE,
        )
    val queried =
        runCatching {
            contentResolver.query(uri, projection, null, null)?.use { cursor ->
                if (!cursor.moveToFirst()) return@use null
                val mimeIndex = cursor.getColumnIndex(MediaStore.MediaColumns.MIME_TYPE)
                val name =
                    cursor.getString(cursor.getColumnIndexOrThrow(MediaStore.MediaColumns.DISPLAY_NAME))
                        ?: uri.lastPathSegment
                        ?: "file"
                val size =
                    if (cursor.getColumnIndex(MediaStore.MediaColumns.SIZE) >= 0) {
                        cursor.getLong(cursor.getColumnIndexOrThrow(MediaStore.MediaColumns.SIZE))
                    } else {
                        0L
                    }
                FileInfo(
                    uri = uri,
                    name = name,
                    mimeType =
                        if (mimeIndex >= 0) {
                            cursor.getString(mimeIndex) ?: "application/octet-stream"
                        } else {
                            contentResolver.getType(uri) ?: "application/octet-stream"
                        },
                    size = size,
                    textContent = null,
                )
            }
        }.getOrNull()
    if (queried != null) return queried
    return FileInfo(
        uri = uri,
        name = uri.lastPathSegment ?: "file",
        mimeType = contentResolver.getType(uri) ?: "application/octet-stream",
        size = 0L,
        textContent = null,
    )
}
