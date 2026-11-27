"""A-033: Tests für den Mini-PC-Verarbeiter (reine Logik, ohne Modelle)."""
import unittest

import va_worker


class StueckplanungTests(unittest.TestCase):
    def test_schneidet_in_der_stille(self):
        # Stille bei 20–21 s: Schnitt in deren Mitte, nicht hart bei 28 s.
        plan = va_worker.plan_chunks(40.0, [(20.0, 21.0)], max_len=28.0)
        self.assertEqual(plan, [(0.0, 20.5), (20.5, 40.0)])

    def test_ohne_stille_harter_schnitt(self):
        plan = va_worker.plan_chunks(60.0, [], max_len=28.0)
        self.assertEqual(plan, [(0.0, 28.0), (28.0, 56.0), (56.0, 60.0)])

    def test_stuecke_ueberschreiten_nie_die_hoechstlaenge(self):
        stille = [(5.0, 5.5), (12.0, 12.5), (31.0, 32.0), (70.0, 71.0)]
        plan = va_worker.plan_chunks(100.0, stille, max_len=28.0)
        self.assertTrue(all(e - s <= 28.0 + 1e-9 for s, e in plan))
        self.assertEqual(plan[0][0], 0.0)
        self.assertEqual(plan[-1][1], 100.0)
        self.assertTrue(all(a[1] == b[0] for a, b in zip(plan, plan[1:])))

    def test_stille_parser(self):
        log = ("[silencedetect @ 0x1] silence_start: 3.5\n"
               "[silencedetect @ 0x1] silence_end: 4.25 | silence_duration: 0.75\n")
        self.assertEqual(va_worker.parse_silences(log), [(3.5, 4.25)])


class TextteilungTests(unittest.TestCase):
    def test_teilt_an_satzgrenzen_nahe_der_ziellaenge(self):
        text = ' '.join(['Satz Nummer %d ist hier.' % i for i in range(200)])
        teile = va_worker.text_chunks(text, target=300, minimum=200)
        self.assertTrue(all(len(t) <= 400 for t in teile))
        self.assertEqual(' '.join(teile), text)


class SprachgruppenTests(unittest.TestCase):
    def test_gleiche_sprache_wird_zusammengefasst(self):
        plan = [(0, 28), (28, 56), (56, 80), (80, 100)]
        langs = ['german', 'german', 'english', 'english']
        self.assertEqual(va_worker.group_by_language(plan, langs),
                         [(0, 56, 'de'), (56, 100, 'en')])

    def test_fremde_sprache_uebernimmt_nachbarn(self):
        plan = [(0, 28), (28, 56), (56, 80)]
        langs = ['english', 'portuguese', 'english']
        self.assertEqual(va_worker.group_by_language(plan, langs), [(0, 80, 'en')])

    def test_gruppen_haben_hoechstlaenge(self):
        plan = [(i * 28, (i + 1) * 28) for i in range(30)]
        groups = va_worker.group_by_language(plan, ['german'] * 30, max_len=300)
        self.assertTrue(all(e - s <= 300 for s, e, _ in groups))
        self.assertEqual(groups[0][0], 0)
        self.assertEqual(groups[-1][1], 840)

    def test_ohne_erlaubte_sprache_gilt_deutsch(self):
        self.assertEqual(va_worker.group_by_language([(0, 10)], ['japanese']), [(0, 10, 'de')])


class ZusammenhangTests(unittest.TestCase):
    def test_nimmt_den_schluss_des_vorigen_textes(self):
        segs = [{'text': 'Erster Satz.'}, {'text': 'Zweiter Satz mit mehr Inhalt.'}]
        self.assertEqual(va_worker.context_prompt(segs, max_chars=21), 'Satz mit mehr Inhalt.')

    def test_ohne_vorigen_text_kein_zusammenhang(self):
        self.assertEqual(va_worker.context_prompt([], max_chars=200), '')

    def test_schneidet_an_wortgrenze(self):
        segs = [{'text': 'eins zwei drei vier'}]
        self.assertEqual(va_worker.context_prompt(segs, max_chars=12), 'drei vier')


class SherpaAusgabeTests(unittest.TestCase):
    def test_liest_texte_in_eingabereihenfolge(self):
        out = ("Done!\nC:\\a\\0.wav\n----\nC:\\a\\1.wav\n----\nnum threads: 16\n"
               '{"lang": "", "text": "Alles hat ein Ende.", "timestamps": [0.0]}\n'
               '{"lang": "", "text": " Ask not.", "timestamps": [0.0]}\n')
        self.assertEqual(va_worker.parse_sherpa(out, 2), ['Alles hat ein Ende.', 'Ask not.'])

    def test_falsche_anzahl_ist_fehler(self):
        with self.assertRaises(RuntimeError):
            va_worker.parse_sherpa('{"text": "a"}\n', 2)


class BereinigungTests(unittest.TestCase):
    def test_nummerierte_zeilen_hin_und_zurueck(self):
        segs = [{'start': 0, 'end': 1, 'text': 'ich hab das gesehn'}, {'start': 1, 'end': 2, 'text': 'okay'}]
        prompt = va_worker.cleanup_input(segs)
        self.assertEqual(prompt, '1| ich hab das gesehn\n2| okay')
        antwort = '1| Ich hab das gesehen.\n2| Okay.'
        self.assertEqual(va_worker.apply_cleanup(segs, antwort),
                         [{'start': 0, 'end': 1, 'text': 'Ich hab das gesehen.'}, {'start': 1, 'end': 2, 'text': 'Okay.'}])

    def test_fehlende_oder_zusaetzliche_zeilen_lassen_original_stehen(self):
        segs = [{'start': 0, 'end': 1, 'text': 'a'}, {'start': 1, 'end': 2, 'text': 'b'}]
        self.assertEqual(va_worker.apply_cleanup(segs, '1| A'), segs)
        self.assertEqual(va_worker.apply_cleanup(segs, '1| A\n2| B\n3| C'), segs)

    def test_stark_veraenderte_zeile_bleibt_original(self):
        # Schutz gegen Umformulieren/Erfinden: mehr als die Hälfte der Wörter neu → Original.
        segs = [{'start': 0, 'end': 1, 'text': 'wir treffen uns am montag'}]
        self.assertEqual(va_worker.apply_cleanup(segs, '1| Die Firma plant eine große Feier im Sommer'), segs)


class VoxtralTests(unittest.TestCase):
    def test_anfrage_enthaelt_ton_und_wortlaut_anweisung(self):
        body = va_worker.voxtral_payload('QUJD')
        msg = body['messages'][0]['content']
        self.assertEqual(msg[0], {'type': 'input_audio', 'input_audio': {'data': 'QUJD', 'format': 'wav'}})
        self.assertIn('wörtlich', msg[1]['text'])
        self.assertIn('Originalsprache', msg[1]['text'])
        self.assertEqual(body['temperature'], 0)

    def test_antwort_ohne_anfuehrungszeichen(self):
        self.assertEqual(va_worker.voxtral_text('"Alles hat ein Ende."'), 'Alles hat ein Ende.')
        self.assertEqual(va_worker.voxtral_text('  Text  '), 'Text')


class NemoAusgabeTests(unittest.TestCase):
    def _w(self, word, start, end, speaker=None):
        d = {'word': word, 'start': start, 'end': end, 'confidence': 1}
        if speaker is not None:
            d['speaker'] = speaker
        return d

    def test_woerter_werden_an_pausen_zu_abschnitten_mit_versatz(self):
        r = {'text': 'Hallo zusammen. Wie geht es?', 'words': [
            self._w('Hallo', 0.0, 0.4), self._w('zusammen.', 0.5, 1.0),
            self._w('Wie', 2.5, 2.7), self._w('geht', 2.8, 3.0), self._w('es?', 3.1, 3.3)]}
        self.assertEqual(va_worker.nemo_segments(r, offset=100.0), [
            {'start': 100.0, 'end': 101.0, 'text': 'Hallo zusammen.'},
            {'start': 102.5, 'end': 103.3, 'text': 'Wie geht es?'}])

    def test_lange_rede_ohne_pause_wird_nach_hoechstzahl_geteilt(self):
        r = {'text': '', 'words': [self._w(f'w{i}', i * 0.3, i * 0.3 + 0.2) for i in range(30)]}
        segs = va_worker.nemo_segments(r, offset=0.0, max_words=12)
        self.assertEqual([len(s['text'].split()) for s in segs], [12, 12, 6])

    def test_sprecherwechsel_beginnt_neuen_abschnitt(self):
        r = {'text': '', 'words': [self._w('ja', 0.0, 0.2, 1), self._w('genau', 0.3, 0.5, 2)]}
        segs = va_worker.nemo_segments(r, offset=0.0)
        self.assertEqual([(s['text'], s.get('speaker')) for s in segs], [('ja', 1), ('genau', 2)])

    def test_ohne_wortzeiten_ein_abschnitt_ueber_das_stueck(self):
        r = {'text': ' Alles klar. ', 'duration': 4.0}
        self.assertEqual(va_worker.nemo_segments(r, offset=10.0), [{'start': 10.0, 'end': 14.0, 'text': 'Alles klar.'}])

    def test_unvollstaendige_wortzeiten_nehmen_den_ganzen_text(self):
        # Wortzuordnung deckt nur einen Teil des Texts ab: lieber grobe Zeit als fehlender Text.
        r = {'text': 'eins zwei drei vier fünf sechs sieben acht neun zehn', 'duration': 20.0,
             'words': [self._w('eins', 0.0, 0.2), self._w('zwei', 0.3, 0.5)]}
        self.assertEqual(va_worker.nemo_segments(r, offset=0.0),
                         [{'start': 0.0, 'end': 20.0, 'text': 'eins zwei drei vier fünf sechs sieben acht neun zehn'}])

    def test_leere_ausgabe_ergibt_nichts(self):
        self.assertEqual(va_worker.nemo_segments({'text': '', 'words': []}, offset=0.0), [])


class QwenTests(unittest.TestCase):
    def test_anfrage_nur_mit_ton(self):
        body = va_worker.asr_payload('QUJD')
        self.assertEqual(body['messages'][0]['content'],
                         [{'type': 'input_audio', 'input_audio': {'data': 'QUJD', 'format': 'wav'}}])
        self.assertEqual(body['temperature'], 0)

    def test_anfrage_mit_anweisung_nach_dem_ton(self):
        body = va_worker.asr_payload('QUJD', 'Transcribe.')
        self.assertEqual(body['messages'][0]['content'],
                         [{'type': 'input_audio', 'input_audio': {'data': 'QUJD', 'format': 'wav'}},
                          {'type': 'text', 'text': 'Transcribe.'}])

    def test_sprache_aus_dem_denkblock(self):
        self.assertEqual(va_worker.qwen_reasoning_language('language German'), 'de')
        self.assertEqual(va_worker.qwen_reasoning_language(' language English\n'), 'en')
        self.assertEqual(va_worker.qwen_reasoning_language(None), '?')

    def test_sprachnamen_werden_zu_kuerzeln(self):
        self.assertEqual(va_worker.qwen_code('German'), 'de')
        self.assertEqual(va_worker.qwen_code('English'), 'en')
        self.assertEqual(va_worker.qwen_code(None), '?')

    def test_feste_sprache_wird_zum_qwen_namen(self):
        self.assertEqual(va_worker.qwen_language('de'), 'German')
        self.assertIsNone(va_worker.qwen_language('auto'))


class SprachgruppenStueckeTests(unittest.TestCase):
    def test_stuecke_bleiben_in_ihrer_gruppe_und_tragen_deren_sprache(self):
        gruppen = [(0.0, 45.0, 'de'), (45.0, 70.0, 'en')]
        stille = [(20.0, 21.0), (60.0, 61.0)]
        self.assertEqual(va_worker.chunks_in_groups(gruppen, stille, max_len=28.0),
                         [(0.0, 20.5, 'de'), (20.5, 45.0, 'de'), (45.0, 70.0, 'en')])

    def test_ohne_stille_harte_schnitte_innerhalb_der_gruppe(self):
        self.assertEqual(va_worker.chunks_in_groups([(10.0, 70.0, 'en')], [], max_len=28.0),
                         [(10.0, 38.0, 'en'), (38.0, 66.0, 'en'), (66.0, 70.0, 'en')])


class MtmdAusgabeTests(unittest.TestCase):
    def test_qwen_format_mit_sprache(self):
        self.assertEqual(va_worker.mtmd_text('language German<asr_text>Hallo zusammen.\n'), ('de', 'Hallo zusammen.'))

    def test_reiner_text(self):
        self.assertEqual(va_worker.mtmd_text('  Hello there.  \n\n'), ('?', 'Hello there.'))

    def test_leer(self):
        self.assertEqual(va_worker.mtmd_text(''), ('?', ''))

    def test_statuszeilen_des_streamings_fallen_weg(self):
        out = ('Transcribing 51.7 s of audio, fed in chunks of 320 ms\n\n Das ist der Text.\n\n'
               'run_audio_stream: 657 tokens, 51.66 s audio in 25.83 s (2.00x realtime)\n'
               'run_audio_stream: encoder 10.90 s, decoder 14.93 s, 39.3 ms per 80 ms step')
        self.assertEqual(va_worker.mtmd_text(out), ('?', 'Das ist der Text.'))


if __name__ == '__main__':
    unittest.main()
