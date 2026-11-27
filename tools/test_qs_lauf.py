"""A-030: Tests für die QS-Auswertung (nur Zahlen, keine Inhalte)."""
import unittest

import qs_lauf


class VersatzTests(unittest.TestCase):
    def test_versatz_aus_uebereinstimmenden_saetzen(self):
        ref = [(100, 'heute sprechen wir über das neue betriebssystem für kunden'),
               (130, 'danach zeigt andre die demo mit vielen beispielen aus amerika')]
        app = [(10.0, 12.0, 'heute sprechen wir über das neue betriebssystem für kunden'),
               (40.0, 44.0, 'danach zeigt andre die demo mit vielen beispielen aus amerika')]
        versatz, treffer = qs_lauf.versatz(ref, app)
        self.assertEqual(versatz, 90)
        self.assertEqual(treffer, 2)

    def test_ohne_treffer_kein_versatz(self):
        versatz, treffer = qs_lauf.versatz([(0, 'ganz anderer text hier ohne bezug')],
                                           [(0.0, 1.0, 'völlig unterschiedliche wörter stehen in dieser zeile')])
        self.assertIsNone(versatz)
        self.assertEqual(treffer, 0)


class SprachanteilTests(unittest.TestCase):
    def test_englischanteil(self):
        self.assertEqual(qs_lauf.englischanteil('the system and you can see it'), 100)
        self.assertEqual(qs_lauf.englischanteil('das system und ich sehe es nicht'), 0)
        self.assertEqual(qs_lauf.englischanteil(''), 0)


class LaufvergleichTests(unittest.TestCase):
    def test_identische_laeufe(self):
        a = {'segments': [{'start': 0, 'end': 1, 'text': 'eins zwei drei'}], 'rawText': 'eins zwei drei'}
        r = qs_lauf.laufvergleich(a, a)
        self.assertEqual(r['abweichung_zum_vorlauf_%'], 0.0)
        self.assertTrue(r['rohtext_identisch'])

    def test_abweichender_lauf(self):
        a = {'segments': [{'start': 0, 'end': 1, 'text': 'eins zwei drei vier'}], 'rawText': 'x'}
        b = {'segments': [{'start': 0, 'end': 1, 'text': 'eins zwei drei fünf'}], 'rawText': 'y'}
        r = qs_lauf.laufvergleich(a, b)
        self.assertEqual(r['abweichung_zum_vorlauf_%'], 25.0)
        self.assertFalse(r['rohtext_identisch'])


if __name__ == '__main__':
    unittest.main()
