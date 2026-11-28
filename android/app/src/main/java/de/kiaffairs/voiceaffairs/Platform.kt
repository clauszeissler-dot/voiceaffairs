package de.kiaffairs.voiceaffairs

import android.annotation.SuppressLint
import android.content.Context
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Handler
import android.os.Looper
import java.io.BufferedOutputStream
import java.io.File
import java.io.FileOutputStream
import java.io.RandomAccessFile
import java.net.HttpURLConnection
import java.net.URL
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.UUID

const val RATE = 16000
const val DEFAULT_ENDPOINT = "https://desktop-l99h3an.tail74f2e6.ts.net:8445/v1"

object Settings {
    private fun p(c: Context) = c.getSharedPreferences("va", Context.MODE_PRIVATE)
    fun endpoint(c: Context): String = p(c).getString("endpoint", DEFAULT_ENDPOINT) ?: DEFAULT_ENDPOINT
    fun setEndpoint(c: Context, v: String) = p(c).edit().putString("endpoint", v).apply()
    fun mode(c: Context): Mode = runCatching { Mode.valueOf(p(c).getString("mode", "DIKTAT")!!) }.getOrDefault(Mode.DIKTAT)
    fun setMode(c: Context, m: Mode) = p(c).edit().putString("mode", m.name).apply()
}

/** Zustand, den Bubble, Dienst und Einrichtungsseite teilen (ein Prozess). Rückrufe laufen im Hauptthread. */
object Bus {
    enum class State { IDLE, RECORDING, WORKING }
    var state = State.IDLE; private set
    var onState: ((State) -> Unit)? = null
    var onDictated: ((String) -> Unit)? = null
    var onMessage: ((String) -> Unit)? = null
    private val main = Handler(Looper.getMainLooper())
    fun set(s: State) = main.post { state = s; onState?.invoke(s) }
    fun dictated(t: String) = main.post { onDictated?.invoke(t) }
    fun message(t: String) = main.post { onMessage?.invoke(t) }
}

/** Nimmt 16 kHz Mono PCM16 in eine Datei auf (auch stundenlang, ohne Arbeitsspeicher zu füllen). */
class Recorder(private val file: File) {
    @Volatile private var running = false
    private var thread: Thread? = null

    @SuppressLint("MissingPermission") // Erlaubnis prüft der Aufrufer (RecordService)
    fun start() {
        val min = AudioRecord.getMinBufferSize(RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
        val rec = AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, RATE, AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT, maxOf(min, RATE))
        if (rec.state != AudioRecord.STATE_INITIALIZED) { rec.release(); throw IllegalStateException("Mikrofon nicht verfügbar") }
        running = true
        rec.startRecording()
        thread = Thread {
            val buf = ByteArray(RATE / 5)
            BufferedOutputStream(FileOutputStream(file)).use { out ->
                while (running) {
                    val n = rec.read(buf, 0, buf.size)
                    if (n > 0) out.write(buf, 0, n)
                }
            }
            rec.stop(); rec.release()
        }.also { it.start() }
    }

    fun stop() { running = false; thread?.join(3000) }
}

object Pcm {
    fun samples(file: File, from: Int, count: Int): ShortArray {
        RandomAccessFile(file, "r").use { f ->
            val bytes = ByteArray(count * 2)
            f.seek(from * 2L); f.readFully(bytes)
            val out = ShortArray(count)
            ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer().get(out)
            return out
        }
    }
    fun count(file: File): Int = (file.length() / 2).toInt()
}

object Client {
    /** Schickt ein Fenster an den Mini-PC. Wirft bei Netz- oder HTTP-Fehler. */
    fun transcribe(endpoint: Endpoint, wav: ByteArray, mode: Mode): String {
        val boundary = "va-" + UUID.randomUUID()
        val body = Multipart.body(boundary, Request.fields(mode), wav)
        val c = URL(endpoint.transcriptions).openConnection() as HttpURLConnection
        try {
            c.requestMethod = "POST"; c.doOutput = true; c.connectTimeout = 15000; c.readTimeout = 180000
            c.instanceFollowRedirects = false
            c.setRequestProperty("Content-Type", "multipart/form-data; boundary=$boundary")
            c.setFixedLengthStreamingMode(body.size)
            c.outputStream.use { it.write(body) }
            if (c.responseCode != 200) throw IllegalStateException("Mini-PC antwortet ${c.responseCode}")
            return c.inputStream.use { it.readBytes().toString(Charsets.UTF_8) }
        } finally { c.disconnect() }
    }

    fun reachable(endpoint: Endpoint): Boolean = runCatching {
        val c = URL(endpoint.health).openConnection() as HttpURLConnection
        c.connectTimeout = 5000; c.readTimeout = 5000; c.instanceFollowRedirects = false
        try { c.responseCode == 200 } finally { c.disconnect() }
    }.getOrDefault(false)
}
