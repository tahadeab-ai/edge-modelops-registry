package com.tahadeab.modelops

import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import org.json.JSONObject

data class OtaArtifact(
    val filename: String,
    val role: String,
    val downloadUrl: String,
    val sizeBytes: Long,
    val sha256: String,
)

object OtaModelFetcher {
    private const val BASE_FEED_URL =
        "https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds"

    fun fetchAppFeed(appSlug: String): JSONObject {
        val conn = URL("$BASE_FEED_URL/$appSlug.json").openConnection() as HttpURLConnection
        conn.requestMethod = "GET"
        conn.connectTimeout = 15_000
        conn.readTimeout = 15_000
        return conn.inputStream.bufferedReader().use { JSONObject(it.readText()) }
    }

    fun verifySha256(file: File, expectedSha256: String): Boolean {
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().use { input ->
            val buffer = ByteArray(8192)
            var read = input.read(buffer)
            while (read != -1) {
                digest.update(buffer, 0, read)
                read = input.read(buffer)
            }
        }
        val actual = digest.digest().joinToString("") { "%02x".format(it) }
        return actual.equals(expectedSha256, ignoreCase = true)
    }
}
