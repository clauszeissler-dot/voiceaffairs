package de.kiaffairs.voiceaffairs

import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.URI
import kotlin.math.sqrt

/** Reine Logik ohne Android-Abhängigkeiten (JVM-getestet). */

enum class Mode { DIKTAT, MEETING }

data class Segment(val start: Double, val end: Double, val text: String)
data class Result(val text: String, val segments: List<Segment>)
data class Window(val range: IntRange, val offsetSeconds: Double)

/** Nur HTTPS, ohne Zugangsdaten in der Adresse. Eingabe z. B. `https://host:8445/v1`. */
data class Endpoint(val transcriptions: String, val health: String) {
    companion object {
        fun parse(url: String): Endpoint? {
            val uri = try { URI(url.trim()) } catch (e: Exception) { return null }
            if (uri.scheme != "https" || uri.host.isNullOrEmpty() || uri.userInfo != null) return null
            val port = if (uri.port > 0) ":${uri.port}" else ""
            val root = "https://${uri.host}$port"
            val path = (uri.path ?: "").trimEnd('/')
            return Endpoint("$root$path/audio/transcriptions", "$root/")
        }
    }
}

object Wav {
    fun encode(samples: ShortArray, rate: Int): ByteArray {
        val data = samples.size * 2
        val out = ByteArrayOutputStream(44 + data)
        fun i32(v: Int) { out.write(v and 0xff); out.write(v shr 8 and 0xff); out.write(v shr 16 and 0xff); out.write(v shr 24 and 0xff) }
        fun i16(v: Int) { out.write(v and 0xff); out.write(v shr 8 and 0xff) }
        out.write("RIFF".toByteArray()); i32(36 + data); out.write("WAVE".toByteArray())
        out.write("fmt ".toByteArray()); i32(16); i16(1); i16(1); i32(rate); i32(rate * 2); i16(2); i16(16)
        out.write("data".toByteArray()); i32(data)
        val buf = ByteArray(data)
        for (i in samples.indices) {
            val s = samples[i].toInt()
            buf[2 * i] = (s and 0xff).toByte()
            buf[2 * i + 1] = (s shr 8 and 0xff).toByte()
        }
        out.write(buf)
        return out.toByteArray()
    }
}

object Windows {
    fun split(total: Int, rate: Int, maxSeconds: Double): List<Window> {
        val step = (rate * maxSeconds).toInt()
        return (0 until total step step).map { start ->
            Window(start until minOf(total, start + step), start.toDouble() / rate)
        }
    }
}

object Request {
    /**
     * Bewusst ohne `language`: Mit fester Sprache reicht der Mini-PC lange Fenster unverändert durch und
     * verliert die Spracherkennung je Abschnitt (Befund 25,9 % statt 11,3 %, E-034).
     */
    fun fields(mode: Mode): List<Pair<String, String>> = listOf(
        "model" to "whisper-large-v3-turbo",
        "response_format" to "verbose_json",
    )
}

object Multipart {
    fun body(boundary: String, fields: List<Pair<String, String>>, wav: ByteArray): ByteArray {
        val out = ByteArrayOutputStream(wav.size + 512)
        fun w(s: String) = out.write(s.toByteArray(Charsets.UTF_8))
        for ((k, v) in fields) w("--$boundary\r\nContent-Disposition: form-data; name=\"$k\"\r\n\r\n$v\r\n")
        w("--$boundary\r\nContent-Disposition: form-data; name=\"file\"; filename=\"audio.wav\"\r\nContent-Type: audio/wav\r\n\r\n")
        out.write(wav)
        w("\r\n--$boundary--\r\n")
        return out.toByteArray()
    }
}

object Transcript {
    fun parse(json: String, offset: Double): Result {
        val o = JSONObject(json)
        val segs = mutableListOf<Segment>()
        val arr = o.optJSONArray("segments")
        if (arr != null) for (i in 0 until arr.length()) {
            val s = arr.getJSONObject(i)
            val t = s.optString("text").trim()
            if (t.isEmpty()) continue
            segs += Segment(offset + s.optDouble("start", 0.0), offset + s.optDouble("end", 0.0), t)
        }
        return Result(o.optString("text").trim(), segs)
    }

    fun toText(segments: List<Segment>): String = buildString {
        for (s in segments) {
            val t = s.start.toLong()
            append(String.format(java.util.Locale.ROOT, "[%02d:%02d:%02d] %s\n", t / 3600, t % 3600 / 60, t % 60, s.text))
        }
    }
}

object TextMerge {
    /** Fügt [dictated] an der Auswahl ein. Gibt neuen Text und Cursorposition zurück. */
    fun insert(current: String?, hint: Boolean, selStart: Int, selEnd: Int, dictated: String): Pair<String, Int> {
        val base = if (hint || current == null) "" else current
        var a = if (selStart in 0..base.length) selStart else base.length
        var b = if (selEnd in 0..base.length) selEnd else a
        if (a > b) { val t = a; a = b; b = t }
        val before = base.substring(0, a)
        val after = base.substring(b)
        val lead = if (before.isNotEmpty() && !before.last().isWhitespace()) " " else ""
        val trail = if (after.isNotEmpty() && !after.first().isWhitespace()) " " else ""
        val piece = lead + dictated.trim() + trail
        return before + piece + after to (before.length + lead.length + dictated.trim().length)
    }
}

object Level {
    /** Hintergrund-Apps bekommen vom System nur Nullen statt eines Fehlers – das erkennen wir hier. */
    fun isSilent(samples: ShortArray): Boolean {
        if (samples.isEmpty()) return true
        var sum = 0.0
        for (s in samples) sum += s.toDouble() * s
        return sqrt(sum / samples.size) < 8.0
    }
}
