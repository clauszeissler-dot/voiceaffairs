package de.kiaffairs.voiceaffairs

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.provider.Settings as SysSettings
import android.text.InputType
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.ScrollView
import android.widget.TextView
import java.io.File

/** Einrichtung (Mikrofon, Bedienungshilfe, Adresse) und Liste der Meeting-Transkripte. */
class MainActivity : Activity() {

    private lateinit var root: LinearLayout
    private val pad get() = (resources.displayMetrics.density * 16).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(pad, pad, pad, pad) }
        setContentView(ScrollView(this).apply { addView(root) })
    }

    override fun onResume() { super.onResume(); build() }

    private fun build() {
        root.removeAllViews()
        heading("VoiceAffAIrs")

        val mic = checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        line(if (mic) "Erledigt: Mikrofon erlaubt" else "1. Mikrofon erlauben")
        if (!mic) button("Mikrofon erlauben") {
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO, Manifest.permission.POST_NOTIFICATIONS), 1)
        }

        val a11y = (SysSettings.Secure.getString(contentResolver, SysSettings.Secure.ENABLED_ACCESSIBILITY_SERVICES) ?: "")
            .contains("$packageName/")
        line(if (a11y) "Erledigt: Bubble-Dienst an" else "2. Bubble-Dienst einschalten: Installierte Apps → VoiceAffAIrs → An")
        if (!a11y) {
            button("Bedienungshilfen öffnen") { startActivity(Intent(SysSettings.ACTION_ACCESSIBILITY_SETTINGS)) }
            line("Ausgegraut? App-Info → Menü (drei Punkte) → „Eingeschränkte Einstellungen zulassen“.")
            button("App-Info öffnen") {
                startActivity(Intent(SysSettings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:$packageName")))
            }
        }
        line("Für lange Meetings: App-Info → Akku → „Nicht eingeschränkt“. Tailscale muss verbunden sein.")

        heading("Mini-PC")
        val url = EditText(this).apply {
            setText(Settings.endpoint(this@MainActivity)); inputType = InputType.TYPE_TEXT_VARIATION_URI; setSingleLine()
        }
        root.addView(url)
        val status = line("")
        button("Speichern und prüfen") {
            val e = Endpoint.parse(url.text.toString())
            if (e == null) { status.text = "Nur https-Adressen, z. B. $DEFAULT_ENDPOINT"; return@button }
            Settings.setEndpoint(this, url.text.toString().trim())
            status.text = "prüfe …"
            Thread { val ok = Client.reachable(e); runOnUiThread { status.text = if (ok) "Mini-PC erreichbar" else "Nicht erreichbar – Tailscale an?" } }.start()
        }

        heading("Modus der Bubble")
        val group = RadioGroup(this)
        val d = RadioButton(this).apply { text = "Diktat – Text ins Feld"; id = View.generateViewId() }
        val m = RadioButton(this).apply { text = "Meeting – lange Aufnahme, Transkript hier"; id = View.generateViewId() }
        group.addView(d); group.addView(m)
        group.check(if (Settings.mode(this) == Mode.MEETING) m.id else d.id)
        group.setOnCheckedChangeListener { _, id -> Settings.setMode(this, if (id == m.id) Mode.MEETING else Mode.DIKTAT) }
        root.addView(group)
        line("An der Bubble: antippen = starten/stoppen, gedrückt halten = Modus wechseln.")
        if (RecordService.running == Mode.MEETING) button("Meeting stoppen") { RecordService.stop(this) }

        val pending = RecordService.pendingDir(this).listFiles { f -> f.extension == "pcm" }?.sortedDescending().orEmpty()
            .filter { RecordService.running == null }
        if (pending.isNotEmpty()) {
            heading("Nicht übertragen")
            for (f in pending) button("${f.nameWithoutExtension} erneut senden") { RecordService.retry(this, f); build() }
        }

        heading("Meetings")
        val files = RecordService.meetingsDir(this).listFiles { f -> f.extension == "txt" }?.sortedDescending().orEmpty()
        if (files.isEmpty()) line("Noch keine Transkripte.")
        for (f in files) button(f.nameWithoutExtension.replace('_', ' ')) { open(f) }
    }

    private fun open(f: File) {
        val text = f.readText()
        AlertDialog.Builder(this).setTitle(f.nameWithoutExtension).setMessage(text)
            .setPositiveButton("Teilen") { _, _ ->
                startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text), null))
            }
            .setNeutralButton("Löschen") { _, _ -> f.delete(); build() }
            .setNegativeButton("Schließen", null).show()
    }

    private fun heading(t: String) = TextView(this).apply {
        text = t; textSize = 20f; setPadding(0, pad, 0, pad / 2)
    }.also { root.addView(it) }

    private fun line(t: String) = TextView(this).apply { text = t; textSize = 15f; setPadding(0, 4, 0, 4) }.also { root.addView(it) }

    private fun button(t: String, action: () -> Unit) = Button(this).apply { text = t; setOnClickListener { action() } }
        .also { root.addView(it) }
}
