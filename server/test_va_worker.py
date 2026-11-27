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


if __name__ == '__main__':
    unittest.main()
