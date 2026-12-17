package com.tahadeab.modelops

import java.io.File
import java.io.IOException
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

data class OtaModel(
    val id: String,
    val name: String,
    val version: String,
    val family: String,
    val format: String,
    val hfRepo: String,
    val hfRevision: String,
    val quant: String,
    val minRamMb: Int,
    val contextLength: Int?,
    val promptTemplate: String?,
    val license: String,
    val status: String,
    val artifacts: List<OtaArtifact>,
)

object OtaModelFetcher {
    private const val BASE_FEED_URL =
        "https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds"

    fun fetchAppFeed(appSlug: String): List<OtaModel> {
        val conn = URL("$BASE_FEED_URL/$appSlug.json").openConnection() as HttpURLConnection
        try {
            conn.requestMethod = "GET"
            conn.connectTimeout = 15_000
            conn.readTimeout = 15_000

            val code = conn.responseCode
            if (code !in 200..299) {
                throw IOException("Failed to fetch OTA feed for '$appSlug': HTTP $code")
            }

            val body = conn.inputStream.bufferedReader().use { it.readText() }
            val root = JSONObject(body)
            val modelsJson = root.getJSONArray("models")
            val models = ArrayList<OtaModel>(modelsJson.length())

            for (i in 0 until modelsJson.length()) {
                val m = modelsJson.getJSONObject(i)
                val artifactsJson = m.getJSONArray("artifacts")
                val artifacts = ArrayList<OtaArtifact>(artifactsJson.length())

                for (j in 0 until artifactsJson.length()) {
                    val a = artifactsJson.getJSONObject(j)
                    artifacts.add(
                        OtaArtifact(
                            filename = a.getString("filename"),
                            role = a.getString("role"),
                            downloadUrl = a.getString("download_url"),
                            sizeBytes = a.getLong("size_bytes"),
                            sha256 = a.getString("sha256"),
                        ),
                    )
                }

                models.add(
                    OtaModel(
                        id = m.getString("id"),
                        name = m.getString("name"),
                        version = m.getString("version"),
                        family = m.getString("family"),
                        format = m.getString("format"),
                        hfRepo = m.getString("hf_repo"),
                        hfRevision = m.getString("hf_revision"),
                        quant = m.getString("quant"),
                        minRamMb = m.getInt("min_ram_mb"),
                        contextLength = if (m.isNull("context_length")) null else m.getInt("context_length"),
                        promptTemplate = if (m.isNull("prompt_template")) null else m.getString("prompt_template"),
                        license = m.getString("license"),
                        status = m.getString("status"),
                        artifacts = artifacts,
                    ),
                )
            }
            return models
        } finally {
            conn.disconnect()
        }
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
