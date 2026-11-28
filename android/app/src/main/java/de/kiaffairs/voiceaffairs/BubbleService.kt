package de.kiaffairs.voiceaffairs

import android.accessibilityservice.AccessibilityService
import android.animation.ObjectAnimator
import android.animation.ValueAnimator
import android.content.ClipData
import android.content.ClipboardManager
import android.graphics.PixelFormat
import android.graphics.Rect
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.Toast

/**
 * Bedienungshilfe wie bei Wispr Flow: Wird ein Eingabefeld angetippt, erscheint daneben die Bubble.
 * Antippen = Aufnahme starten/stoppen, gedrückt halten = Diktat ⇄ Meeting.
 *
 * Sicherheitsgrenze (S1): reagiert nur auf Fokus/Antippen editierbarer Felder, nie auf Passwortfelder;
 * Feldinhalt wird nur zum Einfügen im Speicher gehalten, nie protokolliert oder gespeichert.
 */
class BubbleService : AccessibilityService() {

    private lateinit var wm: WindowManager
    private var bubble: FrameLayout? = null
    private var icon: ImageView? = null
    private var spin: ObjectAnimator? = null
    private var target: AccessibilityNodeInfo? = null
    private val size get() = (resources.displayMetrics.density * 48).toInt()

    override fun onServiceConnected() {
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        Bus.onState = { render() ; if (it == Bus.State.IDLE && target == null) hide() }
        Bus.onDictated = { insert(it) }
        Bus.onMessage = { Toast.makeText(this, it, Toast.LENGTH_SHORT).show() }
    }

    override fun onAccessibilityEvent(e: AccessibilityEvent) {
        if (e.packageName == packageName) return
        when (e.eventType) {
            AccessibilityEvent.TYPE_VIEW_FOCUSED, AccessibilityEvent.TYPE_VIEW_CLICKED -> {
                val n = e.source ?: return
                if (n.isEditable && !n.isPassword) { target = n; show(n) }
                else if (e.eventType == AccessibilityEvent.TYPE_VIEW_FOCUSED) leave()
            }
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED -> leave()
            else -> {}
        }
    }

    override fun onInterrupt() {}

    override fun onDestroy() {
        hide(); Bus.onState = null; Bus.onDictated = null; Bus.onMessage = null
        super.onDestroy()
    }

    /** Fokus woanders: Bubble weg, außer während einer Aufnahme (dann bleibt sie zum Stoppen). */
    private fun leave() {
        if (Bus.state != Bus.State.IDLE || RecordService.running == Mode.MEETING) return
        target = null; hide()
    }

    private fun show(n: AccessibilityNodeInfo) {
        val r = Rect(); n.getBoundsInScreen(r)
        val dm = resources.displayMetrics
        val gap = (dm.density * 6).toInt()
        val x = (r.right - size - gap).coerceIn(0, dm.widthPixels - size)
        val y = (if (r.height() < size * 3) r.centerY() - size / 2 else r.bottom - size - gap).coerceIn(0, dm.heightPixels - size)
        val lp = WindowManager.LayoutParams(size, size, WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT).apply { gravity = Gravity.TOP or Gravity.START; this.x = x; this.y = y }
        val b = bubble
        if (b == null) {
            val v = FrameLayout(this)
            val img = ImageView(this).apply {
                val p = (dm.density * 12).toInt(); setPadding(p, p, p, p)
                importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
            }
            v.addView(img, FrameLayout.LayoutParams(size, size))
            v.setOnClickListener { tap() }
            v.setOnLongClickListener { toggleMode(); true }
            bubble = v; icon = img
            wm.addView(v, lp)
        } else wm.updateViewLayout(b, lp)
        render()
    }

    private fun hide() {
        spin?.cancel(); spin = null
        bubble?.let { runCatching { wm.removeView(it) } }
        bubble = null; icon = null
    }

    private fun render() {
        val v = bubble ?: return
        val img = icon ?: return
        val mode = RecordService.running ?: Settings.mode(this)
        val (bg, res, label) = when (Bus.state) {
            Bus.State.RECORDING -> Triple(0xFFF47700.toInt(), R.drawable.ic_square, "Aufnahme stoppen")
            Bus.State.WORKING -> Triple(0xFF00939D.toInt(), R.drawable.ic_loader, "Wird erkannt")
            Bus.State.IDLE -> Triple(0xFF0F1416.toInt(),
                if (mode == Mode.MEETING) R.drawable.ic_users else R.drawable.ic_mic,
                if (mode == Mode.MEETING) "Meeting starten" else "Diktat starten")
        }
        v.background = GradientDrawable().apply {
            shape = GradientDrawable.OVAL; setColor(bg); setStroke((resources.displayMetrics.density * 2).toInt(), 0xFFF47700.toInt())
        }
        img.setImageResource(res)
        v.contentDescription = label
        spin?.cancel(); spin = null; img.rotation = 0f
        if (Bus.state == Bus.State.WORKING) spin = ObjectAnimator.ofFloat(img, View.ROTATION, 0f, 360f).apply {
            duration = 900; repeatCount = ValueAnimator.INFINITE; start()
        }
    }

    private fun tap() {
        when (Bus.state) {
            Bus.State.IDLE -> RecordService.start(this, Settings.mode(this))
            Bus.State.RECORDING -> RecordService.stop(this)
            Bus.State.WORKING -> {}
        }
    }

    private fun toggleMode() {
        if (Bus.state != Bus.State.IDLE) return
        val m = if (Settings.mode(this) == Mode.DIKTAT) Mode.MEETING else Mode.DIKTAT
        Settings.setMode(this, m)
        Toast.makeText(this, if (m == Mode.MEETING) "Modus: Meeting" else "Modus: Diktat", Toast.LENGTH_SHORT).show()
        render()
    }

    /** Fügt am Cursor ein; geht das nicht, über Einfügen aus der Zwischenablage; sonst bleibt der Text dort. */
    private fun insert(text: String) {
        val n = target
        if (n != null && n.refresh() && n.isEditable && !n.isPassword) {
            val (merged, cursor) = TextMerge.insert(n.text?.toString(), n.isShowingHintText,
                n.textSelectionStart, n.textSelectionEnd, text)
            val ok = n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, Bundle().apply {
                putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, merged)
            })
            if (ok) {
                n.performAction(AccessibilityNodeInfo.ACTION_SET_SELECTION, Bundle().apply {
                    putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_START_INT, cursor)
                    putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_END_INT, cursor)
                })
                return
            }
            toClipboard(text)
            if (n.performAction(AccessibilityNodeInfo.ACTION_PASTE)) return
        } else toClipboard(text)
        Toast.makeText(this, "Text liegt in der Zwischenablage", Toast.LENGTH_SHORT).show()
    }

    private fun toClipboard(text: String) {
        (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Diktat", text))
    }
}
