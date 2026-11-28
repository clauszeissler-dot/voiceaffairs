package de.kiaffairs.voiceaffairs

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.os.IBinder
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Vordergrunddienst mit Typ „Mikrofon“: Ohne ihn liefert Android Hintergrund-Apps nur Stille.
 * Nimmt auf, schickt den Ton nach dem Stopp an den Mini-PC und gibt das Ergebnis weiter:
 * Diktat → Bubble fügt ein; Meeting → Transkript als Datei in der App.
 */
class RecordService : Service() {

    companion object {
        private const val START = "start"
        private const val STOP = "stop"
        private const val RETRY = "retry"
        private const val CHANNEL = "aufnahme"
        private const val ID = 1
        @Volatile var running: Mode? = null; private set

        fun start(c: Context, mode: Mode) =
            c.startForegroundService(Intent(c, RecordService::class.java).setAction(START).putExtra("mode", mode.name))
        fun stop(c: Context) = c.startService(Intent(c, RecordService::class.java).setAction(STOP))
        fun retry(c: Context, pcm: File) =
            c.startForegroundService(Intent(c, RecordService::class.java).setAction(RETRY).putExtra("file", pcm.name))

        fun meetingsDir(c: Context) = File(c.filesDir, "meetings").apply { mkdirs() }
        fun pendingDir(c: Context) = File(c.filesDir, "offen").apply { mkdirs() }
    }

    private var recorder: Recorder? = null
    private var file: File? = null
    private var mode = Mode.DIKTAT

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            START -> begin(Mode.valueOf(intent.getStringExtra("mode") ?: "DIKTAT"))
            STOP -> finish()
            RETRY -> {
                foreground("Meeting wird erneut gesendet")
                val f = File(pendingDir(this), intent.getStringExtra("file") ?: "")
                if (f.isFile && f.parentFile == pendingDir(this)) process(f, Mode.MEETING, f.nameWithoutExtension) else stopSelf()
            }
            else -> stopSelf()
        }
        return START_NOT_STICKY
    }

    private fun begin(m: Mode) {
        if (recorder != null) return
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            Bus.message("Mikrofon nicht erlaubt – VoiceAffAIrs öffnen und erlauben")
            stopSelf(); return
        }
        mode = m
        foreground(if (m == Mode.MEETING) "Meeting läuft" else "Diktat läuft")
        val f = File(if (m == Mode.MEETING) pendingDir(this) else cacheDir,
            (if (m == Mode.MEETING) stamp() else "diktat") + ".pcm")
        try {
            recorder = Recorder(f).also { it.start() }
            file = f; running = m
            Bus.set(Bus.State.RECORDING)
        } catch (e: Exception) {
            f.delete(); Bus.message("Mikrofon nicht verfügbar"); Bus.set(Bus.State.IDLE); stopSelf()
        }
    }

    private fun finish() {
        val r = recorder ?: run { stopSelf(); return }
        r.stop(); recorder = null; running = null
        val f = file!!
        process(f, mode, f.nameWithoutExtension)
    }

    private fun process(pcm: File, m: Mode, name: String) {
        Bus.set(Bus.State.WORKING)
        if (m == Mode.MEETING) foreground("Meeting wird am Mini-PC erkannt")
        Thread {
            try {
                val endpoint = Endpoint.parse(Settings.endpoint(this)) ?: throw IllegalStateException("Adresse ungültig")
                val total = Pcm.count(pcm)
                val windows = Windows.split(total, RATE, 600.0)
                val probe = Pcm.samples(pcm, 0, minOf(total, RATE * 30))
                if (windows.isEmpty() || Level.isSilent(probe)) throw SilenceException()
                val segs = mutableListOf<Segment>(); val texts = mutableListOf<String>()
                for (w in windows) {
                    val s = Pcm.samples(pcm, w.range.first, w.range.last - w.range.first + 1)
                    val r = Transcript.parse(Client.transcribe(endpoint, Wav.encode(s, RATE), m), w.offsetSeconds)
                    if (r.text.isNotEmpty()) texts += r.text
                    segs += r.segments
                }
                if (m == Mode.DIKTAT) {
                    pcm.delete()
                    val t = texts.joinToString(" ").trim()
                    if (t.isEmpty()) Bus.message("Nichts erkannt") else Bus.dictated(t)
                } else {
                    File(meetingsDir(this), "$name.txt").writeText(
                        if (segs.isNotEmpty()) Transcript.toText(segs) else texts.joinToString("\n"))
                    pcm.delete()
                    notifyDone("Meeting-Transkript fertig", "In VoiceAffAIrs öffnen")
                }
            } catch (e: SilenceException) {
                pcm.delete()
                Bus.message("Kein Ton aufgenommen – Mikrofon blockiert?")
            } catch (e: Exception) {
                if (m == Mode.DIKTAT) { pcm.delete(); Bus.message("Mini-PC nicht erreichbar – Tailscale an?") }
                else notifyDone("Meeting nicht übertragen", "Aufnahme bleibt gespeichert – in der App erneut senden")
            } finally {
                Bus.set(Bus.State.IDLE)
                stopForeground(STOP_FOREGROUND_REMOVE); stopSelf()
            }
        }.start()
    }

    private class SilenceException : Exception()

    private fun stamp() = SimpleDateFormat("yyyy-MM-dd_HH-mm", Locale.GERMANY).format(Date())

    private fun channel(): NotificationManager {
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(NotificationChannel(CHANNEL, "Aufnahme", NotificationManager.IMPORTANCE_LOW))
        return nm
    }

    private fun foreground(text: String) {
        channel()
        val stop = PendingIntent.getService(this, 0, Intent(this, RecordService::class.java).setAction(STOP),
            PendingIntent.FLAG_IMMUTABLE)
        val n = Notification.Builder(this, CHANNEL).setSmallIcon(R.drawable.ic_mic).setContentTitle("VoiceAffAIrs")
            .setContentText(text).setOngoing(true)
            .addAction(Notification.Action.Builder(null, "Stopp", stop).build()).build()
        startForeground(ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
    }

    private fun notifyDone(title: String, text: String) {
        val open = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        channel().notify(2, Notification.Builder(this, CHANNEL).setSmallIcon(R.drawable.ic_users).setContentTitle(title)
            .setContentText(text).setContentIntent(open).setAutoCancel(true).build())
    }
}
