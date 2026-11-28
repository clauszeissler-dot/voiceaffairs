package de.kiaffairs.voiceaffairs

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class WavTest {
    @Test fun kopf_und_laenge_stimmen() {
        val wav = Wav.encode(ShortArray(16000) { 1 }, 16000)
        assertEquals(44 + 32000, wav.size)
        assertEquals("RIFF", String(wav, 0, 4))
        assertEquals("WAVE", String(wav, 8, 4))
        // Abtastrate little-endian an Byte 24
        assertEquals(16000, (wav[24].toInt() and 0xff) or ((wav[25].toInt() and 0xff) shl 8) or ((wav[26].toInt() and 0xff) shl 16))
        assertEquals(1, wav[22].toInt())   // Mono
        assertEquals(16, wav[34].toInt())  // 16 Bit
    }
}

class FensterTest {
    @Test fun lange_aufnahme_in_600_s_fenster() {
        val f = Windows.split(16000 * 1500, 16000, 600.0)
        assertEquals(3, f.size)
        assertEquals(0 until 16000 * 600, f[0].range)
        assertEquals(600.0, f[1].offsetSeconds, 1e-9)
        assertEquals(16000 * 1200 until 16000 * 1500, f[2].range)
    }

    @Test fun kurzes_diktat_ein_fenster() {
        assertEquals(1, Windows.split(16000 * 5, 16000, 600.0).size)
    }

    @Test fun leer_ergibt_keine_fenster() {
        assertTrue(Windows.split(0, 16000, 600.0).isEmpty())
    }
}

class AnfrageTest {
    @Test fun nie_eine_feste_sprache_sonst_umgeht_der_mini_pc_die_sprachabschnitte() {
        for (m in Mode.values()) {
            val f = Request.fields(m)
            assertFalse(f.any { it.first == "language" })
            assertTrue(f.contains("response_format" to "verbose_json"))
        }
    }

    @Test fun multipart_mit_feldern_und_datei_zuletzt() {
        val body = String(Multipart.body("b", listOf("model" to "whisper"), byteArrayOf(65, 66)), Charsets.ISO_8859_1)
        assertEquals(
            "--b\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nwhisper\r\n" +
                "--b\r\nContent-Disposition: form-data; name=\"file\"; filename=\"audio.wav\"\r\nContent-Type: audio/wav\r\n\r\nAB\r\n--b--\r\n",
            body)
    }
}

class AntwortTest {
    @Test fun segmente_mit_versatz_und_ohne_leere() {
        val json = """{"text":" Hallo Welt","segments":[{"start":0.0,"end":1.5,"text":" Hallo"},{"start":1.5,"end":2.0,"text":"  "},{"start":2.0,"end":3.0,"text":" Welt"}]}"""
        val r = Transcript.parse(json, 600.0)
        assertEquals("Hallo Welt", r.text)
        assertEquals(listOf(Segment(600.0, 601.5, "Hallo"), Segment(602.0, 603.0, "Welt")), r.segments)
    }

    @Test fun ohne_segmente_nur_text() {
        val r = Transcript.parse("""{"text":"Nur Text"}""", 0.0)
        assertEquals("Nur Text", r.text)
        assertTrue(r.segments.isEmpty())
    }

    @Test fun protokoll_mit_zeitmarken() {
        val t = Transcript.toText(listOf(Segment(0.0, 1.0, "Hallo"), Segment(3725.0, 3726.0, "Ende")))
        assertEquals("[00:00:00] Hallo\n[01:02:05] Ende\n", t)
    }
}

class EinfuegenTest {
    @Test fun am_cursor_mit_leerzeichen() {
        val (text, cursor) = TextMerge.insert("Hallo", false, 5, 5, "Welt")
        assertEquals("Hallo Welt", text)
        assertEquals(10, cursor)
    }

    @Test fun ersetzt_markierung() {
        val (text, cursor) = TextMerge.insert("Hallo alte Welt", false, 6, 10, "neue")
        assertEquals("Hallo neue Welt", text)
        assertEquals(10, cursor)
    }

    @Test fun platzhaltertext_zaehlt_als_leer() {
        val (text, cursor) = TextMerge.insert("Nachricht schreiben", true, 0, 0, "Hallo")
        assertEquals("Hallo", text)
        assertEquals(5, cursor)
    }

    @Test fun ohne_auswahl_ans_ende() {
        val (text, _) = TextMerge.insert("Hallo", false, -1, -1, "Welt")
        assertEquals("Hallo Welt", text)
    }

    @Test fun kein_doppeltes_leerzeichen_und_vor_folgetext() {
        val (text, _) = TextMerge.insert("Hallo da", false, 6, 6, "du")
        assertEquals("Hallo du da", text)
    }
}

class PegelTest {
    @Test fun nullen_gelten_als_stumm() {
        assertTrue(Level.isSilent(ShortArray(16000)))
    }

    @Test fun sprache_ist_nicht_stumm() {
        val s = ShortArray(16000) { if (it % 2 == 0) 800 else -800 }
        assertFalse(Level.isSilent(s))
    }
}

class EndpunktTest {
    @Test fun https_endpunkt_wird_angenommen() {
        val e = Endpoint.parse("https://desktop-l99h3an.tail74f2e6.ts.net:8445/v1/")!!
        assertEquals("https://desktop-l99h3an.tail74f2e6.ts.net:8445/v1/audio/transcriptions", e.transcriptions)
        assertEquals("https://desktop-l99h3an.tail74f2e6.ts.net:8445/", e.health)
    }

    @Test fun http_und_kaputte_adressen_abgelehnt() {
        assertNull(Endpoint.parse("http://desktop-l99h3an.tail74f2e6.ts.net:8445/v1"))
        assertNull(Endpoint.parse("https://user:pw@host/v1"))
        assertNull(Endpoint.parse("kein url"))
        assertNull(Endpoint.parse("https:///v1"))
    }
}
